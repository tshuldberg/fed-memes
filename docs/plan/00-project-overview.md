# Federal Reserve of Memes — Project Overview

**Project:** Federal Reserve of Memes (working title)
**Created:** 2026-02-08
**Status:** Planning Phase

---

## Vision

A high-quality GIF and meme platform filling the gap left by Tenor's shutdown and Giphy's decline. The platform prioritizes content quality, developer-friendly APIs, and seamless platform integrations — starting with an iMessage extension as the MVP.

## Market Opportunity

### Why Now

1. **Tenor Shutdown** — Google is shutting down Tenor, which powered GIF search in Discord, Google Messages, WhatsApp, and many third-party apps. This leaves hundreds of millions of users without their primary GIF source.
2. **Giphy's Decline** — After Meta's acquisition, Giphy has faced API pricing changes, developer trust erosion, and content quality stagnation. Many developers are looking for alternatives.
3. **Gfycat Gone** — Gfycat shut down in September 2023, further consolidating the market.
4. **No Clear Successor** — No platform has emerged to capture the opportunity. The market is wide open for a quality-focused, developer-friendly alternative.

### Target Users

| Segment | Need | Our Value |
|---------|------|-----------|
| iOS Users | Quick meme/GIF sharing in iMessage | Native iMessage extension with fast search |
| Discord Communities | GIF picker replacement post-Tenor | Discord bot/integration partnership |
| Developers | Reliable, free GIF API | Developer-friendly API with generous free tier |
| Content Creators | Platform to share memes | Upload tools, attribution, analytics |

## Product Strategy

### MVP: iMessage Extension (Stage 2)
Ship fast as an iMessage app. Users search and send GIFs/memes directly within their iMessage conversations. This validates the content library, search quality, and user experience before scaling to other platforms.

### Growth: API + Platform Integrations (Stages 3-6)
After proving the product in iMessage, launch a public API and pursue high-value integrations — Discord (massive reach, Tenor gap), Slack, iOS keyboard extension (system-wide access), and web embeds.

## Technical Architecture (High Level)

```
┌──────────────────────────────────────────────────────────┐
│                    Client Layer                          │
├──────────────┬───────────────┬────────────────────────────┤
│ iMessage Ext │ iOS Keyboard  │ Discord Bot / Web Widget  │
│ (Swift/UIKit)│ (Swift)       │ (Node.js)                 │
└──────┬───────┴───────┬───────┴──────────┬────────────────┘
       │               │                  │
       └───────────────┼──────────────────┘
                       │
              ┌────────▼────────┐
              │   REST API      │
              │  (Django/DRF)   │
              └────────┬────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
  ┌─────▼─────┐ ┌─────▼─────┐ ┌─────▼─────┐
  │ PostgreSQL │ │ Meilisearch│ │ Cloudflare│
  │ (metadata) │ │ (search)   │ │ R2 + CDN  │
  └────────────┘ └────────────┘ └───────────┘
                       │
              ┌────────▼────────┐
              │  Worker Queue   │
              │  (Celery/Redis) │
              │  - Transcoding  │
              │  - Moderation   │
              │  - Auto-tagging │
              └─────────────────┘
```

## Technology Stack

### Backend (API + Services)
| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Framework | Django 5.x + DRF | Team has Django/DRF experience from receipts project, excellent for APIs |
| Database | PostgreSQL 16 | Proven, JSONB for flexible metadata, full-text search fallback |
| Search | Meilisearch | Sub-50ms search, typo-tolerant, easy to deploy, great for this scale |
| Object Storage | Cloudflare R2 | S3-compatible, zero egress fees (critical for media-heavy service) |
| CDN | Cloudflare CDN | Integrated with R2, global edge network, image/video optimization |
| Queue/Workers | Celery + Redis | Transcoding, moderation, auto-tagging pipelines |
| Cache | Redis | API response caching, rate limiting, trending calculations |

### iOS (iMessage Extension + Keyboard)
| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Language | Swift 5.9+ | Required for iOS extensions |
| UI Framework | UIKit | Better iMessage extension support than SwiftUI, more mature |
| Networking | URLSession | Native, no dependencies needed for extensions |
| Image Loading | SDWebImage or Nuke | Efficient GIF/WebP loading with caching |
| Project Gen | XcodeGen | Consistent project file generation (used in EasyStreet) |

### Integrations
| Platform | Approach | Priority |
|----------|----------|----------|
| Discord | Bot + Rich Embed API | High — Tenor gap |
| Slack | Slack App (slash command) | Medium |
| Web | Embeddable JS widget + REST API | Medium |
| Telegram | Bot API | Low (future) |

## Content Strategy

### Formats Served
| Format | Use Case | Priority |
|--------|----------|----------|
| MP4 (H.264) | Primary — small file size, universal playback | Core |
| WebP (animated) | Modern browsers, smaller than GIF | Core |
| GIF | Legacy compatibility, iMessage | Core |
| AVIF (animated) | Next-gen format, smallest size | Future |
| Thumbnail (WebP) | Grid previews, search results | Core |

### Content Sources (MVP)
1. **Curated uploads** — Manual curation of high-quality, popular memes
2. **Community uploads** — User-submitted content with moderation queue
3. **Licensed content** — Partnerships with meme creators/pages

### Content Moderation
- Automated NSFW detection (AI-based)
- Manual review queue for flagged content
- Community reporting system
- Content categories: Safe, Teen, Mature (default: Safe)

## Project Stages

| Stage | Name | Description | Prerequisites |
|-------|------|-------------|---------------|
| 1 | Foundation & Backend API | Django project, database, R2 storage, basic API | None |
| 2 | iMessage MVP | iOS iMessage extension with search, browse, send | Stage 1 |
| 3 | Content Pipeline | Upload, transcode, moderate, auto-tag workflow | Stage 1 |
| 4 | Search & Discovery | Meilisearch integration, trending, categories | Stage 1, 3 |
| 5 | Discord Integration | Discord bot with GIF search + inline results | Stage 1, 4 |
| 6 | iOS Keyboard Extension | System-wide GIF keyboard for all iOS apps | Stage 2 |
| 7 | Public API & Web SDK | Developer portal, API keys, embeddable widget | Stage 4 |

Each stage has its own detailed requirements document in this folder (01 through 07).

## Success Metrics

### MVP (iMessage Extension)
- Search returns relevant results in <200ms
- GIF loads and previews in <500ms
- Users can search, browse trending, and send GIFs
- App Store approval

### Growth (Post-MVP)
- API response time <100ms (p95)
- 10,000+ GIFs/memes in library
- Discord bot serving 1,000+ servers
- Public API with 100+ registered developers

## Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Content licensing issues | Legal | Start with original/CC content, clear upload ToS |
| Apple iMessage extension rejection | Blocks MVP | Study App Store guidelines early, no API abuse |
| CDN costs at scale | Financial | Cloudflare R2 zero-egress, aggressive format optimization |
| Search quality with small library | Poor UX | Heavy curation initially, synonym/tag expansion |
| Discord doesn't allow third-party GIF providers | Blocks key integration | Bot approach as fallback, don't depend on single platform |

## Naming & Branding

- **Working title:** Federal Reserve of Memes
- **Project directory:** `fed-memes`
- **Final name:** TBD (will change before launch)
- **Tone:** Authoritative but fun — "the central bank of internet culture"

## Related Projects in /Apps/

| Project | Relationship |
|---------|-------------|
| receipts | Reference for Django/DRF patterns, project structure, CLAUDE.md Tier 3 |
| EasyStreet | Reference for iOS development patterns, XcodeGen, App Store process |
| macos-hub | Reference for MCP server patterns (if we build one for the platform) |
