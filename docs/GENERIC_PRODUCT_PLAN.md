# Textual Chemistry Starter: Genericization Plan

## Goal

Turn the current personal Textual Chemistry prototype into a reusable starter
project that anyone can clone, connect to their local iMessage archive, generate
their own relationship/chat analytics, and publish a static story site.

The starter should ship with sample data only. It must not contain personal
names, relationship-specific copy, private snippets, raw iMessage exports, or
derived data from the original project.

## Current Starting Point

This directory was copied from `/Users/rishi/Projects/vow-metrics` with only
the reusable project files:

- `site/`
- `scripts/`
- `.gitignore`
- `AGENTS.md`
- `CLAUDE.md`

The copy intentionally excludes:

- `.git/`
- `data/private/`
- generated private analysis JSON
- local `.DS_Store` files
- Python `__pycache__/` files

## Non-Goals For The First Generic Pass

- Do not build a full native app.
- Do not sync directly from iCloud.
- Do not send private messages to hosted services.
- Do not implement authentication or hosting dashboards.
- Do not preserve the original couple-specific story content.

## Phase 1: Remove Personal Content

Files to audit:

- `site/index.html`
- `site/data.js`
- `site/app.js`
- `site/styles.css`
- `scripts/analyze-messages/imessage_analyzer.py`
- `scripts/analyze-messages/test_imessage_analyzer.py`
- `AGENTS.md`
- `CLAUDE.md`

Required changes:

- Replace original personal labels with generic labels such as `Person A + Person B`.
- Replace personal snippets with fictional sample snippets.
- Replace dates and counts with sample/demo values unless generated from a
  local user dataset.
- Replace relationship-specific terms with configurable example topics.
- Keep `Textual Chemistry` as the product/project name.
- Make `site/data.js` clearly sample data, not real data.

Acceptance criteria:

- `rg -n "<original-name>|<private-place>|<private-phrase>" .`
  returns no real personal references outside documentation explaining removed
  examples.
- Opening `site/index.html` shows a complete demo site using sample data.
- Tests and syntax checks pass.

## Phase 2: Create A User-Owned Configuration Layer

Add a local config file pattern:

```text
config/
  sample.analysis.json
  analysis.local.json       # ignored
```

Suggested config fields:

```json
{
  "chatId": 34,
  "personA": "Me",
  "personB": "Partner",
  "relationshipStart": "2024-01-01",
  "publicTitle": "Textual Chemistry",
  "topics": {
    "affection": ["love", "cutie", "babe"],
    "travel": ["flight", "airport", "trip"],
    "milestones": ["proposal", "wedding", "home"]
  },
  "publish": {
    "includeSnippets": false,
    "maxSnippetLength": 180
  }
}
```

Required changes:

- Teach the analyzer to load optional config.
- Stop hardcoding `DEFAULT_CHAT_ID = 34` as the only expected path.
- Let users define sender display names.
- Let users define topics/categories without editing Python source.
- Keep config local by default.

Acceptance criteria:

- Running the analyzer with `--config config/sample.analysis.json` works.
- Running without config still gives a useful error or demo-safe behavior.
- `config/*.local.json` is ignored.

## Phase 3: Add iMessage Setup Instructions

Document a local-only ingestion workflow:

1. Give Terminal full disk access if needed.
2. Copy the macOS Messages database into the project:

   ```sh
   mkdir -p data/private/messages
   cp ~/Library/Messages/chat.db data/private/messages/chat.db
   cp ~/Library/Messages/chat.db-wal data/private/messages/chat.db-wal
   cp ~/Library/Messages/chat.db-shm data/private/messages/chat.db-shm
   ```

3. List chats to find the desired conversation.
4. Run bounded monthly analysis.
5. Generate a publishable static data file.

Add commands:

```sh
python3 scripts/analyze-messages/imessage_analyzer.py --list-chats
python3 scripts/analyze-messages/imessage_analyzer.py --chat-id <id> --aggregate-monthly
python3 scripts/analyze-messages/imessage_analyzer.py --chat-id <id> --topic-snippets
python3 scripts/generate-site-data.py --config config/analysis.local.json
```

Acceptance criteria:

- A new user can follow `README.md` from clone to local demo.
- Instructions clearly separate private local data from public site data.

## Phase 4: Generate Public Site Data

Current issue:

- `site/data.js` is hand-curated and should become generated output.

Target structure:

```text
data/
  private/       # ignored raw and processed private data
  public/        # reviewed publishable JSON
site/
  data.js        # generated from data/public/site-data.json
```

Required changes:

- Add `scripts/generate-site-data.py`.
- Read aggregate/topic outputs from `data/private/processed/`.
- Apply redaction and snippet inclusion rules from config.
- Write `data/public/site-data.json`.
- Optionally write `site/data.js` as a browser-ready wrapper.

Acceptance criteria:

- `site/data.js` can be regenerated.
- Demo data is clearly separable from user-generated data.
- No raw message dump is written to `site/`.

## Phase 5: Make The Site A Reusable Template

Site changes:

- Add empty/loading states for missing modules.
- Show configurable title/subtitle.
- Support generic topic names.
- Use neutral copy: no wedding assumption by default.
- Keep the current static no-build workflow for easy GitHub Pages publishing.
- Add optional theme variables for color and typography.

Acceptance criteria:

- Demo site works by opening `site/index.html` or serving `site/`.
- Generated user site works with the same files.
- No build step is required for the first version.

## Phase 6: Documentation And Agent Guidance

Create or rewrite:

- `README.md`
- `AGENTS.md`
- `docs/PRIVACY_MODEL.md`
- `docs/IMESSAGE_SETUP.md`
- `docs/PUBLISHING.md`

`AGENTS.md` should tell future agents:

- This is a generic starter/template, not a personal project.
- Never commit `data/private/` or `config/*.local.json`.
- Keep sample data fictional.
- Keep user-specific names and snippets out of tracked files unless explicitly
  requested.
- Prefer local processing.
- Add tests before changing analyzer behavior.
- Verify with:

  ```sh
  python3 -m unittest scripts/analyze-messages/test_imessage_analyzer.py
  python3 -m py_compile scripts/analyze-messages/imessage_analyzer.py scripts/analyze-messages/test_imessage_analyzer.py
  node --check site/app.js
  node --check site/data.js
  ```

Acceptance criteria:

- A future agent can read `AGENTS.md` and safely continue the genericization.
- A human user can read `README.md` and run the starter locally.

## Phase 7: Publish The Generic Starter

Recommended repository name:

```text
textual-chemistry-starter
```

Publishing steps:

1. Initialize a fresh Git repo in this directory.
2. Confirm ignored files:

   ```sh
   git status --ignored --short
   ```

3. Commit only generic files.
4. Create a public GitHub repo.
5. Enable GitHub Pages from a `gh-pages` branch or `/docs`.

Acceptance criteria:

- Public repo has no personal data.
- Public Pages demo uses fictional sample data.
- Setup docs explain how a user can generate their own local site.

## Suggested Next Session Order

1. Rewrite `AGENTS.md` for the generic starter.
2. Add `README.md`, `docs/PRIVACY_MODEL.md`, and `docs/IMESSAGE_SETUP.md`.
3. Replace `site/data.js` with fictional sample data.
4. Update site copy to remove personal names and relationship specifics.
5. Add config loading to the analyzer.
6. Add `--list-chats`.
7. Add generated public site data workflow.
8. Run verification.
9. Initialize and publish the generic repository.
