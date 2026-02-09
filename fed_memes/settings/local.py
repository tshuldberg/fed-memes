from .base import *  # noqa: F403
from .base import env

DEBUG = True

CORS_ALLOW_ALL_ORIGINS = env.bool("CORS_ALLOW_ALL_ORIGINS", default=True)
