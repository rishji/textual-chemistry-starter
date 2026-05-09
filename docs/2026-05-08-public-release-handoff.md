# Public Release Handoff Plan

This is the next-session plan for taking `textual-chemistry-starter` from the
current private working state to a safe public GitHub starter repo.

## Goal

Publish a public `textual-chemistry-starter` repository that:

- contains no personal names, snippets, or private derived data
- includes generic/sample site content only
- includes setup and privacy docs for local-only analysis
- keeps iMessage + WhatsApp merged analysis support
- preserves the sample preview workflow for safe local review

## Current State

Completed in this session:

- merged iMessage + WhatsApp pipeline with normalized messages
- config-driven analyzer support
- WhatsApp `.txt` import
- sample preview under `preview/`
- config assistant prompt
- comparison against prior iMessage-only aggregate-safe outputs

Not yet safe for public release:

- `AGENTS.md` still describes the original personal project
- `site/index.html` still contains personal labels/copy
- `site/data.js` still contains hand-curated personal content
- tracked tests still contain some personal names in fixtures
- public-facing docs are incomplete
- repo has not been initialized/published yet

## Phase 1: Genericize Tracked Files

### 1. Rewrite `AGENTS.md`

Update `AGENTS.md` so it describes:

- a generic starter/template
- local-only processing
- strict separation of `data/private/` and publishable outputs
- requirement to keep sample data fictional
- requirement to avoid committing `config/*.local.json`
- requirement to review public snippets before publishing

### 2. Replace `site/index.html` copy

Remove:

- original personal labels
- private relationship-specific terms
- any relationship-specific or personal framing

Replace with:

- generic labels such as `Person A + Person B`
- neutral sample-story copy
- module framing that matches the sample preview direction

### 3. Replace `site/data.js`

Replace the entire file with fictional/sample data only.

Requirements:

- no real snippets
- no real names
- no real dates/counts unless clearly labeled as sample/demo values
- match the current reusable sample direction from `preview/`

### 4. Update `site/app.js` if needed

Adjust only what is necessary to support:

- generic sample schema
- hero/receipt summary
- sender/source breakdown modules
- disabled snippet module by default

### 5. Clean tracked tests

Update fixtures in:

- `scripts/analyze-messages/test_imessage_analyzer.py`
- `scripts/analyze-messages/test_analysis_config.py`
- `scripts/analyze-messages/test_whatsapp_source.py`

Requirements:

- remove personal names from tracked fixtures
- keep behavior coverage intact
- use neutral aliases like `Me`, `Partner`, `Person A`, `Person B`

## Phase 2: Public Documentation

### 1. Add `README.md`

Include:

- what Textual Chemistry Starter is
- local-first privacy model
- supported data sources: iMessage `chat.db`, WhatsApp `.txt`
- sample preview workflow
- config workflow
- public publishing workflow at a high level

### 2. Add `docs/PRIVACY_MODEL.md`

Cover:

- what stays local
- what can become public only after review
- draft vs approved publishable data
- why raw chat exports should never be committed

### 3. Add `docs/IMESSAGE_SETUP.md`

Cover:

- Terminal Full Disk Access
- copying `chat.db`, `chat.db-wal`, `chat.db-shm`
- locating the right chat
- safe local analysis commands

### 4. Add `docs/PUBLISHING.md`

Cover:

- generating draft site data
- reviewing the preview locally
- promoting approved public data
- publishing via GitHub Pages

### 5. Review `docs/CONFIG_ASSISTANT_PROMPT.md`

Make sure it is aligned with the public docs and clearly says not to paste raw
chat content into an LLM.

## Phase 3: Public Data Workflow

### 1. Define the public site data contract

Decide whether `site/data.js` remains:

```js
window.VOW_DATA = ...
```

or gets renamed to something more starter-specific.

### 2. Introduce public data directories

Target structure:

```text
data/
  private/
  public/
```

Add clear meaning for:

- `data/public/draft-site-data.json`
- `data/public/site-data.json`

Draft should remain private/ignored until explicitly approved.

### 3. Add site-data generation if time allows

Add `scripts/generate-site-data.py` to:

- read private processed outputs
- apply config and publish rules
- write draft public JSON
- optionally write `site/data.js`

This can slip to a later session if genericization and docs take longer.

## Phase 4: Preview And Verification

### 1. Keep `preview/` as the safe review surface

Use `preview/` for:

- sample/demo inspection
- future draft public data review
- visual smoke testing before promoting data to `site/`

### 2. Run verification

Run:

```sh
python3 -m unittest discover scripts/analyze-messages -p 'test*.py'
python3 -m py_compile scripts/analyze-messages/*.py
node --check site/app.js
node --check site/data.js
node --check preview/preview-app.js
node --check preview/sample-data.js
```

### 3. Run a final personal-reference search

Search tracked files only for:

- original personal names
- private relationship-specific terms
- other obviously personal text

Ignore:

- documentation describing cleanup work
- private ignored outputs under `data/private/`

## Phase 5: Publish

### 1. Initialize a fresh Git repo

Only after the genericization pass is complete.

### 2. Confirm ignore boundaries

At minimum:

- `data/private/`
- `config/*.local.json`
- any draft publishable data not yet approved

### 3. Commit only generic files

Do not include:

- private processed outputs
- copied databases
- local configs
- any personal snippets or names

### 4. Create the public GitHub repo

Preferred name:

```text
textual-chemistry-starter
```

### 5. Push and optionally enable GitHub Pages

Pages can wait until after the sample site and docs are stable if needed.

## Recommended Next-Session Order

1. Rewrite `AGENTS.md`
2. Replace `site/data.js`
3. Replace `site/index.html` copy
4. Clean tracked tests
5. Add `README.md` and the docs set
6. Run verification
7. Initialize git and publish

## Start Here Next Session

Do not publish anything until `site/data.js`, `site/index.html`, and
`AGENTS.md` are genericized.

First command to run next session:

```sh
rg -n "<original-name>|<private-place>|<private-phrase>" AGENTS.md site scripts docs
```

That gives a precise cleanup list before any publish step.
