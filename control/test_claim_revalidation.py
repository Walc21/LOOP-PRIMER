"""Claim continuity after a legitimate M10 promotion (offline, no Lean)."""

import json
from pathlib import Path
import tempfile
import unittest

from control.m13_fixture import SyntheticCycle, remove_fixture
from article_loop.blackboard import Blackboard
from article_loop.claim_revalidation import read_revalidation, record_path, require_claims, revalidate_claims
from article_loop.store import IntegrityError


class _Cycle(SyntheticCycle):
    w41_claims: list = []

    def proposal(self, role):
        value = super().proposal(role)
        if role == "W41":
            value["affected_claims"] = list(self.w41_claims)
        return value


def _claim(fixture, text, *, dependencies=()):
    return Blackboard(fixture.root).append(fixture.run_id, "claims", {
        "text": text, "type": "lemma", "location": {"page": 1, "section": "proof"},
        "dependencies": list(dependencies), "evidence": ["page:1"], "status": "active", "severity": 5,
        "source_hash": fixture.base_hash, "last_validated_cycle": 0,
    })["claim_id"]


class ClaimRevalidationTests(unittest.TestCase):
    def fixture(self):
        directory = tempfile.TemporaryDirectory(prefix="claim-revalidation-")
        self.addCleanup(directory.cleanup)
        fixture = _Cycle(Path(directory.name) / "run")
        self.addCleanup(remove_fixture, fixture.root)
        return fixture

    def promoted(self):
        fixture = self.fixture()
        carried = _claim(fixture, "An auxiliary lemma outside the revision")
        changed = _claim(fixture, "A lemma rewritten by the style editor")
        dependent = _claim(fixture, "A corollary of the rewritten lemma", dependencies=[changed])
        fixture.w41_claims = [changed]
        self.assertEqual(fixture.run()["action"], "PROMOTE")
        return fixture, carried, changed, dependent

    def test_promotion_carries_revalidates_and_blocks_with_lineage(self):
        fixture, carried, changed, dependent = self.promoted()
        record = revalidate_claims(fixture.root, fixture.run_id, 1)
        statuses = {key: value["status"] for key, value in record["claims"].items()}
        self.assertEqual(statuses, {fixture.claim_id: "revalidated", carried: "carried",
                                    changed: "blocked", dependent: "blocked"})
        self.assertEqual(record["claims"][dependent]["reason"], "dependency_blocked_or_unknown")
        self.assertEqual(record["champion"]["candidate_id"], "v0001")
        claims = Blackboard(fixture.root).claims(fixture.run_id)
        for old in (fixture.claim_id, carried):
            new = record["claims"][old]["new_claim_id"]
            self.assertEqual(claims[new]["supersedes"], old)
            self.assertEqual(claims[new]["source_hash"], record["champion"]["content_hash"])
            self.assertEqual(claims[new]["last_validated_cycle"], 1)
        self.assertEqual(require_claims(record, [fixture.claim_id]),
                         {fixture.claim_id: record["claims"][fixture.claim_id]["new_claim_id"]})
        for blocked in (changed, dependent):
            with self.assertRaises(IntegrityError):
                require_claims(record, [blocked])
        # Interrupted or repeated revalidation resolves to the same immutable bytes.
        self.assertEqual(revalidate_claims(fixture.root, fixture.run_id, 1), record)
        self.assertEqual(read_revalidation(fixture.root, fixture.run_id, 1), record)

    def test_disk_full_while_recording_leaves_no_record_and_retry_converges(self):
        import errno
        from unittest import mock
        from article_loop.store import DurableStore
        fixture, carried, changed, dependent = self.promoted()
        with mock.patch.object(DurableStore, "_atomic_bytes",
                               side_effect=OSError(errno.ENOSPC, "No space left on device")):
            with self.assertRaises(OSError):
                revalidate_claims(fixture.root, fixture.run_id, 1)
        self.assertFalse(record_path(fixture.root, fixture.run_id, 1).exists())
        record = revalidate_claims(fixture.root, fixture.run_id, 1)
        self.assertEqual(record["claims"][carried]["status"], "carried")
        claims = Blackboard(fixture.root).claims(fixture.run_id)
        successors = [value for value in claims.values() if value.get("supersedes") == carried]
        self.assertEqual(len(successors), 1)
        self.assertEqual(read_revalidation(fixture.root, fixture.run_id, 1), record)

    def test_altered_record_or_pointer_blocks_continuation(self):
        fixture, *_ = self.promoted()
        record = revalidate_claims(fixture.root, fixture.run_id, 1)
        path = record_path(fixture.root, fixture.run_id, 1)
        forged = dict(record, claims={**record["claims"]})
        path.chmod(0o600)
        path.write_text(json.dumps(forged, indent=1))
        with self.assertRaises(IntegrityError):
            revalidate_claims(fixture.root, fixture.run_id, 1)
        with self.assertRaises(IntegrityError):
            read_revalidation(fixture.root, fixture.run_id, 1)
        path.unlink()
        pointer = fixture.root / "versions/champion/current.json"
        value = json.loads(pointer.read_bytes())
        value["decision_id"] = "d-forged"
        pointer.chmod(0o600)
        pointer.write_text(json.dumps(value, sort_keys=True, separators=(",", ":")))
        with self.assertRaises(IntegrityError):
            revalidate_claims(fixture.root, fixture.run_id, 1)

    def test_without_promotion_claims_stay_current_and_no_record_is_written(self):
        fixture = self.fixture()
        fixture.candidate()
        fixture.gates()
        fixture.evaluate(winner="A", scores=(5, 3))
        fixture.diagnose()
        fixture.decide()
        self.assertNotEqual(fixture.finalize()["action"], "PROMOTE")
        record = revalidate_claims(fixture.root, fixture.run_id, 1)
        self.assertEqual(record["status"], "current")
        self.assertIn(fixture.claim_id, record["current"])
        self.assertFalse(record_path(fixture.root, fixture.run_id, 1).exists())

    def test_revalidation_requires_the_completed_preceding_cycle(self):
        fixture = self.fixture()
        fixture.candidate()
        with self.assertRaises(IntegrityError):
            revalidate_claims(fixture.root, fixture.run_id, 1)
        with self.assertRaises(IntegrityError):
            revalidate_claims(fixture.root, fixture.run_id, 0)


if __name__ == "__main__":
    unittest.main()
