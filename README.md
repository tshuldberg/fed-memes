# Federal Reserve of Memes

> The central bank of internet culture.

A high-quality GIF and meme platform filling the gap left by Tenor's shutdown. Search, browse, and share the internet's best memes — starting with an iMessage extension, expanding to Discord, iOS keyboard, public API, and beyond.

## Why

Tenor is shutting down. Giphy is owned by Meta and declining. Gfycat is gone. The market is wide open for a quality-focused, developer-friendly meme platform.

## What

- **iMessage Extension** — Search and send GIFs directly in iMessage
- **iOS Keyboard** — System-wide GIF keyboard for all apps
- **Discord Bot** — `/gif` slash command for Discord servers
- **Public API** — Developer-friendly REST API with free tier
- **Web SDK** — Embeddable GIF picker for any website

## Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 5 + DRF, PostgreSQL, Redis, Celery |
| Search | Meilisearch |
| Storage | Cloudflare R2 + CDN |
| iOS | Swift, UIKit, XcodeGen |
| Bot | TypeScript, discord.js |
| Web SDK | TypeScript (vanilla JS output) |

## Getting Started

```bash
# Backend
poetry install
docker-compose up -d          # PostgreSQL + Redis + Meilisearch
python manage.py migrate
make seed                      # Load sample data
make verify-storage            # Validate local/R2 storage wiring
make dev                       # Start dev server

# iOS
cd FedMemes && xcodegen generate
open FedMemes.xcodeproj

# Discord Bot
cd bot && npm install && npm run dev

# Web SDK
cd sdk && npm install && npm run dev
```

## Project Status

**Phase:** Sprint 1 In Progress (Stage 1 Backend Foundation)

See `docs/plan/` for the full implementation plan:
- [00 — Project Overview](docs/plan/00-project-overview.md)
- [01 — Foundation & Backend API](docs/plan/01-foundation-backend-api.md)
- [02 — iMessage MVP](docs/plan/02-imessage-mvp.md)
- [03 — Content Pipeline](docs/plan/03-content-pipeline.md)
- [04 — Search & Discovery](docs/plan/04-search-discovery.md)
- [05 — Discord Integration](docs/plan/05-discord-integration.md)
- [06 — iOS Keyboard Extension](docs/plan/06-keyboard-extension.md)
- [07 — Public API & Web SDK](docs/plan/07-public-api-web-sdk.md)

## Testing Guides

When the iMessage MVP is ready for QA and external testers, use:
- [Non-Technical Friend Demo Guide](docs/testing/non-technical-friend-demo.md)
- [Technical Tester Setup Guide](docs/testing/technical-tester-setup.md)
- [Local Xcode + iPhone Setup Guide](docs/testing/local-xcode-iphone-setup.md)

## License

Private — All rights reserved.
