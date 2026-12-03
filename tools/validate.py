#!/usr/bin/env python3
"""
Validate every record against the schemas and enforce the registry rules a JSON
Schema cannot express.

    pip install jsonschema
    python tools/validate.py            # what CI runs on every push
    python tools/validate.py --release  # also fails while anything is unconfirmed

--release is the gate before a tagged release or before the repository goes
public: every 'secondary' position, source and milestone must first be checked
against the official document and upgraded.
"""

from __future__ import annotations

import sys
from datetime import date

from jsonschema import Draft202012Validator, FormatChecker

from registry import ROOT, VERIFICATION_RANK, load, load_algorithms, load_sources

MAX_QUOTE_WORDS = 25


def schema_errors(validator, rel: str, doc) -> list[str]:
    return [f"{rel}: {'/'.join(map(str, e.path)) or '<root>'}: {e.message}" for e in validator.iter_errors(doc)]


def check(release: bool = False) -> list[str]:
    fc = FormatChecker()
    src_v = Draft202012Validator(load(ROOT / "schema" / "source.schema.json"), format_checker=fc)
    alg_v = Draft202012Validator(load(ROOT / "schema" / "algorithm.schema.json"), format_checker=fc)
    Draft202012Validator.check_schema(load(ROOT / "schema" / "feed.schema.json"))

    errors: list[str] = []
    sources, algorithms = load_sources(), load_algorithms()

    for sid, s in sources.items():
        rel = f"sources/{sid}.json"
        errors += schema_errors(src_v, rel, s)
        if s.get("id") != sid:
            errors.append(f"{rel}: filename does not match id {s.get('id')}")

    unconfirmed: list[str] = []
    for aid, a in algorithms.items():
        rel = f"algorithms/{aid}.json"
        errors += schema_errors(alg_v, rel, a)
        if a.get("id") != aid:
            errors.append(f"{rel}: filename does not match id {a.get('id')}")

        dated: dict[tuple, dict[str, str]] = {}
        for i, p in enumerate(a.get("positions", [])):
            where = f"{rel}: positions/{i}"
            src = sources.get(p.get("source"))
            if src is None:
                errors.append(f"{where}: unknown source '{p.get('source')}'")
                continue
            # A position cannot be better verified than the document it cites was read.
            if VERIFICATION_RANK.get(p.get("verification"), 0) > VERIFICATION_RANK.get(src.get("verification"), 0):
                errors.append(f"{where}: verification '{p['verification']}' exceeds source '{src['verification']}'")
            if p.get("verification") == "secondary":
                unconfirmed.append(where)
            if "quote" in p and len(p["quote"].split()) > MAX_QUOTE_WORDS:
                errors.append(f"{where}: quote longer than {MAX_QUOTE_WORDS} words; paraphrase in 'statement'")
            if p.get("start"):
                try:
                    if date.fromisoformat(p["start"]) < date.fromisoformat(src["published"]):
                        errors.append(f"{where}: start precedes the source's publication; omit start instead")
                except ValueError:
                    pass  # the schema check reports malformed dates
                dated.setdefault((p["source"], p.get("scope")), {})[p["status"]] = p["start"]

        # Within one source and scope, disallowance cannot begin before deprecation.
        for (sid, scope), by_status in dated.items():
            d, x = by_status.get("deprecated"), by_status.get("disallowed")
            if d and x and x < d:
                errors.append(f"{rel}: {sid} disallows ({x}) before it deprecates ({d})")

    for sid, s in sources.items():
        if s.get("verification") == "secondary":
            unconfirmed.append(f"sources/{sid}.json")
        for j, m in enumerate(s.get("milestones", [])):
            if m.get("verification") == "secondary":
                unconfirmed.append(f"sources/{sid}.json: milestones/{j}")

    # The compiled feed must match the records it is built from.
    sys.path.insert(0, str(ROOT / "tools"))
    import build_feed
    feed_path = build_feed.FEED
    if not feed_path.exists() or feed_path.read_text(encoding="utf-8") != build_feed.render(build_feed.build()):
        errors.append("feed/crypto-status.json is stale: run python tools/build_feed.py --write")

    # Every source is watched, and every watch is well formed.
    import re
    import watch
    watched = set()
    for w in watch.load_watchlist():
        where = f"watch/watchlist.json: {w.get('id')}"
        watched.add(w.get("source"))
        if w.get("source") not in sources:
            errors.append(f"{where}: unknown source '{w.get('source')}'")
        if w.get("kind") not in watch.KINDS:
            errors.append(f"{where}: kind must be one of {watch.KINDS}")
        elif w["kind"] == "sha256" and not re.fullmatch(r"[0-9a-f]{64}", w.get("expect", "")):
            errors.append(f"{where}: expect must be a full lowercase SHA-256")
        elif w["kind"] == "pattern":
            try:
                if re.compile(w.get("pattern", "")).groups != 1 or not w.get("expect"):
                    errors.append(f"{where}: pattern needs exactly one group and an expect value")
            except re.error as exc:
                errors.append(f"{where}: bad pattern ({exc})")
        if not str(w.get("url", "")).startswith("https://"):
            errors.append(f"{where}: url must be https")
    for sid in sorted(set(sources) - watched):
        errors.append(f"sources/{sid}.json: no entry in watch/watchlist.json")

    if release:
        errors += [f"{u}: still 'secondary'; confirm against the official document first" for u in unconfirmed]
    else:
        print(f"{len(unconfirmed)} item(s) still 'secondary' (allowed now; blocked by --release).")

    print(f"{len(sources)} sources, {len(algorithms)} algorithms, "
          f"{sum(len(a.get('positions', [])) for a in algorithms.values())} positions.")
    return errors


def main() -> int:
    errors = check(release="--release" in sys.argv)
    for e in errors:
        print(f"ERROR  {e}")
    print(f"{len(errors)} error(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
