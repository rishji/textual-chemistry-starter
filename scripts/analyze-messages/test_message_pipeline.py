import datetime as dt
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_config
import imessage_analyzer as analyzer
from message_model import NormalizedMessage, sort_messages, source_breakdown


class MessageModelTests(unittest.TestCase):
    def test_sort_messages_orders_by_timestamp_then_source_id(self):
        later = NormalizedMessage(
            "whatsapp_txt",
            "b",
            dt.datetime(2024, 1, 2, 9),
            "personB",
            "Partner",
            "hi",
            False,
            "Partner",
        )
        earlier = NormalizedMessage(
            "imessage",
            "a",
            dt.datetime(2024, 1, 1, 9),
            "personA",
            "Me",
            "hello",
            False,
            None,
        )

        self.assertEqual(sort_messages([later, earlier]), [earlier, later])

    def test_source_breakdown_counts_by_source(self):
        messages = [
            NormalizedMessage("imessage", "1", dt.datetime(2024, 1, 1), "personA", "Me", "a", False, None),
            NormalizedMessage(
                "whatsapp_txt",
                "2",
                dt.datetime(2024, 1, 1),
                "personB",
                "Partner",
                "b",
                False,
                "Partner",
            ),
        ]

        self.assertEqual(source_breakdown(messages), {"imessage": 1, "whatsapp_txt": 1})

    def test_summarize_metadata_uses_normalized_messages_and_source_breakdown(self):
        messages = [
            NormalizedMessage(
                "imessage",
                "1",
                dt.datetime(2024, 1, 1, 8),
                "personA",
                "Me",
                "love you",
                False,
                None,
            ),
            NormalizedMessage(
                "whatsapp_txt",
                "2",
                dt.datetime(2024, 1, 2, 9),
                "personB",
                "Partner",
                "safe flight lol",
                False,
                "Partner",
            ),
        ]

        summary = analyzer.summarize_metadata(messages)

        self.assertEqual(summary["messageCount"], 2)
        self.assertEqual(summary["senderBreakdown"], {"Me": 1, "Partner": 1})
        self.assertEqual(summary["sourceBreakdown"], {"imessage": 1, "whatsapp_txt": 1})

    def test_configured_terms_and_categories_are_counted(self):
        messages = [
            NormalizedMessage(
                "imessage",
                "1",
                dt.datetime(2024, 1, 1, 8),
                "personA",
                "Me",
                "love you cutie",
                False,
                None,
            ),
            NormalizedMessage(
                "whatsapp_txt",
                "2",
                dt.datetime(2024, 1, 2, 9),
                "personB",
                "Partner",
                "safe flight lol",
                False,
                "Partner",
            ),
        ]
        terms = {"cutie": ["cutie"], "love": ["love you"]}
        categories = {"affection": ["love you"], "travel": ["flight"], "humor": ["lol"]}

        summary = analyzer.summarize_topic_snippets(
            messages,
            terms_of_endearment=terms,
            conversation_categories=categories,
        )

        self.assertEqual(summary["termsOfEndearment"]["cutie"]["total"], 1)
        self.assertEqual(summary["categories"]["travel"]["total"], 1)
        self.assertEqual(summary["categories"]["humor"]["total"], 1)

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
                    analysis_config.SourceConfig(
                        "whatsapp_txt",
                        whatsapp_path,
                        timezone="America/Los_Angeles",
                    ),
                ],
                terms_of_endearment={},
                conversation_categories={},
                publish={},
            )

            original = analyzer.load_imessage_source
            analyzer.load_imessage_source = lambda source, loaded_config: [
                NormalizedMessage(
                    "imessage",
                    "1",
                    dt.datetime(2024, 1, 1, 9),
                    "personA",
                    "Me",
                    "imessage",
                    False,
                    None,
                )
            ]
            try:
                messages = analyzer.load_messages_from_config(cfg)
            finally:
                analyzer.load_imessage_source = original

        self.assertEqual([message.text for message in messages], ["imessage", "whatsapp"])


if __name__ == "__main__":
    unittest.main()
