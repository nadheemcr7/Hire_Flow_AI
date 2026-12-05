from .settings import *  # noqa: F403

DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}

# Browser tests run migrations and the API in separate processes.
DATABASES["default"]["NAME"] = env.str("HIREFLOW_TEST_SQLITE", default=":memory:")
CSRF_TRUSTED_ORIGINS = ["http://127.0.0.1:5187"]

from tempfile import mkdtemp
MEDIA_ROOT = env.str("HIREFLOW_TEST_MEDIA", default=mkdtemp(prefix="hireflow-test-media-"))

from pathlib import Path
RESEARCH_RUN_ROOT = Path(MEDIA_ROOT) / "research-runs"
