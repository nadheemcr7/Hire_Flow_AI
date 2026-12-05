from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    role = models.CharField(max_length=12, choices=[("candidate", "Candidate"), ("recruiter", "Recruiter")], default="candidate")

    @property
    def workspace_role(self):
        return "administrator" if self.is_superuser else self.role
