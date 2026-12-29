"""Production settings: debug off and Neon Postgres."""

import os
import sys

import dj_database_url

from .base import *

DEBUG = False

# Comma-separated, e.g. "example.com,www.example.com"
ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("ALLOWED_HOSTS", "").split(",")
    if host.strip()
]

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

database_url = os.environ["DATABASE_URL"]

# DATABASE_URL is pooled. Schema changes, including the test database
# setup, need the direct connection.
if sys.argv[1:2] in (["migrate"], ["test"]):
    database_url = os.environ.get("DATABASE_URL_UNPOOLED", database_url)

DATABASES = {
    "default": dj_database_url.parse(
        database_url,
        conn_health_checks=True,
        # Required behind Neon's pooler (PgBouncer in transaction mode).
        disable_server_side_cursors=True,
    )
}
