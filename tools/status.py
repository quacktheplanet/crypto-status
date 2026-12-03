#!/usr/bin/env python3
"""
Look up what each authority says about an algorithm.

    python tools/status.py P-256
    python tools/status.py secp256r1 --as-of 2031-06-01
    python tools/status.py ed25519 --json
    python tools/status.py --list

Matches ids, names, aliases, curve names and parameter sets, ignoring case and
punctuation. A curve name returns every record that uses it (ECDH and ECDSA).
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date

from registry import headline, load_algorithms, load_sources, lookup, positions_as_of

MARK = {"primary": "", "primary-excerpt": " [excerpt]", "secondary": " [secondary - unconfirmed]"}
SCOPE = {"us-national-security-systems": "applies to U.S. National Security Systems",
         "nist-standards": "applies under NIST standards",
         "bsi-recommendations": "German BSI recommendations",
         "uk-ncsc-guidance": "UK NCSC guidance",
         "fr-anssi-guidance": "French ANSSI rules and recommendations",
         "ca-cccs-guidance": "Canadian Cyber Centre guidance",
         "au-asd-ism": "Australian ISM",
         "eu-member-states": "EU Member States roadmap"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name", nargs="?", help="algorithm, alias, curve or parameter set")
    ap.add_argument("--as-of", type=date.fromisoformat, default=date.today(), help="evaluate on this date (YYYY-MM-DD)")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--list", action="store_true", help="list every record id")
    args = ap.parse_args(argv)

    sources, algorithms = load_sources(), load_algorithms()

    if args.list:
        for a in algorithms.values():
            print(f"{a['id']:12s} {a['name']}")
        return 0
    if not args.name:
        ap.error("give an algorithm name, or --list")

    matches = lookup(args.name, algorithms)
    if not matches:
        print(f"No record for '{args.name}'. Run with --list to see what is covered.", file=sys.stderr)
        return 2

    if args.json:
        out = []
        for a in matches:
            grouped = positions_as_of(a, args.as_of, sources)
            out.append({"id": a["id"], "asOf": args.as_of.isoformat(),
                        "quantumVulnerable": a["quantumVulnerable"],
                        "bySource": {sid: {"headline": headline(b["inForce"]), **b} for sid, b in grouped.items()}})
        print(json.dumps(out, indent=2))
        return 0

    for a in matches:
        qv = "quantum-vulnerable" if a["quantumVulnerable"] else "not quantum-vulnerable"
        print(f"\n{a['name']}  ({a['id']}, {qv})  as of {args.as_of}")
        for sid, b in positions_as_of(a, args.as_of, sources).items():
            src = sources[sid]
            print(f"  {src['title']} ({SCOPE.get(src['scope'], src['scope'])})")
            for p in b["inForce"]:
                scope = f" ({p['scope']})" if "scope" in p else ""
                print(f"    now:   {p['status'].upper()}{scope}{MARK[p['verification']]}")
            if not b["inForce"]:
                print("    now:   no position recorded")
            for p in b["scheduled"]:
                print(f"    later: {p['status'].upper()} from {p['start']} ('{p['asWritten']}')")
        if a.get("notes"):
            print(f"  note: {a['notes']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
