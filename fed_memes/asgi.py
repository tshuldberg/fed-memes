"""ASGI config for fed_memes project."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "fed_memes.settings.local")

application = get_asgi_application()
