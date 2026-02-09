# Stage 2: iMessage MVP

**Stage:** 2 of 7
**Prerequisites:** Stage 1 (Backend API deployed to staging)
**Blocks:** Stage 6 (iOS Keyboard Extension)

---

## Overview

Build an iMessage app extension that lets users search, browse, and send GIFs/memes directly within their iMessage conversations. This is the MVP product — the first user-facing experience. The extension communicates with the backend API from Stage 1 to fetch content.

## Assumptions

1. Backend API (Stage 1) is deployed and accessible from iOS devices
2. Developer has Xcode 16+ and an Apple Developer account
3. Initial content library has 500+ curated GIFs/memes (loaded via Stage 1 seed data + manual curation)
4. Target iOS 17+ (allows us to use modern APIs while covering ~90% of active devices)
5. iMessage extension will be the primary app — no separate standalone app needed for MVP
6. Content rating defaults to "safe" for iMessage (no mature content in this extension)

## Key Concepts: iMessage Extensions

### Architecture
An iMessage extension is a special iOS app extension that runs inside the Messages app. It uses the `Messages` framework and has two presentation modes:

- **Compact mode**: Shown in the app drawer strip at the bottom of Messages. Limited height (~80% of keyboard height). This is where search + results grid lives.
- **Expanded mode**: Full-screen overlay within Messages. Used for detail views or settings.

### Key Classes
- `MSMessagesAppViewController` — Main view controller (replaces UIViewController)
- `MSMessage` — Represents a message to send
- `MSSticker` — For sticker-like content (static images)
- `MSStickerBrowserViewController` — Grid browser for stickers
- Extension transitions between compact/expanded via `willTransition(to:)` and `didTransition(to:)`

### Constraints
- Extensions have limited memory (~120MB before termination)
- Background networking is supported but limited
- No access to main app's data unless using App Groups
- Must handle being suspended/resumed frequently

---

## Requirements

### 2.1 — Xcode Project Setup

**Goal:** Create the iOS project with iMessage extension target.

**Tasks:**
- [ ] Create new Xcode project: `FedMemes`
- [ ] Add iMessage Extension target: `FedMemesMessages`
- [ ] Configure App Groups for shared data (cache, favorites)
- [ ] Set up XcodeGen (`project.yml`) for reproducible project generation
- [ ] Configure deployment target: iOS 17.0
- [ ] Set up code signing with developer account
- [ ] Add SPM dependencies:
  - SDWebImage (or Nuke) — animated image loading
  - No other external dependencies needed for MVP

**Project Structure:**
```
FedMemes/
├── project.yml                    # XcodeGen project spec
├── FedMemes/                      # Main app target (minimal)
│   ├── AppDelegate.swift
│   ├── Assets.xcassets
│   └── Info.plist
├── FedMemesMessages/              # iMessage Extension
│   ├── MessagesViewController.swift   # Main controller
│   ├── Views/
│   │   ├── SearchBar.swift            # Search input
│   │   ├── MemeGridCell.swift         # Collection view cell
│   │   ├── MemeGridView.swift         # Grid layout
│   │   ├── TrendingHeader.swift       # Trending/categories strip
│   │   └── LoadingView.swift          # Loading states
│   ├── Networking/
│   │   ├── APIClient.swift            # URLSession wrapper
│   │   ├── APIEndpoints.swift         # Endpoint definitions
│   │   └── MemeResponse.swift         # Response models
│   ├── Models/
│   │   ├── Meme.swift                 # Meme data model
│   │   ├── Category.swift             # Category model
│   │   └── SearchResult.swift         # Search result wrapper
│   ├── Cache/
│   │   ├── ImageCache.swift           # In-memory + disk cache
│   │   └── SearchCache.swift          # Recent search cache
│   ├── Assets.xcassets
│   ├── Info.plist
│   └── MainInterface.storyboard
├── Shared/                        # Shared code (App Group)
│   ├── Constants.swift
│   └── UserPreferences.swift
└── Tests/
    ├── APIClientTests.swift
    ├── MemeModelTests.swift
    └── SearchCacheTests.swift
```

**Acceptance Criteria:**
- Project builds for iOS Simulator
- iMessage extension appears in Messages app drawer
- XcodeGen generates project successfully

---

### 2.2 — Main View Controller (Compact Mode)

**Goal:** Implement the primary iMessage interface with search and grid results.

**Layout (Compact Mode):**
```
┌─────────────────────────────────┐
│ 🔍 Search memes...              │  ← Search bar (44pt)
├─────────────────────────────────┤
│ Trending │ Reactions │ Animals  │  ← Category pills (32pt)
├─────┬─────┬─────┬─────┬────────┤
│     │     │     │     │        │
│ GIF │ GIF │ GIF │ GIF │  ...   │  ← Grid (3 columns)
│     │     │     │     │        │
├─────┼─────┼─────┼─────┼────────┤
│     │     │     │     │        │
│ GIF │ GIF │ GIF │ GIF │  ...   │
│     │     │     │     │        │
└─────┴─────┴─────┴─────┴────────┘
```

**Tasks:**
- [ ] Implement `MessagesViewController` extending `MSMessagesAppViewController`
- [ ] Search bar with debounced input (300ms delay)
- [ ] Category pill strip (horizontal scroll, `UICollectionView` with flow layout)
- [ ] Results grid (`UICollectionView` with `UICollectionViewCompositionalLayout`)
  - 3 columns in compact mode
  - Waterfall/Pinterest-style layout (variable height based on aspect ratio)
- [ ] Handle compact ↔ expanded transitions
- [ ] Empty state: "Search for memes" with suggestions
- [ ] No results state: "No memes found for '{query}'"
- [ ] Loading state: skeleton placeholders while content loads
- [ ] Infinite scroll pagination (load more on scroll to bottom)
- [ ] Pull-to-refresh on results

**UX Flow:**
1. User opens extension → sees trending memes in grid
2. User taps search bar → keyboard appears, grid adjusts
3. User types query → results update after 300ms debounce
4. User taps category pill → filters/searches that category
5. User taps a meme → meme is inserted into message (see 2.4)

**Acceptance Criteria:**
- Grid loads and displays content in compact mode
- Search works with debounced input
- Categories filter content
- Smooth scrolling at 60fps
- Memory stays under 100MB

---

### 2.3 — API Client & Networking

**Goal:** Build the networking layer to communicate with the backend API.

**Tasks:**
- [ ] Create `APIClient` using `URLSession` (no external dependencies)
- [ ] Define endpoints matching Stage 1 API:
  ```swift
  enum APIEndpoint {
      case trending(limit: Int, offset: String?)
      case search(query: String, limit: Int, offset: String?)
      case category(slug: String, limit: Int, offset: String?)
      case random
      case memeDetail(slug: String)
  }
  ```
- [ ] Implement response parsing with `Codable`:
  ```swift
  struct MemeResponse: Codable {
      let results: [Meme]
      let next: String?    // Pagination cursor
      let total: Int
  }

  struct Meme: Codable {
      let id: String
      let slug: String
      let title: String
      let media: MediaSet
      let tags: [String]
      let contentRating: String
      let createdAt: Date
  }

  struct MediaSet: Codable {
      let mp4: MediaVariant?
      let webp: MediaVariant?
      let gif: MediaVariant?
      let thumbnail: MediaVariant?
  }

  struct MediaVariant: Codable {
      let url: URL
      let width: Int
      let height: Int
      let size: Int
  }
  ```
- [ ] Add request caching (URLCache with 50MB disk limit)
- [ ] Add retry logic (1 retry on network failure, exponential backoff)
- [ ] Add request timeout: 10 seconds
- [ ] Handle errors gracefully (show user-friendly error messages)
- [ ] Configure base URL via Info.plist or build config (staging vs production)

**Acceptance Criteria:**
- API client fetches trending memes successfully
- Search returns results within 2 seconds
- Error states display correctly
- No memory leaks from networking (verified with Instruments)

---

### 2.4 — Meme Sending (Message Insertion)

**Goal:** When a user taps a meme, insert it into the iMessage conversation.

**Approach:**
The most reliable way to send GIFs in iMessage is to download the GIF data and insert it as an attachment. iMessage natively animates GIF attachments.

**Tasks:**
- [ ] On meme tap: download the GIF (or MP4) version
- [ ] Insert into conversation using one of these approaches:
  - **Option A (Preferred):** Use `MSConversation.insert(MSMessage)` with the media as a `MSMessageTemplateLayout`
  - **Option B:** Use `UIPasteboard` to copy GIF data, then paste (less reliable)
  - **Option C:** Use `MSSticker` if the content fits sticker constraints
- [ ] Show download progress indicator on tap
- [ ] Handle download failures gracefully
- [ ] Track share analytics (fire-and-forget API call to record share)

**Technical Notes:**
- GIF format is preferred for iMessage insertion (best compatibility)
- File size limit for smooth sending: aim for <5MB per GIF
- If GIF is too large, fall back to smaller WebP or MP4 variant
- Consider pre-caching the GIF version when thumbnail is visible

**Acceptance Criteria:**
- Tapping a meme inserts it into the conversation
- GIF animates when received by the other party
- Download progress is visible
- Works on both Wi-Fi and cellular

---

### 2.5 — Image Loading & Caching

**Goal:** Efficiently load and cache animated images in the grid.

**Tasks:**
- [ ] Integrate SDWebImage (or Nuke) via SPM for animated image support
- [ ] Configure memory cache: 50MB limit
- [ ] Configure disk cache: 200MB limit with 7-day expiry
- [ ] Load thumbnails for grid cells (small static images)
- [ ] Load animated content only when cell is focused/selected
- [ ] Implement progressive loading: thumbnail → animated preview
- [ ] Cancel image loads when cells are recycled (`prepareForReuse`)
- [ ] Shared cache between main app and extension (App Groups container)

**Performance Targets:**
- Thumbnail load: <100ms (from cache), <500ms (network)
- Animated preview load: <1s (from cache), <2s (network)
- Grid scrolling: 60fps with no jank
- Memory: <80MB during normal use

**Acceptance Criteria:**
- Images load smoothly in grid
- Scrolling is fluid at 60fps
- Cache is shared between sessions
- Memory stays within extension limits

---

### 2.6 — Search Experience

**Goal:** Build a fast, responsive search experience.

**Tasks:**
- [ ] Implement search bar with:
  - Placeholder text: "Search memes..."
  - Clear button
  - Cancel button
  - Keyboard dismiss on scroll
- [ ] Debounce search input (300ms)
- [ ] Show recent searches (stored locally, last 10)
- [ ] Show search suggestions while typing (from API or local)
- [ ] Transition from trending → search results seamlessly
- [ ] Preserve search state across compact/expanded transitions
- [ ] Handle empty search results with suggestions:
  - "Try searching for: 'happy', 'reaction', 'cat', 'thumbs up'"

**Acceptance Criteria:**
- Search returns results within 2 seconds
- Recent searches persist between sessions
- No duplicate API calls from rapid typing
- Search state preserved across mode transitions

---

### 2.7 — App Store Preparation

**Goal:** Prepare the app for App Store submission.

**Tasks:**
- [ ] Create App Store Connect entry
- [ ] Configure app metadata:
  - Name: Federal Reserve of Memes (or final name)
  - Subtitle: "GIF & Meme Keyboard for iMessage"
  - Category: Entertainment
  - Age Rating: 12+ (if allowing teen content) or 4+ (safe only)
- [ ] Create app icon (1024x1024 + all required sizes)
- [ ] Create iMessage extension icon (separate from main app icon)
- [ ] Take screenshots for required device sizes:
  - iPhone 15 Pro Max (6.7")
  - iPhone 15 Pro (6.1")
  - iPad Pro 12.9"
- [ ] Write App Store description and keywords
- [ ] Configure privacy labels:
  - Data used to track: None (MVP)
  - Data linked to user: None (no accounts in MVP)
  - Data not linked to user: Usage data, diagnostics
- [ ] Privacy policy URL (required)
- [ ] Create TestFlight build for beta testing

**App Store Review Considerations:**
- iMessage extensions are reviewed more strictly — ensure all network calls work
- Content must comply with Apple's content guidelines
- Extension must work offline gracefully (show cached content or clear error)
- Must not crash or hang (test on older devices)

**Acceptance Criteria:**
- TestFlight build installs and works
- All metadata complete in App Store Connect
- Screenshots captured for all required sizes
- Privacy policy published

---

## Testing Plan

### Unit Tests
- API client: mock URLSession, verify request construction and response parsing
- Models: verify Codable conformance, edge cases
- Cache: verify storage, retrieval, expiry, size limits
- Search: verify debounce behavior, recent search persistence

### UI Tests
- Extension launches in Messages simulator
- Search flow: type query → results appear → tap to send
- Category browsing: tap pill → content filters
- Error states: disable network → verify error display
- Memory: profile with Instruments, verify <100MB

### Manual Testing
- Test on physical device (iMessage extensions can behave differently on device)
- Test on Wi-Fi and cellular
- Test with slow network (Network Link Conditioner)
- Test compact ↔ expanded transitions
- Test with different message thread types (1:1, group)
- Verify GIF animation on receiving device

---

## Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| iMessage extension memory limits (120MB) | Aggressive image cache management, load thumbnails first |
| GIF files too large for smooth sending | Serve optimized formats, fallback to smaller variants |
| App Store rejection for content | Default to "safe" rating, implement basic content filtering |
| Extension killed by iOS in background | Save state, restore gracefully on relaunch |
| Slow initial load (no cache) | Show trending immediately, prefetch next page |

## Completion Checklist

- [ ] iMessage extension loads in Messages app
- [ ] Trending memes display on launch
- [ ] Search works with debounced input
- [ ] Category filtering works
- [ ] Tapping a meme inserts it into conversation
- [ ] GIF animates on receiving end
- [ ] Image caching works across sessions
- [ ] Memory stays under 100MB
- [ ] TestFlight build submitted
- [ ] All unit tests passing

## Next Stage

After completing Stage 2, the product is live (or in TestFlight). Proceed to either:
- [Stage 3: Content Pipeline](03-content-pipeline.md) — to scale up the content library
- [Stage 6: iOS Keyboard Extension](06-keyboard-extension.md) — to expand iOS reach beyond iMessage
