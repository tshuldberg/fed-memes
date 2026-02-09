from django.conf import settings
from rest_framework.permissions import SAFE_METHODS, BasePermission


class HasAPIKeyOrReadOnly(BasePermission):
    message = "Write access requires a valid API key."

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        provided_key = request.headers.get("X-API-Key")
        if not provided_key and request.headers.get("Authorization", "").startswith(
            "Bearer "
        ):
            provided_key = request.headers["Authorization"].split(" ", 1)[1].strip()

        return bool(provided_key and provided_key in settings.API_WRITE_KEYS)
