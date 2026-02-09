from django.contrib.postgres.indexes import GinIndex
from django.contrib.postgres.search import SearchVector
from django.db import models

from core.models import BaseModel


class ContentRating(models.TextChoices):
    SAFE = "safe", "Safe"
    TEEN = "teen", "Teen"
    MATURE = "mature", "Mature"


class MemeStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"
    ARCHIVED = "archived", "Archived"


class TagSource(models.TextChoices):
    MANUAL = "manual", "Manual"
    AUTO = "auto", "Auto"
    USER = "user", "User"


class VariantFormat(models.TextChoices):
    MP4 = "mp4", "MP4"
    WEBP = "webp", "WebP"
    GIF = "gif", "GIF"
    AVIF = "avif", "AVIF"
    THUMBNAIL = "thumbnail", "Thumbnail"


class VariantQuality(models.TextChoices):
    ORIGINAL = "original", "Original"
    HIGH = "high", "High"
    MEDIUM = "medium", "Medium"
    LOW = "low", "Low"
    NANO = "nano", "Nano"


class Category(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, db_index=True)
    description = models.TextField(blank=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="children",
    )
    display_order = models.PositiveIntegerField(default=0, db_index=True)
    icon_url = models.URLField(blank=True)

    class Meta:
        ordering = ("display_order", "name")

    def __str__(self):
        return self.name


class Tag(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, db_index=True)
    usage_count = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        ordering = ("-usage_count", "name")

    def __str__(self):
        return self.name


class Meme(BaseModel):
    slug = models.SlugField(max_length=255, unique=True, db_index=True)
    title = models.CharField(max_length=500)
    description = models.TextField(blank=True)
    source_url = models.URLField(blank=True)
    attribution = models.CharField(max_length=255, blank=True)

    original_file = models.URLField(max_length=1024)
    mp4_url = models.URLField(max_length=1024, blank=True)
    webp_url = models.URLField(max_length=1024, blank=True)
    gif_url = models.URLField(max_length=1024, blank=True)
    thumbnail_url = models.URLField(max_length=1024, blank=True)

    width = models.PositiveIntegerField()
    height = models.PositiveIntegerField()
    duration_ms = models.PositiveIntegerField(null=True, blank=True)
    file_size_bytes = models.PositiveIntegerField()
    content_type = models.CharField(max_length=50)
    is_animated = models.BooleanField(default=True)

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="memes",
    )
    tags = models.ManyToManyField(Tag, through="MemeTag", related_name="memes")
    content_rating = models.CharField(
        max_length=16,
        choices=ContentRating.choices,
        default=ContentRating.SAFE,
        db_index=True,
    )

    status = models.CharField(
        max_length=16,
        choices=MemeStatus.choices,
        default=MemeStatus.PENDING,
        db_index=True,
    )
    moderation_notes = models.TextField(blank=True)

    view_count = models.PositiveIntegerField(default=0)
    share_count = models.PositiveIntegerField(default=0)
    favorite_count = models.PositiveIntegerField(default=0)
    trending_score = models.FloatField(default=0.0, db_index=True)

    class Meta:
        ordering = ("-trending_score", "-created_at")
        indexes = [
            models.Index(fields=["slug"], name="meme_slug_idx"),
            models.Index(fields=["status"], name="meme_status_idx"),
            models.Index(fields=["trending_score"], name="meme_trending_idx"),
            models.Index(fields=["created_at"], name="meme_created_idx"),
            models.Index(fields=["content_rating"], name="meme_rating_idx"),
            GinIndex(
                SearchVector("title", "description"),
                name="meme_search_idx",
            ),
        ]

    def __str__(self):
        return self.title


class MemeTag(BaseModel):
    meme = models.ForeignKey(Meme, on_delete=models.CASCADE, related_name="meme_tags")
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE, related_name="meme_tags")
    is_primary = models.BooleanField(default=False)
    source = models.CharField(
        max_length=16, choices=TagSource.choices, default=TagSource.MANUAL
    )

    class Meta:
        unique_together = ("meme", "tag")
        indexes = [
            models.Index(fields=["source"], name="memetag_source_idx"),
        ]

    def __str__(self):
        return f"{self.meme.slug}:{self.tag.slug}"


class MediaVariant(BaseModel):
    meme = models.ForeignKey(Meme, on_delete=models.CASCADE, related_name="variants")
    format = models.CharField(max_length=16, choices=VariantFormat.choices)
    quality = models.CharField(
        max_length=16, choices=VariantQuality.choices, default=VariantQuality.ORIGINAL
    )
    url = models.URLField(max_length=1024)
    width = models.PositiveIntegerField()
    height = models.PositiveIntegerField()
    file_size_bytes = models.PositiveIntegerField()

    class Meta:
        unique_together = ("meme", "format", "quality")
        indexes = [
            models.Index(fields=["format"], name="variant_format_idx"),
            models.Index(fields=["quality"], name="variant_quality_idx"),
        ]

    def __str__(self):
        return f"{self.meme.slug}:{self.format}:{self.quality}"
