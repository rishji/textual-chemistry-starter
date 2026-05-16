from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

from analysis_config import SenderResolver
from message_model import NormalizedMessage


DASH_RE = re.compile(
    r"^(?P<date>\d{1,2}/\d{1,2}/\d{2,4}), (?P<time>\d{1,2}:\d{2}(?::\d{2})?\s*[AP]M) - (?P<body>.*)$"
)
BRACKET_RE = re.compile(
    r"^\[(?P<date>\d{1,2}/\d{1,2}/\d{2,4}), (?P<time>\d{1,2}:\d{2}(?::\d{2})?\s*[AP]M)\] (?P<body>.*)$"
)
SYSTEM_MESSAGES = (
    "messages and calls are end-to-end encrypted",
    "created group",
    "added ",
    "left",
    "changed the subject",
    "changed this group's icon",
)
MEDIA_MARKERS = ("<media omitted>", "image omitted", "video omitted", "audio omitted", "sticker omitted")


def load_whatsapp_txt(
    path: Path,
    sender_resolver: SenderResolver,
    timezone_name: str | None = None,
) -> list[NormalizedMessage]:
    del timezone_name
    messages: list[NormalizedMessage] = []
    current: dict[str, object] | None = None

    for line in path.read_text(encoding="utf-8").splitlines():
        parsed = parse_message_start(line)
        if parsed:
            if current:
                append_message(messages, current, sender_resolver, path)
            timestamp, body = parsed
            current = {"timestamp": timestamp, "body": body}
            continue
        if current:
            current["body"] = f"{current['body']}\n{line}"

    if current:
        append_message(messages, current, sender_resolver, path)
    return messages


def parse_message_start(line: str) -> tuple[dt.datetime, str] | None:
    match = DASH_RE.match(line) or BRACKET_RE.match(line)
    if not match:
        return None
    timestamp = parse_timestamp(match.group("date"), match.group("time"))
    return timestamp, match.group("body")


def parse_timestamp(date_value: str, time_value: str) -> dt.datetime:
    for fmt in ("%m/%d/%y %I:%M %p", "%m/%d/%Y %I:%M %p", "%m/%d/%y %I:%M:%S %p", "%m/%d/%Y %I:%M:%S %p"):
        try:
            return dt.datetime.strptime(f"{date_value} {time_value}", fmt)
        except ValueError:
            continue
    raise ValueError(f"Unsupported WhatsApp timestamp: {date_value} {time_value}")


def append_message(
    messages: list[NormalizedMessage],
    current: dict[str, object],
    sender_resolver: SenderResolver,
    path: Path,
) -> None:
    body = str(current["body"])
    if ":" not in body:
        if is_system_message(body):
            return
        raw_sender = None
        text = body.strip()
    else:
        raw_sender, text = body.split(":", 1)
        raw_sender = raw_sender.strip()
        text = text.strip()

    if not text and not raw_sender:
        return
    sender_key, sender_display = sender_resolver.resolve(raw_sender)
    source_id = f"{path.name}:{len(messages) + 1}"
    messages.append(
        NormalizedMessage(
            source="whatsapp_txt",
            source_id=source_id,
            timestamp=current["timestamp"],  # type: ignore[arg-type]
            sender_key=sender_key,
            sender_display=sender_display,
            text=text,
            has_attachments=is_media_placeholder(text),
            raw_sender=raw_sender,
        )
    )


def is_system_message(text: str) -> bool:
    lowered = text.strip().lower()
    return any(marker in lowered for marker in SYSTEM_MESSAGES)


def is_media_placeholder(text: str) -> bool:
    lowered = text.strip().lower()
    return any(marker in lowered for marker in MEDIA_MARKERS)
