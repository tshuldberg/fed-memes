# Stage 7: Public API & Web SDK

**Stage:** 7 of 7
**Prerequisites:** Stage 4 (Search & Discovery)
**Blocks:** None

---

## Overview

Launch a public API for third-party developers and an embeddable web SDK/widget. This transforms Fed Memes from a standalone product into a platform — enabling any app, website, or service to integrate GIF/meme search. This is what made Tenor and Giphy dominant: their APIs were everywhere.

## Assumptions

1. Internal API from Stage 1/4 is stable and performant
2. Public API will be a versioned, rate-limited layer on top of the internal API
3. Free tier is generous (to drive adoption), paid tiers for high-volume commercial use
4. API keys are required (even for free tier) to track usage and prevent abuse
5. Web SDK is a lightweight JavaScript widget that can be embedded in any website

---

## Requirements

### 7.1 — Developer Portal

**Goal:** Web portal where developers register, get API keys, and read documentation.

**Tasks:**
- [ ] Create developer portal web app (Django templates or simple Next.js)
- [ ] Developer registration (email + password, or OAuth with GitHub/Google)
- [ ] API key generation and management:
  - Each developer gets a public API key
  - Keys can be regenerated
  - Multiple keys per account (production, staging, testing)
- [ ] Usage dashboard:
  - API calls per day/month
  - Current rate limit status
  - Top endpoints used
  - Error rates
- [ ] Interactive API documentation (Swagger/ReDoc from drf-spectacular)
- [ ] Code examples in: Python, JavaScript, Swift, Kotlin, cURL
- [ ] "Getting Started" guide with 5-minute integration tutorial

**Portal Pages:**
```
/developers/                 # Landing page
/developers/register/        # Sign up
/developers/login/           # Sign in
/developers/dashboard/       # Usage stats + API keys
/developers/docs/            # API documentation
/developers/docs/quickstart/ # Getting started guide
/developers/docs/endpoints/  # Endpoint reference
/developers/docs/sdks/       # SDK downloads
/developers/billing/         # Usage + upgrade plans
```

**Acceptance Criteria:**
- Developers can register and get an API key in <2 minutes
- API docs are complete and interactive
- Usage dashboard shows real-time stats

---

### 7.2 — Public API Layer

**Goal:** Rate-limited, versioned API for third-party consumption.

**API Design (modeled after Tenor API v2 for developer familiarity):**

| Endpoint | Method | Description | Rate Limit |
|----------|--------|-------------|------------|
| `/api/v1/search` | GET | Search for memes | 100/min |
| `/api/v1/trending` | GET | Trending memes | 100/min |
| `/api/v1/categories` | GET | List categories | 100/min |
| `/api/v1/random` | GET | Random meme | 100/min |
| `/api/v1/memes/{id}` | GET | Get specific meme | 100/min |
| `/api/v1/autocomplete` | GET | Search suggestions | 200/min |
| `/api/v1/register-share` | POST | Track a share event | 200/min |

**Authentication:**
```
GET /api/v1/search?q=happy+cat&key=YOUR_API_KEY&limit=20
```
- API key passed as query parameter (`key`) or header (`X-API-Key`)
- No API key = rejected with 401

**Rate Limiting Tiers:**

| Tier | Rate Limit | Monthly Calls | Price |
|------|-----------|---------------|-------|
| Free | 100/min | 50,000 | $0 |
| Starter | 300/min | 500,000 | $29/mo |
| Pro | 1,000/min | 5,000,000 | $99/mo |
| Enterprise | Custom | Custom | Contact us |

**Tasks:**
- [ ] Create API key authentication middleware
- [ ] Implement per-key rate limiting (Redis-based sliding window)
- [ ] Add API key to all public endpoint views
- [ ] Usage logging: log every API call with key, endpoint, response time
- [ ] Monthly usage counter per API key
- [ ] Overage handling: return 429 with retry-after header
- [ ] Response format standardization (consistent error format):
  ```json
  {
    "error": {
      "code": "rate_limit_exceeded",
      "message": "Rate limit exceeded. Retry after 30 seconds.",
      "retry_after": 30
    }
  }
  ```
- [ ] CORS configuration for web-based API consumers
- [ ] API versioning strategy (URL prefix, deprecation headers)

**Acceptance Criteria:**
- API keys authenticate requests
- Rate limiting enforces tier limits
- Usage tracking is accurate
- Error responses are consistent and helpful
- CORS allows web-based integration

---

### 7.3 — Web SDK (Embeddable GIF Picker)

**Goal:** JavaScript widget that any website can embed for GIF search.

**Integration (for website developers):**
```html
<!-- Add to HTML -->
<div id="fed-memes-picker"></div>

<script src="https://sdk.fedmemes.com/v1/picker.js"></script>
<script>
  FedMemes.init({
    apiKey: 'YOUR_API_KEY',
    container: '#fed-memes-picker',
    theme: 'dark',         // 'light' or 'dark'
    width: 400,
    height: 500,
    columns: 3,
    onSelect: function(meme) {
      console.log('Selected:', meme.media.gif.url);
      // Insert GIF into your app
    }
  });
</script>
```

**Widget Features:**
- Search bar with autocomplete
- Category browsing
- Trending feed
- Grid results with animated previews
- Click to select → fires `onSelect` callback with meme data
- Responsive sizing
- Light/dark theme support
- Customizable colors to match host site
- Keyboard navigation (arrow keys, enter to select)

**Tasks:**
- [ ] Create JavaScript SDK as standalone package
- [ ] Build as vanilla JS (no framework dependency) for maximum compatibility
- [ ] Bundle size target: <50KB gzipped
- [ ] Implement search with debounced input
- [ ] Implement grid view with lazy-loading thumbnails
- [ ] Implement category browsing
- [ ] Add `onSelect`, `onClose`, `onError` event callbacks
- [ ] Theme system (light/dark + custom CSS variables)
- [ ] Host on CDN (sdk.fedmemes.com)
- [ ] Create React wrapper: `@fedmemes/react`
- [ ] Create Vue wrapper: `@fedmemes/vue` (if demand exists)
- [ ] NPM package: `@fedmemes/picker`

**SDK Configuration Options:**
```typescript
interface FedMemesConfig {
  apiKey: string;          // Required
  container: string;       // CSS selector for mount point
  theme?: 'light' | 'dark';
  width?: number;          // Default: 400
  height?: number;         // Default: 500
  columns?: number;        // Default: 3
  rating?: 'safe' | 'teen'; // Default: 'safe'
  locale?: string;         // Default: 'en'
  onSelect?: (meme: Meme) => void;
  onClose?: () => void;
  onError?: (error: Error) => void;
}
```

**Acceptance Criteria:**
- Widget loads and renders on any website
- Search works with <500ms response time
- `onSelect` fires with full meme data
- Bundle <50KB gzipped
- Works in Chrome, Firefox, Safari, Edge

---

### 7.4 — API Client Libraries (SDKs)

**Goal:** Official client libraries for popular languages.

**Priority Libraries:**

| Language | Package Name | Priority |
|----------|-------------|----------|
| JavaScript/TypeScript | `@fedmemes/sdk` | High |
| Python | `fedmemes` | High |
| Swift | `FedMemesSDK` (SPM) | Medium |
| Kotlin | `com.fedmemes:sdk` | Low |

**JavaScript SDK Example:**
```typescript
import { FedMemes } from '@fedmemes/sdk';

const client = new FedMemes({ apiKey: 'YOUR_KEY' });

// Search
const results = await client.search('happy cat', { limit: 10 });

// Trending
const trending = await client.trending({ limit: 20 });

// Random
const random = await client.random({ category: 'reactions' });
```

**Tasks:**
- [ ] Create JavaScript/TypeScript SDK
- [ ] Create Python SDK
- [ ] Create Swift SDK (SPM package)
- [ ] Each SDK: search, trending, random, categories, autocomplete
- [ ] Publish to npm, PyPI, SPM registry
- [ ] Write README with installation + usage examples for each

**Acceptance Criteria:**
- SDKs install from package managers
- All core endpoints covered
- TypeScript types included for JS SDK
- README with clear examples

---

### 7.5 — Slack Integration

**Goal:** Slack app with `/gif` slash command.

**Tasks:**
- [ ] Create Slack App in API dashboard
- [ ] Implement `/gif [query]` slash command
  - Returns ephemeral message with results
  - User selects a GIF to post in channel
- [ ] Implement search with interactive message blocks
- [ ] Submit to Slack App Directory
- [ ] Handle Slack's message formatting (mrkdwn, blocks)

**Slack Command Flow:**
1. User types `/gif happy cat`
2. Bot responds with ephemeral message showing 5 results as buttons
3. User clicks a result
4. GIF is posted in the channel as a public message
5. Ephemeral results message is dismissed

**Acceptance Criteria:**
- `/gif` command works in Slack channels
- GIF posts publicly when selected
- Listed in Slack App Directory
- Response time <3 seconds

---

### 7.6 — API Analytics & Monitoring

**Goal:** Comprehensive analytics for the public API.

**Tasks:**
- [ ] Dashboard showing:
  - Total API calls (today, week, month, all-time)
  - Calls by endpoint
  - Calls by API key / developer
  - Average response time (p50, p95, p99)
  - Error rates by type
  - Geographic distribution of requests
- [ ] Alert on:
  - Error rate spike (>5% 5xx errors)
  - Response time degradation (p95 > 500ms)
  - Single API key abuse (>10x normal usage)
  - Search infrastructure down (Meilisearch health)
- [ ] Weekly email report to developers:
  - Their usage stats
  - New features/endpoints
  - Any breaking changes planned

**Acceptance Criteria:**
- Real-time monitoring dashboard
- Alerts fire on anomalies
- Developer weekly reports sent

---

## Completion Checklist

- [ ] Developer portal live with registration
- [ ] API documentation complete and interactive
- [ ] Public API with rate limiting and authentication
- [ ] Web SDK (picker widget) published to CDN
- [ ] JavaScript and Python SDKs published
- [ ] Slack integration submitted to App Directory
- [ ] Analytics dashboard monitoring API health
- [ ] At least 10 developers registered and making API calls

## Post-Stage 7: Growth & Maintenance

After all 7 stages, the platform has:
- iOS presence (iMessage + keyboard)
- Discord bot
- Slack app
- Public API + SDKs
- Web embeddable widget

**Ongoing work:**
- Content library growth (more GIFs, better curation)
- Search quality improvements (ML ranking, user feedback)
- Platform partnerships (Telegram, WhatsApp Business API)
- Android keyboard extension
- Creator tools (meme generator, template editor)
- Monetization (premium content, brand integrations, API tiers)
- Community features (favorites, user profiles, voting)
