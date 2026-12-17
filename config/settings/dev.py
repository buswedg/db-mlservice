import os

from config.logger import build_logging_config

from .common import *

# DEVELOPMENT DEFAULTS
# ------------------------------------------------------------------------------

DEBUG = env_bool("DJANGO_DEBUG", default=True)
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "").strip() or "django-insecure-local-dev-only"
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")
INTERNAL_IPS = ["127.0.0.1"]
LOGGING = build_logging_config(BASE_DIR, debug=DEBUG)
