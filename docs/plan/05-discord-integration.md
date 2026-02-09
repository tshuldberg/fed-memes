# Stage 5: Discord Integration

**Stage:** 5 of 7
**Prerequisites:** Stage 1 (Backend API), Stage 4 (Search & Discovery)
**Blocks:** None

---

## Overview

Build a Discord bot that provides GIF/meme search directly within Discord servers. This is the highest-value platform integration because Discord previously relied on Tenor for its built-in GIF picker, and Tenor's shutdown leaves a massive gap. Discord has 200M+ monthly active users who actively share GIFs.

## Assumptions

1. Discord's built-in GIF picker will likely partner with an existing provider (Giphy), but a high-quality bot can capture significant usage
2. Bot approach (vs. official content provider) is the most viable path for an indie platform
3. The bot should feel native — fast responses, rich embeds, inline search
4. API from Stage 4 is deployed and handles 100+ requests/second
5. Discord Developer Portal account is available

## Market Context

### Discord's GIF Ecosystem
- Discord's built-in GIF picker uses a content provider API (previously Tenor, now likely Giphy or custom)
- Third-party bots can provide GIF search via slash commands and message interactions
- Popular GIF bots (like the Tenor bot before shutdown) had millions of server installs
- Discord supports rich embeds, inline images, and application commands — all useful for a GIF bot

### Opportunity
- Users who preferred Tenor over Giphy are underserved
- Bots with `/gif` commands are widely used and can be added to any server
- Bot installs create organic distribution (users in one server see it, add it to their servers)

---

## Requirements

### 5.1 — Discord Bot Setup

**Goal:** Create and configure the Discord bot application.

**Tasks:**
- [ ] Create Discord Application in Developer Portal
- [ ] Create Bot user with appropriate permissions
- [ ] Configure OAuth2 scopes: `bot`, `applications.commands`
- [ ] Configure bot permissions:
  - Send Messages
  - Embed Links
  - Attach Files
  - Use External Emojis
  - Add Reactions
  - Use Slash Commands
- [ ] Create bot invite URL with correct permissions
- [ ] Set up development/testing Discord server
- [ ] Choose bot framework: discord.js (Node.js) or discord.py (Python)
  - **Recommendation:** discord.js — better maintained, faster for real-time interactions

**Bot Project Structure:**
```
fed-memes/
├── bot/                           # Discord bot (Node.js)
│   ├── package.json
│   ├── src/
│   │   ├── index.ts               # Bot entry point
│   │   ├── commands/
│   │   │   ├── gif.ts             # /gif slash command
│   │   │   ├── trending.ts       # /trending command
│   │   │   ├── random.ts         # /random command
│   │   │   └── categories.ts    # /categories command
│   │   ├── interactions/
│   │   │   ├── autocomplete.ts   # Search autocomplete
│   │   │   └── buttons.ts       # Button interactions
│   │   ├── api/
│   │   │   └── client.ts        # Fed Memes API client
│   │   ├── utils/
│   │   │   ├── embed.ts         # Rich embed builder
│   │   │   └── cache.ts         # Response caching
│   │   └── config.ts            # Bot configuration
│   ├── tsconfig.json
│   └── .env.example
```

**Acceptance Criteria:**
- Bot comes online in Discord
- Bot responds to a basic ping/health command
- Bot invite URL works and adds bot to test server

---

### 5.2 — /gif Slash Command

**Goal:** Primary command for searching and sending GIFs.

**Command Definition:**
```
/gif <query>

Options:
  query: string (required, autocomplete enabled)
    Description: "Search for a GIF or meme"
    Autocomplete: Yes (suggests as user types)
```

**UX Flow:**
1. User types `/gif happy cat`
2. While typing, autocomplete suggests: "happy cat", "happy dance", "happy birthday"
3. User selects or submits query
4. Bot responds with a rich embed containing the top result
5. Below the embed: navigation buttons [◀️ Previous] [▶️ Next] [🔀 Random] [❌ Cancel]
6. User clicks Next/Previous to browse results
7. After 60 seconds of inactivity, buttons are removed (embed stays)

**Tasks:**
- [ ] Register `/gif` slash command with Discord API
- [ ] Implement autocomplete handler:
  - Call search API with partial query
  - Return top 5 suggestions with result counts
  - Debounce/cache to avoid rate limits
- [ ] Implement main command handler:
  - Search the Fed Memes API
  - Build rich embed with GIF
  - Add navigation buttons
- [ ] Implement button interaction handlers:
  - Previous/Next cycle through results
  - Random fetches a new random result
  - Cancel removes the message (only for command invoker)
- [ ] Track result selection for analytics

**Rich Embed Format:**
```
┌──────────────────────────────────┐
│                                  │
│          [GIF/Meme Image]        │
│                                  │
├──────────────────────────────────┤
│ 🔍 "happy cat" · Result 1 of 24 │
│ 🏷️ cat, happy, dance, funny     │
│ Fed Memes · fedmemes.com        │
├──────────────────────────────────┤
│ [◀️ Prev] [▶️ Next] [🔀 Random]  │
└──────────────────────────────────┘
```

**Acceptance Criteria:**
- `/gif` command returns relevant results
- Autocomplete works as user types
- Navigation buttons cycle through results
- Buttons expire after 60 seconds
- Response time <2 seconds

---

### 5.3 — /trending and /random Commands

**Goal:** Additional discovery commands.

**Commands:**
```
/trending [category]
  category: string (optional, autocomplete)
  Description: "See what's trending"

/random [category]
  category: string (optional, autocomplete)
  Description: "Get a random GIF"
```

**Tasks:**
- [ ] Implement `/trending` command
  - Shows top 5 trending GIFs as a carousel with navigation
  - Optional category filter
- [ ] Implement `/random` command
  - Single random GIF with "Another!" button
  - Optional category filter
- [ ] Implement category autocomplete (shared with /gif)
- [ ] Add rate limiting per user (5 commands/minute)

**Acceptance Criteria:**
- `/trending` shows current trending content
- `/random` returns a random GIF each time
- Category filter works on both commands
- Rate limiting prevents abuse

---

### 5.4 — Inline Search (Message Components)

**Goal:** Enable GIF search inline within messages (without slash commands).

**Approach:** Use Discord's message component system to create an interactive GIF picker.

**Tasks:**
- [ ] Create a "GIF Picker" button that opens a modal/select menu
- [ ] Implement search modal with text input
- [ ] Return results as a select menu or button grid
- [ ] Selected GIF is posted in the channel
- [ ] Consider: React to messages with GIFs (reply with related meme)

**Acceptance Criteria:**
- Users can search for GIFs without using slash commands
- Selected GIF posts cleanly in the channel

---

### 5.5 — Bot Hosting & Deployment

**Goal:** Deploy the Discord bot for production use.

**Tasks:**
- [ ] Set up hosting (options):
  - Railway / Render / Fly.io for simple deployment
  - VPS for more control
  - Cloudflare Workers for serverless (if using HTTP-only interactions)
- [ ] Configure environment variables (bot token, API URL, etc.)
- [ ] Set up health monitoring and restart on crash
- [ ] Configure logging (structured JSON logs)
- [ ] Set up Discord bot listing:
  - top.gg
  - discord.bots.gg
  - discordbotlist.com
- [ ] Create bot landing page with:
  - Feature overview
  - Add to server button
  - Usage examples
  - Privacy policy

**Acceptance Criteria:**
- Bot runs 24/7 with automatic restart
- Bot responds to commands in <2 seconds
- Monitoring alerts on downtime
- Bot listed on major bot directories

---

### 5.6 — Analytics & Usage Tracking

**Goal:** Track bot usage for growth insights and content improvement.

**Metrics to Track:**
- Commands per day/week/month
- Unique users
- Unique servers
- Most searched queries
- Most shared GIFs
- Average results per search
- Zero-result queries (content gaps)
- Server growth/churn

**Tasks:**
- [ ] Log all commands with metadata (guild_id, user_id hash, query, results)
- [ ] Create analytics dashboard (or feed into existing Django admin)
- [ ] Weekly automated report of bot usage
- [ ] Monitor for abuse patterns

**Acceptance Criteria:**
- All bot interactions logged
- Weekly usage report generated
- Abuse patterns detectable

---

## Dependencies

```json
// bot/package.json
{
  "dependencies": {
    "discord.js": "^14.16",
    "dotenv": "^16.4"
  },
  "devDependencies": {
    "typescript": "^5.6",
    "@types/node": "^22"
  }
}
```

## Completion Checklist

- [ ] Discord bot online and responding
- [ ] `/gif` command with search and autocomplete
- [ ] `/trending` and `/random` commands
- [ ] Navigation buttons for browsing results
- [ ] Rate limiting configured
- [ ] Bot deployed to production hosting
- [ ] Listed on major bot directories
- [ ] Analytics tracking active

## Next Stage

The Discord bot is a key growth driver. After launch, monitor usage and iterate on search quality. Proceed to:
- [Stage 6: iOS Keyboard Extension](06-keyboard-extension.md) — expand iOS reach
- [Stage 7: Public API & Web SDK](07-public-api-web-sdk.md) — enable developer ecosystem
