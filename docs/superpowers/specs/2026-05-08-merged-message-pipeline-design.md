# Merged Message Pipeline Design

## Goal

Build the first reusable data pipeline for Textual Chemistry so a user can
analyze one relationship timeline across both iMessage and exported WhatsApp
chats. The first implementation should support:

- iMessage `chat.db` imports for a selected chat.
- WhatsApp exported `.txt` imports.
- A shared normalized message model.
- Merged chronological analytics across sources.
- Human-editable local configuration with an LLM-assisted setup prompt.

The pipeline remains local-first. Raw chat databases, WhatsApp exports, private
processed outputs, and local configs stay out of public site files unless a user
explicitly chooses reviewed publishable output.

## Non-Goals

- Do not parse WhatsApp database backups in the first pass.
- Do not build a native app or hosted ingestion flow.
- Do not send private messages or derived datasets to external services.
- Do not fully redesign the static site in this pass.
- Do not make public `site/data.js` generation the first milestone; the data
  pipeline comes first.

## Architecture

Keep `scripts/analyze-messages/imessage_analyzer.py` as the CLI entry point for
now, but move source-specific behavior behind adapters.

```text
config/analysis.local.json
  -> source adapters
    -> NormalizedMessage[]
      -> merged chronological timeline
        -> shared analytics
          -> data/private/processed/*.json
```

Add these modules under `scripts/analyze-messages/`:

- `message_model.py`: normalized message dataclass and helpers.
- `analysis_config.py`: config loading, path resolution, alias matching, and
  source definitions.
- `imessage_source.py`: reads macOS Messages `chat.db` rows for one chat and
  converts them to normalized messages.
- `whatsapp_source.py`: parses WhatsApp `.txt` exports and converts them to
  normalized messages.

Existing analytics functions should gradually move away from raw SQLite rows
and operate on `NormalizedMessage` objects. This keeps monthly summaries, sender
breakdowns, topic/category counts, first mentions, snippets, and emoji analysis
consistent across iMessage and WhatsApp.

## Normalized Message Model

`NormalizedMessage` should include:

```python
source: str                  # "imessage" or "whatsapp_txt"
source_id: str               # stable enough for debugging/source traceability
timestamp: datetime
sender_key: str              # "personA", "personB", or "unknown"
sender_display: str
text: str
has_attachments: bool
raw_sender: str | None
```

The model may also include optional metadata later, such as reply markers,
attachment labels, or source file path. The first pass should keep the required
surface small so analytics can be tested easily.

## Configuration

Add:

```text
config/
  sample.analysis.json       # committed example
  analysis.local.json        # ignored private local config
```

`analysis.local.json` should support multiple sources:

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
  "relationshipStart": "2024-01-01",
  "publicTitle": "Textual Chemistry",
  "sources": [
    {
      "type": "imessage",
      "chatId": 34,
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
      "love": ["love", "love you", "lovey"],
      "babe": ["babe", "baby"],
      "sweetheart": ["sweetheart", "sweetie"],
      "honey": ["honey", "hun"]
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
```

Users may add arbitrary conversation categories. The starter defaults are a
seed list, not a fixed taxonomy.

## Sender Resolution

The config defines canonical people and aliases. Resolution rules:

- iMessage `is_from_me = 1` maps to `personA` by default.
- iMessage non-me messages map to `personB` by default for a two-person chat.
- WhatsApp sender names match aliases case-insensitively.
- If no alias matches, keep `sender_key = "unknown"` and preserve
  `raw_sender`.
- Unknown senders should appear in diagnostics so users can update aliases.

This keeps the first pass pragmatic while still allowing group-export edge cases
to be surfaced rather than silently misclassified.

## WhatsApp Text Import

The first WhatsApp adapter should parse common export formats:

```text
12/31/24, 10:45 PM - Name: message
[12/31/24, 10:45:03 PM] Name: message
```

Parser behavior:

- Detect message boundaries using timestamp prefixes.
- Attach continuation lines to the previous message.
- Skip or mark common system messages.
- Preserve media placeholders as text only if useful, but set
  `has_attachments = true` for attachment placeholders when detectable.
- Use the source timezone from config when the export lacks timezone metadata.

The parser should be table-driven enough that new export formats can be added
with focused tests.

## Analytics Behavior

The merged timeline should be sorted by timestamp before analytics run.

Shared analytics should compute:

- Total messages, active days, quiet days, and date range.
- Sender breakdown by configured display names.
- Optional source breakdown for diagnostics and future site modules.
- Monthly counts across all sources.
- Top words and emojis across all sources.
- Terms of endearment counts from `termsOfEndearment`.
- Conversation category counts from `conversationCategories`.
- First mentions and example snippets from the merged timeline.

The public site can later decide whether to show channel-specific counts, but
the private processed output should retain source metadata for review and
debugging.

## Guided Config Setup

Add `docs/CONFIG_ASSISTANT_PROMPT.md`. It should be written for a user to paste
into an LLM and should ask for:

- Person A and Person B display names.
- Aliases for each person across iMessage and WhatsApp exports.
- iMessage chat id and copied database path.
- One or more WhatsApp `.txt` export paths.
- Timezone for WhatsApp exports.
- Relationship start date and public title.
- Terms of endearment and variants.
- Conversation categories, starting with affection, logistics, humor, travel,
  and milestones.
- Additional custom categories.
- Ambiguous terms and false-positive notes.
- Snippet publishing preference.

The prompt should output only valid JSON for `config/analysis.local.json`, plus
a short checklist of private files the user must place under `data/private/`.

## CLI Shape

The existing CLI should support config-driven runs:

```sh
python3 scripts/analyze-messages/imessage_analyzer.py \
  --config config/analysis.local.json \
  --aggregate-monthly

python3 scripts/analyze-messages/imessage_analyzer.py \
  --config config/analysis.local.json \
  --topic-snippets
```

For backward compatibility during the transition, direct iMessage arguments can
remain temporarily:

```sh
python3 scripts/analyze-messages/imessage_analyzer.py --chat-id 34 --month 2024-07
```

The config path should become the documented path for new users.

## Testing

Add focused tests for:

- Config loading and relative path resolution.
- Alias matching and unknown sender handling.
- iMessage row-to-normalized-message conversion.
- WhatsApp `.txt` parsing for at least two timestamp formats.
- WhatsApp multiline messages.
- WhatsApp system/media placeholder handling.
- Merged chronological sorting.
- Analytics over mixed iMessage and WhatsApp normalized messages.
- Terms of endearment and conversation category counting from config.

Existing analyzer tests should be updated to use generic names and sample data
as part of the broader genericization work.

## Rollout Plan

1. Add config schema/sample and ignore `config/*.local.json`.
2. Add `message_model.py` and `analysis_config.py`.
3. Add WhatsApp `.txt` parser with tests.
4. Extract iMessage source adapter with tests.
5. Convert analytics entry points to consume normalized messages.
6. Add merged-source CLI behavior under `--config`.
7. Add `docs/CONFIG_ASSISTANT_PROMPT.md`.
8. Run focused verification.

The static site cleanup and public data generation should follow after merged
private analytics are working.
