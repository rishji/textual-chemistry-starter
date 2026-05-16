#!/usr/bin/env python3
"""Export analyzed data to a publishable site format.

Reads:
  config/analysis.local.json
  data/private/processed/merged-aggregate.json
  data/private/processed/merged-all-topic-snippets.json

Writes:
  data/public/draft-site-data.json   (always — review before promoting)
  site/data.js                        (only with --write-site)

Usage:
  python3 scripts/export-site-data.py
  python3 scripts/export-site-data.py --write-site
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent


def load_json(path: Path) -> dict:
    if not path.exists():
        print(f"error: missing required file: {path}", file=sys.stderr)
        sys.exit(1)
    return json.loads(path.read_text(encoding="utf-8"))


def format_month_label(ym: str) -> str:
    """'2024-11' -> 'Nov 24'"""
    return dt.datetime.strptime(ym, "%Y-%m").strftime("%b %y")


def source_display(key: str) -> str:
    return {"whatsapp_txt": "WhatsApp", "imessage": "iMessage"}.get(key, key.title())


def build_vow_data(config: dict, aggregate: dict, snippets: dict) -> dict:
    people = config.get("people", {})
    person_names = [v.get("displayName", k) for k, v in people.items()]
    label = " + ".join(person_names) if person_names else "Person A + Person B"
    title = config.get("publicTitle", "Textual Chemistry")

    totals_raw = aggregate.get("totals", {})
    months_raw = aggregate.get("monthsChronological", [])

    sender_breakdown = sorted(
        [[name, count] for name, count in totals_raw.get("senderBreakdown", {}).items()],
        key=lambda x: x[1],
        reverse=True,
    )
    source_breakdown = sorted(
        [[source_display(src), count] for src, count in totals_raw.get("sourceBreakdown", {}).items()],
        key=lambda x: x[1],
        reverse=True,
    )

    years_covered = 1
    if len(months_raw) >= 2:
        years_covered = max(1, int(months_raw[-1]["month"][:4]) - int(months_raw[0]["month"][:4]) + 1)

    totals = {
        "messages": totals_raw.get("messageCount", 0),
        "activeDays": totals_raw.get("activeDays", 0),
        "totalDays": totals_raw.get("totalCalendarDays", 0),
        "yearsCovered": years_covered,
        "quietDays": totals_raw.get("quietDays", 0),
        "activePct": totals_raw.get("activeDayPct", 0),
        "attachments": totals_raw.get("attachments", 0),
        "senderBreakdown": sender_breakdown,
        "sourceBreakdown": source_breakdown,
    }

    months = [
        {"month": format_month_label(m["month"]), "messages": m["messages"], "activeDays": m.get("activeDays", 0)}
        for m in months_raw
    ]

    emojis = [[e, c] for e, c in aggregate.get("topEmojis", [])]
    heatmap = aggregate.get("heatmap", [])
    weekday_averages = aggregate.get("weekdayAverages", [])

    toe = snippets.get("termsOfEndearment", {})
    terms = []
    for term, info in toe.items():
        peak_month = info.get("peakMonth", "")
        peak_count = info.get("peakMonthCount", 0)
        note = f"Peaks in {format_month_label(peak_month)} ({peak_count} mentions)" if peak_month else ""
        terms.append([term, info.get("total", 0), note, "mentions"])
    terms.sort(key=lambda x: x[1], reverse=True)

    cats = snippets.get("categories", {})
    categories = sorted(
        [[name.title(), info.get("total", 0)] for name, info in cats.items()],
        key=lambda x: x[1],
        reverse=True,
    )

    raw_eras = snippets.get("conversationEras", [])
    eras = [[e.get("label", ""), e.get("range", ""), e.get("evidence", "")] for e in raw_eras]

    modules = {
        "hero": True,
        "monthlyRhythm": bool(months),
        "heatmap": bool(heatmap),
        "termsOfEndearment": bool(terms),
        "emojis": bool(emojis),
        "firstMentions": False,
        "categories": bool(categories),
        "eras": bool(eras),
        "snippets": False,
    }

    msg_count = totals_raw.get("messageCount", 0)
    month_count = len(months_raw)
    subtitle = f"{msg_count:,} messages across {month_count} month{'s' if month_count != 1 else ''}."

    return {
        "meta": {
            "title": title,
            "label": label,
            "generatedAt": dt.date.today().isoformat(),
            "mode": "Private analysis",
            "subtitle": subtitle,
        },
        "modules": modules,
        "totals": totals,
        "months": months,
        "weekdayAverages": weekday_averages,
        "heatmap": heatmap,
        "terms": terms,
        "emojis": emojis,
        "origins": [],
        "categories": categories,
        "eras": eras,
        "snippets": [],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--write-site",
        action="store_true",
        help="Also overwrite site/data.js (run after reviewing draft-site-data.json)",
    )
    args = parser.parse_args()

    config = load_json(ROOT / "config" / "analysis.local.json")
    aggregate = load_json(ROOT / "data" / "private" / "processed" / "merged-aggregate.json")
    snippets = load_json(ROOT / "data" / "private" / "processed" / "merged-all-topic-snippets.json")

    vow_data = build_vow_data(config, aggregate, snippets)

    draft_path = ROOT / "data" / "public" / "draft-site-data.json"
    draft_path.parent.mkdir(parents=True, exist_ok=True)
    draft_path.write_text(json.dumps(vow_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {draft_path.relative_to(ROOT)}")

    if args.write_site:
        site_js = ROOT / "site" / "data.js"
        payload = json.dumps(vow_data, indent=2, ensure_ascii=False)
        site_js.write_text(f"window.VOW_DATA = {payload};\n", encoding="utf-8")
        print(f"wrote {site_js.relative_to(ROOT)}")
        print("serve with: python3 -m http.server 5179 --directory site")
    else:
        print("review draft-site-data.json then run with --write-site to push to site/data.js")


if __name__ == "__main__":
    main()
