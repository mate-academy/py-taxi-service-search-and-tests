"""Development settings: debug tools and a local SQLite database."""

from .base import *

DEBUG = True

# With DEBUG on, Django allows localhost when this list is empty.
ALLOWED_HOSTS = []

INTERNAL_IPS = [
    "127.0.0.1",
]

INSTALLED_APPS += [
    "debug_toolbar",
    "django_extensions",
]

# The toolbar has to come as early as possible, after SecurityMiddleware.
MIDDLEWARE.insert(1, "debug_toolbar.middleware.DebugToolbarMiddleware")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
