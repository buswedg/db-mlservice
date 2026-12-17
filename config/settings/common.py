import json
import os
from datetime import timedelta
from pathlib import Path

from config.logger import build_logging_config


def env_bool(name: str, default: bool = False) -> bool:
    """Parse a boolean environment variable."""
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in ("true", "1", "yes")


def env_int(name: str, default: int) -> int:
    """Parse an integer environment variable, falling back to default when unset or blank."""
    value = os.getenv(name, "").strip()
    return int(value) if value else default


def env_list(name: str, default: str = "") -> list[str]:
    """Parse a comma-separated environment variable into stripped non-empty items."""
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


# PATHS
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/stable/ref/settings/#base-dir

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# CORE
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/stable/ref/settings/#secret-key

DEBUG = env_bool("DJANGO_DEBUG")
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "").strip()
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS")

ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "").strip()
ADMINS = [("Admin", ADMIN_EMAIL)] if ADMIN_EMAIL else []
DEFAULT_FROM_EMAIL = os.getenv("DJANGO_DEFAULT_FROM_EMAIL") or ADMIN_EMAIL or "webmaster@localhost"

# APPLICATION DEFINITION
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/stable/ref/settings/#installed-apps

DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.forms",
]

THIRD_PARTY_APPS = [
    "django_celery_beat",
    "rest_framework",
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",
]

LOCAL_APPS = [
    "apps.account.apps.AccountConfig",
    "apps.core.apps.CoreConfig",
    "apps.endpoints.apps.EndpointsConfig",
    "apps.log.apps.LogConfig",
    "apps.ml.apps.MLConfig",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

FORM_RENDERER = "django.forms.renderers.TemplatesSetting"
AUTH_USER_MODEL = "account.User"
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"
X_FRAME_OPTIONS = "SAMEORIGIN"

PASSWORD_RESET_TIMEOUT = env_int("DJANGO_PASSWORD_RESET_TIMEOUT", 60 * 60 * 24)
SESSION_COOKIE_AGE = env_int("DJANGO_SESSION_COOKIE_AGE", 60 * 60 * 24 * 30)
MAX_UPLOAD_SIZE = env_int("DJANGO_MAX_UPLOAD_SIZE", 4 * 1024 * 1024)

# MIDDLEWARE
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/stable/ref/settings/#middleware

MIDDLEWARE = [
    "config.health.HealthCheckMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# URLS & WSGI / ASGI
# ------------------------------------------------------------------------------

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# TEMPLATES
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/stable/ref/settings/#templates

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.template.context_processors.media",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# DATABASES
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/stable/ref/settings/#databases

DATABASES = {
    "default": {
        "ENGINE": os.getenv("DB_ENGINE") or os.getenv("DJANGO_DB_ENGINE", "django.db.backends.postgresql"),
        "NAME": os.getenv("DB_NAME") or os.getenv("DJANGO_DB_NAME", "postgres"),
        "USER": os.getenv("DB_USERNAME") or os.getenv("DJANGO_DB_USER", "postgres"),
        "PASSWORD": os.getenv("DB_PASSWORD") or os.getenv("DJANGO_DB_PASSWORD", ""),
        "HOST": os.getenv("DB_HOST") or os.getenv("DJANGO_DB_HOST", "db"),
        "PORT": os.getenv("DB_PORT") or os.getenv("DJANGO_DB_PORT", "5432"),
        "CONN_MAX_AGE": env_int("DJANGO_DB_CONN_MAX_AGE", 60),
        "CONN_HEALTH_CHECKS": True,
        "OPTIONS": json.loads(os.getenv("DB_OPTIONS", "{}")),
    }
}

# AUTHENTICATION & PASSWORDS
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/stable/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# INTERNATIONALIZATION
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/stable/topics/i18n/

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# STATIC & STORAGES
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/stable/howto/static-files/

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "private": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

# CELERY
# ------------------------------------------------------------------------------
# https://docs.celeryq.dev/en/stable/django/first-steps-with-django.html

CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL") or os.getenv("DJANGO_CELERY_BROKER_URL", "redis://redis:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND") or os.getenv(
    "DJANGO_CELERY_RESULT_BACKEND", "redis://redis:6379/0"
)
CELERY_BEAT_SCHEDULER = os.getenv("CELERY_BEAT_SCHEDULER") or os.getenv(
    "DJANGO_CELERY_BEAT_SCHEDULER", "django_celery_beat.schedulers.DatabaseScheduler"
)
CELERY_TASK_ALWAYS_EAGER = env_bool("DJANGO_CELERY_TASK_ALWAYS_EAGER")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_ENABLE_UTC = True
CELERY_TIMEZONE = TIME_ZONE

# DJANGO REST FRAMEWORK & SIMPLE JWT
# ------------------------------------------------------------------------------
# https://www.django-rest-framework.org/

REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": (
        "rest_framework.renderers.JSONRenderer",
        "rest_framework.renderers.BrowsableAPIRenderer",
    ),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework.authentication.BasicAuthentication",
        "rest_framework.authentication.TokenAuthentication",
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=5),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=14),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": False,
    "ALGORITHM": "HS256",
    "VERIFYING_KEY": None,
    "AUTH_HEADER_TYPES": ("JWT",),
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",
    "AUTH_TOKEN_CLASSES": ("rest_framework_simplejwt.tokens.AccessToken",),
    "TOKEN_TYPE_CLAIM": "token_type",
}

# SENTRY
# ------------------------------------------------------------------------------
# https://docs.sentry.io/platforms/python/integrations/django/

SENTRY_ENABLED = env_bool("SENTRY_ENABLED")
if SENTRY_ENABLED:
    try:
        import sentry_sdk
        from sentry_sdk.integrations.django import DjangoIntegration
    except ImportError:
        sentry_sdk = None
    else:
        MIDDLEWARE.append("apps.core.middleware.SentryUserMiddleware")
        sentry_sdk.init(
            dsn=os.getenv("SENTRY_DSN", ""),
            integrations=[DjangoIntegration()],
            traces_sample_rate=float(os.getenv("SENTRY_TRACES_SAMPLE_RATE", "0.1")),
            send_default_pii=True,
            release=os.getenv("SENTRY_RELEASE", "1.0.0"),
        )

# LOGGING
# ------------------------------------------------------------------------------
# https://docs.djangoproject.com/en/stable/topics/logging/

LOGGING = build_logging_config(BASE_DIR, debug=DEBUG)
