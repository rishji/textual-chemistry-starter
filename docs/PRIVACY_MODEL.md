# Privacy Model

Textual Chemistry Starter is designed for local-first analysis and deliberate
publication.

## What Stays Local

Keep these out of Git and off public hosting:

- copied iMessage databases: `chat.db`, `chat.db-wal`, `chat.db-shm`
- WhatsApp exported `.txt` files
- attachments and media
- `config/*.local.json`
- private processed JSON
- draft data that has not been reviewed
- unreviewed message snippets

Use `data/private/` for local inputs and private generated outputs.

## What Can Become Public

Public data must be explicitly reviewed. Safe public outputs can include:

- aggregate counts
- chart-ready monthly or category summaries
- fictional sample content
- manually approved snippets
- public labels that do not reveal anything unintended

Use `data/public/site-data.json` for approved publishable data.

## Draft Versus Approved

`data/public/draft-site-data.json` is a review surface, not a publication
artifact. Treat it as private until every field has been checked.

Before promoting draft data, verify:

- sender labels are acceptable
- dates and counts are intentionally public
- snippets are manually approved
- ambiguous topic matches have been filtered
- no raw export text or private metadata is included

## Why Raw Exports Should Never Be Committed

Raw chat databases and exports can contain complete message history, contacts,
timestamps, attachments, reactions, deleted context, and unrelated third-party
information. Once committed, they can be copied or cached even if later removed.

Keep raw inputs local and publish only reviewed derivatives.
