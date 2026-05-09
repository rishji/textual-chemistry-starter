import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_config as config
import whatsapp_source


class WhatsAppSourceTests(unittest.TestCase):
    def resolver(self):
        return config.SenderResolver(
            {
                "personA": config.PersonConfig("Me", ["Me", "Sender A"]),
                "personB": config.PersonConfig("Partner", ["Partner", "Sender B"]),
            }
        )

    def parse_text(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "chat.txt"
            path.write_text(text, encoding="utf-8")
            return whatsapp_source.load_whatsapp_txt(
                path, self.resolver(), timezone_name="America/Los_Angeles"
            )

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


if __name__ == "__main__":
    unittest.main()
