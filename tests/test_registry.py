"""Behaviour tests for lookup, date evaluation and the validation gates.

    python -m unittest discover tests -v
"""

import io
import sys
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import build_feed  # noqa: E402
import validate  # noqa: E402
from registry import headline, load_algorithms, load_sources, lookup, positions_as_of  # noqa: E402

SOURCES = load_sources()
ALGS = load_algorithms()


def ids(query):
    return {a["id"] for a in lookup(query, ALGS)}


class Lookup(unittest.TestCase):
    def test_curve_name_returns_both_uses(self):
        self.assertEqual(ids("secp256r1"), {"ecdh-p256", "ecdsa-p256"})
        self.assertEqual(ids("P-256"), ids("p256"))

    def test_protocol_names(self):
        self.assertEqual(ids("ES256"), {"ecdsa-p256"})
        self.assertEqual(ids("ssh-ed25519"), {"ed25519"})
        self.assertEqual(ids("mlkem768"), {"ml-kem-768"})

    def test_hybrid_tls_groups_by_name_and_codepoint(self):
        self.assertEqual(ids("X25519MLKEM768"), {"x25519mlkem768"})
        self.assertEqual(ids("0x11ED"), {"secp384r1mlkem1024"})
        self.assertEqual(ids("SecP256r1MLKEM768"), {"secp256r1mlkem768"})

    def test_unknown_returns_nothing_rather_than_guessing(self):
        self.assertEqual(ids("X448MLKEM1024"), set())
        self.assertEqual(ids(""), set())


class Dates(unittest.TestCase):
    def nist(self, alg_id, on):
        return positions_as_of(ALGS[alg_id], date.fromisoformat(on), SOURCES)["nist-ir-8547"]

    def test_after_2030_means_from_2031(self):
        self.assertIsNone(headline(self.nist("ecdsa-p256", "2030-12-31")["inForce"]))
        self.assertEqual(headline(self.nist("ecdsa-p256", "2031-01-01")["inForce"]), "deprecated")

    def test_most_severe_wins_once_both_apply(self):
        self.assertEqual(headline(self.nist("ed25519", "2036-01-01")["inForce"]), "disallowed")

    def test_scheduled_positions_are_reported_not_hidden(self):
        sched = self.nist("rsa-3072", "2026-12-03")["scheduled"]
        self.assertEqual([p["status"] for p in sched], ["deprecated", "disallowed"])

    def test_post_quantum_has_no_retirement_date(self):
        for alg_id in ("ml-kem-768", "ml-dsa-87", "aes-256", "sha-384"):
            self.assertEqual(self.nist(alg_id, "2040-01-01")["scheduled"], [], alg_id)


    def bsi(self, alg_id, on):
        return headline(positions_as_of(ALGS[alg_id], date.fromisoformat(on), SOURCES)["bsi-tr-02102-1"]["inForce"])

    def test_bsi_end_of_recommendation_dates(self):
        self.assertEqual(self.bsi("ffdh-3072", "2031-12-31"), "approved")
        self.assertEqual(self.bsi("ffdh-3072", "2032-01-01"), "restricted")
        self.assertEqual(self.bsi("dsa", "2029-12-31"), "approved")
        self.assertEqual(self.bsi("dsa", "2030-01-01"), "not-approved")


class Content(unittest.TestCase):
    def test_flagged_is_never_recorded_as_broken(self):
        # The registry records guidance, not cryptanalysis rumours. A flag must say so.
        for a in ALGS.values():
            for p in a["positions"]:
                if p["status"] == "flagged" and p["basis"] == "category":
                    self.assertIn("not a statement that the algorithm is broken", p["statement"], a["id"])

    def test_every_quantum_vulnerable_public_key_record_has_a_nist_date_or_a_reason(self):
        for a in ALGS.values():
            if a["kind"] == "public-key" and a["quantumVulnerable"]:
                has_nist = any(p["source"] == "nist-ir-8547" for p in a["positions"])
                self.assertTrue(has_nist or "NIST" in a.get("notes", ""), a["id"])


class Gates(unittest.TestCase):
    def run_check(self, release):
        with redirect_stdout(io.StringIO()):
            return validate.check(release=release)

    def test_registry_is_valid(self):
        self.assertEqual(self.run_check(release=False), [])

    def test_release_gate_blocks_unconfirmed_items(self):
        errors = self.run_check(release=True)
        secondary = [s for s in SOURCES.values() if s.get("verification") == "secondary"]
        secondary += [m for s in SOURCES.values() for m in s.get("milestones", []) if m.get("verification") == "secondary"]
        secondary += [p for a in ALGS.values() for p in a["positions"] if p.get("verification") == "secondary"]
        # Every unconfirmed item blocks the release, and nothing else does.
        self.assertEqual(len(errors), len(secondary))
        self.assertTrue(all("secondary" in e for e in errors))

    def test_feed_is_in_sync(self):
        self.assertEqual(build_feed.FEED.read_text(encoding="utf-8"), build_feed.render(build_feed.build()))


if __name__ == "__main__":
    unittest.main()
