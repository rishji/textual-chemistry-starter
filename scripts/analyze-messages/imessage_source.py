from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Callable

from message_model import NormalizedMessage


def connect(db_path: Path) -> sqlite3.Connection:
    uri = f"file:{db_path}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def iter_messages(
    conn: sqlite3.Connection,
    chat_id: int,
    start_day: str | None,
    end_day: str | None,
) -> list[sqlite3.Row]:
    where = ["cmj.chat_id = ?"]
    params: list[Any] = [chat_id]
    if start_day:
        where.append("datetime(m.date / 1000000000 + 978307200, 'unixepoch', 'localtime') >= ?")
        params.append(start_day)
    if end_day:
        where.append("datetime(m.date / 1000000000 + 978307200, 'unixepoch', 'localtime') < ?")
        params.append(end_day)

    query = f"""
        select
          m.rowid,
          m.date,
          m.is_from_me,
          m.text,
          m.attributedBody,
          m.cache_has_attachments,
          m.associated_message_type,
          m.associated_message_emoji
        from chat_message_join cmj
        join message m on m.rowid = cmj.message_id
        where {" and ".join(where)}
        order by m.date
    """
    return list(conn.execute(query, params))


def rows_to_normalized(
    rows: list[Any],
    chat_id: int,
    person_a: str,
    person_b: str,
    timestamp_converter: Callable[[int], object],
    text_getter: Callable[[Any], str],
) -> list[NormalizedMessage]:
    messages: list[NormalizedMessage] = []
    for row in rows:
        is_from_me = bool(row["is_from_me"])
        sender_key = "personA" if is_from_me else "personB"
        sender_display = person_a if is_from_me else person_b
        messages.append(
            NormalizedMessage(
                source="imessage",
                source_id=f"chat-{chat_id}:message-{row['rowid']}",
                timestamp=timestamp_converter(row["date"]),  # type: ignore[arg-type]
                sender_key=sender_key,
                sender_display=sender_display,
                text=text_getter(row),
                has_attachments=bool(row["cache_has_attachments"]),
                raw_sender=None,
            )
        )
    return messages
