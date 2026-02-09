import pytest
from rest_framework.test import APIClient

from memes.models import Category, ContentRating, Meme, MemeStatus, MemeTag, Tag

WRITE_API_KEY = "test-write-key"


def build_meme_payload(slug: str, title: str, category_id=None, **overrides):
    payload = {
        "slug": slug,
        "title": title,
        "description": f"{title} description",
        "source_url": "https://example.com/source",
        "attribution": "Fed Memes",
        "original_file": f"https://cdn.example.com/originals/{slug}.gif",
        "mp4_url": f"https://cdn.example.com/mp4/{slug}.mp4",
        "webp_url": f"https://cdn.example.com/webp/{slug}.webp",
        "gif_url": f"https://cdn.example.com/gif/{slug}.gif",
        "thumbnail_url": f"https://cdn.example.com/thumbnails/{slug}.jpg",
        "width": 480,
        "height": 360,
        "duration_ms": 1500,
        "file_size_bytes": 123_456,
        "content_type": "image/gif",
        "is_animated": True,
        "content_rating": ContentRating.SAFE,
        "status": MemeStatus.APPROVED,
        "trending_score": 42.0,
    }
    if category_id:
        payload["category_id"] = str(category_id)
    payload.update(overrides)
    return payload


def to_api_payload(payload: dict):
    api_payload = payload.copy()
    category_id = api_payload.pop("category_id", None)
    if category_id:
        api_payload["category"] = category_id
    return api_payload


@pytest.fixture
def api_client(settings):
    settings.API_WRITE_KEYS = {WRITE_API_KEY}
    return APIClient()


@pytest.fixture
def category(db):
    return Category.objects.create(name="Reactions", slug="reactions")


@pytest.fixture
def approved_safe_meme(db, category):
    return Meme.objects.create(
        **build_meme_payload(
            slug="happy-cat",
            title="Happy Cat",
            category_id=category.id,
            trending_score=99.0,
        )
    )


@pytest.mark.django_db
def test_healthcheck(api_client):
    response = api_client.get("/health/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.django_db
def test_meme_list_only_returns_safe_and_approved_by_default(
    api_client, category, approved_safe_meme
):
    Meme.objects.create(
        **build_meme_payload(
            slug="teen-meme",
            title="Teen Meme",
            category_id=category.id,
            content_rating=ContentRating.TEEN,
            trending_score=100.0,
        )
    )
    Meme.objects.create(
        **build_meme_payload(
            slug="pending-meme",
            title="Pending Meme",
            category_id=category.id,
            status=MemeStatus.PENDING,
            trending_score=101.0,
        )
    )

    response = api_client.get("/api/v1/memes/")
    assert response.status_code == 200
    result_slugs = {item["slug"] for item in response.json()["results"]}
    assert approved_safe_meme.slug in result_slugs
    assert "teen-meme" not in result_slugs
    assert "pending-meme" not in result_slugs


@pytest.mark.django_db
def test_rating_filter_allows_teen_results(api_client, category):
    Meme.objects.create(
        **build_meme_payload(
            slug="teen-reaction",
            title="Teen Reaction",
            category_id=category.id,
            content_rating=ContentRating.TEEN,
            trending_score=11.0,
        )
    )

    response = api_client.get("/api/v1/memes/?rating=teen")
    assert response.status_code == 200
    result_slugs = {item["slug"] for item in response.json()["results"]}
    assert "teen-reaction" in result_slugs


@pytest.mark.django_db
def test_format_filter_works_for_list_and_search(api_client, category):
    Meme.objects.create(
        **build_meme_payload(
            slug="cat-gif",
            title="Cat Gif",
            category_id=category.id,
            gif_url="https://cdn.example.com/gif/cat-gif.gif",
            mp4_url="",
            trending_score=20.0,
        )
    )
    Meme.objects.create(
        **build_meme_payload(
            slug="cat-mp4",
            title="Cat Mp4",
            category_id=category.id,
            gif_url="",
            mp4_url="https://cdn.example.com/mp4/cat-mp4.mp4",
            trending_score=21.0,
        )
    )

    list_response = api_client.get("/api/v1/memes/?format=gif")
    assert list_response.status_code == 200
    list_slugs = {item["slug"] for item in list_response.json()["results"]}
    assert "cat-gif" in list_slugs
    assert "cat-mp4" not in list_slugs

    search_response = api_client.get("/api/v1/search/?q=cat&format=mp4")
    assert search_response.status_code == 200
    search_slugs = {item["slug"] for item in search_response.json()["results"]}
    assert "cat-mp4" in search_slugs
    assert "cat-gif" not in search_slugs


@pytest.mark.django_db
def test_search_matches_tag_slug_and_name(api_client, category):
    meme = Meme.objects.create(
        **build_meme_payload(
            slug="reaction-only",
            title="Completely Different Title",
            category_id=category.id,
            description="No cat words in here",
        )
    )
    tag = Tag.objects.create(name="Cat Mood", slug="cat-mood")
    MemeTag.objects.create(meme=meme, tag=tag, is_primary=True)

    response = api_client.get("/api/v1/search/?q=cat")
    assert response.status_code == 200
    result_slugs = {item["slug"] for item in response.json()["results"]}
    assert meme.slug in result_slugs


@pytest.mark.django_db
def test_create_requires_api_key(api_client, category):
    payload = to_api_payload(
        build_meme_payload("new-meme", "New Meme", category_id=category.id)
    )
    denied = api_client.post("/api/v1/memes/", payload, format="json")
    assert denied.status_code == 403

    allowed = api_client.post(
        "/api/v1/memes/",
        payload,
        format="json",
        HTTP_X_API_KEY=WRITE_API_KEY,
    )
    assert allowed.status_code == 201
    assert allowed.json()["slug"] == "new-meme"


@pytest.mark.django_db
def test_create_rejects_oversized_media(api_client, category, settings):
    settings.MEDIA_MAX_UPLOAD_BYTES = 1000
    payload = to_api_payload(
        build_meme_payload(
            "oversized-meme",
            "Oversized Meme",
            category_id=category.id,
            file_size_bytes=1001,
        )
    )
    response = api_client.post(
        "/api/v1/memes/",
        payload,
        format="json",
        HTTP_X_API_KEY=WRITE_API_KEY,
    )
    assert response.status_code == 400
    assert "file_size_bytes" in response.json()


@pytest.mark.django_db
def test_delete_soft_archives_meme(api_client, approved_safe_meme):
    response = api_client.delete(
        f"/api/v1/memes/{approved_safe_meme.slug}/",
        HTTP_X_API_KEY=WRITE_API_KEY,
    )
    assert response.status_code == 204

    approved_safe_meme.refresh_from_db()
    assert approved_safe_meme.is_deleted is True
    assert approved_safe_meme.status == MemeStatus.ARCHIVED

    list_response = api_client.get("/api/v1/memes/")
    listed_slugs = {item["slug"] for item in list_response.json()["results"]}
    assert approved_safe_meme.slug not in listed_slugs


@pytest.mark.django_db
def test_category_detail_only_includes_public_memes(api_client, category):
    Meme.objects.create(
        **build_meme_payload(
            slug="safe-visible",
            title="Safe Visible",
            category_id=category.id,
            content_rating=ContentRating.SAFE,
            status=MemeStatus.APPROVED,
        )
    )
    Meme.objects.create(
        **build_meme_payload(
            slug="teen-hidden",
            title="Teen Hidden",
            category_id=category.id,
            content_rating=ContentRating.TEEN,
            status=MemeStatus.APPROVED,
        )
    )
    Meme.objects.create(
        **build_meme_payload(
            slug="pending-hidden",
            title="Pending Hidden",
            category_id=category.id,
            status=MemeStatus.PENDING,
        )
    )

    response = api_client.get(f"/api/v1/categories/{category.slug}/")
    assert response.status_code == 200
    included_slugs = {item["slug"] for item in response.json()["memes"]}
    assert included_slugs == {"safe-visible"}
