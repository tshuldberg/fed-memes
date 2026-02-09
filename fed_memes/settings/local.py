from .base import *  # noqa: F403
from .base import env

DEBUG = True

# Allow LAN access from physical iOS devices during local development.
ALLOWED_HOSTS = ["*"]

CORS_ALLOW_ALL_ORIGINS = env.bool("CORS_ALLOW_ALL_ORIGINS", default=True)
