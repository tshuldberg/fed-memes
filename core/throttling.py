import hashlib

from django.conf import settings
from rest_framework.permissions import SAFE_METHODS
from rest_framework.throttling import ScopedRateThrottle


class APIKeyScopedRateThrottle(ScopedRateThrottle):
    """
    For unsafe methods, throttle by API key when present.
    Falls back to IP-based throttling when no valid key is supplied.
    """

    def _provided_api_key(self, request):
        header_key = request.headers.get("X-API-Key")
        if header_key:
            return header_key

        authorization = request.headers.get("Authorization", "")
        if authorization.startswith("Bearer "):
            return authorization.split(" ", 1)[1].strip()
        return None

    def get_cache_key(self, request, view):
        if request.method in SAFE_METHODS:
            return super().get_cache_key(request, view)

        api_key = self._provided_api_key(request)
        if not api_key or api_key not in settings.API_WRITE_KEYS:
            return super().get_cache_key(request, view)

        key_hash = hashlib.sha256(api_key.encode("utf-8")).hexdigest()
        return self.cache_format % {
            "scope": self.scope,
            "ident": key_hash,
        }
