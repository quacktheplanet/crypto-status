#!/usr/bin/env python3
"""
Compile sources/ and algorithms/ into feed/crypto-status.json, the single file tools fetch.

    python tools/build_feed.py           # report whether the committed feed is current
    python tools/build_feed.py --write   # regenerate it

The output is deterministic (sorted, no timestamps) so CI can check it is in sync.
"""

from __future__ import annotations

import json
import sys

from registry import ROOT, STATUSES, load_algorithms, load_sources

FEED = ROOT / "feed" / "crypto-status.json"


def build() -> dict:
    return {
        "feedVersion": (ROOT / "VERSION").read_text(encoding="utf-8").strip(),
        "schemaVersion": "0.1",
        "statusVocabulary": STATUSES,
        "sources": list(load_sources().values()),
        "algorithms": list(load_algorithms().values()),
    }


def render(feed: dict) -> str:
    return json.dumps(feed, indent=2, ensure_ascii=False) + "\n"


def main() -> int:
    text = render(build())
    if "--write" in sys.argv:
        FEED.parent.mkdir(parents=True, exist_ok=True)
        FEED.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {FEED.relative_to(ROOT)}")
        return 0
    current = FEED.exists() and FEED.read_text(encoding="utf-8") == text
    print("feed is current" if current else "feed is stale: run python tools/build_feed.py --write")
    return 0 if current else 1


if __name__ == "__main__":
    sys.exit(main())
