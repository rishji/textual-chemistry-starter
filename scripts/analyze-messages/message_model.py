from __future__ import annotations

import collections
import datetime as dt
from dataclasses import dataclass


@dataclass(frozen=True)
class NormalizedMessage:
    source: str
    source_id: str
    timestamp: dt.datetime
    sender_key: str
    sender_display: str
    text: str
    has_attachments: bool
    raw_sender: str | None


def sort_messages(messages: list[NormalizedMessage]) -> list[NormalizedMessage]:
    return sorted(messages, key=lambda message: (message.timestamp, message.source, message.source_id))


def source_breakdown(messages: list[NormalizedMessage]) -> dict[str, int]:
    return dict(collections.Counter(message.source for message in messages))
