import hashlib
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Count
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import mixins, serializers, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.response import Response

from .models import (
    Application,
    Entry,
    Event,
    Job,
    JobRevision,
    Membership,
    Note,
    Organization,
    Profile,
    Resume,
    Version,
)
from .parsing import validate_file
from .serializers import (
    ApplicationData,
    EntryData,
    JobData,
    MemberData,
    NoteData,
    OrgData,
    ProfileData,
    VersionData,
)


class Participant(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and request.user.workspace_role in view.roles
        )


class Pages(PageNumberPagination):
    page_size = 12


class Resource(
    mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    roles = ("candidate", "recruiter")
    permission_classes = [Participant]
    pagination_class = Pages
    filter_backends = [SearchFilter, OrderingFilter]
    ordering = ["-id"]
    ordering_fields = ["id"]

    def org(self, pk, roles):
        if self.request.user.workspace_role != "recruiter":
            raise PermissionDenied()
        membership = get_object_or_404(
            Membership, user=self.request.user, organization_id=integer(pk)
        )
        if membership.role not in roles:
            raise PermissionDenied()
        return membership.organization


MANAGERS = ("owner", "admin")
EDITORS = (*MANAGERS, "recruiter")


def integer(value):
    try:
        result = int(str(value))
        if not 0 < result < 2**63:
            raise ValueError()
        return result
    except (TypeError, ValueError):
        raise ValidationError("Expected a positive record ID.")


def profile(user):
    return Profile.objects.get_or_create(user=user)[0]


class Profiles(Resource):
    roles = ("candidate",)
    serializer_class = ProfileData

    def list(self, request):
        return Response(ProfileData(profile(request.user)).data)

    def create(self, request):
        data = ProfileData(profile(request.user), data=request.data, partial=True)
        data.is_valid(raise_exception=True)
        data.save()
        return Response(data.data)

    def get_queryset(self):
        return Profile.objects.filter(user=self.request.user)


class Entries(
    mixins.CreateModelMixin, mixins.UpdateModelMixin, mixins.DestroyModelMixin, Resource
):
    roles = ("candidate",)
    serializer_class = EntryData

    def get_queryset(self):
        return Entry.objects.filter(profile__user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(profile=profile(self.request.user))


class Organizations(Resource):
    roles = ("recruiter",)
    serializer_class = OrgData

    def get_queryset(self):
        return Organization.objects.filter(members__user=self.request.user)

    @transaction.atomic
    def create(self, request):
        data = OrgData(data=request.data)
        data.is_valid(raise_exception=True)
        org = data.save()
        Membership.objects.create(organization=org, user=request.user, role="owner")
        return Response(data.data, status=201)

    def partial_update(self, request, pk=None):
        data = OrgData(self.org(pk, MANAGERS), data=request.data, partial=True)
        data.is_valid(raise_exception=True)
        data.save()
        return Response(data.data)

    @action(detail=True, methods=["get", "post", "delete"])
    def team(self, request, pk=None):
        org = self.get_object()
        if request.method == "GET":
            return Response(
                MemberData(
                    org.members.select_related("user").order_by("id"), many=True
                ).data
            )
        self.org(pk, MANAGERS)
        username = request.data.get("username")
        user = get_object_or_404(
            get_user_model(), username=username, role="recruiter", is_superuser=False
        )
        if org.members.filter(user=user, role="owner").exists():
            raise ValidationError("The owner membership is permanent.")
        if request.method == "DELETE":
            get_object_or_404(org.members, user=user).delete()
            return Response(status=204)
        role = request.data.get("role")
        if role not in ("admin", "recruiter", "reviewer"):
            raise ValidationError("Choose a team role.")
        row, _ = org.members.update_or_create(user=user, defaults={"role": role})
        return Response(MemberData(row).data)


def revision(job, actor):
    JobRevision.objects.create(job=job, actor=actor, snapshot=dict(JobData(job).data))


class Jobs(Resource):
    serializer_class = JobData
    search_fields = ["title", "organization__name", "location"]
    ordering_fields = ["title", "created", "id"]

    def get_queryset(self):
        qs = Job.objects.select_related("organization").prefetch_related("requirements")
        if self.request.user.workspace_role == "candidate":
            qs = qs.filter(status="published", organization__active=True)
        else:
            qs = qs.filter(organization__members__user=self.request.user)
        status = self.request.query_params.get("status")
        return (qs.filter(status=status) if status else qs).annotate(
            applicant_count=Count("applications")
        )

    @transaction.atomic
    def create(self, request):
        org = self.org(request.data.get("organization"), EDITORS)
        data = JobData(data=request.data)
        data.is_valid(raise_exception=True)
        job = data.save(organization=org, creator=request.user)
        revision(job, request.user)
        return Response(data.data, status=201)

    def editable(self, pk):
        job = get_object_or_404(Job.objects.select_for_update(), pk=integer(pk))
        self.org(job.organization_id, EDITORS)
        return job

    @transaction.atomic
    def partial_update(self, request, pk=None):
        job = self.editable(pk)
        if job.status == "closed":
            raise ValidationError("Closed jobs are final.")
        data = JobData(job, data=request.data, partial=True)
        data.is_valid(raise_exception=True)
        data.save()
        revision(job, request.user)
        return Response(data.data)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def transition(self, request, pk=None):
        job = self.editable(pk)
        target = request.data.get("status")
        if (job.status, target) not in [
            ("draft", "published"),
            ("published", "closed"),
        ]:
            raise ValidationError("Invalid job transition.")
        if target == "published" and (
            not job.organization.active
            or (job.deadline and job.deadline < timezone.localdate())
        ):
            raise ValidationError("Check organization status and application deadline.")
        job.status = target
        setattr(job, target, timezone.now())
        job.save()
        revision(job, request.user)
        return Response(JobData(job).data)


class Versions(Resource):
    serializer_class = VersionData
    search_fields = ["resume__label", "filename"]

    def get_queryset(self):
        user = self.request.user
        qs = Version.objects.select_related("resume")
        if user.workspace_role == "candidate":
            return qs.filter(resume__candidate=user)
        return qs.filter(application__job__organization__members__user=user).distinct()

    @transaction.atomic
    def create(self, request):
        if request.user.workspace_role != "candidate":
            raise PermissionDenied()
        upload = request.FILES.get("file")
        label = serializers.CharField(max_length=120).run_validation(
            request.data.get("label")
        )
        if not upload:
            raise ValidationError("Choose a resume file.")
        suffix = validate_file(upload)
        resume, _ = Resume.objects.get_or_create(candidate=request.user, label=label)
        resume = Resume.objects.select_for_update().get(pk=resume.pk)
        version = Version(
            resume=resume,
            number=resume.version_set.count() + 1,
            filename=upload.name,
            size=upload.size,
            digest=hashlib.sha256(upload.read()).hexdigest(),
        )
        upload.seek(0)
        version.file.save(uuid4().hex + suffix, upload, save=False)
        try:
            version.save()
        except Exception:
            version.file.delete(save=False)
            raise
        return Response(VersionData(version).data, status=201)

    @action(detail=True)
    def download(self, request, pk=None):
        version = self.get_object()
        response = FileResponse(
            version.file.open("rb"), as_attachment=True, filename=version.filename
        )
        response["Cache-Control"] = "private, no-store"
        return response


FLOW = {
    "Applied": ["Under Review", "Rejected"],
    "Under Review": ["Shortlisted", "Rejected"],
    "Shortlisted": ["Interview", "Rejected"],
    "Interview": ["Offered", "Rejected"],
    "Offered": ["Hired", "Rejected"],
}


class Applications(Resource):
    serializer_class = ApplicationData
    search_fields = ["candidate__username", "job__title"]
    ordering_fields = ["id", "created", "updated", "stage"]

    def get_queryset(self):
        qs = Application.objects.select_related(
            "candidate", "job", "revision", "version"
        ).prefetch_related("events")
        if self.request.user.workspace_role == "candidate":
            qs = qs.filter(candidate=self.request.user)
        else:
            qs = qs.filter(job__organization__members__user=self.request.user)
        for key in ("job", "stage"):
            value = self.request.query_params.get(key)
            if value:
                qs = qs.filter(**{key: integer(value) if key == "job" else value})
        return qs

    @transaction.atomic
    def create(self, request):
        if request.user.workspace_role != "candidate":
            raise PermissionDenied()
        job = get_object_or_404(
            Job.objects.select_for_update(),
            pk=integer(request.data.get("job")),
            status="published",
            organization__active=True,
        )
        if job.deadline and job.deadline < timezone.localdate():
            raise ValidationError("Application deadline has passed.")
        version = get_object_or_404(
            Version,
            pk=integer(request.data.get("version")),
            resume__candidate=request.user,
            status="ready",
        )
        if Application.objects.filter(candidate=request.user, job=job).exists():
            raise ValidationError("You already applied to this job.")
        row = Application.objects.create(
            candidate=request.user,
            job=job,
            revision=job.revisions.latest("id"),
            version=version,
        )
        Event.objects.create(application=row, actor=request.user, stage=row.stage)
        return Response(ApplicationData(row).data, status=201)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def transition(self, request, pk=None):
        row = self.get_queryset().select_for_update().filter(pk=integer(pk)).first()
        if row is None:
            raise Http404
        target = request.data.get("stage")
        if request.user.workspace_role == "candidate":
            allowed = ["Withdrawn"] if row.stage in FLOW else []
        else:
            self.org(row.job.organization_id, EDITORS)
            allowed = FLOW.get(row.stage, [])
        if target not in allowed:
            raise ValidationError("Invalid application transition.")
        reason = serializers.CharField(max_length=500, allow_blank=True).run_validation(
            request.data.get("reason", "")
        )
        Event.objects.create(
            application=row,
            actor=request.user,
            previous=row.stage,
            stage=target,
            reason=reason,
        )
        row.stage = target
        row.save()
        row._prefetched_objects_cache.clear()
        return Response(ApplicationData(row).data)

    @action(detail=True)
    def candidate_profile(self, request, pk=None):
        row = self.get_object()
        record = Profile.objects.filter(user=row.candidate).first()
        return Response(ProfileData(record).data if record else {})

    @action(detail=True, methods=["get", "post"])
    def notes(self, request, pk=None):
        if request.user.workspace_role != "recruiter":
            raise PermissionDenied()
        row = self.get_object()
        if request.method == "POST":
            text = serializers.CharField(max_length=2000).run_validation(
                request.data.get("text")
            )
            Note.objects.create(application=row, actor=request.user, text=text)
        return Response(
            NoteData(row.notes.select_related("actor").order_by("id"), many=True).data
        )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def summary(request):
    user = request.user
    if user.workspace_role == "candidate":
        return Response(
            {
                "applications": Application.objects.filter(candidate=user).count(),
                "resume_versions": Version.objects.filter(
                    resume__candidate=user
                ).count(),
                "published_jobs": Job.objects.filter(
                    status="published", organization__active=True
                ).count(),
            }
        )
    if user.workspace_role != "recruiter":
        raise PermissionDenied()
    orgs = Organization.objects.filter(members__user=user)
    return Response(
        {
            "organizations": orgs.count(),
            "published_jobs": Job.objects.filter(
                organization__in=orgs, status="published"
            ).count(),
            "applications": Application.objects.filter(
                job__organization__in=orgs
            ).count(),
        }
    )
