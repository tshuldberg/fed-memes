# AGENTS.md — Federal Reserve of Memes

## Instruction Sync (Critical)

- Keep this file and `CLAUDE.md` synchronized for persistent project rules.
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
