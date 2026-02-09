"""WSGI config for fed_memes project."""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "fed_memes.settings.local")

application = get_wsgi_application()
