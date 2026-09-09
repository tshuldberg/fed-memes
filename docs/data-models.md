# Fed Memes -- Data Models & System Architecture

> Auto-generated architecture diagrams for the Federal Reserve of Memes platform.
> Last updated: 2026-02-09

---

## Entity-Relationship Diagram

Models extracted from `core/models.py` and `memes/models.py`. All concrete models inherit from `BaseModel` which provides UUID primary key, timestamps, and soft-delete support.

```mermaid
erDiagram
    BaseModel {
        UUID id PK
        DateTime created_at
        DateTime updated_at
        Boolean is_deleted
        DateTime deleted_at
    }

    Category {
        UUID id PK
        String name UK
        String slug UK
        Text description
        UUID parent_id FK
        Int display_order
        URL icon_url
    }

    Tag {
        UUID id PK
        String name UK
        String slug UK
        Int usage_count
    }

    Meme {
        UUID id PK
        String slug UK
        String title
        Text description
        URL source_url
        String attribution
        URL original_file
        URL mp4_url
        URL webp_url
        URL gif_url
        URL thumbnail_url
        Int width
        Int height
        Int duration_ms
        Int file_size_bytes
        String content_type
        Boolean is_animated
        UUID category_id FK
        Enum content_rating "safe|teen|mature"
        Enum status "pending|approved|rejected|archived"
        Text moderation_notes
        Int view_count
        Int share_count
        Int favorite_count
        Float trending_score
    }

    MemeTag {
        UUID id PK
        UUID meme_id FK
        UUID tag_id FK
        Boolean is_primary
        Enum source "manual|auto|user"
    }

    MediaVariant {
        UUID id PK
        UUID meme_id FK
        Enum format "mp4|webp|gif|avif|thumbnail"
        Enum quality "original|high|medium|low|nano"
        URL url
        Int width
        Int height
        Int file_size_bytes
    }

    Category ||--o{ Category : "parent (self-referencing)"
    Category ||--o{ Meme : "has many"
    Meme ||--o{ MemeTag : "has many"
    Tag ||--o{ MemeTag : "has many"
    Meme ||--o{ MediaVariant : "has many"
```

### Model Summary

| Model | App | Inherits | Key Constraints |
|-------|-----|----------|-----------------|
| BaseModel | core | `models.Model` (abstract) | UUID PK, soft delete, timestamps |
| Category | memes | BaseModel | Unique name + slug, self-referential parent, ordered by `display_order` |
| Tag | memes | BaseModel | Unique name + slug, denormalized `usage_count`, ordered by `-usage_count` |
| Meme | memes | BaseModel | Unique slug, GIN index on title+description, indexes on slug/status/trending/created/rating |
| MemeTag | memes | BaseModel | Unique together (meme, tag), through-model for Meme-Tag M2M |
| MediaVariant | memes | BaseModel | Unique together (meme, format, quality), indexes on format/quality |

### Enum Types

| Enum | Values | Used In |
|------|--------|---------|
| ContentRating | safe, teen, mature | Meme.content_rating |
| MemeStatus | pending, approved, rejected, archived | Meme.status |
| TagSource | manual, auto, user | MemeTag.source |
| VariantFormat | mp4, webp, gif, avif, thumbnail | MediaVariant.format |
| VariantQuality | original, high, medium, low, nano | MediaVariant.quality |

---

## System Architecture (Flowchart)

Full-system view including implemented backend (Stage 1), planned client surfaces (Stages 2-7), and infrastructure services.

```mermaid
flowchart LR
    subgraph Clients["Client Layer"]
        iMsg["iMessage Extension\n(Swift/UIKit)"]
        KBD["iOS Keyboard Extension\n(Swift/UIKit)"]
        Bot["Discord Bot\n(TypeScript/discord.js)"]
        Slack["Slack App\n(Slash Commands)"]
        SDK["Web SDK Picker\n(Vanilla JS <50KB)"]
    end

    subgraph API["Django Backend"]
        DRF["REST API\n(DRF v1)"]
        Admin["Django Admin\n(Content Management)"]
        DevPortal["Developer Portal\n(API Keys)"]
    end

    subgraph Data["Data Layer"]
        PG["PostgreSQL 16\n(Primary DB)"]
        MS["Meilisearch\n(Search Engine)"]
        Redis["Redis\n(Cache + Queue Broker)"]
    end

    subgraph Storage["Media Storage"]
        R2["Cloudflare R2\n(S3-compatible)"]
        CDN["Cloudflare CDN\n(Global Edge)"]
    end

    subgraph Workers["Celery Workers"]
        Transcode["Transcode Task\n(FFmpeg)"]
        Moderate["Moderate Task\n(NSFW + Dedup)"]
        AutoTag["Auto-Tag Task\n(OCR + Vision)"]
        Trending["Trending Score\n(Periodic 15min)"]
        Index["Meilisearch Index\n(On Approval)"]
    end

    iMsg -->|URLSession| DRF
    KBD -->|URLSession| DRF
    Bot -->|HTTP Client| DRF
    Slack -->|HTTP| DRF
    SDK -->|fetch/XHR| DRF

    DRF --> PG
    DRF --> MS
    DRF --> Redis
    Admin --> PG

    DRF -->|Dispatch| Redis
    Redis -->|Consume| Transcode
    Redis -->|Consume| Moderate
    Redis -->|Consume| AutoTag
    Redis -->|Consume| Trending
    Redis -->|Consume| Index

    Transcode -->|Upload Variants| R2
    Transcode --> PG
    Moderate --> PG
    AutoTag --> PG
    Trending --> PG
    Index --> MS

    R2 --> CDN
    CDN -->|Media URLs| iMsg
    CDN -->|Media URLs| KBD
    CDN -->|Media URLs| Bot
    CDN -->|Media URLs| SDK
```

### API Endpoints (Implemented)

| Method | Path | View | Auth |
|--------|------|------|------|
| GET | `/api/v1/memes/` | MemeViewSet (list) | Public |
| POST | `/api/v1/memes/` | MemeViewSet (create) | API Key |
| GET | `/api/v1/memes/{slug}/` | MemeViewSet (retrieve) | Public |
| PATCH | `/api/v1/memes/{slug}/` | MemeViewSet (partial_update) | API Key |
| DELETE | `/api/v1/memes/{slug}/` | MemeViewSet (destroy) | API Key |
| GET | `/api/v1/memes/trending/` | MemeViewSet.trending | Public |
| GET | `/api/v1/memes/random/` | MemeViewSet.random | Public |
| GET | `/api/v1/categories/` | CategoryViewSet (list) | Public |
| GET | `/api/v1/categories/{slug}/` | CategoryViewSet (retrieve) | Public |
| GET | `/api/v1/tags/` | TagViewSet (list) | Public |
| GET | `/api/v1/search/` | SearchAPIView | Public |
| GET | `/api/docs/` | Swagger UI | Public |
| GET | `/api/schema/` | OpenAPI Schema | Public |
| GET | `/health/` | Healthcheck | Public |

### Rate Limiting

| Scope | Default Rate |
|-------|-------------|
| anon (public reads) | 100/minute |
| api_write (mutations) | 1000/minute |

---

## Minimal Diagram (Quick Reference)

Compact view showing only entities and their primary relationships. Suitable for embedding in CLAUDE.md.

```mermaid
erDiagram
    Category ||--o{ Meme : "has many"
    Category ||--o{ Category : "parent"
    Meme ||--o{ MemeTag : "tagged via"
    Tag ||--o{ MemeTag : "tagged via"
    Meme ||--o{ MediaVariant : "has variants"
```

---

## Content Pipeline Flow (Planned -- Stage 3)

```mermaid
flowchart TD
    Upload["User Upload\n(POST /api/v1/upload/)"]
    Validate["Validate\n(format, size, dims)"]
    StoreOrig["Store Original\n(R2 originals/)"]
    CreateMeme["Create Meme Record\n(status: pending)"]
    Dispatch["Dispatch Celery Chain"]

    Extract["Extract Metadata\n(dims, duration, frames)"]
    Thumb["Generate Thumbnail\n(WebP 320px)"]
    MP4["Transcode to MP4\n(high/medium/low)"]
    WebP["Transcode to WebP\n(high/medium)"]
    GIF["Generate GIF\n(480px, 256 colors)"]
    StoreVariants["Upload Variants to R2\nCreate MediaVariant records"]

    NSFW["NSFW Detection\n(AI classification)"]
    Dedup["Duplicate Detection\n(perceptual hash)"]
    Quality["Quality Check\n(resolution, blur)"]
    Decision{"Confidence?"}
    Approve["Auto-Approve\n(status: approved)"]
    Review["Manual Review Queue\n(status: pending)"]
    Reject["Auto-Reject\n(status: rejected)"]

    OCR["Text Extraction\n(OCR)"]
    Vision["Visual Tagging\n(object detection)"]
    Emotion["Emotion Classification"]
    MergeTags["Merge + Dedup Tags\nCreate MemeTag records"]

    Upload --> Validate --> StoreOrig --> CreateMeme --> Dispatch
    Dispatch --> Extract --> Thumb --> MP4 --> WebP --> GIF --> StoreVariants
    StoreVariants --> NSFW --> Dedup --> Quality --> Decision
    Decision -->|High confidence safe| Approve
    Decision -->|Low confidence| Review
    Decision -->|Clear violation| Reject
    Approve --> OCR
    OCR --> Vision --> Emotion --> MergeTags
```

---

## Implementation Status

| Stage | Name | Status | Models Implemented |
|-------|------|--------|-------------------|
| 1 | Foundation & Backend API | **Done** | Category, Tag, Meme, MemeTag, MediaVariant, BaseModel |
| 2 | iMessage MVP | Planned | iOS-side: Meme, MediaSet, MediaVariant (Swift Codable) |
| 3 | Content Pipeline | Planned | Upload endpoint, Celery tasks (transcode, moderate, auto-tag) |
| 4 | Search & Discovery | Planned | Meilisearch index document, SearchQuery analytics model |
| 5 | Discord Integration | Planned | No new Django models; bot/src/ TypeScript codebase |
| 6 | iOS Keyboard Extension | Planned | No new models; shares FedMemesShared framework |
| 7 | Public API & Web SDK | Planned | Developer, APIKey, UsageLog models (developer portal) |
