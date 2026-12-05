from django.db import transaction
from django.db.models import Count, F
from django.shortcuts import get_object_or_404
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from .matching import enqueue
from .models import Job, MatchingRun, MatchingResult
from .views import Resource, Pages, EDITORS, integer


class RunData(serializers.ModelSerializer):
    total = serializers.IntegerField(read_only=True)

    class Meta:
        model = MatchingRun
        exclude = ["signature"]


class ResultData(serializers.ModelSerializer):
    candidate = serializers.CharField(source="application.candidate.username")
    resume_number = serializers.IntegerField(source="version.number")

    class Meta:
        model = MatchingResult
        fields = "__all__"


class Runs(Resource):
    roles = ("recruiter",)
    serializer_class = RunData

    def get_queryset(self):
        qs = MatchingRun.objects.filter(
            job__organization__members__user=self.request.user
        ).annotate(total=Count("results"))
        job = self.request.query_params.get("job")
        return qs.filter(job_id=integer(job)) if job else qs

    @transaction.atomic
    def create(self, request):
        job = get_object_or_404(
            Job.objects.select_for_update(),
            pk=integer(request.data.get("job")),
            organization__members__user=request.user,
        )
        self.org(job.organization_id, EDITORS)
        if job.status != "published":
            raise ValidationError("Choose a published vacancy.")
        profile = request.data.get("profile", "general-it")
        if profile not in ("general-it", "uniform"):
            raise ValidationError("Unknown weighting profile.")
        run = enqueue(job, request.user, profile)
        return Response(
            RunData(self.get_queryset().get(pk=run.pk)).data,
            status=202 if run.status in ("queued", "running") else 200,
        )


class ResultPages(Pages):
    page_size_query_param = "limit"
    max_page_size = 100


class RankedOrdering(OrderingFilter):
    def filter_queryset(self, request, queryset, view):
        terms = self.get_ordering(request, queryset, view)
        fields = [
            F(term.lstrip("-")).desc(nulls_last=True)
            if term.startswith("-")
            else F(term).asc(nulls_last=True)
            for term in terms
        ]
        return queryset.order_by(*fields, "application_id")


class Results(Resource):
    filter_backends = [SearchFilter, RankedOrdering]
    roles = ("recruiter",)
    serializer_class = ResultData
    pagination_class = ResultPages
    search_fields = ["application__candidate__username"]
    ordering_fields = ["rank", "score", "application_id"]
    ordering = ["rank", "application_id"]

    def get_queryset(self):
        qs = (
            MatchingResult.objects.filter(
                run__job__organization__members__user=self.request.user,
                run__status="completed",
            )
            .select_related("application__candidate", "version")
            .defer("version__text")
        )
        run = self.request.query_params.get("run")
        if run:
            qs = qs.filter(run_id=integer(run))
        state = self.request.query_params.get("state")
        if state in ("scored", "review"):
            qs = qs.filter(score__isnull=state == "review")
        return qs
