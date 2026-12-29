"""Production settings: debug off and Neon Postgres."""

import os
import sys

import dj_database_url

from .base import *

DEBUG = False

ALLOWED_HOSTS = []


RENDER_EXTERNAL_HOSTNAME = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

# WhiteNoise serves STATIC_ROOT. It has to come right after SecurityMiddleware.
MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

STATIC_URL = "/static/"

if not DEBUG:
    STATIC_ROOT = os.path.join(BASE_DIR, "staticfiles")

    # Creates gzip and Brotli copies and adds a content hash to file names.
    # Needs collectstatic to be run with these settings on every deploy.
    STORAGES = {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": (
                "whitenoise.storage.CompressedManifestStaticFilesStorage"
            ),
        },
    }

SECRET_KEY = os.environ["SECRET_KEY"]

database_url = os.environ["DATABASE_URL"]

# DATABASE_URL is pooled. Schema changes, including the test database
# setup, need the direct connection.
if sys.argv[1:2] in (["migrate"], ["test"]):
    database_url = os.environ.get("DATABASE_URL_UNPOOLED", database_url)

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ["POSTGRES_DB"],
        "USER": os.environ["POSTGRES_USER"],
        "PASSWORD": os.environ["POSTGRES_PASSWORD"],
        "HOST": os.environ["POSTGRES_HOST"],
        "PORT": os.environ["POSTGRES_DB_PORT"],
        "OPTIONS": {
            "sslmode": "require",
        },
    }
}
