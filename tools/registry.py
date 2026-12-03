"""Shared loading and lookup for the crypto-status registry. Standard library only."""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Most severe first. Used to pick a headline when several positions apply at once.
STATUSES = ["disallowed", "deprecated", "not-approved", "flagged", "not-flagged", "interim", "restricted", "approved"]
VERIFICATION_RANK = {"secondary": 0, "primary-excerpt": 1, "primary": 2}


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_sources(root: Path = ROOT) -> dict[str, dict]:
    return {p.stem: load(p) for p in sorted((root / "sources").glob("*.json"))}


def load_algorithms(root: Path = ROOT) -> dict[str, dict]:
    return {p.stem: load(p) for p in sorted((root / "algorithms").glob("*.json"))}


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def names_of(alg: dict) -> set[str]:
    p = alg.get("parameters", {})
    raw = [alg["id"], alg["name"], *alg.get("aliases", []), p.get("curve", ""), p.get("parameterSet", "")]
    return {_norm(n) for n in raw if n}


def lookup(query: str, algorithms: dict[str, dict]) -> list[dict]:
    """Every record whose id, name, alias, curve or parameter set matches the query.

    A curve name such as P-256 deliberately returns both the ECDH and the ECDSA record.
    """
    q = _norm(query)
    return [a for a in algorithms.values() if q and q in names_of(a)]


def positions_as_of(alg: dict, on: date, sources: dict[str, dict]) -> dict[str, dict[str, list[dict]]]:
    """Group an algorithm's positions by source into those in force on `on` and those scheduled later.

    A position with no `start` is in force from its source's publication date.
    """
    out: dict[str, dict[str, list[dict]]] = {}
    for pos in alg["positions"]:
        src = sources.get(pos["source"], {})
        begins = date.fromisoformat(pos.get("start") or src.get("published", "0001-01-01"))
        bucket = out.setdefault(pos["source"], {"inForce": [], "scheduled": []})
        bucket["inForce" if begins <= on else "scheduled"].append(pos)
    for b in out.values():
        b["inForce"].sort(key=lambda p: STATUSES.index(p["status"]))
        b["scheduled"].sort(key=lambda p: p.get("start", ""))
    return out


def headline(in_force: list[dict]) -> str | None:
    """The most severe whole-scope status in force, falling back to any scoped one."""
    unscoped = [p for p in in_force if "scope" not in p]
    pick = unscoped or in_force
    return pick[0]["status"] if pick else None
