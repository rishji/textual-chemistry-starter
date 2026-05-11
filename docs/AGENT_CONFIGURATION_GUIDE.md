# Agent Configuration Guide

Use this guide when a user opens a fresh clone in Claude, Codex, or another
coding agent and asks to configure Textual Chemistry Starter for their own local
chat exports.

The clone starts with no private data. Your job is to help the user create a
local config and local folder structure without exposing private content.

## Hard Privacy Rules

- Do not ask the user to paste raw message text.
- Do not ask the user to paste WhatsApp exports.
- Do not ask the user to paste iMessage database contents.
- Do not ask for attachments, contact dumps, or private processed JSON.
- Do not send private chat data to external services.
- Keep `config/analysis.local.json` private and uncommitted.
- Keep snippets disabled by default.

Acceptable information to ask for:

- display names or labels
- sender aliases as they appear in exports
- local file paths
- chat IDs
- timezone
- relationship or conversation start date
- topic/category keywords
- false-positive rules
- whether reviewed snippets should eventually be enabled

## First Agent Steps

1. Read `AGENTS.md`, `README.md`, and `config/sample.analysis.json`.
2. Explain that the repo contains fictional sample data only.
3. Offer to run the sample demo:

   ```sh
   python3 -m http.server 5179 --directory site
   ```

4. Offer to run the review preview:

   ```sh
   python3 -m http.server 5180 --directory .
   ```

   Preview URL: `http://localhost:5180/preview/`

5. Start the configuration interview below.

## Configuration Interview

Ask one question at a time. Do not ask the next question until the user answers.
If the user does not know an answer yet, use the safe default and note that it
can be edited later.

### People

1. What public label should Person A use? Default: `Me`.
2. What aliases might Person A appear under in iMessage or WhatsApp exports?
3. What public label should Person B use? Default: `Partner`.
4. What aliases might Person B appear under in iMessage or WhatsApp exports?

### Timeline

5. What conversation or relationship start date should the analysis use?
   Format: `YYYY-MM-DD`. If unknown, ask whether to infer it from the first
   analyzed message.
6. What public title should the site use? Default: `Textual Chemistry`.

### Sources

7. Will the user analyze iMessage, WhatsApp, or both?
8. For iMessage: what local copied database path should be used?
   Default: `data/private/messages/chat.db`.
9. For iMessage: does the user know the chat ID? If not, help them run local
   chat-listing or inspection commands without printing private message text.
10. For WhatsApp: what local `.txt` export paths should be included?
    Recommend paths under `data/private/whatsapp/`.
11. What timezone should WhatsApp exports use?
    Default: `America/Los_Angeles`.

### Language Tracking

12. What recurring nicknames, terms of endearment, or important phrases should
    be tracked?
13. For each tracked term, what variants should count as the same term?
14. Which broad categories should be tracked?
    Recommended defaults: `affection`, `logistics`, `humor`, `travel`,
    `milestones`.
15. For each category, what keywords or phrases usually indicate it?

### False Positives

16. Which words are ambiguous and need filtering?
    Examples: `ring` as a phone ringing, `proposal` as proposing a plan,
    `baby` as someone else's child.
17. Are there names, places, or third-party topics that should be excluded from
    public outputs?

### Publishing Preferences

18. Should publishable site data include reviewed snippets?
    Default: `false`.
19. If snippets are eventually enabled, what maximum snippet length should be
    used? Default: `180`.
20. Should `site/data.js` remain fictional demo data until the user explicitly
    approves generated public data? Default: `yes`.

## Confirm Before Writing

Before writing `config/analysis.local.json`, summarize:

- people and aliases
- sources and paths
- timezone
- start date
- terms and categories
- false-positive rules
- publish settings

Ask the user to confirm. Only then create or update
`config/analysis.local.json`.

## Config Shape

Write JSON matching this shape:

```json
{
  "people": {
    "personA": {
      "displayName": "Me",
      "aliases": ["Me"]
    },
    "personB": {
      "displayName": "Partner",
      "aliases": ["Partner"]
    }
  },
  "relationshipStart": "2025-01-01",
  "publicTitle": "Textual Chemistry",
  "sources": [
    {
      "type": "imessage",
      "chatId": 1,
      "dbPath": "data/private/messages/chat.db"
    },
    {
      "type": "whatsapp_txt",
      "path": "data/private/whatsapp/chat.txt",
      "timezone": "America/Los_Angeles"
    }
  ],
  "termsOfEndearment": {
    "enabled": true,
    "terms": {
      "love": ["love", "love you"],
      "sweetheart": ["sweetheart"]
    }
  },
  "conversationCategories": {
    "affection": ["love you", "miss you", "proud of you", "thinking of you"],
    "logistics": ["call", "schedule", "reservation", "book", "time"],
    "humor": ["lol", "haha", "lmao", "joke", "funny"],
    "travel": ["flight", "airport", "hotel", "trip", "train"],
    "milestones": ["anniversary", "moving", "home", "family"]
  },
  "publish": {
    "includeSnippets": false,
    "maxSnippetLength": 180
  }
}
```

Omit source entries the user is not using.

## After Config Creation

1. Confirm `config/analysis.local.json` is ignored by Git.
2. Help the user copy private files under `data/private/`.
3. Run local-only analysis commands.
4. Review generated outputs before promoting anything public.
5. Keep `site/data.js` fictional until the user approves public generated data.
