# Federal Reserve of Memes

## Overview

GIF and meme platform replacing Tenor (shutting down) and competing with Giphy. MVP ships as an iMessage extension for iOS, with expansion to Discord bot, iOS keyboard extension, public API, and web SDK. The "central bank of internet culture."

## Instruction Sync (Critical)

- Keep `/Users/trey/Desktop/Apps/fed-memes/CLAUDE.md` and `/Users/trey/Desktop/Apps/fed-memes/AGENTS.md` synchronized for persistent project rules.
- Any new rule or rule change must be applied in both files in the same change.
- The `Agent Operating Rules (Mirrored)` section below is the canonical synchronized rule set.

## Agent Operating Rules (Mirrored)

### Workspace Scope
- Primary workspace: `/Users/trey/Desktop/Apps/fed-memes`
- This repo is inside `/Users/trey/Desktop/Apps`; do not edit sibling app folders unless explicitly requested.

### File Ownership
When using agent teams, assign clear file ownership:
- **Backend agent:** `fed_memes/`, `core/`, `memes/`, `pyproject.toml`, `Makefile`
- **iOS agent:** `FedMemes/` (all Swift sources)
- **Bot agent:** `bot/` (Discord bot)
- **SDK agent:** `sdk/` (Web SDK)
- **Docs agent:** `timeline.md`, `docs/`, `README.md`

### Task Decomposition
- Break work into self-contained tasks per stage document
- Stage requirements live in `docs/plan/00-*.md` through `docs/plan/07-*.md`
- Start new agent sessions by reading `docs/plan/00-project-overview.md` first, then the active stage document
- Sprint 1 execution targets `docs/plan/01-foundation-backend-api.md`

### Code Conventions
- **Python:** black + isort + ruff, follow receipts project patterns
- **Swift:** Standard conventions, 4-space indent, prefer `let`
- **TypeScript:** ESLint + Prettier, strict mode

### Testing Requirements
- Run full test suite before claiming any task complete
- Backend: `make test`
- iOS: `xcodebuild test`
- Bot: `npm test`

### Timeline Updates
- Update `timeline.md` after every development session.
- Follow the existing timeline entry format in this repo.

### Tester Onboarding (Release Readiness)
- Before any external iOS testing round, keep these docs current:
  - `docs/testing/non-technical-friend-demo.md`
  - `docs/testing/technical-tester-setup.md`
  - `docs/testing/local-xcode-iphone-setup.md`
- Required tester validation flow: open Messages, tap `+`, open `Fed Memes`, search, and send a meme/image.

## Stack

### Backend (API + Services)
- **Language:** Python 3.12+
- **Framework:** Django 5.x, Django REST Framework
- **Database:** PostgreSQL 16
- **Search:** Meilisearch
- **Object Storage:** Cloudflare R2 (S3-compatible, zero egress)
- **CDN:** Cloudflare CDN
- **Queue/Workers:** Celery + Redis
- **Cache:** Redis
- **Media Processing:** FFmpeg

### iOS (iMessage Extension + Keyboard)
- **Language:** Swift 5.9+
- **UI Framework:** UIKit (better extension support than SwiftUI)
- **Networking:** URLSession
- **Image Loading:** SDWebImage or Nuke
- **Project Generation:** XcodeGen
- **Target:** iOS 17.0+

### Discord Bot
- **Language:** TypeScript
- **Framework:** discord.js 14.x
- **Runtime:** Node.js 22+

### Web SDK
- **Language:** TypeScript
- **Bundled as:** Vanilla JS (no framework dependency)
- **Target:** <50KB gzipped

## Key Commands

```bash
# Backend
poetry install && python manage.py migrate
python manage.py runserver               # Dev server (port 8000)
python manage.py test                    # Run tests
make dev                                 # Start full dev stack
make test                                # Run test suite
make lint                                # Run linter
make seed                                # Load seed data

# iOS
xcodegen generate                        # Generate Xcode project
xcodebuild -project FedMemes.xcodeproj -scheme FedMemes -sdk iphonesimulator build

# Discord Bot
cd bot && npm install
cd bot && npm run dev                    # Dev mode
cd bot && npm run build                  # Build

# Web SDK
cd sdk && npm install
cd sdk && npm run build                  # Build SDK
cd sdk && npm run dev                    # Dev with hot reload
```

## Architecture

### Directory Structure
```
fed-memes/
├── CLAUDE.md                          # This file
├── AGENTS.md                          # Agent instructions
├── README.md                          # Project overview
├── timeline.md                        # Development timeline
├── docs/
│   └── plan/                          # Implementation plan
│       ├── 00-project-overview.md     # Vision + architecture
│       ├── 01-foundation-backend-api.md
│       ├── 02-imessage-mvp.md
│       ├── 03-content-pipeline.md
│       ├── 04-search-discovery.md
│       ├── 05-discord-integration.md
│       ├── 06-keyboard-extension.md
│       └── 07-public-api-web-sdk.md
├── fed_memes/                         # Django project (Stage 1)
│   ├── settings/
│   ├── urls.py
│   └── wsgi.py
├── core/                              # Shared Django utilities
├── memes/                             # Main Django app
├── FedMemes/                          # iOS project (Stage 2)
│   ├── FedMemes/                      # Main app target
│   ├── FedMemesMessages/              # iMessage extension
│   ├── FedMemesKeyboard/              # Keyboard extension (Stage 6)
│   └── FedMemesShared/                # Shared iOS framework
├── bot/                               # Discord bot (Stage 5)
├── sdk/                               # Web SDK (Stage 7)
├── pyproject.toml
├── Makefile
└── docker-compose.yml
```

### Design Patterns
- **Backend:** Django apps with service objects, DRF serializers (list/detail convention from receipts), Celery tasks for async processing
- **iOS:** MVC with UIKit, extensions share code via shared framework + App Groups
- **API:** RESTful, versioned (v1), cursor-based pagination, consistent error format
- **Content Pipeline:** Upload → Transcode → Moderate → Tag → Approve (async Celery chain)

### Key Components
| Component | Location | Purpose |
|-----------|----------|---------|
| Meme API | `memes/views/` | CRUD + search endpoints |
| Transcoder | `memes/tasks/transcode.py` | FFmpeg format conversion |
| Moderator | `memes/tasks/moderate.py` | Content safety checks |
| Auto-tagger | `memes/tasks/tag.py` | AI-based content tagging |
| API Client (iOS) | `FedMemesShared/APIClient.swift` | URLSession wrapper |
| Image Cache | `FedMemesShared/Cache/` | SDWebImage/Nuke cache |
| Discord Bot | `bot/src/` | Slash commands + interactions |
| Web Picker | `sdk/src/` | Embeddable GIF picker widget |

## Testing

### Backend
- **Framework:** pytest + pytest-django
- **Factories:** factory-boy
- **Run:** `make test` or `python manage.py test`
- **Coverage:** aim for 80%+ on core paths

### iOS
- **Framework:** XCTest
- **Run:** Cmd+U in Xcode or `xcodebuild test`
- **Focus:** API client, models, cache behavior

### Discord Bot
- **Framework:** Vitest or Jest
- **Run:** `cd bot && npm test`

## Code Style

### Python
- **Formatter:** black (line length 88)
- **Import sorting:** isort
- **Linter:** ruff
- **Django conventions:** follow receipts project patterns

### Swift
- **Style:** Swift standard conventions, 4-space indent
- **Prefer:** `let` over `var`, descriptive naming

### TypeScript
- **Style:** ESLint + Prettier
- **Prefer:** strict mode, explicit types

## Environment Setup

### Prerequisites
- Python 3.12+
- PostgreSQL 16+
- Redis 7+
- FFmpeg 6+
- Meilisearch 1.6+
- Node.js 22+ (for bot/SDK)
- Xcode 16+ (for iOS)
- Apple Developer Account (for iOS deployment)
- Cloudflare account (for R2 + CDN)
- Discord Developer account (for bot)

### Installation
```bash
# Clone and enter project
cd /Users/trey/Desktop/Apps/fed-memes

# Backend
poetry install
cp .env.example .env                    # Edit with your credentials
docker-compose up -d                    # Start PostgreSQL + Redis + Meilisearch
python manage.py migrate
python manage.py createsuperuser
make seed                                # Load sample data

# iOS
cd FedMemes && xcodegen generate
open FedMemes.xcodeproj

# Discord Bot
cd bot && npm install
cp .env.example .env                    # Add bot token

# Web SDK
cd sdk && npm install
```

## Git Workflow

### Branch Naming
- `feature/description` — New features
- `fix/description` — Bug fixes
- `refactor/description` — Code improvements
- `docs/description` — Documentation changes

### Commit Messages
Conventional Commits format:
```
feat: add search autocomplete to iMessage extension
fix: handle nil response in API client
refactor: extract shared image cache to framework
docs: update Stage 2 completion status
```

### Merge Strategy
- Squash merge to `main`
- Feature branches from `main`

## Important Notes

- **Content rating:** Default to "safe" for all user-facing surfaces. No mature content in iMessage extension.
- **API keys:** Never commit API keys, bot tokens, or R2 credentials. Use `.env` files (gitignored).
- **Memory limits:** iMessage extension ~120MB, keyboard extension ~60MB. Profile with Instruments.
- **Cloudflare R2:** Zero egress fees are critical for the business model. Do not switch to S3 without cost analysis.
- **Meilisearch vs Elasticsearch:** Meilisearch chosen for speed and simplicity at our scale. Re-evaluate if >1M documents.
- **Working title:** "Federal Reserve of Memes" is temporary. Name will change before launch.

## Development Timeline
**File:** timeline.md
Update after every development session using the workspace timeline entry template.

## Implementation Plan
**Location:** `docs/plan/`
See `docs/plan/00-project-overview.md` for the full project vision and stage breakdown.
Each stage has its own detailed requirements document (01 through 07).

## Architecture Diagrams

**Full reference:** @.claude/docs/data-models.md (erDiagram, system flowchart, pipeline flow, API endpoint map)

### Data Model (Quick Reference)

```mermaid
erDiagram
    Category ||--o{ Meme : "has many"
    Category ||--o{ Category : "parent"
    Meme ||--o{ MemeTag : "tagged via"
    Tag ||--o{ MemeTag : "tagged via"
    Meme ||--o{ MediaVariant : "has variants"
```

**5 implemented models** (all inherit BaseModel with UUID PK, timestamps, soft-delete):
- **Category** -- hierarchical content grouping (self-referential parent)
- **Tag** -- content tags with denormalized usage_count
- **Meme** -- core content entity (media URLs, dimensions, ratings, status, analytics)
- **MemeTag** -- M2M through-table (tracks source: manual/auto/user, primary flag)
- **MediaVariant** -- transcoded renditions per meme (format x quality matrix)

## Context7 — Live Documentation

When writing or modifying code that uses external libraries, automatically use Context7 MCP tools (`resolve-library-id` → `query-docs`) to fetch current documentation instead of relying on training data.

**Pre-resolved library IDs for this project:**
- Django: `/djangoproject/django`
- DRF: `/encode/django-rest-framework`
- Celery: `/celery/celery`
- Meilisearch: `/meilisearch/meilisearch`
- discord.js: `/discordjs/discord.js`

Use when: implementing library APIs, upgrading dependencies, debugging API behavior, writing framework configuration.
Skip when: pure business logic, editing docs/config with no framework dependency.

## Parallel Agent Work

This project participates in the workspace plan queue system. See `/Users/trey/Desktop/Apps/CLAUDE.md` for the full Plan Queue Protocol.

### Worktree Setup
- Bootstrap: `.cmux/setup` handles env symlinks and dependency installation
- Branch naming: `plan/[plan-name]` for plan-driven work, `feature/[name]` for ad-hoc

### File Ownership Boundaries
When multiple agents work on this project simultaneously, use these boundaries to avoid conflicts:

| Agent Role | Owned Paths |
|------------|-------------|
| Backend | `fed_memes/` (Django project settings), `core/`, `memes/`, `pyproject.toml`, `Makefile`, `docker-compose.yml` |
| iOS | `FedMemes/` (main app, iMessage extension, keyboard extension, shared framework) |
| Bot | `bot/` (Discord bot -- TypeScript/discord.js) |
| SDK | `sdk/` (Web SDK -- vanilla JS picker widget) |
| Tests | Backend: `memes/tests/`, `core/tests/`; iOS: `FedMemes/` test targets; Bot: `bot/` test files |
| Docs | `timeline.md`, `docs/`, `README.md`, `CLAUDE.md`, `AGENTS.md` |

**Rules:**
- Each file belongs to exactly one zone
- Never have two agents editing the same file simultaneously

### Conflict Prevention
- Check which files other active plans target before starting (read `docs/plans/active/*.md`)
- If your scope overlaps with an active plan, coordinate or wait
- After completing work, run the relevant test suite (`make test`, `xcodebuild test`, or `cd bot && npm test`) before marking the plan done

### Agent Teams Strategy
When `/dispatch` detects 2+ plans targeting this project with overlapping scope, it creates an Agent Team instead of parallel subagents. Custom agent definitions from `/Users/trey/Desktop/Apps/.claude/agents/` are available:
- `plan-executor` — Execute plan phases with testing and verification
- `test-writer` — Write tests without modifying source code
- `docs-agent` — Update documentation (CLAUDE.md, timeline, diagrams)
- `reviewer` — Read-only code review and quality gates (uses Sonnet)

## Workspace Skills

- `/daily-report-ops` — Daily/ad-hoc reporting (workspace skill)
- `/research-app` — Codebase analysis (workspace skill)
- `/onboard-new-app` — New project onboarding (workspace skill)


## Writing Style
- Do not use em dashes in documents or writing.


### Code Intelligence

Prefer LSP over Grep/Read for code navigation - it's faster, precise, and avoids reading entire files:
- `workspaceSymbol` to find where something is defined
- `findReferences` to see all usages across the codebase
- `goToDefinition` / `goToImplementation` to jump to source
- `hover` for type info without reading the file

Use Grep only when LSP isn't available or for text/pattern searches (comments, strings, config).

After writing or editing code, check LSP diagnostics and fix errors before proceeding.