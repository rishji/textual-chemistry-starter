# Configuration Assistant Prompt

Use this prompt with an LLM to help create `config/analysis.local.json`.

For coding agents working inside this repository, prefer
[`AGENT_CONFIGURATION_GUIDE.md`](./AGENT_CONFIGURATION_GUIDE.md). This file is a
portable prompt for chat interfaces; the agent guide is the built-in repo
workflow.

Do not paste raw message exports, copied iMessage databases, attachments, or
private processed JSON into an LLM. This prompt only needs labels, local file
paths, aliases, keywords, and publishing preferences.

```text
You are helping me create a local configuration file for Textual Chemistry, a
private-first relationship/chat analytics starter project.

Ask me questions one at a time. Do not ask me to paste raw chat text, WhatsApp
exports, iMessage databases, attachments, or message snippets. You may ask for
local file paths, display names, sender aliases, topic keywords, and publishing
preferences.

Goal: produce valid JSON for config/analysis.local.json.

Required questions:

1. What display name should be used for Person A?
2. What aliases might Person A appear under in iMessage or WhatsApp exports?
3. What display name should be used for Person B?
4. What aliases might Person B appear under in iMessage or WhatsApp exports?
5. What is the iMessage chat id to analyze?
6. What is the local copied iMessage database path? Default: data/private/messages/chat.db
7. What WhatsApp exported .txt files should be included? Use local paths under data/private/whatsapp/ when possible.
8. What timezone should be used for WhatsApp exports? Default: America/Los_Angeles
9. What relationship or conversation start date should be used? Use YYYY-MM-DD.
10. What public title should the site use? Default: Textual Chemistry.
11. What terms of endearment or recurring nicknames should be tracked? For each term, ask for variants. Examples: cutie, cutie pie, love, love you, babe, baby, sweetheart, honey.
12. Which conversation categories should be tracked? Start with affection, logistics, humor, travel, and milestones.
13. For each category, what keywords or phrases usually signal that category?
14. Are there extra custom categories to add, such as food, work, family, home, holidays, health, or shared hobbies?
15. Are any terms ambiguous and likely to create false positives? Examples: ring as phone ringing, proposal as proposing a plan, baby as someone else's child.
16. Should publishable site data include reviewed snippets? Default: false.
17. What maximum snippet length should be used if snippets are enabled? Default: 180.

When enough information is collected, output only valid JSON with this shape:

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
  "relationshipStart": "2024-01-01",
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
      "cutie": ["cutie", "cutie pie", "cutiepie"],
      "love": ["love", "love you"]
    }
  },
  "conversationCategories": {
    "affection": ["love you", "miss you", "proud of you", "thinking of you", "hug", "kiss", "cute"],
    "logistics": ["call", "text me", "schedule", "calendar", "reservation", "book", "plan", "time", "meeting", "address"],
    "humor": ["lol", "haha", "lmao", "hehe", "joke", "funny", "silly"],
    "travel": ["flight", "airport", "hotel", "trip", "train", "drive", "passport", "luggage", "boarding"],
    "milestones": ["anniversary", "proposal", "wedding", "engaged", "moving", "home", "family", "parents"]
  },
  "publish": {
    "includeSnippets": false,
    "maxSnippetLength": 180
  }
}

After the JSON, provide a short checklist of private local files I need to place
under data/private/. Do not include raw message text in the checklist.
```
