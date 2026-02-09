import uuid

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Category",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("name", models.CharField(max_length=100, unique=True)),
                ("slug", models.SlugField(db_index=True, max_length=120, unique=True)),
                ("description", models.TextField(blank=True)),
                ("display_order", models.PositiveIntegerField(db_index=True, default=0)),
                ("icon_url", models.URLField(blank=True)),
                (
                    "parent",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="children",
                        to="memes.category",
                    ),
                ),
            ],
            options={"ordering": ("display_order", "name")},
        ),
        migrations.CreateModel(
            name="Tag",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("name", models.CharField(max_length=100, unique=True)),
                ("slug", models.SlugField(db_index=True, max_length=120, unique=True)),
                ("usage_count", models.PositiveIntegerField(db_index=True, default=0)),
            ],
            options={"ordering": ("-usage_count", "name")},
        ),
        migrations.CreateModel(
            name="Meme",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("slug", models.SlugField(db_index=True, max_length=255, unique=True)),
                ("title", models.CharField(max_length=500)),
                ("description", models.TextField(blank=True)),
                ("source_url", models.URLField(blank=True)),
                ("attribution", models.CharField(blank=True, max_length=255)),
                ("original_file", models.URLField(max_length=1024)),
                ("mp4_url", models.URLField(blank=True, max_length=1024)),
                ("webp_url", models.URLField(blank=True, max_length=1024)),
                ("gif_url", models.URLField(blank=True, max_length=1024)),
                ("thumbnail_url", models.URLField(blank=True, max_length=1024)),
                ("width", models.PositiveIntegerField()),
                ("height", models.PositiveIntegerField()),
                ("duration_ms", models.PositiveIntegerField(blank=True, null=True)),
                ("file_size_bytes", models.PositiveIntegerField()),
                ("content_type", models.CharField(max_length=50)),
                ("is_animated", models.BooleanField(default=True)),
                (
                    "content_rating",
                    models.CharField(
                        choices=[("safe", "Safe"), ("teen", "Teen"), ("mature", "Mature")],
                        db_index=True,
                        default="safe",
                        max_length=16,
                    ),
                ),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("pending", "Pending"),
                            ("approved", "Approved"),
                            ("rejected", "Rejected"),
                            ("archived", "Archived"),
                        ],
                        db_index=True,
                        default="pending",
                        max_length=16,
                    ),
                ),
                ("moderation_notes", models.TextField(blank=True)),
                ("view_count", models.PositiveIntegerField(default=0)),
                ("share_count", models.PositiveIntegerField(default=0)),
                ("favorite_count", models.PositiveIntegerField(default=0)),
                ("trending_score", models.FloatField(db_index=True, default=0.0)),
                (
                    "category",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="memes",
                        to="memes.category",
                    ),
                ),
            ],
            options={
                "ordering": ("-trending_score", "-created_at"),
                "indexes": [
                    models.Index(fields=["slug"], name="meme_slug_idx"),
                    models.Index(fields=["status"], name="meme_status_idx"),
                    models.Index(fields=["trending_score"], name="meme_trending_idx"),
                    models.Index(fields=["created_at"], name="meme_created_idx"),
                    models.Index(fields=["content_rating"], name="meme_rating_idx"),
                ],
            },
        ),
        migrations.CreateModel(
            name="MemeTag",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("is_primary", models.BooleanField(default=False)),
                (
                    "source",
                    models.CharField(
                        choices=[("manual", "Manual"), ("auto", "Auto"), ("user", "User")],
                        default="manual",
                        max_length=16,
                    ),
                ),
                (
                    "meme",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="meme_tags",
                        to="memes.meme",
                    ),
                ),
                (
                    "tag",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="meme_tags",
                        to="memes.tag",
                    ),
                ),
            ],
            options={
                "indexes": [models.Index(fields=["source"], name="memetag_source_idx")],
                "unique_together": {("meme", "tag")},
            },
        ),
        migrations.CreateModel(
            name="MediaVariant",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                (
                    "format",
                    models.CharField(
                        choices=[
                            ("mp4", "MP4"),
                            ("webp", "WebP"),
                            ("gif", "GIF"),
                            ("avif", "AVIF"),
                            ("thumbnail", "Thumbnail"),
                        ],
                        max_length=16,
                    ),
                ),
                (
                    "quality",
                    models.CharField(
                        choices=[
                            ("original", "Original"),
                            ("high", "High"),
                            ("medium", "Medium"),
                            ("low", "Low"),
                            ("nano", "Nano"),
                        ],
                        default="original",
                        max_length=16,
                    ),
                ),
                ("url", models.URLField(max_length=1024)),
                ("width", models.PositiveIntegerField()),
                ("height", models.PositiveIntegerField()),
                ("file_size_bytes", models.PositiveIntegerField()),
                (
                    "meme",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="variants",
                        to="memes.meme",
                    ),
                ),
            ],
            options={
                "indexes": [
                    models.Index(fields=["format"], name="variant_format_idx"),
                    models.Index(fields=["quality"], name="variant_quality_idx"),
                ],
                "unique_together": {("meme", "format", "quality")},
            },
        ),
        migrations.AddField(
            model_name="meme",
            name="tags",
            field=models.ManyToManyField(related_name="memes", through="memes.MemeTag", to="memes.tag"),
        ),
    ]
