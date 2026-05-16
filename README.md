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
5. export to a local site preview,
6. review outputs before anything is published.

## Privacy Model

Raw exports stay local. Do not commit copied databases, WhatsApp exports,
attachments, local config, private processed JSON, or unreviewed snippets.

Use this separation:

- `data/private/`: raw local inputs and private generated outputs
- `data/public/draft-site-data.json`: generated draft data for review (gitignored)
- `data/public/site-data.json`: approved public data only
- `site/data.sample.js`: fictional demo (tracked, always safe to commit)
- `site/data.js`: your real exported data (gitignored, never committed)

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

```sh
python3 scripts/analyze-messages/imessage_analyzer.py --config config/analysis.local.json --aggregate-monthly
python3 scripts/analyze-messages/imessage_analyzer.py --config config/analysis.local.json --topic-snippets
```

Generated outputs stay under `data/private/processed/` until reviewed.

## Export to Site

After analysis, export to a local site preview:

```sh
python3 scripts/export-site-data.py
```

Review `data/public/draft-site-data.json`, then push to the live site:

```sh
python3 scripts/export-site-data.py --write-site
python3 -m http.server 5179 --directory site
```

`site/data.js` is gitignored — your real data never gets committed.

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

1. Run analysis locally.
2. Export draft with `python3 scripts/export-site-data.py`.
3. Review all aggregates, labels, and snippets.
4. Promote with `--write-site` and verify locally.
5. Publish the static site, for example with GitHub Pages.

See [docs/PUBLISHING.md](docs/PUBLISHING.md).

## Verification

```sh
python3 -m unittest discover scripts/analyze-messages -p 'test*.py'
python3 -m py_compile scripts/analyze-messages/*.py
node --check site/app.js
node --check site/data.sample.js
node --check preview/preview-app.js
node --check preview/sample-data.js
```
