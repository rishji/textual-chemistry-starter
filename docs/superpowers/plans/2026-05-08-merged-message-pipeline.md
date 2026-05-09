# Merged Message Pipeline Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a config-driven local message pipeline that imports iMessage `chat.db` and WhatsApp exported `.txt` chats into one normalized timeline for shared analytics.

**Architecture:** Keep `imessage_analyzer.py` as the CLI entry point while adding focused modules for config, normalized messages, iMessage source loading, and WhatsApp text parsing. Convert analytics functions to accept `NormalizedMessage` objects, then retain direct iMessage CLI compatibility through adapter wrappers.

**Tech Stack:** Python standard library (`argparse`, `dataclasses`, `datetime`, `json`, `pathlib`, `re`, `sqlite3`, `unittest`), static site checks with Node syntax validation.

---

## Files

- Create `scripts/analyze-messages/message_model.py`: normalized message dataclass, sorting, source diagnostics.
- Create `scripts/analyze-messages/analysis_config.py`: config loading, relative path resolution, aliases, source definitions, default topics/categories.
- Create `scripts/analyze-messages/whatsapp_source.py`: WhatsApp exported `.txt` parser.
- Create `scripts/analyze-messages/imessage_source.py`: iMessage `chat.db` adapter.
- Modify `scripts/analyze-messages/imessage_analyzer.py`: consume normalized messages for config-driven runs, preserve legacy direct iMessage flags.
- Modify `scripts/analyze-messages/test_imessage_analyzer.py`: update existing tests to generic senders and normalized analytics.
- Create `scripts/analyze-messages/test_analysis_config.py`: config tests.
- Create `scripts/analyze-messages/test_whatsapp_source.py`: WhatsApp parser tests.
- Create `scripts/analyze-messages/test_message_pipeline.py`: merged-source analytics tests.
- Create `config/sample.analysis.json`: human-editable sample config.
- Modify `.gitignore`: ignore `config/*.local.json`.
- Create `docs/CONFIG_ASSISTANT_PROMPT.md`: LLM setup prompt for producing `analysis.local.json`.

## Task 1: Config And Alias Model

**Files:**
- Create: `scripts/analyze-messages/analysis_config.py`
- Create: `scripts/analyze-messages/test_analysis_config.py`
- Create: `config/sample.analysis.json`
- Modify: `.gitignore`

- [ ] **Step 1: Write failing config tests**

Add tests covering relative path resolution, source loading, alias matching, and unknown sender behavior:

```python
import json
import tempfile
import unittest
from pathlib import Path

import analysis_config as config


class AnalysisConfigTests(unittest.TestCase):
    def test_load_config_resolves_source_paths_relative_to_project_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "config" / "analysis.local.json"
            path.parent.mkdir()
            path.write_text(json.dumps({
                "people": {
                    "personA": {"displayName": "Me", "aliases": ["Me", "R"]},
                    "personB": {"displayName": "Partner", "aliases": ["Partner", "E"]}
                },
                "sources": [
                    {"type": "imessage", "chatId": 12, "dbPath": "data/private/messages/chat.db"},
                    {"type": "whatsapp_txt", "path": "data/private/whatsapp/chat.txt", "timezone": "America/Los_Angeles"}
                ]
            }), encoding="utf-8")

            loaded = config.load_analysis_config(path, project_root=root)

        self.assertEqual(loaded.people["personA"].display_name, "Me")
        self.assertEqual(loaded.sources[0].path, root / "data/private/messages/chat.db")
        self.assertEqual(loaded.sources[1].path, root / "data/private/whatsapp/chat.txt")

    def test_alias_matching_is_case_insensitive_and_preserves_unknown(self):
        people = {
            "personA": config.PersonConfig("Me", ["Me", "Sender A"]),
            "personB": config.PersonConfig("Partner", ["Partner", "Sender B"]),
        }
        resolver = config.SenderResolver(people)

        self.assertEqual(resolver.resolve("sender b"), ("personB", "Partner"))
        self.assertEqual(resolver.resolve("Unknown Name"), ("unknown", "Unknown Name"))
```

- [ ] **Step 2: Run tests and verify failure**

Run:

```sh
python3 -m unittest scripts/analyze-messages/test_analysis_config.py
```

Expected: fails because `analysis_config` does not exist.

- [ ] **Step 3: Implement config module and sample config**

Implement dataclasses for `PersonConfig`, `SourceConfig`, `AnalysisConfig`, `SenderResolver`, and `load_analysis_config(path, project_root)`. Add `config/sample.analysis.json` using generic people and sample sources. Add `config/*.local.json` to `.gitignore`.

- [ ] **Step 4: Run tests and verify pass**

Run:

```sh
python3 -m unittest scripts/analyze-messages/test_analysis_config.py
```

Expected: passes with 2 tests.

## Task 2: Normalized Message Model

**Files:**
- Create: `scripts/analyze-messages/message_model.py`
- Create: `scripts/analyze-messages/test_message_pipeline.py`

- [ ] **Step 1: Write failing normalized model tests**

Add tests for chronological sorting and source breakdown:

```python
import datetime as dt
import unittest

from message_model import NormalizedMessage, sort_messages, source_breakdown


class MessageModelTests(unittest.TestCase):
    def test_sort_messages_orders_by_timestamp_then_source_id(self):
        later = NormalizedMessage("whatsapp_txt", "b", dt.datetime(2024, 1, 2, 9), "personB", "Partner", "hi", False, "Partner")
        earlier = NormalizedMessage("imessage", "a", dt.datetime(2024, 1, 1, 9), "personA", "Me", "hello", False, None)

        self.assertEqual(sort_messages([later, earlier]), [earlier, later])

    def test_source_breakdown_counts_by_source(self):
        messages = [
            NormalizedMessage("imessage", "1", dt.datetime(2024, 1, 1), "personA", "Me", "a", False, None),
            NormalizedMessage("whatsapp_txt", "2", dt.datetime(2024, 1, 1), "personB", "Partner", "b", False, "Partner"),
        ]

        self.assertEqual(source_breakdown(messages), {"imessage": 1, "whatsapp_txt": 1})
```

- [ ] **Step 2: Run tests and verify failure**

Run:

```sh
python3 -m unittest scripts/analyze-messages/test_message_pipeline.py
```

Expected: fails because `message_model` does not exist.

- [ ] **Step 3: Implement message model**

Create frozen `NormalizedMessage` dataclass plus `sort_messages(messages)` and `source_breakdown(messages)` helpers.

- [ ] **Step 4: Run tests and verify pass**

Run:

```sh
python3 -m unittest scripts/analyze-messages/test_message_pipeline.py
```

Expected: passes with 2 tests.

## Task 3: WhatsApp Text Parser

**Files:**
- Create: `scripts/analyze-messages/whatsapp_source.py`
- Create: `scripts/analyze-messages/test_whatsapp_source.py`

- [ ] **Step 1: Write failing WhatsApp parser tests**

Add tests for common timestamp formats, multiline messages, media placeholders, and system line skipping:

```python
import tempfile
import unittest
from pathlib import Path

import analysis_config as config
import whatsapp_source


class WhatsAppSourceTests(unittest.TestCase):
    def resolver(self):
        return config.SenderResolver({
            "personA": config.PersonConfig("Me", ["Me", "Sender A"]),
            "personB": config.PersonConfig("Partner", ["Partner", "Sender B"]),
        })

    def parse_text(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "chat.txt"
            path.write_text(text, encoding="utf-8")
            return whatsapp_source.load_whatsapp_txt(path, self.resolver(), timezone_name="America/Los_Angeles")

    def test_parses_dash_export_format(self):
        messages = self.parse_text("12/31/24, 10:45 PM - Sender B: hello there\n")

        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0].sender_key, "personB")
        self.assertEqual(messages[0].text, "hello there")

    def test_parses_bracket_export_format_with_seconds_and_multiline(self):
        messages = self.parse_text("[12/31/24, 10:45:03 PM] Sender A: first line\nsecond line\n")

        self.assertEqual(messages[0].sender_key, "personA")
        self.assertEqual(messages[0].text, "first line\nsecond line")

    def test_marks_media_placeholders_as_attachments(self):
        messages = self.parse_text("12/31/24, 10:45 PM - Sender B: <Media omitted>\n")

        self.assertTrue(messages[0].has_attachments)

    def test_skips_system_messages_without_sender(self):
        messages = self.parse_text("12/31/24, 10:45 PM - Messages and calls are end-to-end encrypted.\n")

        self.assertEqual(messages, [])
```

- [ ] **Step 2: Run tests and verify failure**

Run:

```sh
python3 -m unittest scripts/analyze-messages/test_whatsapp_source.py
```

Expected: fails because `whatsapp_source` does not exist.

- [ ] **Step 3: Implement WhatsApp parser**

Implement regex-based parsing for dash and bracket formats, datetime parsing for 2-digit and 4-digit years, continuation-line accumulation, alias resolution, and media placeholder detection.

- [ ] **Step 4: Run tests and verify pass**

Run:

```sh
python3 -m unittest scripts/analyze-messages/test_whatsapp_source.py
```

Expected: passes with 4 tests.

## Task 4: iMessage Source Adapter

**Files:**
- Create: `scripts/analyze-messages/imessage_source.py`
- Modify: `scripts/analyze-messages/test_imessage_analyzer.py`

- [ ] **Step 1: Write failing iMessage adapter test**

Add a test using fake row objects to prove `is_from_me` maps to configured people and Apple timestamps become normalized timestamps:

```python
def test_imessage_rows_convert_to_normalized_messages(self):
    class FakeRow(dict):
        def __getitem__(self, key):
            return dict.__getitem__(self, key)

    rows = [
        FakeRow({"rowid": 1, "date": 725846400000000000, "is_from_me": 1, "text": "hello", "attributedBody": None, "cache_has_attachments": 0}),
        FakeRow({"rowid": 2, "date": 725846401000000000, "is_from_me": 0, "text": "hi", "attributedBody": None, "cache_has_attachments": 1}),
    ]

    messages = analyzer.imessage_rows_to_normalized(rows, chat_id=34, person_a="Me", person_b="Partner")

    self.assertEqual(messages[0].sender_key, "personA")
    self.assertEqual(messages[0].sender_display, "Me")
    self.assertEqual(messages[1].sender_key, "personB")
    self.assertTrue(messages[1].has_attachments)
```

- [ ] **Step 2: Run test and verify failure**

Run:

```sh
python3 -m unittest scripts/analyze-messages/test_imessage_analyzer.py
```

Expected: fails because `imessage_rows_to_normalized` does not exist.

- [ ] **Step 3: Implement iMessage source adapter**

Move or wrap `connect`, `iter_messages`, Apple timestamp conversion, attributed-body cleaning, and row conversion in `imessage_source.py`. Re-export or call through `imessage_analyzer.imessage_rows_to_normalized` for compatibility during transition.

- [ ] **Step 4: Run test and verify pass**

Run:

```sh
python3 -m unittest scripts/analyze-messages/test_imessage_analyzer.py
```

Expected: passes existing tests plus new adapter test.

## Task 5: Config-Driven Merged Analytics

**Files:**
- Modify: `scripts/analyze-messages/imessage_analyzer.py`
- Modify: `scripts/analyze-messages/test_message_pipeline.py`
- Modify: `scripts/analyze-messages/test_imessage_analyzer.py`

- [ ] **Step 1: Write failing mixed analytics tests**

Add tests proving metadata, text summaries, terms of endearment, and categories work over mixed normalized messages with generic senders:

```python
def test_summarize_metadata_uses_normalized_messages_and_source_breakdown(self):
    messages = [
        NormalizedMessage("imessage", "1", dt.datetime(2024, 1, 1, 8), "personA", "Me", "love you", False, None),
        NormalizedMessage("whatsapp_txt", "2", dt.datetime(2024, 1, 2, 9), "personB", "Partner", "safe flight lol", False, "Partner"),
    ]

    summary = analyzer.summarize_metadata(messages)

    self.assertEqual(summary["messageCount"], 2)
    self.assertEqual(summary["senderBreakdown"], {"Me": 1, "Partner": 1})
    self.assertEqual(summary["sourceBreakdown"], {"imessage": 1, "whatsapp_txt": 1})

def test_configured_terms_and_categories_are_counted(self):
    messages = [
        NormalizedMessage("imessage", "1", dt.datetime(2024, 1, 1, 8), "personA", "Me", "love you cutie", False, None),
        NormalizedMessage("whatsapp_txt", "2", dt.datetime(2024, 1, 2, 9), "personB", "Partner", "safe flight lol", False, "Partner"),
    ]
    terms = {"cutie": ["cutie"], "love": ["love you"]}
    categories = {"affection": ["love you"], "travel": ["flight"], "humor": ["lol"]}

    summary = analyzer.summarize_topic_snippets(messages, terms_of_endearment=terms, conversation_categories=categories)

    self.assertEqual(summary["termsOfEndearment"]["cutie"]["total"], 1)
    self.assertEqual(summary["categories"]["travel"]["total"], 1)
    self.assertEqual(summary["categories"]["humor"]["total"], 1)
```

- [ ] **Step 2: Run tests and verify failure**

Run:

```sh
python3 -m unittest scripts/analyze-messages/test_message_pipeline.py scripts/analyze-messages/test_imessage_analyzer.py
```

Expected: fails because analytics still expect SQLite rows and hardcoded senders/categories.

- [ ] **Step 3: Convert analytics to normalized messages**

Update `message_text`, `summarize_metadata`, `summarize_text`, `snippet_object`, and `summarize_topic_snippets` to accept `NormalizedMessage`. Preserve legacy row behavior only through conversion before analytics run.

- [ ] **Step 4: Run tests and verify pass**

Run:

```sh
python3 -m unittest scripts/analyze-messages/test_message_pipeline.py scripts/analyze-messages/test_imessage_analyzer.py
```

Expected: passes.

## Task 6: CLI Source Loading

**Files:**
- Modify: `scripts/analyze-messages/imessage_analyzer.py`
- Modify: `scripts/analyze-messages/test_message_pipeline.py`

- [ ] **Step 1: Write failing source loading test**

Add a test for loading and sorting messages from multiple source configs using temporary WhatsApp data and a monkeypatched iMessage loader:

```python
def test_load_messages_from_config_merges_sources_chronologically(self):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        whatsapp_path = root / "data/private/whatsapp/chat.txt"
        whatsapp_path.parent.mkdir(parents=True)
        whatsapp_path.write_text("1/2/24, 9:00 AM - Partner: whatsapp\n", encoding="utf-8")
        cfg = analysis_config.AnalysisConfig(
            people={
                "personA": analysis_config.PersonConfig("Me", ["Me"]),
                "personB": analysis_config.PersonConfig("Partner", ["Partner"]),
            },
            sources=[
                analysis_config.SourceConfig("imessage", root / "chat.db", chat_id=34),
                analysis_config.SourceConfig("whatsapp_txt", whatsapp_path, timezone="America/Los_Angeles"),
            ],
            terms_of_endearment={},
            conversation_categories={},
            publish={},
        )

        original = analyzer.load_imessage_source
        analyzer.load_imessage_source = lambda source, loaded_config: [
            NormalizedMessage("imessage", "1", dt.datetime(2024, 1, 1, 9), "personA", "Me", "imessage", False, None)
        ]
        try:
            messages = analyzer.load_messages_from_config(cfg)
        finally:
            analyzer.load_imessage_source = original

    self.assertEqual([message.text for message in messages], ["imessage", "whatsapp"])
```

- [ ] **Step 2: Run test and verify failure**

Run:

```sh
python3 -m unittest scripts/analyze-messages/test_message_pipeline.py
```

Expected: fails because `load_messages_from_config` does not exist.

- [ ] **Step 3: Implement config-driven source loading and CLI flag**

Add `--config`. When present, load all sources, merge/sort messages, and run the requested analytics over the merged set. Keep legacy `--db`, `--chat-id`, `--month`, and `--start-day` paths by converting iMessage rows to normalized messages before analysis.

- [ ] **Step 4: Run tests and verify pass**

Run:

```sh
python3 -m unittest scripts/analyze-messages/test_message_pipeline.py scripts/analyze-messages/test_imessage_analyzer.py
```

Expected: passes.

## Task 7: Guided Config Prompt

**Files:**
- Create: `docs/CONFIG_ASSISTANT_PROMPT.md`

- [ ] **Step 1: Draft the prompt**

Create a prompt that asks for person display names, aliases, iMessage chat id, copied database path, WhatsApp export paths, timezone, relationship start date, public title, terms of endearment, conversation categories, custom categories, ambiguous terms, and snippet publishing preference. It must instruct the LLM to output valid JSON for `config/analysis.local.json`.

- [ ] **Step 2: Review for private-data safety**

Check that the prompt asks for paths and labels, not pasted raw chat text. It may ask for keywords and aliases, but should not ask users to paste message exports into an LLM.

## Task 8: Comparison With Prior Project Output

**Files:**
- No source edits expected.

- [ ] **Step 1: Locate comparable prior outputs by filename only**

Run:

```sh
find /Users/rishi/Projects/vow-metrics/data/private/processed -maxdepth 1 -type f
```

Expected: list processed JSON filenames without printing message contents.

- [ ] **Step 2: Run the starter analyzer against equivalent local inputs**

Use the same chat id, date range, and flags as the old output filenames. Write outputs to `data/private/processed/` in this starter project.

- [ ] **Step 3: Compare aggregate-safe fields**

Compare only non-snippet aggregate fields first:

```sh
python3 - <<'PY'
import json
from pathlib import Path

old = json.loads(Path("/Users/rishi/Projects/vow-metrics/data/private/processed/chat-34-aggregate.json").read_text())
new = json.loads(Path("data/private/processed/chat-34-aggregate.json").read_text())
for path in [
    ("totals", "messageCount"),
    ("totals", "activeDays"),
    ("totals", "totalCalendarDays"),
    ("totals", "senderBreakdown"),
]:
    cursor_old = old
    cursor_new = new
    for key in path:
        cursor_old = cursor_old[key]
        cursor_new = cursor_new[key]
    print(".".join(path), cursor_old, cursor_new)
PY
```

Expected: values match for iMessage-only legacy-compatible runs. Merged iMessage + WhatsApp runs should differ by the WhatsApp contribution.

## Task 9: Full Verification

**Files:**
- No source edits expected.

- [ ] **Step 1: Run Python unit tests**

Run:

```sh
python3 -m unittest discover scripts/analyze-messages -p 'test*.py'
```

Expected: all tests pass.

- [ ] **Step 2: Run Python compile check**

Run:

```sh
python3 -m py_compile scripts/analyze-messages/*.py
```

Expected: exit 0.

- [ ] **Step 3: Run site syntax checks**

Run:

```sh
node --check site/app.js
node --check site/data.js
```

Expected: both exit 0.
