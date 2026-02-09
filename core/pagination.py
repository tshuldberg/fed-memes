from urllib.parse import parse_qs, urlparse

from rest_framework.pagination import CursorPagination
from rest_framework.response import Response


class DefaultCursorPagination(CursorPagination):
    page_size = 20
    page_size_query_param = "limit"
    max_page_size = 100
    cursor_query_param = "offset"
    ordering = "-created_at"

    def paginate_queryset(self, queryset, request, view=None):
        self.total_count = queryset.count()
        return super().paginate_queryset(queryset, request, view=view)

    def _extract_cursor(self, link: str | None):
        if not link:
            return None
        parsed = urlparse(link)
        return parse_qs(parsed.query).get(self.cursor_query_param, [None])[0]

    def get_paginated_response(self, data):
        return Response(
            {
                "results": data,
                "next": self._extract_cursor(self.get_next_link()),
                "previous": self._extract_cursor(self.get_previous_link()),
                "total": self.total_count,
            }
        )
