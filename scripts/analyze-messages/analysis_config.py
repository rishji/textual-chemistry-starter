from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class PersonConfig:
    display_name: str
    aliases: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class SourceConfig:
    source_type: str
    path: Path
    chat_id: int | None = None
    timezone: str | None = None


@dataclass(frozen=True)
class AnalysisConfig:
    people: dict[str, PersonConfig]
    sources: list[SourceConfig]
    terms_of_endearment: dict[str, list[str]] = field(default_factory=dict)
    conversation_categories: dict[str, list[str]] = field(default_factory=dict)
    publish: dict[str, Any] = field(default_factory=dict)
    relationship_start: str | None = None
    public_title: str = "Textual Chemistry"


class SenderResolver:
    def __init__(self, people: dict[str, PersonConfig]) -> None:
        self.people = people
        self.aliases: dict[str, tuple[str, str]] = {}
        for key, person in people.items():
            names = [person.display_name, *person.aliases]
            for name in names:
                normalized = normalize_alias(name)
                if normalized:
                    self.aliases[normalized] = (key, person.display_name)

    def resolve(self, raw_sender: str | None) -> tuple[str, str]:
        if raw_sender is None:
            return "unknown", "Unknown"
        normalized = normalize_alias(raw_sender)
        return self.aliases.get(normalized, ("unknown", raw_sender.strip() or "Unknown"))


def normalize_alias(value: str) -> str:
    return " ".join(value.strip().lower().split())


def load_analysis_config(path: Path, project_root: Path) -> AnalysisConfig:
    payload = json.loads(path.read_text(encoding="utf-8"))
    people = {
        key: PersonConfig(
            display_name=value.get("displayName", key),
            aliases=list(value.get("aliases", [])),
        )
        for key, value in payload.get("people", {}).items()
    }
    sources = [parse_source(source, project_root) for source in payload.get("sources", [])]
    terms_config = payload.get("termsOfEndearment", {})
    terms = terms_config.get("terms", {}) if terms_config.get("enabled", True) else {}
    return AnalysisConfig(
        people=people,
        sources=sources,
        terms_of_endearment={key: list(values) for key, values in terms.items()},
        conversation_categories={
            key: list(values) for key, values in payload.get("conversationCategories", {}).items()
        },
        publish=dict(payload.get("publish", {})),
        relationship_start=payload.get("relationshipStart"),
        public_title=payload.get("publicTitle", "Textual Chemistry"),
    )


def parse_source(source: dict[str, Any], project_root: Path) -> SourceConfig:
    source_type = source["type"]
    raw_path = source.get("dbPath") if source_type == "imessage" else source.get("path")
    if raw_path is None:
        raise ValueError(f"Source {source_type} is missing a path")
    path = Path(raw_path)
    if not path.is_absolute():
        path = project_root / path
    return SourceConfig(
        source_type=source_type,
        path=path,
        chat_id=source.get("chatId"),
        timezone=source.get("timezone"),
    )
