# iMessage Setup

This guide is for local analysis only. Do not commit copied iMessage database
files.

## Grant Terminal Full Disk Access

macOS protects Messages data. Give your terminal app Full Disk Access:

1. Open System Settings.
2. Go to Privacy & Security.
3. Open Full Disk Access.
4. Enable the terminal app you use for this project.
5. Restart the terminal app.

## Copy The Database Locally

Create a private working directory:

```sh
mkdir -p data/private/messages
```

Copy these files from `~/Library/Messages/` into `data/private/messages/`:

- `chat.db`
- `chat.db-wal`
- `chat.db-shm`

Do not edit the live Messages database directly. Analyze the copied files.

## Locate The Right Chat

Use local inspection commands against the copied database to identify the chat
ID you want to analyze. Keep any output containing contacts or message text
private.

Once identified, put the chat ID in `config/analysis.local.json`.

## Safe Local Commands

Examples:

```sh
python3 scripts/analyze-messages/imessage_analyzer.py --month 2025-07
python3 scripts/analyze-messages/imessage_analyzer.py --month 2025-07 --include-text
python3 scripts/analyze-messages/imessage_analyzer.py --aggregate-monthly
python3 scripts/analyze-messages/imessage_analyzer.py --topic-snippets
```

Outputs with message text or derived snippets should stay under
`data/private/processed/` until reviewed.
