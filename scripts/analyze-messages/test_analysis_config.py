import json
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_config as config


class AnalysisConfigTests(unittest.TestCase):
    def test_load_config_resolves_source_paths_relative_to_project_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "config" / "analysis.local.json"
            path.parent.mkdir()
            path.write_text(
                json.dumps(
                    {
                        "people": {
                            "personA": {"displayName": "Me", "aliases": ["Me", "R"]},
                            "personB": {"displayName": "Partner", "aliases": ["Partner", "E"]},
                        },
                        "sources": [
                            {"type": "imessage", "chatId": 12, "dbPath": "data/private/messages/chat.db"},
                            {
                                "type": "whatsapp_txt",
                                "path": "data/private/whatsapp/chat.txt",
                                "timezone": "America/Los_Angeles",
                            },
                        ],
                    }
                ),
                encoding="utf-8",
            )

            loaded = config.load_analysis_config(path, project_root=root)

        self.assertEqual(loaded.people["personA"].display_name, "Me")
        self.assertEqual(loaded.sources[0].path, root / "data/private/messages/chat.db")
        self.assertEqual(loaded.sources[0].chat_id, 12)
        self.assertEqual(loaded.sources[1].path, root / "data/private/whatsapp/chat.txt")
        self.assertEqual(loaded.sources[1].timezone, "America/Los_Angeles")

    def test_alias_matching_is_case_insensitive_and_preserves_unknown(self):
        people = {
            "personA": config.PersonConfig("Me", ["Me", "Sender A"]),
            "personB": config.PersonConfig("Partner", ["Partner", "Sender B"]),
        }
        resolver = config.SenderResolver(people)

        self.assertEqual(resolver.resolve("sender b"), ("personB", "Partner"))
        self.assertEqual(resolver.resolve("Unknown Name"), ("unknown", "Unknown Name"))


if __name__ == "__main__":
    unittest.main()
