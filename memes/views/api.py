from django.db.models import Count, Q
from django.utils.translation import gettext_lazy as _
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import SAFE_METHODS
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from core.pagination import DefaultCursorPagination
from core.permissions import HasAPIKeyOrReadOnly
from core.throttling import APIKeyScopedRateThrottle
from memes.filters import MemeFilterSet
from memes.models import Category, ContentRating, Meme, MemeStatus, Tag
from memes.query import apply_meme_format_filter
from memes.serializers import (
    CategoryDetailSerializer,
    CategorySerializer,
    MemeDetailSerializer,
    MemeListSerializer,
    MemeWriteSerializer,
    TagSerializer,
)


class MemeViewSet(viewsets.ModelViewSet):
    queryset = (
        Meme.objects.filter(is_deleted=False)
        .select_related("category")
        .prefetch_related("tags", "variants")
    )
    lookup_field = "slug"
    pagination_class = DefaultCursorPagination
    filterset_class = MemeFilterSet
    permission_classes = (HasAPIKeyOrReadOnly,)
    search_fields = ("title", "description", "tags__name", "tags__slug")
    ordering_fields = ("created_at", "trending_score", "share_count")
    throttle_classes = (APIKeyScopedRateThrottle,)

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.method in ("POST", "PATCH", "PUT", "DELETE"):
            return queryset

        queryset = queryset.filter(status=MemeStatus.APPROVED)
        if self.request.query_params.get("rating"):
            return queryset
        return queryset.filter(content_rating=ContentRating.SAFE)

    def get_serializer_class(self):
        if self.action in {"create", "partial_update", "update"}:
            return MemeWriteSerializer
        if self.action == "retrieve":
            return MemeDetailSerializer
        return MemeListSerializer

    def get_throttles(self):
        throttle = APIKeyScopedRateThrottle()
        throttle.scope = "anon" if self.request.method in SAFE_METHODS else "api_write"
        return [throttle]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        response_serializer = MemeDetailSerializer(
            instance, context=self.get_serializer_context()
        )
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        response_serializer = MemeDetailSerializer(
            instance, context=self.get_serializer_context()
        )
        return Response(response_serializer.data)

    def perform_destroy(self, instance):
        instance.status = MemeStatus.ARCHIVED
        instance.soft_delete(save=False)
        instance.save(
            update_fields=["status", "is_deleted", "deleted_at", "updated_at"]
        )

    @action(detail=False, methods=["get"])
    def trending(self, request):
        queryset = (
            self.get_queryset()
            .filter(status=MemeStatus.APPROVED, content_rating=ContentRating.SAFE)
            .order_by("-trending_score", "-created_at")
        )
        page = self.paginate_queryset(queryset)
        serializer = MemeListSerializer(
            page, many=True, context=self.get_serializer_context()
        )
        return self.get_paginated_response(serializer.data)

    @action(detail=False, methods=["get"])
    def random(self, request):
        meme = (
            self.get_queryset()
            .filter(status=MemeStatus.APPROVED, content_rating=ContentRating.SAFE)
            .order_by("?")
            .first()
        )
        if not meme:
            return Response(
                {"detail": _("No memes available.")}, status=status.HTTP_404_NOT_FOUND
            )
        serializer = MemeDetailSerializer(meme, context=self.get_serializer_context())
        return Response(serializer.data)


class CategoryViewSet(
    mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    queryset = Category.objects.filter(is_deleted=False).annotate(
        meme_count=Count(
            "memes",
            filter=Q(
                memes__is_deleted=False,
                memes__status=MemeStatus.APPROVED,
                memes__content_rating=ContentRating.SAFE,
            ),
            distinct=True,
        )
    )
    lookup_field = "slug"
    pagination_class = None
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "anon"

    def get_serializer_class(self):
        if self.action == "retrieve":
            return CategoryDetailSerializer
        return CategorySerializer


class TagViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Tag.objects.filter(is_deleted=False).order_by("-usage_count", "name")
    serializer_class = TagSerializer
    pagination_class = DefaultCursorPagination
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "anon"


class SearchAPIView(APIView):
    pagination_class = DefaultCursorPagination
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "anon"

    def get(self, request):
        query = request.query_params.get("q", "").strip()
        queryset = (
            Meme.objects.filter(is_deleted=False, status=MemeStatus.APPROVED)
            .select_related("category")
            .prefetch_related("tags", "variants")
        )
        rating = request.query_params.get("rating")
        if rating:
            queryset = queryset.filter(content_rating=rating)
        else:
            queryset = queryset.filter(content_rating=ContentRating.SAFE)

        queryset = apply_meme_format_filter(
            queryset, request.query_params.get("format")
        )

        if query:
            queryset = queryset.filter(
                Q(title__icontains=query)
                | Q(description__icontains=query)
                | Q(tags__name__icontains=query)
                | Q(tags__slug__icontains=query)
            ).distinct()

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(
            queryset.order_by("-trending_score"), request
        )
        serializer = MemeListSerializer(page, many=True, context={"request": request})
        return paginator.get_paginated_response(serializer.data)
