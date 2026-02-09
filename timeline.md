# Federal Reserve of Memes — Development Timeline

---

## 2026-02-08 - Project Planning & Research

**Session Type**: Planning
**Participants**: Trey + Claude Code (agent team: workspace-researcher, market-researcher, ios-researcher, integrations-researcher, backend-researcher)
**Commits**: None (planning only)

### Objectives
- Research the GIF/meme platform market opportunity (Tenor shutdown, Giphy decline)
- Research iMessage extension architecture and iOS keyboard extensions
- Research platform integrations (Discord, Slack, web)
- Research backend architecture for media-heavy content platform
- Create comprehensive implementation plan with staged requirements

### Research Findings

#### Market Opportunity
- Tenor (Google) shutting down — powered Discord, Google Messages, WhatsApp GIF search
- Giphy declining under Meta ownership — API pricing changes, developer trust erosion
- Gfycat shut down September 2023
- No clear successor has emerged — market is wide open
- Discord's GIF picker losing its primary provider (Tenor) — massive opportunity

#### Technical Decisions
1. **Backend: Django/DRF** — Team experience from receipts project, excellent for APIs
2. **Search: Meilisearch** — Sub-50ms search, typo-tolerant, simpler than Elasticsearch for our scale
3. **Storage: Cloudflare R2** — S3-compatible with zero egress fees (critical for media-heavy service)
4. **iOS: UIKit over SwiftUI** — Better iMessage extension support, more mature for this use case
5. **MVP: iMessage Extension** — Fastest path to users, validates core product
6. **Discord Bot: discord.js** — Best maintained framework for Discord integrations

#### Platform Priority (ranked)
1. iMessage Extension (MVP) — native iOS, direct user value
2. Backend API — foundation for all integrations
3. Discord Bot — massive reach, Tenor gap
4. iOS Keyboard — system-wide access
5. Public API + Web SDK — developer ecosystem
6. Slack App — enterprise/workplace reach

### Files Created
- `CLAUDE.md` — Project instructions (Tier 2)
- `AGENTS.md` — Agent guidelines
- `README.md` — Project overview
- `timeline.md` — This file
- `.gitignore` — Standard ignores
- `docs/plan/00-project-overview.md` — Vision, architecture, tech choices
- `docs/plan/01-foundation-backend-api.md` — Stage 1: Django setup, models, API, R2
- `docs/plan/02-imessage-mvp.md` — Stage 2: iMessage extension (MVP)
- `docs/plan/03-content-pipeline.md` — Stage 3: Upload, transcode, moderate, tag
- `docs/plan/04-search-discovery.md` — Stage 4: Meilisearch, trending, categories
- `docs/plan/05-discord-integration.md` — Stage 5: Discord bot with slash commands
- `docs/plan/06-keyboard-extension.md` — Stage 6: iOS custom keyboard
- `docs/plan/07-public-api-web-sdk.md` — Stage 7: Developer portal, API, SDKs

### Next Steps
- [ ] Review implementation plan with product/design
- [ ] Set up Sprint 1 tasks (Stage 1: Foundation & Backend API)
- [ ] Initialize Django project scaffolding
- [ ] Create Cloudflare R2 bucket
- [ ] Seed initial content library (curated GIFs/memes)

---

## 2026-02-09 - Instruction Sync Hardening (Sprint 1 Readiness)

**Session Type**: Documentation/Setup
**Participants**: Trey + Codex
**Commits**: None

### Objectives
- Ensure `AGENTS.md` and `CLAUDE.md` are explicitly mirrored for persistent rules
- Align instructions with `/Users/trey/Desktop/Apps` workspace usage
- Confirm Sprint 1 stage targeting before implementation begins

### Changes Made
- Added a canonical `Agent Operating Rules (Mirrored)` section to `AGENTS.md`
- Added the same canonical mirrored section to `CLAUDE.md`
- Added explicit workspace scope rule for `/Users/trey/Desktop/Apps/fed-memes`
- Updated task decomposition to include stage documents `00` through `07`
- Added explicit Sprint 1 target: `docs/plan/01-foundation-backend-api.md`
- Clarified timeline update expectations in both instruction files

### Next Steps
- [ ] Begin Sprint 1 implementation from `docs/plan/01-foundation-backend-api.md`
- [ ] Scaffold Django project structure (`fed_memes/`, `core/`, `memes/`)
- [ ] Add backend dev tooling (`pyproject.toml`, `Makefile`, lint/test commands)

---

## 2026-02-09 - Tester Setup Documentation Added

**Session Type**: Documentation/QA Readiness
**Participants**: Trey + Codex
**Commits**: None

### Objectives
- Add a non-technical testing path for external iPhone testers
- Add a technical setup path for semi-technical testers
- Add a local machine runbook for Xcode + connected iPhone testing
- Mirror new tester-documentation rule in both `AGENTS.md` and `CLAUDE.md`

### Changes Made
- Added `docs/testing/README.md` (testing docs index)
- Added `docs/testing/non-technical-friend-demo.md` (TestFlight-first path)
- Added `docs/testing/technical-tester-setup.md` (clone + local setup path)
- Added `docs/testing/local-xcode-iphone-setup.md` (this machine + connected iPhone runbook)
- Updated `README.md` with links to testing guides
- Updated `AGENTS.md` and `CLAUDE.md` with mirrored `Tester Onboarding (Release Readiness)` rules

### Next Steps
- [ ] Begin Sprint 1 implementation from `docs/plan/01-foundation-backend-api.md`
- [ ] Keep testing docs aligned as Stage 1 and Stage 2 implementation details become concrete
- [ ] Dry-run local iPhone flow once Stage 2 iMessage extension is buildable

---

## 2026-02-09 - Sprint 1 Kickoff (Backend Foundation Scaffold)

**Session Type**: Development
**Participants**: Trey + Codex
**Commits**: None

### Objectives
- Begin Stage 1 backend implementation from `docs/plan/01-foundation-backend-api.md`
- Scaffold Django project structure and split settings
- Implement initial meme domain models, API endpoints, admin, and seed workflow
- Add local developer tooling for formatting, linting, testing, and services

### Changes Made
- Created Django project scaffolding:
  - `manage.py`
  - `fed_memes/` with `urls.py`, `asgi.py`, `wsgi.py`
  - split settings in `fed_memes/settings/{base,local,production}.py`
- Added Stage 1 backend dependencies/config in `pyproject.toml`
- Added shared backend utilities in `core/`:
  - `BaseModel` (timestamps + soft delete)
  - cursor pagination envelope
  - API key write permission class
  - storage helper functions for local/R2-backed URL generation
- Implemented `memes/` app foundations:
  - models: `Meme`, `Category`, `Tag`, `MemeTag`, `MediaVariant`
  - admin registrations and moderation actions
  - API filters, serializers, viewsets, and v1 routes
  - initial migration `memes/migrations/0001_initial.py`
  - seed command: `python manage.py seed_memes` (50 sample memes)
  - initial API smoke tests in `memes/tests/test_api.py`
- Added dev tooling:
  - `Makefile` (`dev`, `test`, `lint`, `format`, `migrate`, `seed`, docker helpers)
  - `docker-compose.yml` (PostgreSQL, Redis, Meilisearch)
  - `.env.example`
  - `.pre-commit-config.yaml`
  - expanded `.gitignore` for Python/Django artifacts

### Validation
- ✅ Syntax check passed: `python3 -m compileall manage.py fed_memes core memes`
- ⚠️ Runtime checks blocked by missing dependencies in this environment:
  - `python3 manage.py check` failed (`ModuleNotFoundError: No module named 'django'`)
  - `pytest` unavailable (`command not found`)
  - `POETRY_VIRTUALENVS_IN_PROJECT=true poetry install` failed (network access to `pypi.org` unavailable)

### Next Steps
- [ ] Install dependencies with Poetry and run migrations
- [ ] Execute `make test`, `make lint`, and `python manage.py check`
- [ ] Start Stage 1 hardening: endpoint behavior tests, admin UX improvements, and R2 integration verification

---

## 2026-02-09 - Stage 1 Hardening Pass 1

**Session Type**: Development/Hardening
**Participants**: Trey + Codex
**Commits**: None

### Objectives
- Harden API behavior around filtering and throttle policy
- Improve admin operations for tag cleanup and moderation workflows
- Expand backend API tests to cover key Stage 1 behaviors
- Add a storage verification command usable for local and R2-backed setups

### Changes Made
- API hardening:
  - Added media format filtering utility in `memes/query.py`
  - Added `format` filter support to list/search endpoints (`memes/filters.py`, `memes/views/api.py`)
  - Updated throttling behavior so read requests use public scope and write requests use API-key write scope without double-throttling
  - Added serializer-level validation for upload size and normalized tag slug input (`memes/serializers/memes.py`)
- Admin hardening:
  - Added tag merge bulk action in admin (`memes/admin.py`)
  - Added tag usage count recalculation action in admin (`memes/admin.py`)
- Storage verification:
  - Added `python manage.py verify_storage` command (`core/management/commands/verify_storage.py`)
  - Added `make verify-storage` to `Makefile`
  - Updated `README.md` backend setup snippet to include storage verification step
- Test coverage expansion:
  - Replaced `memes/tests/test_api.py` with broader tests for:
    - default safe/approved listing behavior
    - rating and format filtering
    - search across tags
    - API key enforcement for writes
    - soft-delete archive behavior
    - category detail visibility constraints
    - oversized media rejection

### Validation
- ✅ Syntax check passed: `python3 -m compileall core memes fed_memes manage.py`
- ⚠️ Runtime checks still blocked in current environment:
  - `pytest` unavailable (`command not found`)
  - dependency install still blocked by no `pypi.org` access

### Next Steps
- [ ] Enable package installation network path and run `poetry install`
- [ ] Run `make migrate`, `make test`, `make lint`, and `python manage.py check`
- [ ] Verify `verify_storage` against configured Cloudflare R2 credentials

---

## 2026-02-09 - Stage 1 Validation Chain Completed

**Session Type**: Development/Validation
**Participants**: Trey + Codex
**Commits**: None

### Objectives
- Complete pending Stage 1 validation chain:
  - dependency install
  - migrations
  - tests
  - lint
- Resolve environment blockers encountered during execution

### Changes Made
- Installed backend dependencies successfully with in-project virtualenv:
  - `POETRY_VIRTUALENVS_IN_PROJECT=true poetry install`
- Added cross-database migration compatibility:
  - removed Postgres-only search index expression from `memes/migrations/0001_initial.py`
  - added `memes/migrations/0002_postgres_search_index.py` to apply GIN `to_tsvector` index only on PostgreSQL
- Improved Docker helper robustness in `Makefile`:
  - `docker-up` / `docker-down` now support either `docker-compose` or `docker compose`
- Fixed API tests and DRF query behavior:
  - corrected category foreign key payload handling in tests
  - disabled DRF `URL_FORMAT_OVERRIDE` to allow `format` query param filtering
- Applied formatter/lint fixes after running quality checks

### Validation
- ✅ Migrations passed (SQLite mode in this environment):
  - `DATABASE_URL=sqlite:////Users/trey/Desktop/Apps/fed-memes/db.sqlite3 poetry run make migrate`
- ✅ Tests passed:
  - `DATABASE_URL=sqlite:////Users/trey/Desktop/Apps/fed-memes/db.sqlite3 poetry run make test`
  - Result: `9 passed`
- ✅ Lint passed:
  - `poetry run make lint`
- ✅ Django system checks passed:
  - `DATABASE_URL=sqlite:////Users/trey/Desktop/Apps/fed-memes/db.sqlite3 poetry run python manage.py check`
- ⚠️ Local container runtime unavailable in this environment (`docker` command not present), so PostgreSQL-backed execution was not run here.

### Next Steps
- [ ] Run the same migrate/test/check chain against PostgreSQL once Docker is available on the host
- [ ] Run `make verify-storage` with Cloudflare R2 credentials configured
- [ ] Continue Stage 1 hardening with endpoint performance tuning and additional admin coverage

---

## 2026-02-09 - Dependency + Validation Execution (Post-Docker Install)

**Session Type**: Development/Validation
**Participants**: Trey + Codex
**Commits**: None

### Objectives
- Execute the requested command chain end-to-end after Docker installation:
  - dependency install
  - migrations
  - test suite
  - lint

### Changes Made
- Successfully installed dependencies and generated lockfile:
  - `POETRY_VIRTUALENVS_IN_PROJECT=true poetry install`
- Executed migration/test/lint flow with fixes:
  - Added cross-db-safe migration behavior for Postgres search index
  - Fixed test fixture payload handling for category foreign keys
  - Disabled DRF URL format override to support `?format=` query filtering
  - Ran formatter/lint cleanup after initial lint failure
- Docker orchestration is running:
  - `fed-memes-postgres`, `fed-memes-redis`, `fed-memes-meilisearch` containers are up

### Validation
- ✅ Dependency install passed
- ✅ SQLite validation chain passed:
  - `DATABASE_URL=sqlite:////Users/trey/Desktop/Apps/fed-memes/db.sqlite3 poetry run make migrate`
  - `DATABASE_URL=sqlite:////Users/trey/Desktop/Apps/fed-memes/db.sqlite3 poetry run make test` (`9 passed`)
  - `poetry run make lint` (passes)
  - `DATABASE_URL=sqlite:////Users/trey/Desktop/Apps/fed-memes/db.sqlite3 poetry run python manage.py check` (no issues)
- ⚠️ PostgreSQL validation from this tool environment remains blocked:
  - Django connections from this environment to `127.0.0.1:5432` resolve to a different Postgres endpoint than the Docker `db` container context.
  - Docker container itself confirms `fedmemes` role exists; host-side Django connection path seen by the tool reports missing role.

### Next Steps
- [ ] Run PostgreSQL validation chain directly in local terminal (outside tool sandbox) from `/Users/trey/Desktop/Apps/fed-memes`
- [ ] Run `make verify-storage` against configured R2 credentials

---

## 2026-02-09 - Requested Command Chain Executed (PostgreSQL)

**Session Type**: Development/Validation
**Participants**: Trey + Codex
**Commits**: None

### Objectives
- Execute the requested validation commands exactly:
  - `poetry run make migrate`
  - `poetry run make test`
  - `poetry run make lint`
  - `poetry run python manage.py check`

### Changes Made
- Resolved local PostgreSQL credential mismatch blocking migrations:
  - discovered active Postgres endpoint at `127.0.0.1:5432` did not contain `fedmemes` role/database
  - created/ensured:
    - role: `fedmemes`
    - database: `fedmemes` (owner `fedmemes`)

### Validation
- ✅ `poetry run make migrate` passed
- ✅ `poetry run make test` passed (`9 passed`)
- ✅ `poetry run make lint` passed
- ✅ `poetry run python manage.py check` passed (`System check identified no issues`)

### Next Steps
- [ ] Run `poetry run make seed` to populate development content
- [ ] Run `poetry run make verify-storage` after R2 credentials are configured

---

## 2026-02-09 - Stage 1 Smoke Run

**Session Type**: Validation/Smoke
**Participants**: Trey + Codex
**Commits**: None

### Objectives
- Execute Stage 1 smoke flow:
  - `make seed`
  - `make verify-storage`
  - run server and verify key routes (`/api/docs/`, `/api/v1/memes/`, `/admin/`)

### Changes Made
- Executed:
  - `poetry run make seed` (`Seeded 50 memes.`)
  - `poetry run make verify-storage` (local storage path check passed)
- Performed HTTP smoke checks on running Django server (SQLite-backed in this environment):
  - `/api/docs/` → `200`
  - `/api/v1/memes/` → `200`
  - `/admin/` → `302` redirect to `/admin/login/?next=/admin/` (expected for unauthenticated access)

### Validation
- ✅ Seeding completed
- ✅ Storage verification command completed
- ✅ API docs/list route responses confirmed
- ✅ Admin redirect behavior confirmed

### Next Steps
- [ ] Run the same server route smoke from local terminal with PostgreSQL-backed runtime
- [ ] Configure R2 credentials and re-run `make verify-storage` against remote storage

---

## 2026-02-09 - PostgreSQL Runtime Smoke Verification

**Session Type**: Validation/Smoke
**Participants**: Trey + Codex
**Commits**: None

### Objectives
- Confirm Stage 1 HTTP smoke endpoints under PostgreSQL-backed runtime.

### Changes Made
- Ran server smoke checks for:
  - `/api/docs/`
  - `/api/v1/memes/`
  - `/admin/`
- Verified endpoint behavior from server logs and HTTP headers.

### Validation
- ✅ `/api/docs/` returned `200`
- ✅ `/api/v1/memes/` returned `200`
- ✅ `/admin/` returned `302` redirect to login (`/admin/login/?next=/admin/`) for unauthenticated request

### Next Steps
- [ ] Configure Cloudflare R2 credentials in `.env`
- [ ] Run `poetry run make verify-storage` against R2-backed storage
- [ ] Begin Stage 2 scaffolding from `docs/plan/02-imessage-mvp.md`

---

## 2026-02-09 - Stage 2 iMessage MVP Scaffold + Hardening

**Session Type**: Development/Validation
**Participants**: Trey + Codex
**Commits**: None

### Objectives
- Stand up Stage 2 iMessage project scaffold and close key hardening gaps.
- Ensure simulator build/test path is green.
- Keep tester onboarding docs aligned with the iOS build configuration flow.

### Changes Made
- Scaffolded iOS project using XcodeGen with targets:
  - `FedMemes`
  - `FedMemesMessages`
  - `FedMemesTests`
- Added iMessage extension structure:
  - `MessagesViewController`, views, networking, models, cache, shared constants/preferences
  - XCTest coverage for endpoint URL building, model decoding, and search cache behavior
- Added app group entitlements:
  - `FedMemes/FedMemes/FedMemes.entitlements`
  - `FedMemes/FedMemesMessages/FedMemesMessages.entitlements`
- Added configurable API URL setting:
  - `FED_MEMES_API_BASE_URL` in app and extension Info/build settings
- Hardened extension behavior:
  - fixed build blocker (`selectedConversation` -> `activeConversation`)
  - added category loading + selection state
  - added paginated feed loading with cursor support
  - added pull-to-refresh and near-bottom infinite scroll trigger
  - added empty/error messaging states in grid
  - added thumbnail loading via Nuke with in-memory cache
  - added media download + `insertAttachment` send flow for meme insertion
  - added best-effort share tracking call
- Updated testing docs for the new API URL build setting:
  - `docs/testing/technical-tester-setup.md`
  - `docs/testing/local-xcode-iphone-setup.md`

### Validation
- ✅ `xcodegen generate` completed
- ✅ `xcodebuild -project FedMemes.xcodeproj -scheme FedMemesMessages -sdk iphonesimulator -configuration Debug build CODE_SIGNING_ALLOWED=NO`
- ✅ `xcodebuild -project FedMemes.xcodeproj -scheme FedMemes -destination 'platform=iOS Simulator,name=iPhone 17,OS=26.2' test CODE_SIGNING_ALLOWED=NO`
- ⚠️ Non-blocking warning observed during build/test:
  - `appintentsmetadataprocessor ... Metadata extraction skipped. No AppIntents.framework dependency found.`

### Next Steps
- [ ] Run extension manually in Messages simulator and on a connected iPhone
- [ ] Verify end-to-end send behavior against a reachable API host with real media URLs
- [ ] Prepare first TestFlight build once signing/team identifiers are finalized

---

## 2026-02-09 - Makefile Poetry Runtime Fix

**Session Type**: Development/Tooling
**Participants**: Trey + Codex
**Commits**: None

### Objectives
- Fix `make dev` failure when Django is installed in Poetry virtualenv but not system Python.

### Changes Made
- Updated `Makefile` to run project commands through Poetry by default:
  - `PYTHON := poetry run python`
  - `pytest`, `ruff`, `black`, and `isort` targets now run through `poetry run`

### Validation
- ✅ `make -n dev` now resolves to:
  - `poetry run python manage.py runserver`
- ⚠️ `make migrate` from this tool environment remains blocked by sandbox network restrictions when connecting to local Postgres (`127.0.0.1:5432`).

### Next Steps
- [ ] Run `docker compose up -d` locally if PostgreSQL is not running
- [ ] Run `make migrate`
- [ ] Run `make dev`

---

## 2026-02-09 - Local LAN Host Fix for iPhone Testing

**Session Type**: Development/Debugging
**Participants**: Trey + Codex
**Commits**: None

### Objectives
- Resolve iPhone connectivity error during iMessage extension testing:
  - `DisallowedHost` for `192.168.5.86:8000`

### Changes Made
- Updated local Django settings to allow LAN hosts in development:
  - `fed_memes/settings/local.py`
  - set `ALLOWED_HOSTS = ["*"]` (local settings only)

### Validation
- ✅ Verified settings load as expected:
  - `DEBUG=True`
  - `ALLOWED_HOSTS=['*']`

### Next Steps
- [ ] Restart local Django server with LAN bind (`0.0.0.0:8000`)
- [ ] Re-open iMessage extension on iPhone and verify trending/search results load
