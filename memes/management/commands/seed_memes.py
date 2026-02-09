import random

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify

from memes.models import Category, ContentRating, Meme, MemeStatus, MemeTag, Tag


class Command(BaseCommand):
    help = "Seed sample meme data for local development."

    @transaction.atomic
    def handle(self, *args, **options):
        categories = self._seed_categories()
        tags = self._seed_tags()
        meme_count = self._seed_memes(categories, tags)
        self.stdout.write(self.style.SUCCESS(f"Seeded {meme_count} memes."))

    def _seed_categories(self):
        category_names = [
            "Reactions",
            "Animals",
            "Sports",
            "Movies",
            "Politics",
        ]
        categories = []
        for order, name in enumerate(category_names):
            category, _ = Category.objects.get_or_create(
                slug=slugify(name),
                defaults={
                    "name": name,
                    "display_order": order,
                },
            )
            categories.append(category)
        return categories

    def _seed_tags(self):
        tag_names = [
            "happy",
            "sad",
            "cat",
            "dog",
            "lol",
            "mood",
            "reaction",
            "win",
            "fail",
            "wow",
        ]
        tags = []
        for name in tag_names:
            tag, _ = Tag.objects.get_or_create(
                slug=slugify(name),
                defaults={"name": name.title()},
            )
            tags.append(tag)
        return tags

    def _seed_memes(self, categories, tags):
        created = 0
        for index in range(1, 51):
            title = f"Sample Meme {index}"
            slug = slugify(title)
            meme, was_created = Meme.objects.get_or_create(
                slug=slug,
                defaults={
                    "title": title,
                    "description": f"Sample seed meme number {index}.",
                    "source_url": "https://example.com/source",
                    "attribution": "Fed Memes Seed",
                    "original_file": f"https://cdn.example.com/originals/{slug}.gif",
                    "mp4_url": f"https://cdn.example.com/mp4/{slug}.mp4",
                    "webp_url": f"https://cdn.example.com/webp/{slug}.webp",
                    "gif_url": f"https://cdn.example.com/gif/{slug}.gif",
                    "thumbnail_url": f"https://cdn.example.com/thumbnails/{slug}.jpg",
                    "width": random.choice([320, 480, 640]),
                    "height": random.choice([180, 270, 360]),
                    "duration_ms": random.choice([700, 1200, 1800, 2400]),
                    "file_size_bytes": random.randint(80_000, 4_000_000),
                    "content_type": "image/gif",
                    "is_animated": True,
                    "category": random.choice(categories),
                    "content_rating": ContentRating.SAFE,
                    "status": MemeStatus.APPROVED,
                    "trending_score": round(random.random() * 100, 2),
                    "share_count": random.randint(0, 200),
                    "view_count": random.randint(0, 5000),
                    "favorite_count": random.randint(0, 500),
                },
            )
            if was_created:
                created += 1
                selected_tags = random.sample(tags, k=3)
                for tag_index, tag in enumerate(selected_tags):
                    MemeTag.objects.get_or_create(
                        meme=meme,
                        tag=tag,
                        defaults={"is_primary": tag_index == 0},
                    )
                    tag.usage_count += 1
                    tag.save(update_fields=["usage_count"])
        return created
