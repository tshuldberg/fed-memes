# Stage 3: Content Pipeline

**Stage:** 3 of 7
**Prerequisites:** Stage 1 (Backend API)
**Blocks:** Stage 4 (Search & Discovery depends on tagged content)

---

## Overview

Build the automated pipeline for ingesting, transcoding, moderating, and tagging GIF/meme content. This stage transforms the platform from a manually-curated library into a scalable content platform that can handle user uploads and bulk ingestion.

## Assumptions

1. Stage 1 backend is deployed with Celery workers and Redis
2. Cloudflare R2 storage is configured and working
3. FFmpeg is available on the server for transcoding
4. Content moderation uses a combination of automated AI checks and manual review
5. Initial focus is on quality over quantity — better to have 1,000 great memes than 10,000 mediocre ones

---

## Requirements

### 3.1 — Upload Endpoint

**Goal:** API endpoint for uploading new meme content.

**Endpoint:**
```
POST /api/v1/upload/
Content-Type: multipart/form-data

Fields:
  file: <binary>           # Required. GIF, MP4, WebM, or image
  title: <string>          # Required. Title/caption
  tags: <string[]>         # Optional. User-provided tags
  category: <string>       # Optional. Category slug
  source_url: <string>     # Optional. Where it came from
  attribution: <string>    # Optional. Creator credit
```

**Validation:**
- Max file size: 50MB
- Allowed formats: GIF, MP4, WebM, MOV, PNG, JPG, WebP
- Min dimensions: 100x100
- Max dimensions: 4096x4096
- Max duration: 60 seconds (for video/animated)
- Must pass virus scan (ClamAV or similar)

**Tasks:**
- [ ] Create upload endpoint with multipart file handling
- [ ] Validate file format, size, dimensions
- [ ] Generate UUID and slug for new meme
- [ ] Upload original file to R2 (`originals/` prefix)
- [ ] Create `Meme` record with status `pending`
- [ ] Dispatch Celery task for transcoding pipeline
- [ ] Return meme ID and status URL for polling

**Acceptance Criteria:**
- Upload accepts valid files and rejects invalid ones
- Original file stored in R2
- Celery task dispatched for processing
- Response includes meme ID for status checking

---

### 3.2 — Transcoding Pipeline

**Goal:** Convert uploaded content into optimized delivery formats.

**Pipeline Steps:**
```
Original Upload
    │
    ├── 1. Extract metadata (dimensions, duration, frame count)
    │
    ├── 2. Generate thumbnail (static WebP, 320px wide)
    │
    ├── 3. Transcode to MP4 (H.264, multiple qualities)
    │   ├── High:   original dimensions, CRF 23
    │   ├── Medium: max 480px wide, CRF 26
    │   └── Low:    max 240px wide, CRF 30
    │
    ├── 4. Transcode to WebP (animated, multiple qualities)
    │   ├── High:   original dimensions, quality 80
    │   └── Medium: max 480px wide, quality 70
    │
    ├── 5. Generate GIF (max 480px wide, 256 colors, max 10MB)
    │
    └── 6. Upload all variants to R2 + create MediaVariant records
```

**Tasks:**
- [ ] Create Celery task: `transcode_meme`
- [ ] Use FFmpeg for all transcoding operations
- [ ] Extract metadata: dimensions, duration, frame count, frame rate
- [ ] Generate static thumbnail (first frame or best frame detection)
- [ ] Transcode to MP4 at multiple quality levels
- [ ] Transcode to animated WebP at multiple quality levels
- [ ] Generate GIF version with optimized palette
- [ ] Upload all variants to R2 with correct paths
- [ ] Create `MediaVariant` records for each variant
- [ ] Update `Meme` record with URLs and metadata
- [ ] Handle errors: retry 3 times, then mark as `failed`
- [ ] Clean up temp files after processing

**FFmpeg Commands (reference):**
```bash
# Thumbnail (static WebP from first frame)
ffmpeg -i input.gif -vframes 1 -vf "scale=320:-1" -f webp thumb.webp

# MP4 High Quality
ffmpeg -i input.gif -c:v libx264 -crf 23 -pix_fmt yuv420p -movflags faststart output_high.mp4

# MP4 Medium
ffmpeg -i input.gif -c:v libx264 -crf 26 -vf "scale='min(480,iw)':-2" -pix_fmt yuv420p -movflags faststart output_med.mp4

# Animated WebP
ffmpeg -i input.gif -c:v libwebp -quality 80 -loop 0 output.webp

# Optimized GIF (two-pass palette)
ffmpeg -i input.mp4 -vf "scale='min(480,iw)':-2,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse" -loop 0 output.gif
```

**Acceptance Criteria:**
- All format variants generated from a single upload
- Variants stored in R2 with correct paths
- MediaVariant records created in database
- Processing completes within 60 seconds for typical GIFs
- Failed transcodes are retried and reported

---

### 3.3 — Content Moderation

**Goal:** Automated and manual moderation pipeline to ensure content quality and safety.

**Automated Checks (run as Celery tasks):**
1. **NSFW Detection** — AI-based classification (safe/suggestive/explicit)
2. **Duplicate Detection** — Perceptual hash comparison against existing library
3. **Quality Check** — Minimum resolution, not blurry, readable text
4. **Content Policy** — No violence, hate speech in text overlays (OCR + classification)

**Moderation Workflow:**
```
Upload → Auto-checks → Decision
    │
    ├── All checks pass + high confidence → Auto-approve (status: approved)
    │
    ├── Low confidence or flagged → Manual review queue (status: pending_review)
    │
    └── Clear violation → Auto-reject with reason (status: rejected)
```

**Tasks:**
- [ ] Create Celery task: `moderate_content`
- [ ] Integrate NSFW detection model (options: NSFWJS via API, or custom model)
- [ ] Implement perceptual hashing for duplicate detection (pHash)
- [ ] Create manual review queue in Django admin
- [ ] Admin actions: approve, reject (with reason), request changes
- [ ] Store moderation results and scores on Meme record
- [ ] Email/notification on moderation decision (future)

**Moderation Rules:**
- NSFW score > 0.8 → auto-reject
- NSFW score 0.3-0.8 → manual review
- NSFW score < 0.3 → auto-approve (if other checks pass)
- Duplicate hash match > 95% → auto-reject with link to existing
- Duplicate hash match 80-95% → manual review (might be remix/variant)

**Acceptance Criteria:**
- Uploaded content goes through moderation pipeline
- High-confidence safe content auto-approves
- Flagged content enters manual review queue
- Admin can approve/reject from Django admin
- Rejected content is not served by API

---

### 3.4 — Auto-Tagging

**Goal:** Automatically generate tags for uploaded content using AI/ML.

**Tagging Sources:**
1. **User-provided tags** — Tags submitted with upload
2. **Visual analysis** — Object detection, scene recognition (what's in the image)
3. **Text extraction** — OCR for text overlays/captions in memes
4. **Emotion/reaction** — Classify the emotional content (happy, sad, confused, etc.)
5. **Category inference** — Auto-assign to best matching category

**Tasks:**
- [ ] Create Celery task: `auto_tag_content`
- [ ] Implement text extraction (OCR) for meme text
- [ ] Implement basic visual tagging (use pre-trained model or API)
- [ ] Implement emotion/reaction classification
- [ ] Merge user tags + auto tags, deduplicate
- [ ] Create `MemeTag` records with `source` field (`manual` vs `auto`)
- [ ] Update tag usage counts

**Tag Quality:**
- Auto-generated tags marked as `source=auto` so they can be reviewed
- Low-confidence auto-tags (< 0.5) are stored but not used for search until reviewed
- User-provided tags are always `source=manual` and used immediately

**Acceptance Criteria:**
- Uploaded content receives auto-generated tags
- Tags are relevant and useful for search
- Auto vs manual tags are distinguished
- Tag usage counts are accurate

---

### 3.5 — Bulk Import Tool

**Goal:** Management command for bulk-importing content from external sources.

**Tasks:**
- [ ] Create management command: `import_memes`
- [ ] Support import from:
  - Local directory of GIF/MP4 files
  - CSV file with URLs + metadata
  - JSON manifest with content details
- [ ] Queue transcoding for each imported item
- [ ] Handle errors gracefully (skip bad items, report at end)
- [ ] Rate limit imports to avoid overwhelming workers
- [ ] De-duplicate against existing library

**Usage:**
```bash
# Import from directory
python manage.py import_memes --source /path/to/gifs/ --category reactions

# Import from CSV
python manage.py import_memes --csv import.csv

# Import from JSON manifest
python manage.py import_memes --manifest import.json
```

**CSV Format:**
```csv
url,title,tags,category,attribution
https://example.com/cat.gif,"Funny Cat","cat,funny,animal",animals,@catmemes
```

**Acceptance Criteria:**
- Bulk import processes 100+ items successfully
- Each item goes through full pipeline (transcode + moderate + tag)
- Errors don't stop the entire import
- Import report shows success/failure counts

---

### 3.6 — Processing Status API

**Goal:** API for checking the status of uploaded/processing content.

**Endpoint:**
```
GET /api/v1/memes/{id}/status/

Response:
{
  "id": "uuid",
  "status": "processing",   // pending, processing, approved, rejected, failed
  "steps": {
    "upload": "complete",
    "transcode": "in_progress",
    "moderation": "pending",
    "tagging": "pending"
  },
  "progress": 0.35,          // Overall progress 0.0-1.0
  "error": null,
  "estimated_completion": "2026-02-08T12:05:00Z"
}
```

**Tasks:**
- [ ] Create status tracking model or use Redis for transient state
- [ ] Update status at each pipeline step
- [ ] Create status API endpoint
- [ ] Add WebSocket support for real-time status updates (optional, future)

**Acceptance Criteria:**
- Status endpoint returns current processing state
- Progress updates as pipeline steps complete
- Error details included for failed items

---

## Dependencies (Additional Python Packages)

```toml
# Add to existing pyproject.toml
ffmpeg-python = "^0.2"      # FFmpeg wrapper
Pillow = "^10.4"            # Image processing
imagehash = "^4.3"          # Perceptual hashing for dedup
pytesseract = "^0.3"        # OCR for text extraction
```

**System Dependencies:**
- FFmpeg 6.x+ with libx264, libwebp, libvpx
- Tesseract OCR (for text extraction)

## Completion Checklist

- [ ] Upload endpoint accepts and validates files
- [ ] Transcoding pipeline generates all format variants
- [ ] Moderation pipeline auto-approves/flags/rejects content
- [ ] Auto-tagging generates relevant tags
- [ ] Bulk import tool works for directory and CSV sources
- [ ] Processing status endpoint returns current state
- [ ] All pipeline steps have retry logic
- [ ] Temp files cleaned up after processing

## Next Stage

After completing Stage 3, proceed to [Stage 4: Search & Discovery](04-search-discovery.md) to build the search engine on top of the tagged content library.
