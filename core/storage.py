from pathlib import PurePosixPath

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage


def build_media_path(prefix: str, filename: str) -> str:
    return str(PurePosixPath(prefix) / filename)


def public_media_url(path: str) -> str:
    if settings.R2_PUBLIC_BASE_URL:
        return f"{settings.R2_PUBLIC_BASE_URL.rstrip('/')}/{path.lstrip('/')}"
    return default_storage.url(path)


def upload_bytes(path: str, data: bytes) -> str:
    saved_path = default_storage.save(path, ContentFile(data))
    return public_media_url(saved_path)
