from django.conf import settings
from django.db import models

USER = settings.AUTH_USER_MODEL


class Profile(models.Model):
    user = models.OneToOneField(USER, on_delete=models.CASCADE)
    headline = models.CharField(max_length=160, blank=True)
    summary = models.TextField(blank=True, max_length=3000)
    location = models.CharField(max_length=160, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    portfolio = models.URLField(blank=True)
    professional_link = models.URLField(blank=True)


class Entry(models.Model):
    profile = models.ForeignKey(
        Profile, on_delete=models.CASCADE, related_name="entries"
    )
    kind = models.CharField(
        max_length=20,
        choices=[
            (k, k)
            for k in (
                "education",
                "experience",
                "technical skill",
                "soft skill",
                "project",
                "certification",
            )
        ],
    )
    title = models.CharField(max_length=160)
    institution = models.CharField(max_length=160, blank=True)
    description = models.TextField(max_length=3000, blank=True)
    start = models.DateField(null=True, blank=True)
    end = models.DateField(null=True, blank=True)
    url = models.URLField(blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(end__gte=models.F("start")),
                name="profile_entry_date_range",
            )
        ]


class Organization(models.Model):
    name = models.CharField(max_length=160)
    description = models.TextField(max_length=4000, blank=True)
    website = models.URLField(blank=True)
    industry = models.CharField(max_length=120, blank=True)
    location = models.CharField(max_length=160, blank=True)
    logo_url = models.URLField(blank=True)
    active = models.BooleanField(default=True)


class Membership(models.Model):
    organization = models.ForeignKey(
        Organization, related_name="members", on_delete=models.CASCADE
    )
    user = models.ForeignKey(USER, on_delete=models.CASCADE)
    role = models.CharField(
        max_length=12,
        choices=[(k, k) for k in ("owner", "admin", "recruiter", "reviewer")],
    )

    class Meta:
        unique_together = ("organization", "user")


class Job(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.PROTECT)
    creator = models.ForeignKey(USER, on_delete=models.PROTECT)
    title = models.CharField(max_length=180)
    description = models.TextField(max_length=12000)
    department = models.CharField(max_length=120, blank=True)
    location = models.CharField(max_length=160, blank=True)
    mode = models.CharField(
        max_length=10,
        choices=[(k, k) for k in ("onsite", "remote", "hybrid")],
        default="onsite",
    )
    employment = models.CharField(max_length=80, default="Full time")
    experience = models.CharField(max_length=180, blank=True)
    education = models.CharField(max_length=180, blank=True)
    salary_min = models.PositiveIntegerField(null=True, blank=True)
    salary_max = models.PositiveIntegerField(null=True, blank=True)
    deadline = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, default="draft", db_index=True)
    published = models.DateTimeField(null=True)
    closed = models.DateTimeField(null=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(salary_min__lte=models.F("salary_max")),
                name="job_salary_range",
            )
        ]


class Requirement(models.Model):
    job = models.ForeignKey(Job, related_name="requirements", on_delete=models.CASCADE)
    text = models.CharField(max_length=300)
    category = models.CharField(max_length=80, default="Skill")
    mandatory = models.BooleanField(default=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("position", "id")


class JobRevision(models.Model):
    job = models.ForeignKey(Job, related_name="revisions", on_delete=models.PROTECT)
    actor = models.ForeignKey(USER, on_delete=models.PROTECT)
    created = models.DateTimeField(auto_now_add=True)
    snapshot = models.JSONField()


class Resume(models.Model):
    candidate = models.ForeignKey(USER, on_delete=models.CASCADE)
    label = models.CharField(max_length=120)

    class Meta:
        unique_together = ("candidate", "label")


class Version(models.Model):
    resume = models.ForeignKey(Resume, on_delete=models.PROTECT)
    number = models.PositiveIntegerField()
    file = models.FileField()
    filename = models.CharField(max_length=180)
    size = models.PositiveIntegerField()
    digest = models.CharField(max_length=64)
    created = models.DateTimeField(auto_now_add=True)
    status = models.CharField(default="queued", max_length=12, db_index=True)
    text = models.TextField(blank=True)
    error = models.CharField(max_length=200, blank=True)
    extractor = models.CharField(max_length=80, blank=True)
    processed = models.DateTimeField(null=True)

    class Meta:
        unique_together = ("resume", "number")


class Application(models.Model):
    candidate = models.ForeignKey(USER, on_delete=models.PROTECT)
    job = models.ForeignKey(Job, on_delete=models.PROTECT, related_name="applications")
    revision = models.ForeignKey(JobRevision, on_delete=models.PROTECT)
    version = models.ForeignKey(Version, on_delete=models.PROTECT)
    stage = models.CharField(default="Applied", max_length=16, db_index=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("candidate", "job")


class Event(models.Model):
    application = models.ForeignKey(
        Application, on_delete=models.CASCADE, related_name="events"
    )
    actor = models.ForeignKey(USER, on_delete=models.PROTECT)
    previous = models.CharField(max_length=16, blank=True)
    stage = models.CharField(max_length=16)
    reason = models.CharField(max_length=500, blank=True)
    created = models.DateTimeField(auto_now_add=True)


class Note(models.Model):
    application = models.ForeignKey(
        Application, on_delete=models.CASCADE, related_name="notes"
    )
    actor = models.ForeignKey(USER, on_delete=models.PROTECT)
    text = models.CharField(max_length=2000)
    created = models.DateTimeField(auto_now_add=True)


class MatchingRun(models.Model):
    job = models.ForeignKey(Job, on_delete=models.PROTECT)
    creator = models.ForeignKey(USER, on_delete=models.PROTECT)
    signature = models.CharField(max_length=64, unique=True)
    configuration = models.JSONField()
    status = models.CharField(max_length=12, default="queued", db_index=True)
    created = models.DateTimeField(auto_now_add=True)
    started = models.DateTimeField(null=True)
    finished = models.DateTimeField(null=True)
    attempts = models.PositiveIntegerField(default=0)
    error = models.CharField(max_length=200, blank=True)


class MatchingResult(models.Model):
    run = models.ForeignKey(MatchingRun, related_name="results", on_delete=models.CASCADE)
    application = models.ForeignKey(Application, on_delete=models.PROTECT)
    revision = models.ForeignKey(JobRevision, on_delete=models.PROTECT)
    version = models.ForeignKey(Version, on_delete=models.PROTECT)
    rank = models.PositiveIntegerField(null=True)
    score = models.FloatField(null=True)
    error = models.CharField(max_length=200, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["run","application"],name="matching_run_application"),
            models.UniqueConstraint(fields=["run","rank"],name="matching_run_rank"),
            models.CheckConstraint(condition=models.Q(score__gte=0,score__lte=1),name="matching_cosine_range"),
        ]
