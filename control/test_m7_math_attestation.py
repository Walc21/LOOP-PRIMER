"""Attested M7 evidence: verifier kinds, separation and fail-closed bindings.

The Lean-kernel kind is exercised with the real verifier in
``control.amkl_lean_integration``.  These offline cases cover every other
binding and the refusal paths that need no Lean process.
"""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from control.test_m7_synthesis_gates import M7ReceiptIntegrationTests as _Fixture
from article_loop.gates import record_math_verification, run_gates, verify_gate_report
from article_loop.math_attestation import (
    POLICY_PATH, digest, program_execution_input, program_execution_message, text_digest, write_policy,
)
from article_loop.store import IntegrityError
from article_loop.synthesis import SynthesisError, recorded_root


def _policy(**changes):
    value = {"version": 1, "mode": "attested", "environment_sha256": None,
             "formalizations": [], "human_reviewers": ["human:revisor-a"], "programs": []}
    value.update(changes)
    return value


class MathAttestationTests(unittest.TestCase):
    setUpClass = classmethod(_Fixture.setUpClass.__func__)
    tearDownClass = classmethod(_Fixture.tearDownClass.__func__)
    setUp = _Fixture.setUp
    tearDown = _Fixture.tearDown
    _manager = _Fixture._manager
    _proposal = _Fixture._proposal
    _m6_state = _Fixture._m6_state
    _approve = _Fixture._approve
    _candidate_state = _Fixture._candidate_state
    _canonical = staticmethod(_Fixture._canonical)

    def correctness(self, candidate):
        report = run_gates(candidate)
        return {gate["gate_id"]: gate for gate in report["gates"]}["correctness_math"]

    def human(self, candidate, manifest, *, reviewer="human:revisor-a", content=None, method="manual-proof-check"):
        return record_math_verification(
            candidate, claim_id=self.claim_id, proposal_id="p-W22", verifier_id=reviewer,
            verifier_version="2026-12-08", method=method, summary="Proof read line by line.",
            attestation={"kind": "human_review", "reviewer_id": reviewer,
                         "reviewed_content_hash": content or manifest["content_hash"],
                         "statement": "The proof of the fixture theorem is complete."})

    def forge_legacy(self, manifest, *, method):
        """Write a legacy approval directly, bypassing the recording API."""
        verification = json.loads(next((self.root / "state/math-verifications" / manifest["candidate_id"]).glob("*.json")).read_bytes())
        evidence_path = self.root / verification["evidence_locator"]
        evidence = json.loads(evidence_path.read_bytes())
        evidence["method"] = method
        raw = self._canonical(evidence)
        evidence_hash = hashlib.sha256(raw).hexdigest()
        new_evidence = evidence_path.with_name(f"{evidence_hash}.json")
        os.unlink(evidence_path)
        new_evidence.write_bytes(raw)
        old = self.root / verification["verification_locator"]
        verification["evidence_locator"] = new_evidence.relative_to(self.root).as_posix()
        verification["evidence_hash"] = evidence_hash
        for field in ("verification_hash", "verification_id", "verification_locator"):
            verification.pop(field)
        value = hashlib.sha256(self._canonical(verification)).hexdigest()
        verification.update(verification_hash=value, verification_id="mv-" + value[:32],
                            verification_locator=f"state/math-verifications/{manifest['candidate_id']}/{value}.json")
        os.unlink(old)
        (self.root / verification["verification_locator"]).write_bytes(self._canonical(verification))

    def test_legacy_formal_method_without_lean_receipt_is_refused(self):
        _, _, _, manifest, candidate = self._candidate_state()
        with self.assertRaises(SynthesisError):
            record_math_verification(candidate, claim_id=self.claim_id, proposal_id="p-W22",
                                     verifier_id="local-fixture", verifier_version="1", method="formal",
                                     summary="A model says the proof is formally valid.")
        self._approve(candidate)
        self.assertTrue(self.correctness(candidate)["passed"])
        self.forge_legacy(manifest, method="formal")
        gate = self.correctness(candidate)
        self.assertFalse(gate["passed"])
        self.assertIn("Lean kernel attestation", gate["output"])

    def test_roles_and_routed_models_cannot_approve(self):
        _, _, _, _, candidate = self._candidate_state()
        receipts = self.root / "state/inference" / self.run_id / "receipts"
        receipts.mkdir(parents=True)
        (receipts / "call.json").write_text(json.dumps({"model": "qwen-produtor", "target_id": "producer",
                                                         "provider": "ollama-loopback"}))
        for verifier in ("W22", "S20", "qwen-produtor", "PRODUCER", "llm-judge", "model:any"):
            with self.subTest(verifier=verifier), self.assertRaises(IntegrityError):
                record_math_verification(candidate, claim_id=self.claim_id, proposal_id="p-W22",
                                         verifier_id=verifier, verifier_version="1",
                                         method="manual-proof-check", summary="approved")
        self.assertFalse((self.root / "state/math-verifications").exists())

    def test_registered_human_review_approves_only_the_reviewed_bytes(self):
        _, _, _, manifest, candidate = self._candidate_state()
        write_policy(self.root, _policy())
        with self.assertRaises(SynthesisError):
            self._approve(candidate)  # unattested evidence under the attested policy
        with self.assertRaises(IntegrityError):
            self.human(candidate, manifest, content="0" * 64)
        with self.assertRaises(IntegrityError):
            self.human(candidate, manifest, reviewer="human:outro")
        with self.assertRaises(IntegrityError):
            self.human(candidate, manifest, method="formal")
        self.human(candidate, manifest)
        gate = self.correctness(candidate)
        self.assertTrue(gate["passed"], gate["output"])
        self.assertIn(POLICY_PATH, gate["evidence_locators"])

    def test_changed_policy_invalidates_existing_attested_evidence(self):
        _, _, _, manifest, candidate = self._candidate_state()
        write_policy(self.root, _policy())
        self.human(candidate, manifest)
        self.assertTrue(self.correctness(candidate)["passed"])
        (self.root / POLICY_PATH).write_bytes(self._canonical(_policy(human_reviewers=["human:revisor-a", "human:b"])))
        gate = self.correctness(candidate)
        self.assertFalse(gate["passed"])
        self.assertIn("different evidence policy", gate["output"])

    def test_legacy_evidence_written_before_an_attested_policy_is_refused(self):
        _, _, _, _, candidate = self._candidate_state(approve=True)
        self.assertTrue(self.correctness(candidate)["passed"])
        write_policy(self.root, _policy())
        self.assertFalse(self.correctness(candidate)["passed"])

    def test_program_evidence_requires_a_successful_signed_execution(self):
        _, _, _, manifest, candidate = self._candidate_state()
        program = self.root / "config/verifiers/recalculate.py"
        program.parent.mkdir(parents=True)
        program.write_text(
            "import json, sys\n"
            "payload = json.loads(json.load(sys.stdin)['payload'])\n"
            "print(json.dumps({'valid': sum(payload) == 2, 'result': str(sum(payload))}))\n"
        )
        program_hash = hashlib.sha256(program.read_bytes()).hexdigest()
        openssl = "/usr/bin/openssl"
        key = Path(self.temp.name) / "test-executor-key.pem"
        subprocess.run([openssl, "genpkey", "-algorithm", "Ed25519", "-out", str(key)], check=True)
        public = subprocess.check_output([openssl, "pkey", "-in", str(key), "-pubout", "-outform", "DER"])
        policy_hash = write_policy(self.root, _policy(programs=[{
            "program_id": "program:recalculate", "kind": "recalculation_program",
            "locator": "config/verifiers/recalculate.py", "sha256": program_hash,
            "execution_public_key": public[-32:].hex()}]))
        from article_loop.blackboard import Blackboard
        from article_loop.gates import _synthesis
        claim = Blackboard(self.root).claims(self.run_id)[self.claim_id]
        w22 = _synthesis(self.root, manifest)["decision"]["proposal_receipts"]["p-W22"]
        binding = {
            "run_id": self.run_id, "cycle_id": manifest["cycle_id"], "base_hash": manifest["base_hash"],
            "candidate_id": manifest["candidate_id"], "candidate_content_hash": manifest["content_hash"],
            "claim_id": self.claim_id, "claim_binding": {"text_sha256": text_digest(claim["text"]), "type": claim["type"]},
            "proposal_id": "p-W22", "request_receipt_sha256": w22["sha256"], "policy_sha256": policy_hash,
        }

        def submit(receipt, verifier="program:recalculate"):
            return record_math_verification(
                candidate, claim_id=self.claim_id, proposal_id="p-W22", verifier_id=verifier,
                verifier_version="1", method="independent-recalculation", summary="1+1=2", attestation=receipt,
            )

        def execute(payload="[1,1]", *, context=binding, exit_code=None):
            data = program_execution_input(context, payload)
            result = subprocess.run([sys.executable, str(program)], input=data, capture_output=True)
            output = json.loads(result.stdout)
            receipt = {"kind": "recalculation_program", "program_id": "program:recalculate",
                       "program_sha256": program_hash, "input": payload, "output": output,
                       "input_sha256": hashlib.sha256(data).hexdigest(), "output_sha256": digest(output),
                       "exit_code": result.returncode if exit_code is None else exit_code}
            message = Path(self.temp.name) / "test-execution-message"
            message.write_bytes(program_execution_message(receipt, "1"))
            receipt["signature"] = subprocess.check_output(
                [openssl, "pkeyutl", "-sign", "-rawin", "-inkey", str(key), "-in", str(message)]
            ).hex()
            return receipt

        valid = execute()
        for missing in ("input", "output", "signature"):
            with self.subTest(missing=missing), self.assertRaises(SynthesisError):
                submit({field: item for field, item in valid.items() if field != missing})
        for receipt in (
            execute("[1,2]"), execute(exit_code=1), dict(valid, input=""),
            execute(context=dict(binding, candidate_id="c-other")),
            execute(context=dict(binding, request_receipt_sha256="0" * 64)),
            dict(valid, output={"valid": True, "result": "another result"}),
            dict(valid, signature="00" * 64),
        ):
            with self.subTest(receipt=receipt), self.assertRaises((IntegrityError, SynthesisError)):
                submit(receipt)
        with self.assertRaises(IntegrityError):
            submit(valid, verifier="program:other")
        self.assertFalse(self.correctness(candidate)["passed"])
        submit(valid)
        approved = run_gates(candidate)
        self.assertTrue(approved["correctness_math_pass"])
        program.write_text("print(3)\n")
        self.assertFalse(self.correctness(candidate)["passed"])
        with self.assertRaises(IntegrityError):
            verify_gate_report(self.root, approved["report_locator"])

    def test_legacy_program_evidence_is_refused_even_on_direct_ingestion(self):
        _, _, _, manifest, candidate = self._candidate_state(approve=True)
        with self.assertRaises(SynthesisError):
            record_math_verification(candidate, claim_id=self.claim_id, proposal_id="p-W22",
                                     verifier_id="local-fixture", verifier_version="1",
                                     method="symbolic", summary="No execution")
        self.forge_legacy(manifest, method="symbolic")
        self.assertFalse(self.correctness(candidate)["passed"])

    def test_lean_attestation_requires_a_registered_formalization(self):
        _, _, _, _, candidate = self._candidate_state()
        attestation = {"kind": "lean_kernel", "formalization_index": 0, "statement_sha256": "1" * 64,
                       "environment_sha256": "2" * 64, "type_sha256": "3" * 64,
                       "inspection_receipt_id": "lean-r-" + "4" * 64, "inspection_statements": ["True"],
                       "inspection_index": 0, "proof_receipt_id": "lean-r-" + "5" * 64,
                       "proof_declaration": "AMKL.Claim"}
        with self.assertRaises(IntegrityError):
            record_math_verification(candidate, claim_id=self.claim_id, proposal_id="p-W22",
                                     verifier_id="amkl-lean-kernel", verifier_version="2" * 64,
                                     method="formal", summary="kernel", attestation=attestation)
        write_policy(self.root, _policy(environment_sha256="2" * 64, formalizations=[{
            "claim_text": "Another theorem", "claim_type": "theorem", "statement": "True",
            "fidelity_reviewer": "human:revisor-a"}]))
        with self.assertRaises(IntegrityError):
            record_math_verification(candidate, claim_id=self.claim_id, proposal_id="p-W22",
                                     verifier_id="amkl-lean-kernel", verifier_version="2" * 64,
                                     method="formal", summary="kernel", attestation=attestation)

    def test_approved_report_is_reverified_after_restore_under_another_root(self):
        from article_loop.gates import _manifest, _synthesis
        _, _, _, manifest, candidate = self._candidate_state()
        write_policy(self.root, _policy())
        self.human(candidate, manifest)
        approved = run_gates(candidate)
        self.assertTrue(approved["correctness_math_pass"])
        locator = approved["report_locator"]
        self.assertEqual(verify_gate_report(self.root, locator), approved)
        snapshot = tempfile.TemporaryDirectory()
        self.addCleanup(snapshot.cleanup)

        def restored(name):
            target = Path(snapshot.name) / name
            shutil.copytree(self.root, target)
            return target.resolve()

        # Rereading the published report from a restored copy re-verifies the
        # same mathematical approvals against bytes found under the new root.
        moved = restored("moved")
        self.assertEqual(verify_gate_report(moved, locator), approved)
        # Producing new evidence still requires receipts recorded under this root.
        moved_manifest = _manifest(moved, moved / "versions/challengers" / manifest["candidate_id"])
        with self.assertRaises(IntegrityError):
            _synthesis(moved, moved_manifest)
        # Mathematical evidence changed in the copy is still refused.
        policy = restored("policy")
        os.chmod(policy / POLICY_PATH, 0o644)
        (policy / POLICY_PATH).write_bytes(self._canonical(_policy(human_reviewers=["human:revisor-a", "human:b"])))
        with self.assertRaises(IntegrityError):
            verify_gate_report(policy, locator)
        # M6 receipt bytes are read from the new root and checked by hash.
        receipts = restored("receipts")
        frozen = json.loads((receipts / manifest["merge_receipt_locator"]).read_bytes())
        artifact = Path(frozen["decision"]["proposal_receipts"]["p-W22"]["immutable_path"])
        self.assertEqual(artifact.parents[5], self.root.resolve())
        target = receipts / artifact.relative_to(self.root.resolve())
        os.chmod(target, 0o644)
        target.write_bytes(target.read_bytes().replace(b"}", b" }", 1))
        with self.assertRaises(IntegrityError):
            verify_gate_report(receipts, locator)

    def test_policy_is_frozen_and_validated(self):
        write_policy(self.root, _policy())
        self.assertEqual(digest(_policy()), digest(json.loads((self.root / POLICY_PATH).read_bytes())))
        with self.assertRaises(IntegrityError):
            write_policy(self.root, _policy(human_reviewers=[]))
        for bad in (_policy(mode="open"), _policy(human_reviewers=["llm:x"]),
                    _policy(formalizations=[{"claim_text": "x", "claim_type": "theorem",
                                             "statement": "True", "fidelity_reviewer": "human:a"}]),
                    _policy(programs=[{"program_id": "program:x", "kind": "recalculation_program",
                                       "locator": "../escape.py", "sha256": "0" * 64}])):
            with self.subTest(policy=bad), self.assertRaises(IntegrityError):
                write_policy(Path(self.temp.name) / "state", bad)


class RecordedRootTests(unittest.TestCase):
    run_id = "run-fixture"

    def receipt(self, base, digest="a" * 64, run_id=None):
        path = f"{base}/state/orchestration/{run_id or self.run_id}/receipts/{digest}/artifact.json"
        return {"sha256": digest, "immutable_path": path}

    def test_one_exact_canonical_recording_root_is_required(self):
        receipts = [self.receipt("/srv/attempt"), self.receipt("/srv/attempt", "b" * 64)]
        self.assertEqual(recorded_root(self.run_id, receipts), Path("/srv/attempt"))
        for bad in (
            [],
            [self.receipt("/srv/attempt"), self.receipt("/srv/other", "b" * 64)],
            [self.receipt("srv/attempt")],
            [self.receipt("/srv/../attempt")],
            [self.receipt("/srv/attempt", run_id="run-other")],
            [dict(self.receipt("/srv/attempt"), sha256="b" * 64)],
            [dict(self.receipt("/srv/attempt"), sha256="A" * 64)],
            [{"sha256": "a" * 64, "immutable_path": f"/state/orchestration/{self.run_id}/receipts/{'a' * 64}/artifact.json/x"}],
            [{"sha256": "a" * 64, "immutable_path": f"/srv/state/orchestration/{self.run_id}/receipts/{'a' * 64}/other.json"}],
            [{"sha256": "a" * 64}],
            ["not a receipt"],
        ):
            with self.subTest(receipts=bad), self.assertRaises(SynthesisError):
                recorded_root(self.run_id, bad)


# Keep the borrowed fixture class out of this module's test discovery.
del _Fixture


if __name__ == "__main__":
    unittest.main()
