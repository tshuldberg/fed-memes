# Stage 4: Search & Discovery

**Stage:** 4 of 7
**Prerequisites:** Stage 1 (Backend API), Stage 3 (Content Pipeline — tagged content exists)
**Blocks:** Stage 5 (Discord), Stage 7 (Public API)

---

## Overview

Replace the basic PostgreSQL full-text search from Stage 1 with a dedicated search engine (Meilisearch) for fast, typo-tolerant, relevant meme search. Build trending algorithms, category browsing, and content discovery features that make finding the right meme effortless.

## Assumptions

1. Content library has 1,000+ tagged memes from Stage 3
2. Meilisearch is chosen over Elasticsearch for this use case (faster, simpler, lower resource usage)
3. Search relevance is the core product differentiator — invest heavily here
4. Trending algorithm uses time-decayed view/share counts
5. Search queries come from iMessage extension, Discord bot, and public API

---

## Requirements

### 4.1 — Meilisearch Setup & Indexing

**Goal:** Deploy Meilisearch and sync the meme catalog.

**Tasks:**
- [ ] Add Meilisearch to docker-compose (development)
- [ ] Configure Meilisearch index: `memes`
- [ ] Define searchable attributes: `title`, `description`, `tags`, `category_name`
- [ ] Define filterable attributes: `content_rating`, `category_slug`, `is_animated`, `status`
- [ ] Define sortable attributes: `trending_score`, `created_at`, `view_count`, `share_count`
- [ ] Define ranking rules:
  ```
  1. words (exact word matching)
  2. typo (typo tolerance)
  3. proximity (word proximity)
  4. attribute (searchable attribute order)
  5. sort (user-requested sort)
  6. exactness (exact matches preferred)
  7. trending_score:desc (custom: prefer trending content)
  ```
- [ ] Create Django management command: `sync_meilisearch`
- [ ] Create Celery task: `index_meme` (triggered on meme approval)
- [ ] Create Celery task: `remove_from_index` (triggered on meme archival/deletion)
- [ ] Set up synonyms for common meme terms:
  ```json
  {
    "lol": ["funny", "hilarious", "laughing"],
    "sad": ["crying", "upset", "depressed"],
    "angry": ["mad", "furious", "rage"],
    "love": ["heart", "crush", "romance"],
    "thumbs up": ["approved", "agree", "yes", "good job"],
    "facepalm": ["embarrassed", "cringe", "disappointed"]
  }
  ```

**Document Schema (indexed in Meilisearch):**
```json
{
  "id": "uuid",
  "slug": "happy-cat-dance",
  "title": "Happy Cat Dance",
  "description": "A cat dancing happily",
  "tags": ["cat", "happy", "dance", "funny", "animal"],
  "category_name": "Animals",
  "category_slug": "animals",
  "content_rating": "safe",
  "is_animated": true,
  "trending_score": 85.5,
  "view_count": 15420,
  "share_count": 3201,
  "created_at": 1707350400,
  "media": {
    "thumbnail_url": "https://cdn.fedmemes.com/thumbnails/abc123.webp",
    "width": 480,
    "height": 360
  }
}
```

**Acceptance Criteria:**
- Meilisearch running and accessible
- All approved memes indexed
- New approvals auto-indexed within 5 seconds
- Synonyms configured and working

---

### 4.2 — Search API Enhancement

**Goal:** Upgrade the search endpoint to use Meilisearch with advanced features.

**Updated Search Endpoint:**
```
GET /api/v1/search/?q=happy+cat&limit=20&offset=0&rating=safe&category=animals&sort=trending
```

**Query Parameters:**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| q | string | required | Search query |
| limit | int | 20 | Results per page (max 50) |
| offset | int | 0 | Pagination offset |
| rating | string | safe | Content rating filter |
| category | string | null | Category slug filter |
| sort | string | relevance | Sort: relevance, trending, newest, popular |
| animated | bool | null | Filter by animated/static |

**Tasks:**
- [ ] Replace PostgreSQL search with Meilisearch queries
- [ ] Add query parameter parsing and validation
- [ ] Add sort options: relevance (default), trending, newest, most popular
- [ ] Add category filtering
- [ ] Add animated/static filtering
- [ ] Return search metadata: query time, total results, applied filters
- [ ] Log search queries for analytics (async, non-blocking)
- [ ] Cache frequent searches in Redis (60-second TTL)

**Response Enhancement:**
```json
{
  "results": [...],
  "query": "happy cat",
  "total": 142,
  "processing_time_ms": 12,
  "offset": 0,
  "limit": 20,
  "filters_applied": {
    "content_rating": "safe",
    "category": null
  }
}
```

**Acceptance Criteria:**
- Search results return in <50ms (Meilisearch query time)
- Typo tolerance works ("hapy cat" → "happy cat" results)
- Filtering by category and rating works
- Sort options produce correct ordering

---

### 4.3 — Trending Algorithm

**Goal:** Calculate and maintain a trending score for content discovery.

**Algorithm: Time-Decayed Popularity**
```
trending_score = (shares * 3 + views * 0.1 + favorites * 2) * decay_factor

decay_factor = exp(-lambda * hours_since_upload)
lambda = 0.02  (half-life ≈ 35 hours)
```

**Tasks:**
- [ ] Create Celery periodic task: `update_trending_scores` (runs every 15 minutes)
- [ ] Calculate trending scores for all memes uploaded in last 7 days
- [ ] Update `trending_score` field on Meme records
- [ ] Re-index updated scores in Meilisearch
- [ ] Create trending endpoint with time windows:
  ```
  GET /api/v1/memes/trending/?window=1h    # Trending last hour
  GET /api/v1/memes/trending/?window=24h   # Trending today
  GET /api/v1/memes/trending/?window=7d    # Trending this week
  ```
- [ ] Track view counts via lightweight analytics endpoint:
  ```
  POST /api/v1/analytics/view/
  {"meme_id": "uuid"}
  ```
- [ ] Track share counts when memes are sent via integrations
- [ ] Use Redis sorted sets for real-time trending calculations

**Acceptance Criteria:**
- Trending scores update every 15 minutes
- Recently popular content surfaces to the top
- Old content naturally decays out of trending
- View/share tracking doesn't impact API response times

---

### 4.4 — Category & Collection System

**Goal:** Organize content into browsable categories and curated collections.

**Default Categories:**
| Category | Slug | Description |
|----------|------|-------------|
| Reactions | reactions | Emotional reactions (thumbs up, facepalm, etc.) |
| Animals | animals | Cats, dogs, wildlife |
| Funny | funny | General humor |
| Movies & TV | movies-tv | Movie/TV show moments |
| Gaming | gaming | Video game memes |
| Sports | sports | Sports moments and celebrations |
| Music | music | Music-related memes |
| Wholesome | wholesome | Feel-good content |
| Cringe | cringe | Awkward/embarrassing moments |
| Classic | classic | Timeless meme templates |

**Tasks:**
- [ ] Seed default categories with icons and descriptions
- [ ] Create category browsing endpoint:
  ```
  GET /api/v1/categories/              # All categories with counts
  GET /api/v1/categories/{slug}/memes/ # Memes in category
  ```
- [ ] Create curated collections (admin-managed):
  ```
  GET /api/v1/collections/             # Featured collections
  GET /api/v1/collections/{slug}/      # Collection detail with memes
  ```
- [ ] Auto-categorize new content based on tags (rule-based + ML)
- [ ] Category hierarchy support (parent/child categories)
- [ ] "Featured" flag for highlighted content on homepage/trending

**Acceptance Criteria:**
- Categories browsable via API
- Each category returns relevant memes
- Collections can be curated by admin
- Auto-categorization works for common content types

---

### 4.5 — Search Analytics & Query Insights

**Goal:** Track search behavior to improve content curation and search quality.

**Tasks:**
- [ ] Log all search queries with:
  - Query text
  - Result count
  - Response time
  - Filters applied
  - Results clicked (click-through tracking)
  - Timestamp
- [ ] Create analytics dashboard in Django admin:
  - Top queries (last 24h, 7d, 30d)
  - Zero-result queries (content gaps to fill)
  - Average response times
  - Query volume over time
- [ ] Use zero-result queries to identify content gaps:
  - "Users searched for X but we have no results"
  - Weekly report of top unfulfilled searches
- [ ] Feed click-through data back into search relevance (future)

**Acceptance Criteria:**
- All search queries logged
- Admin dashboard shows search analytics
- Zero-result queries identified and reported
- Analytics don't impact search performance

---

## Dependencies (Additional)

```toml
meilisearch = "^0.31"     # Meilisearch Python client
```

**System Dependencies:**
- Meilisearch server (v1.6+)

## Completion Checklist

- [ ] Meilisearch deployed and meme catalog indexed
- [ ] Search returns relevant results in <50ms
- [ ] Typo tolerance and synonyms working
- [ ] Trending algorithm calculating and updating scores
- [ ] Categories seeded and browsable
- [ ] Search analytics logging and dashboard working
- [ ] All existing API clients updated to use new search

## Next Stage

After completing Stage 4, the platform has a robust search engine. Proceed to:
- [Stage 5: Discord Integration](05-discord-integration.md) — highest-value platform integration
- [Stage 7: Public API & Web SDK](07-public-api-web-sdk.md) — if developer adoption is prioritized
