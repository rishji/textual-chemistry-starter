import unittest
from pathlib import Path
import sys
import tempfile
import datetime as dt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import imessage_analyzer as analyzer


class CleanupTests(unittest.TestCase):
    def test_tokenize_removes_urls_archive_noise_and_filler(self):
        text = (
            "Cutie https://example.com/path?utm_source=x "
            "kimMessagePartAttributeName rangeVal locationZNS aloved "
            "now also one they some good flight"
        )

        self.assertEqual(analyzer.tokenize(text), ["cutie", "good", "flight"])

    def test_tokenize_normalizes_common_contraction_fragments(self):
        text = "I don know why she didn call but it was okay"

        self.assertEqual(analyzer.tokenize(text), ["know", "why", "call"])

    def test_emoji_tokens_drop_placeholders_and_join_modifiers(self):
        text = "Yay 👏🏽 ️ ❤ ￼ 🎉"

        self.assertEqual(analyzer.emoji_tokens(text), ["👏🏽", "❤", "🎉"])

    def test_aggregate_monthly_summaries_combines_private_outputs(self):
        monthly = [
            {
                "range": {"label": "2024-07"},
                "metadata": {
                    "messageCount": 10,
                    "activeDays": 5,
                    "totalCalendarDays": 5,
                    "senderBreakdown": {"Person A": 4, "Person B": 6},
                },
                "text": {
                    "topWords": [["cutie", 3], ["flight", 2]],
                    "topEmojis": [["👏🏽", 2]],
                },
            },
            {
                "range": {"label": "2024-08"},
                "metadata": {
                    "messageCount": 20,
                    "activeDays": 10,
                    "totalCalendarDays": 12,
                    "senderBreakdown": {"Person A": 9, "Person B": 11},
                },
                "text": {
                    "topWords": [["cutie", 4], ["home", 3]],
                    "topEmojis": [["👏🏽", 1], ["❤", 1]],
                },
            },
        ]

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            for summary in monthly:
                label = summary["range"]["label"]
                analyzer.write_json(tmp_path / f"chat-34-{label}-text.json", summary)

            aggregate = analyzer.aggregate_monthly_summaries(tmp_path, 34)

        self.assertEqual(aggregate["totals"]["messageCount"], 30)
        self.assertEqual(aggregate["totals"]["activeDays"], 15)
        self.assertEqual(aggregate["totals"]["activeDayPct"], 88.2)
        self.assertEqual(aggregate["totals"]["senderBreakdown"], {"Person A": 13, "Person B": 17})
        self.assertEqual(aggregate["topWords"][0], ["cutie", 7])
        self.assertEqual(aggregate["topEmojis"][0], ["👏🏽", 3])

    def test_find_topic_hits_matches_variants_and_phrases(self):
        text = "When did you become my partner, cutie pie? QTPI forever."

        hits = analyzer.find_topic_hits(text)

        self.assertIn("partner_label", hits)
        self.assertIn("cutie_pie", hits)
        self.assertIn("qtpi", hits)

    def test_classify_message_groups_relationship_signals(self):
        text = "baby this ring proposal thing is funny but we need to book the flight"

        categories = analyzer.classify_message(text)

        self.assertEqual(categories, ["affection", "wedding", "travel", "humor", "logistics"])

    def test_find_topic_hits_filters_obvious_non_relationship_uses(self):
        examples = [
            ("I propose we meet at 7 and then call after", "proposal"),
            ("The phone is ringing but I cannot pick up", "ring"),
            ("Their baby is so cute in that photo", "baby"),
            ("A friend's wedding looks fun", "wedding"),
        ]

        for text, topic in examples:
            with self.subTest(topic=topic, text=text):
                self.assertNotIn(topic, analyzer.find_topic_hits(text))

    def test_find_topic_hits_keeps_relationship_uses_after_filtering(self):
        examples = [
            ("Parents meeting will accelerate the timeline to proposal", "proposal"),
            ("Should I bring my ring?", "ring"),
            ("Good night baby", "baby"),
            ("Can I create a wedding WhatsApp group with our parents?", "wedding"),
        ]

        for text, topic in examples:
            with self.subTest(topic=topic, text=text):
                self.assertIn(topic, analyzer.find_topic_hits(text))

    def test_classify_message_filters_wedding_and_affection_false_positives(self):
        text = "I propose we call after a friend's wedding because their baby is crying"

        self.assertEqual(analyzer.classify_message(text), ["logistics"])

    def test_count_term_mentions_counts_phrases_without_double_counting_components(self):
        text = "cutie cutie pie ctp, hb, ctp hb cutiepie"

        self.assertEqual(analyzer.count_term_mentions(text, ["cutie"]), 1)
        self.assertEqual(analyzer.count_term_mentions(text, ["cutie pie", "cutiepie"]), 2)
        self.assertEqual(analyzer.count_term_mentions(text, ["ctp"]), 1)
        self.assertEqual(analyzer.count_term_mentions(text, ["hb"]), 1)
        self.assertEqual(analyzer.count_term_mentions(text, ["ctphb", "ctp hb"]), 1)

    def test_imessage_rows_convert_to_normalized_messages(self):
        class FakeRow(dict):
            def __getitem__(self, key):
                return dict.__getitem__(self, key)

        apple_date = int((dt.datetime(2024, 1, 1, 9).timestamp() - analyzer.APPLE_EPOCH_OFFSET) * 1_000_000_000)
        rows = [
            FakeRow(
                {
                    "rowid": 1,
                    "date": apple_date,
                    "is_from_me": 1,
                    "text": "hello",
                    "attributedBody": None,
                    "cache_has_attachments": 0,
                }
            ),
            FakeRow(
                {
                    "rowid": 2,
                    "date": apple_date + 1_000_000_000,
                    "is_from_me": 0,
                    "text": "hi",
                    "attributedBody": None,
                    "cache_has_attachments": 1,
                }
            ),
        ]

        messages = analyzer.imessage_rows_to_normalized(rows, chat_id=34, person_a="Me", person_b="Partner")

        self.assertEqual(messages[0].sender_key, "personA")
        self.assertEqual(messages[0].sender_display, "Me")
        self.assertEqual(messages[1].sender_key, "personB")
        self.assertTrue(messages[1].has_attachments)


if __name__ == "__main__":
    unittest.main()
