# Stage 6: iOS Keyboard Extension

**Stage:** 6 of 7
**Prerequisites:** Stage 2 (iMessage MVP — shared iOS codebase and patterns)
**Blocks:** None

---

## Overview

Build a custom iOS keyboard extension that provides system-wide GIF/meme search across all iOS apps — not just iMessage. This is what Tenor's "GIF Keyboard" was, and it was their most popular product. When a user installs our keyboard, they can search and send GIFs from any app that accepts image input: WhatsApp, Instagram DMs, Twitter, Slack, Discord mobile, etc.

## Assumptions

1. iMessage extension (Stage 2) is shipped — we reuse networking, caching, and model code
2. User has already granted "Allow Full Access" for the keyboard (required for network access)
3. Keyboard extensions have stricter resource limits than iMessage extensions
4. Target iOS 17+ (consistent with iMessage extension)
5. Users will need to manually enable the keyboard in Settings → General → Keyboard → Keyboards

## Key Concepts: iOS Keyboard Extensions

### Architecture
- Keyboard extensions use `UIInputViewController` as the main view controller
- They replace the system keyboard when active
- Require "Allow Full Access" toggle for network access
- Limited to ~60MB memory (stricter than iMessage extensions)
- Cannot directly insert images into all apps — must use `UIPasteboard` + paste, or `UITextDocumentProxy` for text
- For GIF insertion: keyboard copies GIF to pasteboard, user pastes in target app

### Privacy Considerations
- "Allow Full Access" triggers a scary system warning to users
- Must clearly communicate why full access is needed (network for search)
- Privacy policy must address keyboard data handling
- Never log keystrokes or access text input — only use network for GIF search
- Apple reviews keyboard extensions more strictly

---

## Requirements

### 6.1 — Keyboard Extension Target

**Goal:** Create the keyboard extension and shared code framework.

**Tasks:**
- [ ] Add Custom Keyboard Extension target to FedMemes Xcode project
- [ ] Configure App Groups (shared with iMessage extension and main app)
- [ ] Set up shared framework/module for code reuse:
  - `FedMemesShared` framework containing:
    - API client
    - Models
    - Image cache
    - Constants
- [ ] Configure `Info.plist` for keyboard extension:
  ```xml
  <key>NSExtension</key>
  <dict>
    <key>NSExtensionAttributes</key>
    <dict>
      <key>IsASCIICapable</key>
      <false/>
      <key>PrefersRightToLeft</key>
      <false/>
      <key>PrimaryLanguage</key>
      <string>en-US</string>
      <key>RequestsOpenAccess</key>
      <true/>  <!-- Required for network access -->
    </dict>
    <key>NSExtensionPointIdentifier</key>
    <string>com.apple.keyboard-service</string>
    <key>NSExtensionPrincipalClass</key>
    <string>KeyboardViewController</string>
  </dict>
  ```
- [ ] Handle "Full Access" not granted (show instructions to enable)

**Project Structure:**
```
FedMemes/
├── FedMemesKeyboard/                  # Keyboard Extension
│   ├── KeyboardViewController.swift   # Main controller
│   ├── Views/
│   │   ├── KeyboardSearchBar.swift    # Search input
│   │   ├── MemeGridView.swift         # Results grid (reuse from iMessage)
│   │   ├── CategoryStrip.swift        # Category pills
│   │   ├── GlobeKeyButton.swift       # Switch keyboard button
│   │   └── FullAccessPrompt.swift     # "Enable Full Access" view
│   ├── Info.plist
│   └── Assets.xcassets
├── FedMemesShared/                    # Shared framework
│   ├── APIClient.swift
│   ├── Models/
│   ├── Cache/
│   └── Constants.swift
```

**Acceptance Criteria:**
- Keyboard extension appears in iOS Settings → Keyboards
- Can be activated as active keyboard
- Shows "Enable Full Access" prompt if not granted

---

### 6.2 — Keyboard UI Layout

**Goal:** Design the keyboard interface for GIF search.

**Layout:**
```
┌─────────────────────────────────────┐
│ 🔍 Search memes...          [🌐]   │  ← Search bar + globe key
├─────────────────────────────────────┤
│ Trending │ Reactions │ Animals │ ▸  │  ← Categories
├──────┬──────┬──────┬──────┬─────────┤
│      │      │      │      │         │
│ GIF  │ GIF  │ GIF  │ GIF  │  ...   │  ← Grid row 1
│      │      │      │      │         │
├──────┼──────┼──────┼──────┼─────────┤
│      │      │      │      │         │
│ GIF  │ GIF  │ GIF  │ GIF  │  ...   │  ← Grid row 2
│      │      │      │      │         │
├──────┼──────┼──────┼──────┼─────────┤
│      │      │      │      │         │
│ GIF  │ GIF  │ GIF  │ GIF  │  ...   │  ← Grid row 3
│      │      │      │      │         │
└──────┴──────┴──────┴──────┴─────────┘
```

**Tasks:**
- [ ] Implement `KeyboardViewController` extending `UIInputViewController`
- [ ] Search bar with inline text field (no keyboard-within-keyboard — search bar IS part of the keyboard)
- [ ] Globe key button (🌐) to switch to next keyboard (required by Apple)
- [ ] Category pills strip (horizontal scroll)
- [ ] Results grid: 4 columns, square cells with animated previews
- [ ] Scroll behavior: vertical scroll through results
- [ ] Handle device rotation (adjust grid columns: 4 portrait, 6 landscape)
- [ ] Support both iPhone and iPad sizes
- [ ] Dark mode support (match system appearance)
- [ ] Haptic feedback on GIF selection

**Keyboard Height:**
- Portrait: standard keyboard height (~291pt on iPhone, varies by device)
- Landscape: standard keyboard height (~171pt)
- Override with custom height via `heightAnchor` constraint

**Acceptance Criteria:**
- Keyboard UI renders correctly on all iPhone sizes
- Grid shows animated thumbnails
- Globe key switches to next keyboard
- Search input works within the keyboard view

---

### 6.3 — GIF Selection & Sharing

**Goal:** When user taps a GIF, share it with the target app.

**Sharing Mechanism:**
iOS keyboard extensions cannot directly insert images into most apps. The universal approach is:

1. Download the GIF/image to temp storage
2. Copy to `UIPasteboard.general` as both `public.gif` and `public.png`
3. Show brief "Copied!" confirmation
4. User pastes in target app

**Enhanced Approach (for supported apps):**
Some apps support `UITextDocumentProxy` extensions or file providers. For these:
- Use `textDocumentProxy.insertText()` for text-based responses
- Use `NSItemProvider` if the host app supports it

**Tasks:**
- [ ] On GIF tap: download full-size GIF
- [ ] Copy to pasteboard with multiple representations:
  ```swift
  UIPasteboard.general.setItems([
    [
      "com.compuserve.gif": gifData,       // GIF format
      "public.png": thumbnailData           // Fallback for apps that don't support GIF
    ]
  ])
  ```
- [ ] Show "Copied! Paste to send" overlay (auto-dismiss after 2 seconds)
- [ ] Download progress indicator on selected GIF
- [ ] Handle download failures gracefully
- [ ] Track share analytics (async API call)
- [ ] Pre-cache GIFs that are visible in the grid for faster sharing

**Acceptance Criteria:**
- Tapping a GIF copies it to clipboard
- User can paste the GIF in any app (iMessage, WhatsApp, Slack, etc.)
- GIF animates when pasted in supported apps
- Confirmation overlay shows and auto-dismisses
- Works on both Wi-Fi and cellular

---

### 6.4 — Search Experience (Keyboard-Specific)

**Goal:** Fast, efficient search within the keyboard context.

**Challenges:**
- Keyboard extension IS the keyboard — so search input must be part of the keyboard UI
- Must handle text input within the extension itself (not via `textDocumentProxy`)
- Limited memory means aggressive result limiting

**Tasks:**
- [ ] Implement custom text field within keyboard view
- [ ] Debounce search input (300ms)
- [ ] Show recent searches (stored in shared App Group container, last 5)
- [ ] Search suggestions while typing
- [ ] Default view: trending GIFs (pre-loaded)
- [ ] Results limited to 40 per query (memory constraints)
- [ ] Cancel search: clear results, return to trending
- [ ] Handle keyboard dismiss/switch gracefully

**Acceptance Criteria:**
- Search is responsive (<2 seconds for results)
- Recent searches accessible
- Memory stays under 50MB during active search
- Switching away and back preserves state

---

### 6.5 — Onboarding Flow

**Goal:** Guide users through enabling the keyboard.

**Onboarding Steps (shown in main app):**
1. "Welcome to Fed Memes Keyboard!"
2. "To use Fed Memes in any app, enable the keyboard:"
   - Step 1: Open Settings → General → Keyboard → Keyboards → Add New Keyboard
   - Step 2: Select "Fed Memes"
   - Step 3: Tap "Fed Memes" → Enable "Allow Full Access"
3. Deep link to Settings if possible (`UIApplication.openURL(URL(string: "app-settings:")!)`)
4. "You're all set! Switch to Fed Memes keyboard using 🌐"

**Tasks:**
- [ ] Create onboarding screens in main app
- [ ] Detect if keyboard is already enabled (check installed keyboards)
- [ ] Deep link to keyboard settings
- [ ] Show "Full Access" explanation (why it's needed, what we don't do)
- [ ] Privacy reassurance: "We never read your typing. Full Access is only used to search for GIFs."
- [ ] Mark onboarding complete in shared UserDefaults

**Acceptance Criteria:**
- New users see onboarding on first launch
- Steps are clear and actionable
- Deep link opens correct Settings page
- Onboarding only shows once

---

## Code Reuse Strategy

### Shared Between iMessage Extension and Keyboard Extension
| Component | Location | Reuse Method |
|-----------|----------|--------------|
| API Client | `FedMemesShared/APIClient.swift` | Shared framework |
| Models | `FedMemesShared/Models/` | Shared framework |
| Image Cache | `FedMemesShared/Cache/` | App Group shared container |
| Constants | `FedMemesShared/Constants.swift` | Shared framework |
| Category Data | `FedMemesShared/Categories.swift` | Shared framework |

### Extension-Specific Code
| Component | Why Different |
|-----------|---------------|
| View Controller | Different base class (MSMessagesAppViewController vs UIInputViewController) |
| Grid Layout | Different constraints (keyboard height vs message sheet) |
| Sharing Mechanism | iMessage direct insert vs clipboard copy |
| Search Bar | iMessage uses standard UISearchBar, keyboard needs custom inline input |

---

## Completion Checklist

- [ ] Keyboard extension target created with shared framework
- [ ] Keyboard UI renders correctly on all devices
- [ ] Search works within keyboard interface
- [ ] GIF selection copies to clipboard
- [ ] Paste works in iMessage, WhatsApp, Slack, Instagram
- [ ] Globe key switches keyboards correctly
- [ ] Onboarding flow guides users through setup
- [ ] Memory stays under 50MB
- [ ] Full Access explanation is clear and reassuring

## Next Stage

After completing Stage 6, the iOS experience is comprehensive (iMessage + system-wide keyboard). Proceed to [Stage 7: Public API & Web SDK](07-public-api-web-sdk.md) to enable the developer ecosystem.
