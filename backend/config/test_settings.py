from .settings import *  # noqa: F403

DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}

# Browser tests run migrations and the API in separate processes.
DATABASES["default"]["NAME"] = env.str("HIREFLOW_TEST_SQLITE", default=":memory:")
CSRF_TRUSTED_ORIGINS = ["http://127.0.0.1:5187"]
