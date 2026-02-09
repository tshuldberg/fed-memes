from django.conf import settings
from django.utils.text import slugify
from rest_framework import serializers

from memes.models import (
    Category,
    ContentRating,
    MediaVariant,
    Meme,
    MemeStatus,
    MemeTag,
    Tag,
)


class MemeMediaField(serializers.Field):
    def to_representation(self, obj: Meme):
        media: dict[str, dict] = {}
        for variant in obj.variants.all():
            media[variant.format] = {
                "url": variant.url,
                "width": variant.width,
                "height": variant.height,
                "size": variant.file_size_bytes,
            }

        fallbacks = [
            ("mp4", obj.mp4_url),
            ("webp", obj.webp_url),
            ("gif", obj.gif_url),
            ("thumbnail", obj.thumbnail_url),
        ]
        for media_type, url in fallbacks:
            if url and media_type not in media:
                media[media_type] = {
                    "url": url,
                    "width": obj.width,
                    "height": obj.height,
                    "size": obj.file_size_bytes,
                }
        return media


class MemeListSerializer(serializers.ModelSerializer):
    media = MemeMediaField(source="*")
    tags = serializers.SlugRelatedField(slug_field="slug", many=True, read_only=True)

    class Meta:
        model = Meme
        fields = (
            "id",
            "slug",
            "title",
            "media",
            "tags",
            "content_rating",
            "created_at",
            "trending_score",
        )


class MemeDetailSerializer(MemeListSerializer):
    class Meta(MemeListSerializer.Meta):
        fields = MemeListSerializer.Meta.fields + (
            "description",
            "source_url",
            "attribution",
            "width",
            "height",
            "duration_ms",
            "file_size_bytes",
            "content_type",
            "status",
            "category",
            "view_count",
            "share_count",
            "favorite_count",
        )


class MemeWriteSerializer(serializers.ModelSerializer):
    tag_slugs = serializers.ListField(
        child=serializers.CharField(max_length=120),
        write_only=True,
        required=False,
        default=list,
    )

    class Meta:
        model = Meme
        fields = (
            "slug",
            "title",
            "description",
            "source_url",
            "attribution",
            "original_file",
            "mp4_url",
            "webp_url",
            "gif_url",
            "thumbnail_url",
            "width",
            "height",
            "duration_ms",
            "file_size_bytes",
            "content_type",
            "is_animated",
            "category",
            "content_rating",
            "status",
            "moderation_notes",
            "trending_score",
            "tag_slugs",
        )

    def validate_file_size_bytes(self, value):
        if value > settings.MEDIA_MAX_UPLOAD_BYTES:
            raise serializers.ValidationError(
                f"File size exceeds max upload size ({settings.MEDIA_MAX_UPLOAD_BYTES} bytes)."
            )
        return value

    def validate_tag_slugs(self, value):
        normalized: list[str] = []
        seen: set[str] = set()
        for raw_slug in value:
            cleaned = slugify(raw_slug)
            if not cleaned or cleaned in seen:
                continue
            seen.add(cleaned)
            normalized.append(cleaned)
        return normalized

    def create(self, validated_data):
        tag_slugs = validated_data.pop("tag_slugs", [])
        meme = super().create(validated_data)
        self._sync_tags(meme, tag_slugs)
        return meme

    def update(self, instance, validated_data):
        tag_slugs = validated_data.pop("tag_slugs", None)
        meme = super().update(instance, validated_data)
        if tag_slugs is not None:
            self._sync_tags(meme, tag_slugs)
        return meme

    def _sync_tags(self, meme: Meme, tag_slugs: list[str]):
        existing_tag_ids = set(meme.tags.values_list("id", flat=True))
        meme.tags.clear()
        new_tag_ids = set()
        for index, slug in enumerate(tag_slugs):
            tag, _ = Tag.objects.get_or_create(
                slug=slug,
                defaults={
                    "name": slug.replace("-", " ").title(),
                },
            )
            new_tag_ids.add(tag.id)
            MemeTag.objects.get_or_create(
                meme=meme,
                tag=tag,
                defaults={
                    "is_primary": index == 0,
                },
            )

        affected_tag_ids = existing_tag_ids.union(new_tag_ids)
        for tag in Tag.objects.filter(id__in=affected_tag_ids):
            tag.usage_count = tag.memes.filter(is_deleted=False).count()
            tag.save(update_fields=["usage_count"])


class CategorySerializer(serializers.ModelSerializer):
    meme_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ("id", "name", "slug", "description", "display_order", "meme_count")


class CategoryDetailSerializer(CategorySerializer):
    memes = serializers.SerializerMethodField()

    class Meta(CategorySerializer.Meta):
        fields = CategorySerializer.Meta.fields + ("memes",)

    def get_memes(self, obj):
        queryset = (
            obj.memes.filter(
                is_deleted=False,
                status=MemeStatus.APPROVED,
                content_rating=ContentRating.SAFE,
            )
            .select_related("category")
            .prefetch_related("tags", "variants")[:20]
        )
        return MemeListSerializer(queryset, many=True).data


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ("id", "name", "slug", "usage_count")


class MediaVariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = MediaVariant
        fields = ("format", "quality", "url", "width", "height", "file_size_bytes")
