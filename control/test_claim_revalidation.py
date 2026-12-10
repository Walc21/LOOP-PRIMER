"""Claim continuity after a legitimate M10 promotion (offline, no Lean)."""

import json
from pathlib import Path
import tempfile
import unittest

from control.m13_fixture import SyntheticCycle, remove_fixture
from article_loop.blackboard import Blackboard
from article_loop.claim_revalidation import read_revalidation, record_path, require_claims, revalidate_claims
from article_loop.gates import _math_requests, _proposals, _synthesis, record_math_verification
from article_loop.math_attestation import write_policy
from article_loop.store import IntegrityError
from scripts.synthetic_article import CLAIM_ANCHOR, REVISED_SOURCE


def review_policy(root):
    write_policy(root, {"version": 1, "mode": "attested", "environment_sha256": None,
                        "formalizations": [], "human_reviewers": ["human:fixture-reviewer"], "programs": []})


def review(fixture, candidate, manifest, anchor=CLAIM_ANCHOR):
    synthesis = _synthesis(fixture.root, manifest)
    requests = _math_requests(_proposals(fixture.root, manifest, synthesis))
    proposal, = [proposal for proposal, claim in requests if claim == fixture.claim_id]
    return record_math_verification(
        candidate, claim_id=fixture.claim_id, proposal_id=proposal,
        verifier_id="human:fixture-reviewer", verifier_version="1",
        method="manual-proof-check", summary="The same implication remains valid in the reviewed fixture.",
        attestation={"kind": "human_review", "reviewer_id": "human:fixture-reviewer",
                     "reviewed_content_hash": manifest["content_hash"],
                     "statement": "Both locations assert x+x=2 under exactly the hypothesis x=1.",
                     "continuity": {"candidate_anchor": anchor, "same_proposition_and_hypotheses": True}},
    )


class _Cycle(SyntheticCycle):
    revision: str = REVISED_SOURCE

    def proposal(self, role):
        value = super().proposal(role)
        if role == "W41":
            value["patch_or_operations"]["operations"][0]["value"] = self.revision
        return value


def _claim(fixture, text):
    return Blackboard(fixture.root).append(fixture.run_id, "claims", {
        "text": text, "type": "lemma", "location": {"page": 1, "section": "proof"},
        "dependencies": [], "evidence": ["page:1"], "status": "active", "severity": 5,
        "source_hash": fixture.base_hash, "last_validated_cycle": 0,
    })["claim_id"]


class ClaimRevalidationTests(unittest.TestCase):
    def fixture(self):
        directory = tempfile.TemporaryDirectory(prefix="claim-revalidation-")
        self.addCleanup(directory.cleanup)
        fixture = _Cycle(Path(directory.name) / "run")
        self.addCleanup(remove_fixture, fixture.root)
        return fixture

    def promote(self, fixture, *, anchor=CLAIM_ANCHOR, trusted_review=True):
        if trusted_review:
            review_policy(fixture.root)
        fixture.candidate(approve_math=False)
        if trusted_review:
            review(fixture, fixture.candidate_dir, fixture.manifest, anchor)
        else:
            record_math_verification(fixture.candidate_dir, claim_id=fixture.claim_id, proposal_id="p-W22",
                                     verifier_id="fixture-legacy-review", verifier_version="1",
                                     method="manual-proof-check", summary="Legacy approval of the candidate.")
        fixture.gates()
        fixture.evaluate()
        fixture.diagnose()
        fixture.decide()
        self.assertEqual(fixture.finalize()["action"], "PROMOTE")
        return fixture

    def test_promotion_requires_grounded_lineage_and_blocks_unanchored_claims(self):
        fixture = self.fixture()
        unanchored = _claim(fixture, "An auxiliary lemma outside the revision")
        self.promote(fixture)
        record = revalidate_claims(fixture.root, fixture.run_id, 1)
        statuses = {key: value["status"] for key, value in record["claims"].items()}
        self.assertEqual(statuses, {fixture.claim_id: "revalidated", unanchored: "blocked"})
        self.assertEqual(record["claims"][unanchored]["reason"], "unconfirmed_champion_anchor")
        self.assertEqual(record["champion"]["candidate_id"], "v0001")
        claims = Blackboard(fixture.root).claims(fixture.run_id)
        new = record["claims"][fixture.claim_id]["new_claim_id"]
        self.assertEqual(claims[new]["supersedes"], fixture.claim_id)
        self.assertEqual(claims[new]["source_hash"], record["champion"]["content_hash"])
        self.assertEqual(claims[new]["last_validated_cycle"], 1)
        self.assertEqual(require_claims(record, [fixture.claim_id]),
                         {fixture.claim_id: record["claims"][fixture.claim_id]["new_claim_id"]})
        with self.assertRaises(IntegrityError):
            require_claims(record, [unanchored])
        # Interrupted or repeated revalidation resolves to the same immutable bytes.
        self.assertEqual(revalidate_claims(fixture.root, fixture.run_id, 1), record)
        self.assertEqual(read_revalidation(fixture.root, fixture.run_id, 1), record)

    def test_unreported_tex_changes_block_transfer_even_after_legacy_m7_approval(self):
        for revision, reason in (
            (REVISED_SOURCE.replace("$x+x=2$.", "$x+x=3$.", 1), "challenger_anchor_changed_or_removed"),
            (REVISED_SOURCE.replace("$x=1$, then", "$x=2$, then", 1), "challenger_anchor_changed_or_removed"),
            (REVISED_SOURCE.replace(CLAIM_ANCHOR["excerpt"], ""), "challenger_anchor_changed_or_removed"),
            (REVISED_SOURCE.replace("\nIf ", "\n\nIf "), "challenger_anchor_changed_or_removed"),
            (REVISED_SOURCE.replace("\\begin{document}", "\\begin{document} Assume $x$ is real."),
             "changed_context_requires_review"),
            (REVISED_SOURCE, "changed_context_requires_review"),
        ):
            with self.subTest(revision=revision):
                fixture = self.fixture()
                fixture.revision = revision
                self.promote(fixture, trusted_review=False)
                record = revalidate_claims(fixture.root, fixture.run_id, 1)
                self.assertEqual(record["claims"][fixture.claim_id]["reason"], reason)
                with self.assertRaises(IntegrityError):
                    require_claims(record, [fixture.claim_id])

    def test_human_can_bind_a_moved_claim_and_must_name_its_actual_location(self):
        fixture = self.fixture()
        fixture.revision = REVISED_SOURCE.replace("\nIf ", "\n\nIf ")
        review_policy(fixture.root)
        fixture.candidate(approve_math=False)
        with self.assertRaises(IntegrityError):
            review(fixture, fixture.candidate_dir, fixture.manifest)
        moved = dict(CLAIM_ANCHOR, line=4)
        review(fixture, fixture.candidate_dir, fixture.manifest, moved)
        fixture.gates()
        fixture.evaluate()
        fixture.diagnose()
        fixture.decide()
        self.assertEqual(fixture.finalize()["action"], "PROMOTE")
        record = revalidate_claims(fixture.root, fixture.run_id, 1)
        new, = require_claims(record, [fixture.claim_id]).values()
        self.assertEqual(Blackboard(fixture.root).claims(fixture.run_id)[new]["location"],
                         {"source_anchor": moved})

    def test_disk_full_while_recording_leaves_no_record_and_retry_converges(self):
        import errno
        from unittest import mock
        from article_loop.store import DurableStore
        fixture = self.promote(self.fixture())
        with mock.patch.object(DurableStore, "_atomic_bytes",
                               side_effect=OSError(errno.ENOSPC, "No space left on device")):
            with self.assertRaises(OSError):
                revalidate_claims(fixture.root, fixture.run_id, 1)
        self.assertFalse(record_path(fixture.root, fixture.run_id, 1).exists())
        record = revalidate_claims(fixture.root, fixture.run_id, 1)
        self.assertEqual(record["claims"][fixture.claim_id]["status"], "revalidated")
        claims = Blackboard(fixture.root).claims(fixture.run_id)
        successors = [value for value in claims.values() if value.get("supersedes") == fixture.claim_id]
        self.assertEqual(len(successors), 1)
        self.assertEqual(read_revalidation(fixture.root, fixture.run_id, 1), record)

    def test_altered_record_or_pointer_blocks_continuation(self):
        fixture = self.promote(self.fixture())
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
