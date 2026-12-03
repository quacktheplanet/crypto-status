"""The source watcher, with the network replaced by a fake.

    python -m unittest discover tests -v
"""

import hashlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import watch  # noqa: E402

PDF = b"%PDF-1.7 pretend"
PAGE = b'<a>TR-02102-1 &#034;Cryptographic Mechanisms&#034; Version: 2026-01 (PDF)</a>'


def fake(pages):
    def fetch(url):
        if url not in pages:
            raise RuntimeError("HTTP Error 403: Forbidden")
        return pages[url]
    return fetch


def w(kind, **kw):
    base = {"id": f"t-{kind}", "source": "s", "url": f"https://example.test/{kind}", "kind": kind}
    base.update(kw)
    return base


SHA = w("sha256", expect=hashlib.sha256(PDF).hexdigest())
PAT = w("pattern", pattern=r"TR-02102-1 &#034;[^&]*&#034; Version: (\d{4}-\d{2})", expect="2026-01")


class Watch(unittest.TestCase):
    def states(self, watches, pages):
        return [r["state"] for r in watch.check(watches, fake(pages))]

    def test_unchanged(self):
        self.assertEqual(self.states([SHA, PAT], {SHA["url"]: PDF, PAT["url"]: PAGE}), ["unchanged", "unchanged"])

    def test_changed_bytes_and_new_version(self):
        pages = {SHA["url"]: PDF + b"x", PAT["url"]: PAGE.replace(b"2026-01", b"2027-01")}
        results = watch.check([SHA, PAT], fake(pages))
        self.assertEqual([r["state"] for r in results], ["changed", "changed"])
        self.assertEqual(results[1]["seen"], "2027-01")
        self.assertTrue(watch.issue_for(results[1])[0].startswith("Source changed:"))

    def test_blocked_or_moved_is_unreachable_not_a_crash(self):
        results = watch.check([SHA, PAT], fake({PAT["url"]: b"<html>redesigned</html>"}))
        self.assertEqual([r["state"] for r in results], ["unreachable", "unreachable"])
        self.assertIn("403", results[0]["error"])
        self.assertTrue(watch.issue_for(results[0])[0].startswith("Watcher cannot reach:"))

    def test_manual_entries_are_never_fetched_and_open_no_issue(self):
        results = watch.check([w("manual")], fake({}))
        self.assertEqual(results[0]["state"], "manual")
        self.assertIsNone(watch.issue_for(results[0]))

    def test_real_watchlist_loads(self):
        self.assertTrue(all(x["kind"] in watch.KINDS for x in watch.load_watchlist()))


if __name__ == "__main__":
    unittest.main()
