from rest_framework import serializers as s

from .models import (
    Application,
    Entry,
    Event,
    Job,
    Membership,
    Note,
    Organization,
    Profile,
    Requirement,
    Version,
)


class EntryData(s.ModelSerializer):
    class Meta:
        model = Entry
        exclude = ["profile"]

    def validate(self, data):
        start = data.get("start", getattr(self.instance, "start", None))
        end = data.get("end", getattr(self.instance, "end", None))
        if start and end and end < start:
            raise s.ValidationError("End date must follow start date.")
        return data


class ProfileData(s.ModelSerializer):
    entries = EntryData(many=True, read_only=True)
    completion = s.SerializerMethodField()

    def get_completion(self, obj):
        checks = [
            obj.headline,
            obj.summary,
            obj.email,
            obj.location,
            obj.entries.filter(kind="education").exists(),
            obj.entries.filter(kind__endswith="skill").exists(),
        ]
        return round(100 * sum(map(bool, checks)) / len(checks))

    class Meta:
        model = Profile
        exclude = ["user"]


class ScopedData(s.ModelSerializer):
    my_role = s.SerializerMethodField()

    def get_my_role(self, obj):
        request = self.context.get("request")
        if not request or request.user.workspace_role != "recruiter":
            return None
        org = (
            obj
            if isinstance(obj, Organization)
            else obj.organization
            if isinstance(obj, Job)
            else obj.job.organization
        )
        return (
            org.members.filter(user=request.user).values_list("role", flat=True).first()
        )


class OrgData(ScopedData):
    class Meta:
        model = Organization
        fields = "__all__"


class MemberData(s.ModelSerializer):
    username = s.CharField(source="user.username", read_only=True)

    class Meta:
        model = Membership
        fields = ["id", "username", "role", "organization"]


class RequirementData(s.ModelSerializer):
    class Meta:
        model = Requirement
        exclude = ["job"]


class JobData(ScopedData):
    requirements = RequirementData(many=True, required=False)
    company = s.CharField(source="organization.name", read_only=True)
    applicant_count = s.IntegerField(read_only=True)

    class Meta:
        model = Job
        fields = "__all__"
        read_only_fields = ["creator", "organization", "status", "published", "closed"]

    def validate(self, data):
        low = data.get("salary_min", getattr(self.instance, "salary_min", None))
        high = data.get("salary_max", getattr(self.instance, "salary_max", None))
        if low is not None and high is not None and low > high:
            raise s.ValidationError("Maximum salary must cover minimum salary.")
        return data

    def save(self, **kwargs):
        requirements = self.validated_data.pop("requirements", None)
        job = super().save(**kwargs)
        if requirements is not None:
            job.requirements.all().delete()
            Requirement.objects.bulk_create(
                [Requirement(job=job, **r) for r in requirements]
            )
        return job


class VersionData(s.ModelSerializer):
    label = s.CharField(source="resume.label", read_only=True)

    class Meta:
        model = Version
        exclude = ["file"]


class EventData(s.ModelSerializer):
    class Meta:
        model = Event
        fields = ["previous", "stage", "reason", "created"]


class NoteData(s.ModelSerializer):
    author = s.CharField(source="actor.username")

    class Meta:
        model = Note
        fields = ["author", "text", "created"]


class ApplicationData(ScopedData):
    username = s.CharField(source="candidate.username")
    title = s.SerializerMethodField()
    resume_version = s.IntegerField(source="version.number")
    events = EventData(many=True)

    class Meta:
        model = Application
        fields = "__all__"

    def get_title(self, obj):
        return obj.revision.snapshot["title"]
