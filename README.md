# Textual Chemistry Starter

Textual Chemistry Starter is a local-first template for turning private chat
exports into a reviewed static relationship or conversation analytics site.

The starter supports local analysis of:

- iMessage `chat.db`
- WhatsApp `.txt` exports
- merged normalized message timelines
- configurable people, aliases, terms, categories, and publishing preferences

The public repository contains only code, docs, and fictional sample data.

## Start With Claude Or Codex

This starter is designed for a fresh clone opened directly in a coding agent.
There is no private data in the repo when you clone it.

Recommended first prompt:

```text
Help me configure Textual Chemistry Starter for my own local chat exports.
Read AGENTS.md and docs/AGENT_CONFIGURATION_GUIDE.md first. Ask me one
configuration question at a time. Do not ask me to paste raw message text,
WhatsApp exports, iMessage database contents, attachments, or private processed
JSON.
```

The agent should help you:

1. run the fictional sample demo,
2. create `config/analysis.local.json`,
3. place private exports under `data/private/`,
4. run local-only analysis,
5. review outputs before anything is published.

## Privacy Model

Raw exports stay local. Do not commit copied databases, WhatsApp exports,
attachments, local config, private processed JSON, or unreviewed snippets.

Use this separation:

- `data/private/`: raw local inputs and private generated outputs
- `data/public/draft-site-data.json`: generated draft data for review
- `data/public/site-data.json`: approved public data only
- `site/data.js`: fictional demo data unless replaced with approved output

See [docs/PRIVACY_MODEL.md](docs/PRIVACY_MODEL.md).

## Setup

Create a local config from the sample:

```sh
cp config/sample.analysis.json config/analysis.local.json
```

Edit `config/analysis.local.json` with local file paths, aliases, sources,
terms, categories, and publish preferences. Keep this file private.

For iMessage setup, see [docs/IMESSAGE_SETUP.md](docs/IMESSAGE_SETUP.md).

If you are using a coding agent, use
[docs/AGENT_CONFIGURATION_GUIDE.md](docs/AGENT_CONFIGURATION_GUIDE.md) instead
of filling out the config by hand.

## Analyze Locally

Examples:

```sh
python3 scripts/analyze-messages/imessage_analyzer.py --month 2025-07
python3 scripts/analyze-messages/imessage_analyzer.py --month 2025-07 --include-text
python3 scripts/analyze-messages/imessage_analyzer.py --aggregate-monthly
python3 scripts/analyze-messages/imessage_analyzer.py --topic-snippets
```

Generated outputs should stay under `data/private/processed/` until reviewed.

## Preview

The public demo site is fictional and can be run immediately after clone:

```sh
python3 -m http.server 5179 --directory site
```

Open `http://localhost:5179`.

The checked-in review preview also uses fictional data:

```sh
python3 -m http.server 5180 --directory .
```

Open `http://localhost:5180/preview/` in a browser. The preview imports the
shared site stylesheet, so it must be served from the repository root.

## Publishing

Only publish reviewed public data. At a high level:

1. Generate private analysis outputs locally.
2. Create draft publishable data.
3. Review all aggregates, labels, and snippets.
4. Promote approved data to the public site.
5. Publish the static site, for example with GitHub Pages.

See [docs/PUBLISHING.md](docs/PUBLISHING.md).

## Verification

```sh
python3 -m unittest discover scripts/analyze-messages -p 'test*.py'
python3 -m py_compile scripts/analyze-messages/*.py
node --check site/app.js
node --check site/data.js
node --check preview/preview-app.js
node --check preview/sample-data.js
```
