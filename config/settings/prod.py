import os

from django.core.exceptions import ImproperlyConfigured

from config.logger import build_logging_config

from .common import *

# SECURITY & HTTPS
# ------------------------------------------------------------------------------

DEBUG = False
LOGGING = build_logging_config(BASE_DIR, debug=False)

if not SECRET_KEY or SECRET_KEY.startswith(("django-insecure-", "dev-insecure-")):
    raise ImproperlyConfigured("DJANGO_SECRET_KEY must be set to a non-default secret key in production.")

if not ALLOWED_HOSTS or "*" in ALLOWED_HOSTS:
    raise ImproperlyConfigured("DJANGO_ALLOWED_HOSTS must list explicit hosts (not '*' or empty) in production.")

SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT")
if env_bool("DJANGO_SECURE_PROXY_SSL_HEADER_CHECK"):
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

SESSION_COOKIE_SECURE = env_bool("DJANGO_SESSION_COOKIE_SECURE", default=True)
CSRF_COOKIE_SECURE = env_bool("DJANGO_CSRF_COOKIE_SECURE", default=True)
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")

# PERFORMANCE & CACHING
# ------------------------------------------------------------------------------

GZIP_COMPRESSION_ENABLED = env_bool("DJANGO_GZIP_COMPRESSION_ENABLED")
if GZIP_COMPRESSION_ENABLED:
    MIDDLEWARE.insert(1, "django.middleware.gzip.GZipMiddleware")

REDIS_CACHE_ENABLED = env_bool("DJANGO_REDIS_CACHE_ENABLED")
if REDIS_CACHE_ENABLED:
    MIDDLEWARE.insert(1, "django.middleware.cache.UpdateCacheMiddleware")
    MIDDLEWARE.append("django.middleware.cache.FetchFromCacheMiddleware")
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.redis.RedisCache",
            "LOCATION": os.getenv("REDIS_URL", "redis://redis:6379/1"),
        },
    }
    CACHE_MIDDLEWARE_ALIAS = "default"
    CACHE_MIDDLEWARE_KEY_PREFIX = ""
    CACHE_MIDDLEWARE_SECONDS = 600

# DJANGO REST FRAMEWORK
# ------------------------------------------------------------------------------

REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"] = ("rest_framework.renderers.JSONRenderer",)
