from django.db.models import Q

FORMAT_FIELD_MAP = {
    "mp4": "mp4_url",
    "webp": "webp_url",
    "gif": "gif_url",
    "thumbnail": "thumbnail_url",
}


def apply_meme_format_filter(queryset, media_format: str | None):
    if not media_format:
        return queryset

    normalized = media_format.strip().lower()
    field_name = FORMAT_FIELD_MAP.get(normalized)
    if not field_name:
        return queryset.none()

    return queryset.filter(
        Q(**{f"{field_name}__gt": ""}) | Q(variants__format=normalized)
    ).distinct()
