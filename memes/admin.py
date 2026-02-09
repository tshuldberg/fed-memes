from django.contrib import admin, messages
from django.utils.html import format_html

from memes.models import Category, MediaVariant, Meme, MemeStatus, MemeTag, Tag


class MemeTagInline(admin.TabularInline):
    model = MemeTag
    extra = 0
    autocomplete_fields = ("tag",)


class MediaVariantInline(admin.TabularInline):
    model = MediaVariant
    extra = 0


@admin.register(Meme)
class MemeAdmin(admin.ModelAdmin):
    list_display = (
        "thumbnail_preview",
        "title",
        "status",
        "content_rating",
        "category",
        "share_count",
        "trending_score",
    )
    list_filter = ("status", "content_rating", "is_animated", "category")
    search_fields = ("title", "description", "slug", "tags__name", "tags__slug")
    inlines = [MemeTagInline, MediaVariantInline]
    readonly_fields = ("id", "created_at", "updated_at", "thumbnail_preview")
    prepopulated_fields = {"slug": ("title",)}
    actions = ("approve_memes", "reject_memes")

    @admin.action(description="Mark selected memes as approved")
    def approve_memes(self, _request, queryset):
        queryset.update(status=MemeStatus.APPROVED)

    @admin.action(description="Mark selected memes as rejected")
    def reject_memes(self, _request, queryset):
        queryset.update(status=MemeStatus.REJECTED)

    @admin.display(description="Preview")
    def thumbnail_preview(self, obj):
        if not obj.thumbnail_url:
            return "N/A"
        return format_html(
            '<img src="{}" style="height:48px;width:48px;object-fit:cover;border-radius:6px;" />',
            obj.thumbnail_url,
        )


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "usage_count")
    search_fields = ("name", "slug")
    readonly_fields = ("usage_count",)
    prepopulated_fields = {"slug": ("name",)}
    actions = ("merge_selected_tags", "recalculate_usage_count")

    @admin.action(description="Merge selected tags into the first selected tag")
    def merge_selected_tags(self, request, queryset):
        ordered = queryset.order_by("name")
        if ordered.count() < 2:
            self.message_user(
                request,
                "Select at least two tags to merge.",
                level=messages.WARNING,
            )
            return

        target = ordered.first()
        source_tags = ordered.exclude(pk=target.pk)
        source_count = source_tags.count()
        moved_assignments = 0

        for source_tag in source_tags:
            for source_assignment in source_tag.meme_tags.select_related("meme").all():
                target_assignment, created = MemeTag.objects.get_or_create(
                    meme=source_assignment.meme,
                    tag=target,
                    defaults={
                        "is_primary": source_assignment.is_primary,
                        "source": source_assignment.source,
                    },
                )
                if (
                    not created
                    and source_assignment.is_primary
                    and not target_assignment.is_primary
                ):
                    target_assignment.is_primary = True
                    target_assignment.save(update_fields=["is_primary", "updated_at"])
                source_assignment.delete()
                moved_assignments += 1

            source_tag.soft_delete()

        self._refresh_usage_count(target)
        self.message_user(
            request,
            f"Merged {source_count} tags into '{target.name}' and moved {moved_assignments} assignments.",
            level=messages.SUCCESS,
        )

    @admin.action(description="Recalculate usage_count for selected tags")
    def recalculate_usage_count(self, request, queryset):
        for tag in queryset:
            self._refresh_usage_count(tag)
        self.message_user(
            request,
            f"Recalculated usage_count for {queryset.count()} tags.",
            level=messages.SUCCESS,
        )

    def _refresh_usage_count(self, tag: Tag):
        tag.usage_count = tag.memes.filter(is_deleted=False).count()
        tag.save(update_fields=["usage_count"])


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "parent", "display_order")
    list_filter = ("parent",)
    search_fields = ("name", "slug", "description")
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("display_order", "name")


@admin.register(MediaVariant)
class MediaVariantAdmin(admin.ModelAdmin):
    list_display = ("meme", "format", "quality", "width", "height", "file_size_bytes")
    list_filter = ("format", "quality")
    search_fields = ("meme__title", "meme__slug")


@admin.register(MemeTag)
class MemeTagAdmin(admin.ModelAdmin):
    list_display = ("meme", "tag", "source", "is_primary")
    list_filter = ("source", "is_primary")
    search_fields = ("meme__title", "meme__slug", "tag__name", "tag__slug")
