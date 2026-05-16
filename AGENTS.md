# AGENTS.md

Guidance for AI agents working in this repository.

## Project Goal

Textual Chemistry Starter is a local-first template for turning private chat
exports into a reviewed, publishable relationship or conversation analytics
site.

The repository should be safe to publish publicly. Tracked files must contain
only generic code, fictional sample content, documentation, and test fixtures.
Private exports, local configs, draft analysis outputs, and unreviewed snippets
must stay off the public path.

## Privacy Boundary

- Treat `data/private/` as local-only working storage.
- Never commit raw chat exports, copied iMessage databases, WhatsApp exports,
  attachments, or private processed JSON.
- Keep public/shareable data separate from raw inputs.
- Use fictional sample data in tracked site files and tests.
- Do not send message text, contacts, attachments, or derived private datasets
  to external services without explicit approval for the exact data and purpose.
- Review every snippet before it appears in publishable site data.

## Repository Shape

```text
AGENTS.md
README.md
config/
  sample.analysis.json
data/
  private/                 # ignored local inputs and generated private outputs
  public/                  # reviewed public outputs, when explicitly promoted
docs/
preview/                   # safe sample preview surface
scripts/
  analyze-messages/        # local iMessage and WhatsApp analysis tools
site/                      # static public/demo site
```

## Configuration

- Keep local config in `config/*.local.json`.
- Do not commit `config/*.local.json`.
- Use `config/sample.analysis.json` and docs as the public examples.
- Local config may include aliases, local file paths, chat IDs, topic keywords,
  and publishing preferences.
- When helping a fresh clone, use `docs/AGENT_CONFIGURATION_GUIDE.md` to
  interview the user and create `config/analysis.local.json`.

## Data Handling

- `data/private/` may contain copied `chat.db`, `chat.db-wal`, `chat.db-shm`,
  WhatsApp `.txt` exports, attachments, and generated private analysis.
- `data/public/draft-site-data.json` should be treated as private until reviewed.
- `data/public/site-data.json` should contain only approved aggregate data and
  explicitly reviewed snippets.
- `site/data.js` should remain fictional sample/demo data unless replacing it
  with approved public output.

## Local Analysis Commands

```sh
python3 scripts/analyze-messages/imessage_analyzer.py --month 2025-07
python3 scripts/analyze-messages/imessage_analyzer.py --month 2025-07 --include-text
python3 scripts/analyze-messages/imessage_analyzer.py --aggregate-monthly
python3 scripts/analyze-messages/imessage_analyzer.py --topic-snippets
```

Generated private outputs should stay under `data/private/processed/`.

## Fresh Clone Agent Flow

When a user opens a fresh clone in Claude, Codex, or another coding agent, assume
there is no private data in the repo yet.

1. Read `AGENTS.md`, `README.md`, `config/sample.analysis.json`, and
   `docs/AGENT_CONFIGURATION_GUIDE.md`.
2. Show the sample site or preview first so the user understands the output:

   ```sh
   python3 -m http.server 5179 --directory site
   python3 -m http.server 5180 --directory .
   ```

3. Guide the user through configuration one question at a time. Do not ask for
   raw message text or pasted exports.
4. Help the user place private files under `data/private/`.
5. Write `config/analysis.local.json` only after the user confirms the answers.
6. Run local analysis commands against private local files.
7. Run `python3 scripts/export-site-data.py --write-site` to populate the local site.
8. Serve `site/` on port 5179 so the user can review their real data in the browser.
9. Treat generated outputs as private until the user reviews and approves them.
10. Keep snippets disabled unless the user explicitly enables reviewed snippets.

## Verification

Use focused checks after relevant changes:

```sh
python3 -m unittest discover scripts/analyze-messages -p 'test*.py'
python3 -m py_compile scripts/analyze-messages/*.py
node --check site/app.js
node --check site/data.sample.js
node --check preview/preview-app.js
node --check preview/sample-data.js
```

For the static site, a simple local server is enough:

```sh
python3 -m http.server 5179 --directory site
```

## Agent Workflow

- Follow the workspace policy in `/Users/rishi/Projects/AGENTS.md` when present.
- Prefer targeted reads of `scripts/`, `site/`, `preview/`, and docs.
- Avoid opening `data/private/` unless the exact task needs it.
- Before writing changes, show the proposed changes and wait for confirmation.
- Keep edits scoped and list modified files after edits.
- When changing analyzer behavior, add or update tests first.
- When changing public content, distinguish aggregate facts from manually
  reviewed editorial snippets.

## Public Release Rule

Before publishing or initializing a public repo, search tracked files for
personal names, private snippets, and project-specific relationship details.
Only publish after the remaining tracked content is generic, fictional, or
explicitly approved for public release.
