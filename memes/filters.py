import django_filters

from memes.models import Meme
from memes.query import apply_meme_format_filter


class MemeFilterSet(django_filters.FilterSet):
    rating = django_filters.CharFilter(field_name="content_rating")
    category = django_filters.CharFilter(field_name="category__slug")
    tag = django_filters.CharFilter(field_name="tags__slug")
    status = django_filters.CharFilter(field_name="status")
    format = django_filters.CharFilter(method="filter_format")

    def filter_format(self, queryset, _name, value):
        return apply_meme_format_filter(queryset, value)

    class Meta:
        model = Meme
        fields = ("rating", "category", "tag", "status", "format")
