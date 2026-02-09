# Stage 1: Foundation & Backend API

**Stage:** 1 of 7
**Prerequisites:** None
**Blocks:** Stages 2, 3, 4, 5, 6, 7

---

## Overview

Set up the Django project, PostgreSQL database, Cloudflare R2 storage, and core REST API. This stage creates the foundation that every other stage builds on. By the end, we have a working API that can store, retrieve, and serve GIF/meme content.

## Assumptions

1. Developer has Python 3.12+, PostgreSQL 16+, and Redis installed locally
2. Cloudflare account exists for R2 bucket creation
3. Domain name is not yet needed (local development + staging)
4. No user accounts for MVP — API keys only (public read, admin write)
5. Django/DRF patterns will mirror the receipts project where applicable

## Requirements

### 1.1 — Project Scaffolding

**Goal:** Initialize Django project with standard structure.

**Tasks:**
- [ ] Create Django 5.x project: `fed_memes`
- [ ] Create core app: `memes` (GIF/meme CRUD, metadata)
- [ ] Create utility app: `core` (base models, shared utilities)
- [ ] Set up Poetry for dependency management
- [ ] Configure `pyproject.toml` with project metadata
- [ ] Set up `.env` file pattern (django-environ)
- [ ] Configure settings split: `base.py`, `local.py`, `production.py`
- [ ] Set up logging configuration

**Directory Structure:**
```
fed-memes/
├── fed_memes/               # Django project
│   ├── settings/
│   │   ├── base.py          # Shared settings
│   │   ├── local.py         # Dev settings
│   │   └── production.py    # Prod settings
│   ├── urls.py
│   └── wsgi.py
├── core/                    # Shared utilities
│   ├── models.py            # BaseModel (timestamps, soft delete)
│   ├── pagination.py        # Cursor-based pagination
│   └── permissions.py       # API key auth
├── memes/                   # Main app
│   ├── models.py
│   ├── serializers/
│   ├── views/
│   ├── urls.py
│   └── admin.py
├── manage.py
├── pyproject.toml
├── poetry.lock
└── .env.example
```

**Acceptance Criteria:**
- `python manage.py runserver` starts without errors
- `python manage.py migrate` runs cleanly
- Django admin accessible at `/admin/`

---

### 1.2 — Database Models

**Goal:** Define the core data models for memes/GIFs.

**Models:**

#### `Meme` (core content model)
```python
class Meme(BaseModel):
    # Identity
    id = UUIDField(primary_key=True)
    slug = SlugField(unique=True, max_length=255)

    # Content
    title = CharField(max_length=500)
    description = TextField(blank=True)
    source_url = URLField(blank=True)         # Original source if known
    attribution = CharField(blank=True)        # Creator credit

    # Media files (stored in R2)
    original_file = URLField()                 # Original uploaded file
    mp4_url = URLField(blank=True)             # Transcoded MP4
    webp_url = URLField(blank=True)            # Transcoded WebP
    gif_url = URLField(blank=True)             # GIF version
    thumbnail_url = URLField(blank=True)       # Static thumbnail

    # Metadata
    width = PositiveIntegerField()
    height = PositiveIntegerField()
    duration_ms = PositiveIntegerField(null=True)  # For animated content
    file_size_bytes = PositiveIntegerField()
    content_type = CharField(max_length=50)     # image/gif, video/mp4, etc.
    is_animated = BooleanField(default=True)

    # Classification
    category = ForeignKey('Category', null=True)
    content_rating = CharField(choices=['safe', 'teen', 'mature'], default='safe')

    # Status
    status = CharField(choices=['pending', 'approved', 'rejected', 'archived'])
    moderation_notes = TextField(blank=True)

    # Analytics (denormalized for performance)
    view_count = PositiveIntegerField(default=0)
    share_count = PositiveIntegerField(default=0)
    favorite_count = PositiveIntegerField(default=0)
    trending_score = FloatField(default=0.0)
```

#### `Tag`
```python
class Tag(BaseModel):
    name = CharField(max_length=100, unique=True)
    slug = SlugField(unique=True)
    usage_count = PositiveIntegerField(default=0)  # Denormalized
```

#### `MemeTag` (many-to-many through table)
```python
class MemeTag(BaseModel):
    meme = ForeignKey('Meme')
    tag = ForeignKey('Tag')
    is_primary = BooleanField(default=False)     # Main tag vs secondary
    source = CharField(choices=['manual', 'auto', 'user'])  # How tag was added

    class Meta:
        unique_together = ('meme', 'tag')
```

#### `Category`
```python
class Category(BaseModel):
    name = CharField(max_length=100, unique=True)
    slug = SlugField(unique=True)
    description = TextField(blank=True)
    parent = ForeignKey('self', null=True)        # Hierarchical categories
    display_order = PositiveIntegerField(default=0)
    icon_url = URLField(blank=True)
```

#### `MediaVariant` (multiple renditions per meme)
```python
class MediaVariant(BaseModel):
    meme = ForeignKey('Meme', related_name='variants')
    format = CharField(choices=['mp4', 'webp', 'gif', 'avif', 'thumbnail'])
    quality = CharField(choices=['original', 'high', 'medium', 'low', 'nano'])
    url = URLField()
    width = PositiveIntegerField()
    height = PositiveIntegerField()
    file_size_bytes = PositiveIntegerField()
```

**Acceptance Criteria:**
- All models created with migrations
- Django admin registered for all models
- Indexes on: `slug`, `status`, `trending_score`, `created_at`, `content_rating`
- Full-text search index on `title` + `description` (PostgreSQL GIN)

---

### 1.3 — Cloudflare R2 Storage Integration

**Goal:** Configure media file storage using Cloudflare R2 (S3-compatible).

**Tasks:**
- [ ] Create R2 bucket: `fed-memes-media`
- [ ] Configure django-storages with S3Boto3 backend pointing to R2
- [ ] Set up bucket structure:
  ```
  fed-memes-media/
  ├── originals/       # Original uploads
  ├── mp4/             # Transcoded MP4
  ├── webp/            # Transcoded WebP
  ├── gif/             # GIF versions
  ├── thumbnails/      # Static thumbnails
  └── tmp/             # Processing temp files
  ```
- [ ] Configure CORS for CDN access
- [ ] Set up Cloudflare CDN in front of R2 for public access
- [ ] Create helper functions for upload/download operations
- [ ] Configure max file size limits (50MB for originals)

**Dependencies:**
- `django-storages[s3]`
- `boto3`

**Acceptance Criteria:**
- Can upload a file to R2 from Django
- Can generate a public CDN URL for any stored file
- CORS configured for web clients
- Upload size limits enforced

---

### 1.4 — REST API (Core Endpoints)

**Goal:** Build the public-facing API for meme content.

**Endpoints:**

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| GET | `/api/v1/memes/` | List/search memes | Public |
| GET | `/api/v1/memes/{slug}/` | Get meme detail | Public |
| GET | `/api/v1/memes/trending/` | Trending memes | Public |
| GET | `/api/v1/memes/random/` | Random meme | Public |
| GET | `/api/v1/categories/` | List categories | Public |
| GET | `/api/v1/categories/{slug}/` | Category with memes | Public |
| GET | `/api/v1/tags/` | List popular tags | Public |
| GET | `/api/v1/search/` | Full-text search | Public |
| POST | `/api/v1/memes/` | Upload new meme | API Key |
| PATCH | `/api/v1/memes/{slug}/` | Update meme metadata | API Key |
| DELETE | `/api/v1/memes/{slug}/` | Soft delete meme | API Key |

**Search API (`/api/v1/search/`):**
```
GET /api/v1/search/?q=happy+cat&limit=20&offset=0&rating=safe&format=gif
```

**Response format (mirrors Tenor API patterns):**
```json
{
  "results": [
    {
      "id": "uuid",
      "slug": "happy-cat-dance",
      "title": "Happy Cat Dance",
      "media": {
        "mp4": {"url": "...", "width": 480, "height": 360, "size": 123456},
        "webp": {"url": "...", "width": 480, "height": 360, "size": 98765},
        "gif": {"url": "...", "width": 480, "height": 360, "size": 456789},
        "thumbnail": {"url": "...", "width": 120, "height": 90, "size": 5432}
      },
      "tags": ["cat", "happy", "dance", "funny"],
      "content_rating": "safe",
      "created_at": "2026-02-08T12:00:00Z"
    }
  ],
  "next": "cursor_token",
  "total": 142
}
```

**Tasks:**
- [ ] Create serializers (list, detail, search result)
- [ ] Create viewsets with filtering and pagination
- [ ] Implement cursor-based pagination (better than offset for large datasets)
- [ ] Add rate limiting (100 requests/min for public, 1000 for API key)
- [ ] Add API versioning (URL prefix `/api/v1/`)
- [ ] Set up django-filter for query parameter filtering
- [ ] Add CORS headers (django-cors-headers)
- [ ] Create OpenAPI/Swagger docs (drf-spectacular)

**Acceptance Criteria:**
- All endpoints return correct responses
- Search returns relevant results
- Rate limiting works
- API docs accessible at `/api/docs/`
- Response times <200ms for list/search endpoints (local, with small dataset)

---

### 1.5 — Admin Dashboard

**Goal:** Django admin configured for content management.

**Tasks:**
- [ ] Register all models with customized admin classes
- [ ] Meme admin: thumbnail preview, inline tags, status filter, bulk actions
- [ ] Tag admin: usage count display, merge capability
- [ ] Category admin: tree display, drag-and-drop ordering
- [ ] Add bulk approval/rejection actions for moderation
- [ ] Add search fields: title, description, tags

**Acceptance Criteria:**
- Admin users can CRUD all content
- Bulk moderation actions work
- Thumbnail previews display in list view

---

### 1.6 — Development Tooling

**Goal:** Set up development environment and CI basics.

**Tasks:**
- [ ] Configure `black` + `isort` for formatting
- [ ] Configure `flake8` or `ruff` for linting
- [ ] Set up `pytest` + `pytest-django` for testing
- [ ] Create `Makefile` with common commands
- [ ] Set up `docker-compose.yml` for local PostgreSQL + Redis
- [ ] Create seed data script with 50 sample memes
- [ ] Configure pre-commit hooks

**Makefile Commands:**
```makefile
dev:        # Start dev server
test:       # Run test suite
lint:       # Run linter
format:     # Run formatter
migrate:    # Run migrations
seed:       # Load seed data
docker-up:  # Start PostgreSQL + Redis containers
docker-down: # Stop containers
```

**Acceptance Criteria:**
- `make dev` starts the full development stack
- `make test` runs all tests with coverage report
- `make lint` passes with no errors
- `make seed` populates database with sample content

---

## Dependencies (Python Packages)

```toml
[tool.poetry.dependencies]
python = "^3.12"
django = "^5.1"
djangorestframework = "^3.15"
django-cors-headers = "^4.3"
django-filter = "^24.3"
django-environ = "^0.11"
django-storages = {extras = ["s3"], version = "^1.14"}
boto3 = "^1.35"
psycopg = {extras = ["binary"], version = "^3.2"}
redis = "^5.0"
celery = {extras = ["redis"], version = "^5.4"}
drf-spectacular = "^0.27"
pillow = "^10.4"
gunicorn = "^22.0"

[tool.poetry.group.dev.dependencies]
pytest = "^8.3"
pytest-django = "^4.8"
pytest-cov = "^5.0"
factory-boy = "^3.3"
black = "^24.8"
isort = "^5.13"
ruff = "^0.6"
pre-commit = "^3.8"
```

## Completion Checklist

- [ ] Django project runs locally
- [ ] All models created with migrations
- [ ] R2 storage configured and tested
- [ ] All API endpoints functional
- [ ] Admin dashboard configured
- [ ] Test suite passing
- [ ] Seed data script working
- [ ] Docker Compose for local dependencies
- [ ] API documentation generated

## Next Stage

After completing Stage 1, proceed to [Stage 2: iMessage MVP](02-imessage-mvp.md). The backend API must be deployed (at minimum to a staging server) before the iMessage extension can connect to it.
