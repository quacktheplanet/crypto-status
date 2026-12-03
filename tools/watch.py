#!/usr/bin/env python3
"""Check whether the official documents behind the registry have changed.

    python tools/watch.py              # report only
    python tools/watch.py --issues     # also open one GitHub issue per change (needs GITHUB_TOKEN, GITHUB_REPOSITORY)

Each entry in watch/watchlist.json says what a document looked like when it was last read:
the SHA-256 of a PDF, or a version string found on a page. A difference means "someone
should read this again". The watcher never edits the registry.

Standard library only, so it runs anywhere Python does.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
WATCHLIST = ROOT / "watch" / "watchlist.json"
USER_AGENT = "crypto-status-watcher (+https://github.com/quacktheplanet/crypto-status)"
LABEL = "source-watch"
KINDS = ("sha256", "pattern", "manual")

Fetch = Callable[[str], bytes]


def load_watchlist(path: Path = WATCHLIST) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))["watches"]


def http_fetch(url: str, tries: int = 3) -> bytes:
    last: Exception | None = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read()
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            last = exc
            if isinstance(exc, urllib.error.HTTPError) and exc.code in (401, 403, 404, 410):
                break  # retrying will not help
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(str(last))


def observe(watch: dict, fetch: Fetch) -> str:
    """What the document looks like now, in the same form as the watch's 'expect'."""
    body = fetch(watch["url"])
    if watch["kind"] == "sha256":
        return hashlib.sha256(body).hexdigest()
    match = re.search(watch["pattern"], body.decode("utf-8", errors="replace"))
    if not match:
        raise RuntimeError(f"pattern not found: {watch['pattern']}")
    return match.group(1)


def check(watches: list[dict], fetch: Fetch = http_fetch) -> list[dict]:
    """One result per watch: state is unchanged, changed, unreachable or manual."""
    results = []
    for w in watches:
        r = {"watch": w, "state": "manual", "seen": None, "error": None}
        if w["kind"] != "manual":
            try:
                r["seen"] = observe(w, fetch)
                r["state"] = "unchanged" if r["seen"] == w["expect"] else "changed"
            except Exception as exc:  # noqa: BLE001 - any failure is reported, never fatal
                r["state"], r["error"] = "unreachable", str(exc)
        results.append(r)
    return results


def issue_for(r: dict) -> tuple[str, str] | None:
    """Title and body of the issue a result should open, or None."""
    w = r["watch"]
    if r["state"] == "changed":
        title = f"Source changed: {w['id']}"
        body = (f"The watcher saw a change in a document that `{w['source']}` relies on.\n\n"
                f"- URL: {w['url']}\n- Check: {w['kind']}\n- Expected: `{w['expect']}`\n- Seen: `{r['seen']}`\n\n"
                "Read the document again. Update the positions if the guidance changed, and update "
                "`expect` in `watch/watchlist.json` in the same pull request. A change in bytes alone "
                "(a re-rendered PDF) still needs a look before the fingerprint is updated.")
    elif r["state"] == "unreachable":
        title = f"Watcher cannot reach: {w['id']}"
        body = (f"`{w['url']}` could not be checked: {r['error']}\n\n"
                "The document may have moved. If it was replaced by a new edition, treat this as a change.")
    else:
        return None
    if w.get("note"):
        body += f"\n\nNote: {w['note']}"
    return title, body


def github(method: str, path: str, payload: dict | None = None) -> object:
    req = urllib.request.Request(
        f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}{path}",
        method=method,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
                 "Accept": "application/vnd.github+json", "User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read() or b"null")


def open_issues(results: list[dict]) -> list[str]:
    """Open one issue per change, skipping any already open. Returns the titles opened."""
    wanted = [i for i in map(issue_for, results) if i]
    if not wanted:
        return []
    try:
        github("POST", "/labels", {"name": LABEL, "color": "c5def5",
                                   "description": "Opened by the daily source watcher"})
    except urllib.error.HTTPError as exc:
        if exc.code != 422:  # 422: the label exists already
            raise
    existing = {i["title"] for i in github("GET", f"/issues?state=open&labels={LABEL}&per_page=100")}
    opened = []
    for title, body in wanted:
        if title not in existing:
            github("POST", "/issues", {"title": title, "body": body, "labels": [LABEL]})
            opened.append(title)
    return opened


def report(results: list[dict]) -> str:
    lines = ["| Watch | State | Detail |", "| --- | --- | --- |"]
    for r in results:
        w = r["watch"]
        detail = {"changed": f"expected `{w.get('expect')}`, seen `{r['seen']}`",
                  "unreachable": r["error"] or "",
                  "manual": w.get("note", "check by hand"),
                  "unchanged": ""}[r["state"]]
        lines.append(f"| [{w['id']}]({w['url']}) | {r['state']} | {detail.replace('|', '/')} |")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--issues", action="store_true", help="open GitHub issues for changes")
    args = ap.parse_args(argv)

    results = check(load_watchlist())
    table = report(results)
    print(table)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write("## Source watch\n\n" + table + "\n")
    if args.issues:
        for title in open_issues(results):
            print(f"opened issue: {title}")
    # Changes are news, not failures; the run fails only if the watcher itself breaks.
    return 0


if __name__ == "__main__":
    sys.exit(main())
