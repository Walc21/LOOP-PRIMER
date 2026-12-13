"""Deterministic, networkless tests for the official one-task M6 smoke."""

from __future__ import annotations

import hashlib
import io
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from typing import Callable
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / ".prime/agent/skills/article-loop/src"))

from article_loop.budget import ManualClock
from article_loop.inference import InferenceResult
from article_loop.inference import canonical_bytes
from article_loop.inference_backends import FakeInferenceBackend
from article_loop.inference_backends import (
    OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
)
from article_loop.ingestion import IngestionError, _directory_hash
from article_loop.m6_smoke import (
    CONTEXT_OVERHEAD_TOKENS, M6SmokeError, SmokeConfig,
    W11_MIN_OUTPUT_TOKENS,
    create_context_selection, preflight_official_smoke, run_official_smoke,
)
from article_loop.state_machine import State
from article_loop.store import DurableStore


ATTEMPT_ID = "attempt-12345678-1234-4123-8123-123456789abc"


def _json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, sort_keys=True) + "\n", encoding="utf-8")


def _tree_hash(path: Path) -> str:
    digest = hashlib.sha256()
    for item in sorted(path.rglob("*")):
        relative = item.relative_to(path).as_posix()
        digest.update(relative.encode())
        if item.is_symlink():
            digest.update(b"symlink:")
            digest.update(os.readlink(item).encode())
        elif item.is_file():
            digest.update(hashlib.sha256(item.read_bytes()).digest())
    return digest.hexdigest()


def _budget_events(attempt: Path, run_id: str) -> list[dict[str, object]]:
    path = attempt / "state/budgets" / f"{run_id}.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def _scientific_payload() -> dict[str, object]:
    return {
        "scope": ["abstract"],
        "evidence_locators": ["readonly:synthetic"],
        "patch_or_operations": {
            "kind": "operations",
            "operations": [{"op": "annotate", "target": "abstract", "value": "synthetic"}],
        },
        "affected_claims": [], "dependencies": [],
        "risk": {"level": "low", "factors": [], "technical_effect_possible": False},
        "confidence": 1.0, "requested_validations": [],
    }


def _build_m3(
    root: Path, *, source_ready: bool = True,
    page_texts: tuple[str, ...] = ("Synthetic M3 source.",),
) -> str:
    for relative in (
        "input/inbox", "workspaces", "artifacts/original", "artifacts/extracted",
        "artifacts/rendered", "versions/champion", "config", "state/events",
        "state/snapshots", "state/checkpoints", "state/locks",
    ):
        (root / relative).mkdir(parents=True, exist_ok=True)
    pdf = root / "input/inbox/artigo.pdf"
    pdf.write_bytes(b"%PDF-1.4\nsynthetic fixture only\n%%EOF\n")
    digest = hashlib.sha256(pdf.read_bytes()).hexdigest()
    run_id = "ingest-" + digest
    original = root / "artifacts/original" / digest
    extracted = root / "artifacts/extracted" / digest
    rendered = root / "artifacts/rendered" / digest
    original.mkdir(); extracted.mkdir(); rendered.mkdir()
    (original / "document.pdf").write_bytes(pdf.read_bytes())
    (extracted / "text.txt").write_text("\f\n".join(page_texts) + "\n", encoding="utf-8")
    lines = []
    blocks = []
    line_number = 1
    for page, text in enumerate(page_texts, 1):
        page_lines = text.splitlines() or [""]
        start = line_number
        for content in page_lines:
            lines.append({"page": page, "line": line_number, "text": content})
            line_number += 1
        blocks.append({"page": page, "line_start": start, "line_end": line_number - 1})
    _json(extracted / "normalized.json", {
        "schema_version": "1.1.0", "source_mode": "PDF_ONLY_RECONSTRUCTION",
        "pages": len(page_texts), "blocks": blocks, "lines": lines,
        "equations": [], "equation_candidates": [], "references": [],
        "reference_candidates": [], "issues": [],
    })
    gate = {"id": "SOURCE_READY", "status": "passed", "scope": "synthetic test fixture"}
    _json(extracted / "source_ready.json", gate)
    (rendered / "page-1.png").write_bytes(b"synthetic-render")
    for directory in (original, extracted, rendered):
        _json(directory / "manifest.json", {"directory_hash": _directory_hash(directory)})
    hashes = {
        "original": _directory_hash(original, exclude={"manifest.json"}),
        "extracted": _directory_hash(extracted, exclude={"manifest.json"}),
        "rendered": _directory_hash(rendered, exclude={"manifest.json"}),
    }
    source_identity = {
        "input_sha256": digest, "source_zip_present": False,
        "source_zip_sha256": None, "source_zip_size_bytes": None,
        "source_mode": "PDF_ONLY_RECONSTRUCTION",
    }
    store = DurableStore(root)
    store.create_run(run_id, actor_id="test-m3", event_id=f"{run_id}:new")
    store.record(
        run_id, State.INGESTED, event_id=f"{run_id}:ingested",
        idempotency_key=f"{run_id}:ingested", actor_id="test-m3",
        event_type="M3_INGESTED", payload={"source_identity": source_identity},
    )
    if source_ready:
        store.record(
            run_id, State.SOURCE_READY, event_id=f"{run_id}:source-ready",
            idempotency_key=f"{run_id}:source-ready", actor_id="test-m3",
            event_type="M3_SOURCE_READY",
            payload={"source_identity": source_identity, "gate": gate, "artifacts": hashes},
        )
    champion = root / "versions/champion/v0000"
    champion.mkdir()
    (champion / "baseline.pdf").write_bytes(pdf.read_bytes())
    shutil.copytree(extracted, champion / "source")
    _json(champion / "ingestion-manifest.json", {
        "input_sha256": digest, "source_identity": source_identity,
        "source_mode": source_identity["source_mode"], "source_zip": None,
        "artifact_hashes": hashes,
    })
    content_hash = _directory_hash(champion)
    _json(champion / "manifest.json", {
        "run_id": run_id, "content_hash": content_hash, "workspace_hash": content_hash,
    })
    return run_id


class OfficialM6SmokeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name)
        self.m3_parent = self.base / "m3"
        self.attempt_parent = self.base / "smokes"
        self.selection_parent = self.base / "selections"
        self.m3_parent.mkdir(); self.attempt_parent.mkdir(); self.selection_parent.mkdir()
        self.m3 = self.m3_parent / "canonical-m3"
        self.run_id = _build_m3(self.m3)
        self.attempt = self.attempt_parent / ATTEMPT_ID
        self.selection = self.selection_parent / "selection-12345678-1234-4123-8123-123456789abc.json"
        create_context_selection(
            ROOT, self.m3, self.run_id, self.selection, [1],
            allowed_m3_parent=self.m3_parent,
            allowed_selection_parent=self.selection_parent,
        )
        self.clock = ManualClock(current=datetime(2026, 1, 1, tzinfo=timezone.utc))
        self.compatibility_proof = {
            "schema_version": "1.0.0", "status": "supported_verified_offline",
            "implementation": "ollama", "implementation_version": "test",
            "version_binding": "pinned_by_executable_sha256",
            "executable_sha256": "a" * 64, "executable_size_bytes": 1,
            "dialect": OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
            "endpoint_path": "/v1/chat/completions",
            "evidence_markers_sha256": "b" * 64,
            "server_contacted": False,
            "compatibility_proof_sha256": "c" * 64,
        }
        self.compatibility_patcher = mock.patch(
            "article_loop.m6_smoke.audit_local_ollama_compatibility",
            return_value=self.compatibility_proof,
        )
        self.compatibility_patcher.start()

    def tearDown(self) -> None:
        self.compatibility_patcher.stop()
        self.temporary.cleanup()

    def mapping(self, **changes: object) -> dict[str, object]:
        value: dict[str, object] = {
            "schema_version": "1.1.0", "enabled": True,
            "m3_root": str(self.m3), "m3_run_id": self.run_id,
            "attempt_root": str(self.attempt), "role_id": "W11",
            "selection_manifest": str(self.selection),
            "model": "operator-model", "endpoint": "http://127.0.0.1:11434/v1/chat/completions",
            "structured_output_dialect": OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
            "deadline_utc": "2026-01-01T00:10:00Z", "timeout_seconds": 30,
            "context_limit": 12_288, "max_output_tokens": W11_MIN_OUTPUT_TOKENS,
            "max_calls": 1, "max_concurrency": 1, "max_retries": 0,
            "max_cycles": 1, "max_cost_microunits": 0, "deny_remote": True,
        }
        value.update(changes)
        return value

    def execute_smoke(self, backend: object, **options: object) -> dict[str, object]:
        return run_official_smoke(
            ROOT, SmokeConfig.from_mapping(self.mapping()),
            allowed_m3_parent=self.m3_parent,
            allowed_attempt_parent=self.attempt_parent,
            allowed_selection_parent=self.selection_parent,
            human_authorized=True, allow_test_doubles=True,
            backend=backend, clock=self.clock, **options,
        )

    def backend(self, *, failure: str | None = None) -> FakeInferenceBackend:
        return FakeInferenceBackend(
            result=InferenceResult(
                json.dumps(_scientific_payload()), 10, 5, 0, True,
                wall_time_seconds=1, finish_reason="stop",
            ),
            failure=failure,
        )

    def test_default_configuration_executes_nothing(self) -> None:
        config = SmokeConfig.from_mapping(self.mapping(enabled=False))
        result = run_official_smoke(
            ROOT, config, allowed_m3_parent=self.m3_parent,
            allowed_attempt_parent=self.attempt_parent,
            allowed_selection_parent=self.selection_parent,
        )
        self.assertEqual({"status": "DISABLED", "executed": False, "calls": 0}, result)
        self.assertFalse(self.attempt.exists())

    def test_missing_human_authorization_blocks_before_backend(self) -> None:
        backend = self.backend()
        with self.assertRaisesRegex(M6SmokeError, "human authorization"):
            run_official_smoke(
                ROOT, SmokeConfig.from_mapping(self.mapping()),
                allowed_m3_parent=self.m3_parent,
                allowed_attempt_parent=self.attempt_parent,
                allowed_selection_parent=self.selection_parent, backend=backend,
            )
        self.assertEqual([], backend.calls)
        self.assertFalse(self.attempt.exists())

    def test_invalid_authorization_and_unauthorized_double_are_rejected(self) -> None:
        config = SmokeConfig.from_mapping(self.mapping())
        with self.assertRaisesRegex(M6SmokeError, "strictly boolean"):
            run_official_smoke(
                ROOT, config, allowed_m3_parent=self.m3_parent,
                allowed_attempt_parent=self.attempt_parent,
                allowed_selection_parent=self.selection_parent,
                human_authorized="yes",  # type: ignore[arg-type]
            )
        with self.assertRaisesRegex(M6SmokeError, "test double"):
            run_official_smoke(
                ROOT, config, allowed_m3_parent=self.m3_parent,
                allowed_attempt_parent=self.attempt_parent,
                allowed_selection_parent=self.selection_parent,
                human_authorized=True, backend=self.backend(),
            )
        self.assertFalse(self.attempt.exists())

    def test_only_literal_ipv4_loopback_is_accepted(self) -> None:
        self.assertEqual("S10", SmokeConfig.from_mapping(self.mapping(role_id="S10")).role_id)
        bad = (
            "http://localhost:11434/v1/chat/completions",
            "http://0.0.0.0:11434/v1/chat/completions",
            "http://192.168.1.2:11434/v1/chat/completions",
            "https://example.com/v1/chat/completions",
            "file:///tmp/model",
        )
        for endpoint in bad:
            with self.subTest(endpoint=endpoint), self.assertRaisesRegex(M6SmokeError, "127.0.0.1"):
                SmokeConfig.from_mapping(self.mapping(endpoint=endpoint))

    def test_single_call_limits_cannot_be_enlarged(self) -> None:
        for field, value in (
            ("max_calls", 2), ("max_concurrency", 2), ("max_retries", 1),
            ("max_cycles", 2), ("max_cost_microunits", 1), ("deny_remote", False),
        ):
            with self.subTest(field=field), self.assertRaises(M6SmokeError):
                SmokeConfig.from_mapping(self.mapping(**{field: value}))

    def test_w11_rejects_output_below_the_official_minimum(self) -> None:
        with self.assertRaisesRegex(M6SmokeError, "at least 2048"):
            SmokeConfig.from_mapping(self.mapping(max_output_tokens=2047))
        accepted = SmokeConfig.from_mapping(self.mapping(max_output_tokens=2048))
        self.assertEqual(2048, accepted.max_output_tokens)

    def test_deadline_missing_invalid_expired_or_insufficient_blocks_before_route(self) -> None:
        invalid = (None, "not-a-date", "2026-01-01T00:00:00Z", "2026-01-01T00:00:10Z")
        for index, deadline in enumerate(invalid):
            attempt = self.attempt_parent / f"attempt-12345678-1234-4123-8123-123456789ab{index}"
            mapping = self.mapping(deadline_utc=deadline, attempt_root=str(attempt))
            try:
                config = SmokeConfig.from_mapping(mapping)
            except M6SmokeError:
                continue
            with self.assertRaises(M6SmokeError):
                run_official_smoke(
                    ROOT, config, allowed_m3_parent=self.m3_parent,
                    allowed_attempt_parent=self.attempt_parent,
                    allowed_selection_parent=self.selection_parent,
                    human_authorized=True, allow_test_doubles=True,
                    backend=self.backend(), clock=self.clock,
                )
            self.assertFalse(attempt.exists())

    def test_large_selected_m3_block_is_blocked_before_attempt_or_any_effect(self) -> None:
        large_m3 = self.m3_parent / "large-m3"
        large_run = _build_m3(large_m3, page_texts=("x" * 40_000,))
        large_selection = self.selection_parent / "selection-22345678-1234-4123-8123-123456789abc.json"
        create_context_selection(
            ROOT, large_m3, large_run, large_selection, [1],
            allowed_m3_parent=self.m3_parent,
            allowed_selection_parent=self.selection_parent,
        )
        attempt = self.attempt_parent / "attempt-22345678-1234-4123-8123-123456789abc"
        backend = self.backend()
        before = _tree_hash(large_m3)
        with self.assertRaisesRegex(M6SmokeError, "before attempt creation"):
            run_official_smoke(
                ROOT, SmokeConfig.from_mapping(self.mapping(
                    m3_root=str(large_m3), m3_run_id=large_run,
                    selection_manifest=str(large_selection), attempt_root=str(attempt),
                )), allowed_m3_parent=self.m3_parent,
                allowed_attempt_parent=self.attempt_parent,
                allowed_selection_parent=self.selection_parent,
                human_authorized=True, allow_test_doubles=True,
                backend=backend, clock=self.clock,
            )
        self.assertFalse(attempt.exists(), "regression: the old flow created the attempt before overflow")
        self.assertEqual([], backend.calls)
        self.assertEqual(before, _tree_hash(large_m3))
        self.assertFalse(any(self.attempt_parent.rglob("routes")))
        self.assertFalse(any(self.attempt_parent.rglob("budgets")))
        self.assertFalse(any(self.attempt_parent.rglob("receipts")))

    def test_preflight_materializes_exact_prompt_without_creating_attempt(self) -> None:
        result = preflight_official_smoke(
            ROOT, SmokeConfig.from_mapping(self.mapping()),
            allowed_m3_parent=self.m3_parent,
            allowed_attempt_parent=self.attempt_parent,
            allowed_selection_parent=self.selection_parent,
            clock=self.clock,
        )
        self.assertEqual("READY", result["status"])
        self.assertFalse(result["attempt_created"])
        self.assertFalse(self.attempt.exists())
        admission = result["admission"]
        self.assertEqual(
            admission["total_admission_tokens"],
            admission["estimated_input_tokens"]
            + admission["reserved_output_tokens"]
            + admission["overhead_tokens"],
        )
        self.assertEqual(CONTEXT_OVERHEAD_TOKENS, admission["overhead_tokens"])
        self.assertEqual(admission["estimated_input_tokens"], admission["safe_input_token_upper_bound"])
        self.assertEqual(
            result["request_manifest"]["request"]["request_body_sha256"],
            admission["request_body_sha256"],
        )
        self.assertLessEqual(admission["total_admission_tokens"], admission["context_limit"])

    def test_missing_compatibility_proof_blocks_before_any_durable_effect(self) -> None:
        backend = self.backend()
        with mock.patch(
            "article_loop.m6_smoke.audit_local_ollama_compatibility",
            side_effect=M6SmokeError("offline Ollama compatibility proof is unavailable"),
        ), self.assertRaisesRegex(M6SmokeError, "compatibility proof"):
            run_official_smoke(
                ROOT, SmokeConfig.from_mapping(self.mapping()),
                allowed_m3_parent=self.m3_parent,
                allowed_attempt_parent=self.attempt_parent,
                allowed_selection_parent=self.selection_parent,
                human_authorized=True, allow_test_doubles=True,
                backend=backend, clock=self.clock,
            )
        self.assertFalse(self.attempt.exists())
        self.assertEqual([], backend.calls)
        self.assertFalse(any(self.attempt_parent.rglob("routes")))
        self.assertFalse(any(self.attempt_parent.rglob("budgets")))
        self.assertFalse(any(self.attempt_parent.rglob("receipts")))

    def test_selection_missing_tampered_unsafe_or_noncanonical_blocks_before_attempt(self) -> None:
        with self.assertRaisesRegex(M6SmokeError, "selection paths"):
            SmokeConfig.from_mapping(self.mapping(selection_manifest=None))

        original = json.loads(self.selection.read_text(encoding="utf-8"))
        variants: list[tuple[str, Callable[[dict[str, object]], None]]] = [
            ("hash", lambda value: value.__setitem__("selection_hash", "0" * 64)),
            ("locator", lambda value: value["units"][0].__setitem__("locator", "readonly:/etc/passwd")),  # type: ignore[index,union-attr]
            ("incomplete", lambda value: value.pop("units")),
        ]
        for index, (name, mutate) in enumerate(variants):
            path = self.selection_parent / f"selection-32345678-1234-4123-8123-123456789ab{index}.json"
            value = json.loads(json.dumps(original))
            value["selection_id"] = path.stem
            mutate(value)
            path.write_bytes(canonical_bytes(value) + b"\n")
            attempt = self.attempt_parent / f"attempt-32345678-1234-4123-8123-123456789ab{index}"
            with self.subTest(name=name), self.assertRaises(M6SmokeError):
                run_official_smoke(
                    ROOT, SmokeConfig.from_mapping(self.mapping(
                        selection_manifest=str(path), attempt_root=str(attempt),
                    )), allowed_m3_parent=self.m3_parent,
                    allowed_attempt_parent=self.attempt_parent,
                    allowed_selection_parent=self.selection_parent,
                    human_authorized=True, allow_test_doubles=True,
                    backend=self.backend(), clock=self.clock,
                )
            self.assertFalse(attempt.exists())

        content_hash_path = self.selection_parent / "selection-32345678-1234-4123-8123-123456789ab3.json"
        content_hash_value = json.loads(json.dumps(original))
        content_hash_value["selection_id"] = content_hash_path.stem
        content_hash_value["units"][0]["content_sha256"] = "f" * 64
        content_hash_value["selection_hash"] = hashlib.sha256(canonical_bytes({
            key: value for key, value in content_hash_value.items()
            if key != "selection_hash"
        })).hexdigest()
        content_hash_path.write_bytes(canonical_bytes(content_hash_value) + b"\n")
        content_hash_attempt = self.attempt_parent / "attempt-32345678-1234-4123-8123-123456789ab3"
        with self.assertRaisesRegex(M6SmokeError, "canonical M3 block"):
            run_official_smoke(
                ROOT, SmokeConfig.from_mapping(self.mapping(
                    selection_manifest=str(content_hash_path),
                    attempt_root=str(content_hash_attempt),
                )), allowed_m3_parent=self.m3_parent,
                allowed_attempt_parent=self.attempt_parent,
                allowed_selection_parent=self.selection_parent,
                human_authorized=True, allow_test_doubles=True,
                backend=self.backend(), clock=self.clock,
            )
        self.assertFalse(content_hash_attempt.exists())

        outside = self.base / "selection-42345678-1234-4123-8123-123456789abc.json"
        outside.write_bytes(self.selection.read_bytes())
        with self.assertRaisesRegex(M6SmokeError, "direct selection"):
            preflight_official_smoke(
                ROOT, SmokeConfig.from_mapping(self.mapping(selection_manifest=str(outside))),
                allowed_m3_parent=self.m3_parent,
                allowed_attempt_parent=self.attempt_parent,
                allowed_selection_parent=self.selection_parent,
                clock=self.clock,
            )
        linked = self.selection_parent / "selection-52345678-1234-4123-8123-123456789abc.json"
        linked.symlink_to(self.selection)
        with self.assertRaisesRegex(M6SmokeError, "symlink"):
            preflight_official_smoke(
                ROOT, SmokeConfig.from_mapping(self.mapping(selection_manifest=str(linked))),
                allowed_m3_parent=self.m3_parent,
                allowed_attempt_parent=self.attempt_parent,
                allowed_selection_parent=self.selection_parent,
                clock=self.clock,
            )

    def test_cli_pre_attempt_failure_is_structured_json_without_traceback(self) -> None:
        from scripts import m6_official_smoke as cli
        argv = [
            "--m3-root", str(self.m3), "--m3-run-id", self.run_id,
            "--attempt-root", str(self.attempt),
            "--selection-manifest", str(self.selection), "--role", "W11",
            "--model", "operator-model",
            "--endpoint", "http://127.0.0.1:11434/v1/chat/completions",
            "--structured-output-dialect", OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
            "--deadline-utc", "2026-01-01T00:10:00Z",
            "--timeout-seconds", "30", "--context-limit", "8192",
            "--max-output-tokens", "2048", "--preflight-only",
        ]
        output = io.StringIO()
        with mock.patch.object(
            cli, "preflight_official_smoke",
            side_effect=M6SmokeError("selected M3 context exceeds context_limit before attempt creation"),
        ), redirect_stdout(output):
            code = cli.main(argv)
        value = json.loads(output.getvalue())
        self.assertEqual(2, code)
        self.assertEqual("BLOCKED", value["status"])
        self.assertNotIn("Traceback", output.getvalue())

    def test_selection_generator_is_inert_without_create(self) -> None:
        output = self.selection_parent / "selection-62345678-1234-4123-8123-123456789abc.json"
        result = subprocess.run(
            [
                sys.executable, str(ROOT / "scripts/m6_context_selection.py"),
                "--m3-root", str(self.m3), "--m3-run-id", self.run_id,
                "--output", str(output), "--page", "1",
            ], cwd=ROOT, check=False, text=True, capture_output=True,
        )
        self.assertEqual(0, result.returncode)
        self.assertEqual("DISABLED", json.loads(result.stdout)["status"])
        self.assertFalse(output.exists())
        with self.assertRaisesRegex(M6SmokeError, "already exists"):
            create_context_selection(
                ROOT, self.m3, self.run_id, self.selection, [1],
                allowed_m3_parent=self.m3_parent,
                allowed_selection_parent=self.selection_parent,
            )
        with self.assertRaisesRegex(M6SmokeError, "unique"):
            create_context_selection(
                ROOT, self.m3, self.run_id, output, [1, 1],
                allowed_m3_parent=self.m3_parent,
                allowed_selection_parent=self.selection_parent,
            )

    def test_line_segment_materializes_exact_canonical_subset(self) -> None:
        segmented_m3 = self.m3_parent / "segmented-m3"
        segmented_run = _build_m3(
            segmented_m3, page_texts=("alpha\nbeta\ngamma",),
        )
        selection = (
            self.selection_parent
            / "selection-13345678-1234-4123-8123-123456789abc.json"
        )
        result = create_context_selection(
            ROOT, segmented_m3, segmented_run, selection,
            segments=[(1, 2, 2)],
            allowed_m3_parent=self.m3_parent,
            allowed_selection_parent=self.selection_parent,
        )
        self.assertEqual("2.0.0", result["selection_version"])
        self.assertEqual(
            [{"page": 1, "line_start": 2, "line_end": 2}],
            result["selected_segments"],
        )

        import article_loop.m6_smoke as smoke_module
        binding = smoke_module._source_binding(segmented_m3, segmented_run)
        manifest, _, items = smoke_module._load_selection(
            ROOT, segmented_m3, binding, selection, self.selection_parent,
        )
        expected_fragment = canonical_bytes({
            "schema_version": "2.0.0",
            "locator": "m3-normalized:segment:page-0001:lines-000002-000002",
            "page": 1, "line_start": 2, "line_end": 2,
            "lines": [{"page": 1, "line": 2, "text": "beta"}],
        })
        self.assertEqual(expected_fragment.decode("ascii"), items[0].text)
        self.assertEqual(hashlib.sha256(expected_fragment).hexdigest(), items[0].sha256)
        self.assertLess(manifest["units"][0]["content_bytes"], len(
            canonical_bytes({
                "schema_version": "1.0.0",
                "locator": "m3-normalized:block:page-0001:lines-000001-000003",
                "page": 1, "line_start": 1, "line_end": 3,
                "lines": [
                    {"page": 1, "line": 1, "text": "alpha"},
                    {"page": 1, "line": 2, "text": "beta"},
                    {"page": 1, "line": 3, "text": "gamma"},
                ],
            })
        ))

    def test_line_segments_are_sorted_without_merge_and_overlap_is_rejected(self) -> None:
        segmented_m3 = self.m3_parent / "ordered-m3"
        segmented_run = _build_m3(
            segmented_m3, page_texts=("one\ntwo\nthree\nfour",),
        )
        selection = (
            self.selection_parent
            / "selection-14345678-1234-4123-8123-123456789abc.json"
        )
        create_context_selection(
            ROOT, segmented_m3, segmented_run, selection,
            segments=[(1, 4, 4), (1, 1, 2)],
            allowed_m3_parent=self.m3_parent,
            allowed_selection_parent=self.selection_parent,
        )
        manifest = json.loads(selection.read_text(encoding="utf-8"))
        self.assertEqual(
            [(1, 1, 2), (1, 4, 4)],
            [
                (unit["page"], unit["line_start"], unit["line_end"])
                for unit in manifest["units"]
            ],
        )
        self.assertEqual(2, len(manifest["units"]), "adjacent/gapped units are never merged")

        invalid = (
            ([(1, 1, 2), (1, 1, 2)], "unique"),
            ([(1, 1, 3), (1, 3, 4)], "overlap"),
            ([(1, 3, 2)], "bounds"),
            ([(1, 8, 8)], "empty"),
            ([(2, 1, 1)], "page does not exist"),
        )
        for index, (segments, message) in enumerate(invalid):
            output = (
                self.selection_parent
                / f"selection-15345678-1234-4123-8123-123456789ab{index}.json"
            )
            with self.subTest(segments=segments), self.assertRaisesRegex(
                M6SmokeError, message,
            ):
                create_context_selection(
                    ROOT, segmented_m3, segmented_run, output,
                    segments=segments,
                    allowed_m3_parent=self.m3_parent,
                    allowed_selection_parent=self.selection_parent,
                )
            self.assertFalse(output.exists())

    def test_segment_manifest_tampering_and_m3_change_invalidate_selection(self) -> None:
        segmented_m3 = self.m3_parent / "tamper-m3"
        segmented_run = _build_m3(segmented_m3, page_texts=("one\ntwo",))
        selection = (
            self.selection_parent
            / "selection-16345678-1234-4123-8123-123456789abc.json"
        )
        create_context_selection(
            ROOT, segmented_m3, segmented_run, selection,
            segments=[(1, 1, 1)],
            allowed_m3_parent=self.m3_parent,
            allowed_selection_parent=self.selection_parent,
        )
        value = json.loads(selection.read_text(encoding="utf-8"))
        value["selected_content_sha256"] = "f" * 64
        value["selection_hash"] = hashlib.sha256(canonical_bytes({
            key: item for key, item in value.items() if key != "selection_hash"
        })).hexdigest()
        selection.write_bytes(canonical_bytes(value) + b"\n")
        attempt = (
            self.attempt_parent
            / "attempt-16345678-1234-4123-8123-123456789abc"
        )
        with self.assertRaisesRegex(M6SmokeError, "aggregate"):
            preflight_official_smoke(
                ROOT, SmokeConfig.from_mapping(self.mapping(
                    m3_root=str(segmented_m3), m3_run_id=segmented_run,
                    selection_manifest=str(selection), attempt_root=str(attempt),
                )),
                allowed_m3_parent=self.m3_parent,
                allowed_attempt_parent=self.attempt_parent,
                allowed_selection_parent=self.selection_parent,
                clock=self.clock,
            )
        self.assertFalse(attempt.exists())

        changed_m3 = self.m3_parent / "changed-m3"
        changed_run = _build_m3(changed_m3, page_texts=("one\ntwo",))
        changed_selection = (
            self.selection_parent
            / "selection-17345678-1234-4123-8123-123456789abc.json"
        )
        create_context_selection(
            ROOT, changed_m3, changed_run, changed_selection,
            segments=[(1, 1, 1)],
            allowed_m3_parent=self.m3_parent,
            allowed_selection_parent=self.selection_parent,
        )
        normalized = (
            changed_m3 / "artifacts/extracted"
            / changed_run.removeprefix("ingest-") / "normalized.json"
        )
        normalized_value = json.loads(normalized.read_text(encoding="utf-8"))
        normalized_value["lines"][0]["text"] = "changed"
        _json(normalized, normalized_value)
        with self.assertRaisesRegex(M6SmokeError, "M3 validation failed"):
            preflight_official_smoke(
                ROOT, SmokeConfig.from_mapping(self.mapping(
                    m3_root=str(changed_m3), m3_run_id=changed_run,
                    selection_manifest=str(changed_selection),
                    attempt_root=str(attempt),
                )),
                allowed_m3_parent=self.m3_parent,
                allowed_attempt_parent=self.attempt_parent,
                allowed_selection_parent=self.selection_parent,
                clock=self.clock,
            )
        self.assertFalse(attempt.exists())

    def test_selection_paths_reject_nonregular_absolute_and_traversal_inputs(self) -> None:
        nonregular = (
            self.selection_parent
            / "selection-18345678-1234-4123-8123-123456789abc.json"
        )
        nonregular.mkdir()
        with self.assertRaisesRegex(M6SmokeError, "missing or unsafe"):
            preflight_official_smoke(
                ROOT, SmokeConfig.from_mapping(self.mapping(
                    selection_manifest=str(nonregular),
                )),
                allowed_m3_parent=self.m3_parent,
                allowed_attempt_parent=self.attempt_parent,
                allowed_selection_parent=self.selection_parent,
                clock=self.clock,
            )
        for raw in (str(self.m3), "../runtime/m3-real-attempts/attempt-invalid"):
            result = subprocess.run(
                [
                    sys.executable, str(ROOT / "scripts/m6_context_selection.py"),
                    "--m3-root", raw, "--m3-run-id", self.run_id,
                    "--output", "runtime/m6-context-selections/"
                    "selection-19345678-1234-4123-8123-123456789abc.json",
                    "--segment", "1:1:1", "--create",
                ],
                cwd=ROOT, check=False, text=True, capture_output=True,
            )
            with self.subTest(raw=raw):
                self.assertEqual(2, result.returncode)
                self.assertEqual("BLOCKED", json.loads(result.stdout)["status"])

    def test_page_manifest_version_one_remains_explicitly_compatible(self) -> None:
        manifest = json.loads(self.selection.read_text(encoding="utf-8"))
        self.assertEqual("1.0.0", manifest["schema_version"])
        self.assertNotIn("selection_kind", manifest)
        result = preflight_official_smoke(
            ROOT, SmokeConfig.from_mapping(self.mapping()),
            allowed_m3_parent=self.m3_parent,
            allowed_attempt_parent=self.attempt_parent,
            allowed_selection_parent=self.selection_parent,
            clock=self.clock,
        )
        self.assertEqual("1.0.0", result["selection"]["schema_version"])
        self.assertEqual("page-0001", result["selection"]["units"][0]["unit_id"])

    def test_compact_segment_preflight_and_execution_share_exact_request(self) -> None:
        large_m3 = self.m3_parent / "compact-m3"
        large_run = _build_m3(
            large_m3, page_texts=("pertinent line\n" + "x" * 40_000,),
        )
        compact = (
            self.selection_parent
            / "selection-20345678-1234-4123-8123-123456789abc.json"
        )
        whole = (
            self.selection_parent
            / "selection-21345678-1234-4123-8123-123456789abc.json"
        )
        create_context_selection(
            ROOT, large_m3, large_run, compact,
            segments=[(1, 1, 1)],
            allowed_m3_parent=self.m3_parent,
            allowed_selection_parent=self.selection_parent,
        )
        create_context_selection(
            ROOT, large_m3, large_run, whole, [1],
            allowed_m3_parent=self.m3_parent,
            allowed_selection_parent=self.selection_parent,
        )
        compact_attempt = (
            self.attempt_parent
            / "attempt-20345678-1234-4123-8123-123456789abc"
        )
        compact_config = SmokeConfig.from_mapping(self.mapping(
            m3_root=str(large_m3), m3_run_id=large_run,
            selection_manifest=str(compact), attempt_root=str(compact_attempt),
        ))
        preflight = preflight_official_smoke(
            ROOT, compact_config,
            allowed_m3_parent=self.m3_parent,
            allowed_attempt_parent=self.attempt_parent,
            allowed_selection_parent=self.selection_parent,
            clock=self.clock,
        )
        self.assertEqual("READY", preflight["status"])
        self.assertGreaterEqual(preflight["admission"]["headroom_tokens"], 0)
        self.assertEqual(
            preflight["admission"]["estimated_input_tokens"],
            (
                preflight["admission"]["request_body_bytes"] * 2 + 3
            ) // 4,
        )

        backend = self.backend()
        outcome = run_official_smoke(
            ROOT, compact_config,
            allowed_m3_parent=self.m3_parent,
            allowed_attempt_parent=self.attempt_parent,
            allowed_selection_parent=self.selection_parent,
            human_authorized=True, allow_test_doubles=True,
            backend=backend, clock=self.clock,
        )
        self.assertEqual("STOPPED_AFTER_ONE_TASK", outcome["status"])
        persisted = json.loads(
            (compact_attempt / "inputs/request-manifest.json").read_text(
                encoding="utf-8",
            )
        )
        self.assertEqual(
            preflight["request_manifest"]["request"]["request_body_sha256"],
            persisted["request"]["request_body_sha256"],
        )
        self.assertEqual(preflight["admission"], persisted["admission"])
        self.assertEqual(1, len(backend.calls))

        blocked_attempt = (
            self.attempt_parent
            / "attempt-21345678-1234-4123-8123-123456789abc"
        )
        blocked_config = SmokeConfig.from_mapping(self.mapping(
            m3_root=str(large_m3), m3_run_id=large_run,
            selection_manifest=str(whole), attempt_root=str(blocked_attempt),
        ))
        with self.assertRaisesRegex(M6SmokeError, "before attempt creation") as raised:
            preflight_official_smoke(
                ROOT, blocked_config,
                allowed_m3_parent=self.m3_parent,
                allowed_attempt_parent=self.attempt_parent,
                allowed_selection_parent=self.selection_parent,
                clock=self.clock,
            )
        self.assertEqual("BLOCKED", raised.exception.inspection["admission"]["status"])
        self.assertLess(raised.exception.inspection["admission"]["headroom_tokens"], 0)
        self.assertFalse(blocked_attempt.exists())
        self.assertFalse(any(blocked_attempt.rglob("routes")))
        self.assertFalse(any(blocked_attempt.rglob("budgets")))
        self.assertFalse(any(blocked_attempt.rglob("receipts")))

    def test_source_ready_hash_symlink_and_traversal_fail_before_backend(self) -> None:
        cases: list[tuple[str, Callable[[Path], str]]] = []
        cases.append(("state", lambda root: _build_m3(root, source_ready=False)))
        def corrupt(root: Path) -> str:
            run = _build_m3(root)
            digest = run.removeprefix("ingest-")
            (root / "artifacts/extracted" / digest / "text.txt").write_text("changed", encoding="utf-8")
            return run
        cases.append(("hash", corrupt))
        def symlink(root: Path) -> str:
            run = _build_m3(root)
            digest = run.removeprefix("ingest-")
            text = root / "artifacts/extracted" / digest / "text.txt"
            text.unlink(); text.symlink_to("/etc/passwd")
            return run
        cases.append(("symlink", symlink))
        for index, (name, mutate) in enumerate(cases):
            bad = self.m3_parent / f"bad-{name}"
            run = mutate(bad)
            attempt = self.attempt_parent / f"attempt-22345678-1234-4123-8123-123456789ab{index}"
            backend = self.backend()
            with self.subTest(name=name), self.assertRaises((M6SmokeError, IngestionError)):
                run_official_smoke(
                    ROOT, SmokeConfig.from_mapping(self.mapping(
                        m3_root=str(bad), m3_run_id=run, attempt_root=str(attempt),
                    )), allowed_m3_parent=self.m3_parent,
                    allowed_attempt_parent=self.attempt_parent,
                    allowed_selection_parent=self.selection_parent,
                    human_authorized=True, allow_test_doubles=True,
                    backend=backend, clock=self.clock,
                )
            self.assertEqual([], backend.calls)
            self.assertFalse(attempt.exists())
        outside = self.base / "outside"
        outside.mkdir()
        with self.assertRaisesRegex(M6SmokeError, "direct child"):
            run_official_smoke(
                ROOT, SmokeConfig.from_mapping(self.mapping(m3_root=str(outside))),
                allowed_m3_parent=self.m3_parent,
                allowed_attempt_parent=self.attempt_parent,
                allowed_selection_parent=self.selection_parent,
                human_authorized=True, allow_test_doubles=True,
                backend=self.backend(), clock=self.clock,
            )

    def test_success_preserves_real_order_receipt_reconciliation_and_stop(self) -> None:
        seen: dict[str, object] = {}
        outer = self
        class OrderedBackend(FakeInferenceBackend):
            def complete(self, request, target):  # type: ignore[no-untyped-def]
                route_dir = outer.attempt / "state/inference" / request.run_id / "routes"
                seen["route"] = bool(list(route_dir.glob("*.json")))
                seen["status"] = _budget_events(outer.attempt, request.run_id)[-1]["event_type"]
                return super().complete(request, target)
        backend = OrderedBackend(result=self.backend().result)
        result = self.execute_smoke(backend)
        self.assertEqual("STOPPED_AFTER_ONE_TASK", result["status"])
        self.assertEqual({"route": True, "status": "ADMITTED"}, seen)
        self.assertTrue(result["receipt_created"])
        self.assertTrue(result["reconciled"])
        events = _budget_events(self.attempt, str(result["run_id"]))
        kinds = [event["event_type"] for event in events]
        self.assertLess(kinds.index("RESERVED"), kinds.index("ADMITTED"))
        self.assertLess(kinds.index("ADMITTED"), kinds.index("RECONCILED"))
        self.assertEqual("STOPPED", kinds[-1])
        self.assertEqual(1, len(backend.calls))
        self.assertFalse((self.attempt / "versions/challengers").exists())

    def test_s10_content_becomes_a_packet_bound_to_the_one_task(self) -> None:
        from article_loop.inference import InferenceStore, model_output_schema

        fixture = self

        class DepartmentBackend(FakeInferenceBackend):
            def complete(self, request, target):
                schema = model_output_schema(ROOT, request)
                fixture.assertEqual(set(schema["properties"]), {
                    "status", "no_change_justification", "evidence_locators",
                })
                task = json.loads((fixture.attempt / "inputs/task.json").read_bytes())
                self.result = InferenceResult(json.dumps({
                    "status": "no_change",
                    "no_change_justification": "Inspeção concluída sem mudança proposta.",
                    "evidence_locators": task["input_locators"],
                }), 10, 5, 0, True, wall_time_seconds=1, finish_reason="stop")
                self.request = request
                return super().complete(request, target)

        backend = DepartmentBackend()
        outcome = run_official_smoke(
            ROOT, SmokeConfig.from_mapping(self.mapping(role_id="S10")),
            allowed_m3_parent=self.m3_parent,
            allowed_attempt_parent=self.attempt_parent,
            allowed_selection_parent=self.selection_parent,
            human_authorized=True, allow_test_doubles=True, backend=backend, clock=self.clock,
        )
        self.assertEqual("STOPPED_AFTER_ONE_TASK", outcome["status"])
        self.assertTrue(outcome["reconciled"])
        task = json.loads((self.attempt / "inputs/task.json").read_bytes())
        store = InferenceStore(self.attempt, outcome["run_id"], contract_root=ROOT)
        workspace = self.attempt / "workspaces" / "S10"
        workspace.mkdir(parents=True)
        published = store.materialize_output(outcome["call_id"], workspace, request=backend.request)
        packet_path = workspace / "department-packet.json"
        self.assertEqual(Path(published["path"]), packet_path)
        packet = json.loads(packet_path.read_bytes())
        self.assertEqual(packet["packet_id"], task["task_id"])
        self.assertEqual(packet["base_hash"], task["base_hash"])
        self.assertEqual(packet["department_id"], "S10")
        self.assertEqual(packet["created_at"], task["created_at"])
        self.assertEqual(packet["evidence_locators"], task["input_locators"])
        for field in ("proposal_ids", "specialist_task_ids", "dependency_reviews"):
            self.assertEqual(packet[field], [])
        self.assertEqual(len(backend.calls), 1)

    def test_default_clock_authorization_uses_the_ledgers_canonical_time(self) -> None:
        """Reproduce the pre-reservation microsecond split without bypassing reserve."""
        import article_loop.m6_smoke as smoke_module
        from article_loop.budget import BudgetLedger as RealBudgetLedger

        captured = datetime(2026, 1, 1, tzinfo=timezone.utc)
        independently_emitted = captured + timedelta(microseconds=1)
        real_now = smoke_module._now
        ledgers = []

        def ledger_with_captured_default(*args, **kwargs):  # type: ignore[no-untyped-def]
            self.assertIsNone(kwargs["clock"])
            kwargs["clock"] = ManualClock(current=captured)
            ledger = RealBudgetLedger(*args, **kwargs)
            real_reserve = ledger.reserve

            def reserve_with_live_authorization(*reserve_args, **reserve_kwargs):  # type: ignore[no-untyped-def]
                # The fake backend must remain non-live to prevent I/O, but this
                # regression must exercise the real live authorization gate.
                reserve_kwargs["live"] = True
                return real_reserve(*reserve_args, **reserve_kwargs)

            ledger.reserve = reserve_with_live_authorization  # type: ignore[method-assign]
            ledgers.append(ledger)
            return ledger

        def split_wall_clock(clock):  # type: ignore[no-untyped-def]
            if clock is None:
                return independently_emitted.isoformat().replace("+00:00", "Z")
            return real_now(clock)

        backend = self.backend()
        with (
            mock.patch.object(smoke_module, "BudgetLedger", side_effect=ledger_with_captured_default),
            mock.patch.object(smoke_module, "_now", side_effect=split_wall_clock),
        ):
            result = run_official_smoke(
                ROOT, SmokeConfig.from_mapping(self.mapping()),
                allowed_m3_parent=self.m3_parent,
                allowed_attempt_parent=self.attempt_parent,
                allowed_selection_parent=self.selection_parent,
                human_authorized=True, allow_test_doubles=True,
                backend=backend, clock=None,
            )

        self.assertEqual("STOPPED_AFTER_ONE_TASK", result["status"])
        self.assertEqual(1, len(ledgers))
        self.assertEqual(1, len(backend.calls))
        events = _budget_events(self.attempt, str(result["run_id"]))
        kinds = [event["event_type"] for event in events]
        self.assertEqual(captured.isoformat().replace("+00:00", "Z"), events[0]["payload"]["approved_at"])
        reserved = next(event for event in events if event["event_type"] == "RESERVED")
        self.assertIs(True, reserved["payload"]["live"])
        self.assertLess(kinds.index("AUTHORIZATION"), kinds.index("RESERVED"))
        self.assertLess(kinds.index("RESERVED"), kinds.index("ADMITTED"))
        self.assertLess(kinds.index("ADMITTED"), kinds.index("RECONCILED"))
        self.assertNotIn("RELEASED", kinds)
        self.assertFalse(result["retry_performed"])
        self.assertFalse(result["refund_performed"])

    def test_persisted_selection_and_admission_are_exactly_the_prompt_inputs(self) -> None:
        result = self.execute_smoke(self.backend())
        persisted = self.attempt / "inputs/context-selection.json"
        self.assertEqual(self.selection.read_bytes(), persisted.read_bytes())
        manifest = json.loads(persisted.read_text(encoding="utf-8"))
        prompt = (self.attempt / "inputs/prompt.txt").read_bytes()
        prompt_manifest = json.loads(
            (self.attempt / "inputs/prompt-manifest.json").read_text(encoding="utf-8")
        )
        request_manifest = json.loads(
            (self.attempt / "inputs/request-manifest.json").read_text(encoding="utf-8")
        )
        self.assertEqual(hashlib.sha256(self.selection.read_bytes()).hexdigest(), prompt_manifest["selection_manifest_sha256"])
        self.assertEqual(manifest["selection_hash"], prompt_manifest["selection_hash"])
        self.assertEqual(hashlib.sha256(prompt).hexdigest(), prompt_manifest["prompt_sha256"])
        request_without_hash = {
            key: value for key, value in request_manifest.items()
            if key != "request_manifest_sha256"
        }
        self.assertEqual(
            hashlib.sha256(canonical_bytes(request_without_hash)).hexdigest(),
            request_manifest["request_manifest_sha256"],
        )
        self.assertEqual(
            request_manifest["request_manifest_sha256"],
            prompt_manifest["request_manifest_sha256"],
        )
        self.assertEqual(
            self.compatibility_proof["compatibility_proof_sha256"],
            prompt_manifest["compatibility_proof_sha256"],
        )
        request_record = request_manifest["request"]
        self.assertEqual(len(prompt), request_record["prompt_bytes"])
        self.assertEqual(hashlib.sha256(prompt).hexdigest(), request_record["prompt_sha256"])
        self.assertEqual(admission := prompt_manifest["admission"], request_manifest["admission"])
        self.assertEqual(admission["request_body_bytes"], request_record["request_body_bytes"])
        self.assertEqual(admission["request_body_sha256"], request_record["request_body_sha256"])
        prompt_text = prompt.decode("utf-8")
        projected_text = prompt_text.split("# Schema de saída\n", 1)[1].split(
            "\n\n# Contrato routed de saída", 1,
        )[0]
        projected = json.loads(projected_text)
        self.assertEqual(set(_scientific_payload()) - {"dependencies"}, set(projected["properties"]))
        self.assertFalse({
            "schema_version", "proposal_id", "role_id", "cycle_id",
            "base_hash", "prompt_version", "dependencies",
        } & set(projected["properties"]))
        self.assertIn("exatamente um objeto JSON", prompt_text)
        self.assertIn("nenhum texto, Markdown ou bloco", prompt_text)
        self.assertEqual(len(prompt), admission["compiled_prompt_and_context_bytes"])
        self.assertEqual(
            admission["total_admission_tokens"],
            prompt_manifest["estimated_tokens"]
            + self.mapping()["max_output_tokens"] + CONTEXT_OVERHEAD_TOKENS,
        )
        self.assertEqual("STOPPED_AFTER_ONE_TASK", result["status"])

    def test_invalid_structured_responses_remain_failed_output_without_retry(self) -> None:
        payload_with_protocol = _scientific_payload()
        payload_with_protocol["role_id"] = "W11"
        missing_science = _scientific_payload()
        missing_science.pop("scope")
        invalid_science = _scientific_payload()
        invalid_science["scope"] = []
        responses = (
            json.dumps(_scientific_payload()) + " trailing text",
            "not-json",
            json.dumps(payload_with_protocol),
            json.dumps(missing_science),
            json.dumps(invalid_science),
        )
        for index, response in enumerate(responses):
            attempt = self.attempt_parent / f"attempt-72345678-1234-4123-8123-123456789ab{index}"
            backend = FakeInferenceBackend(result=InferenceResult(
                response, 10, 5, 0, True, wall_time_seconds=1,
                finish_reason="stop",
            ))
            result = run_official_smoke(
                ROOT, SmokeConfig.from_mapping(self.mapping(attempt_root=str(attempt))),
                allowed_m3_parent=self.m3_parent,
                allowed_attempt_parent=self.attempt_parent,
                allowed_selection_parent=self.selection_parent,
                human_authorized=True, allow_test_doubles=True,
                backend=backend, clock=self.clock,
            )
            with self.subTest(index=index):
                self.assertEqual("FAILED_OUTPUT", result["status"])
                self.assertTrue(result["receipt_created"])
                self.assertEqual(1, len(backend.calls))
                self.assertFalse(result["retry_performed"])
                self.assertFalse(result["refund_performed"])
                events = _budget_events(attempt, str(result["run_id"]))
                self.assertIn("RECONCILED", [event["event_type"] for event in events])

    def test_m3_and_selection_are_revalidated_immediately_before_route(self) -> None:
        import article_loop.m6_smoke as smoke_module
        calls = 0
        original = smoke_module._source_binding

        def observed(*args, **kwargs):  # type: ignore[no-untyped-def]
            nonlocal calls
            calls += 1
            return original(*args, **kwargs)

        with mock.patch.object(smoke_module, "_source_binding", side_effect=observed):
            result = self.execute_smoke(self.backend())
        self.assertEqual("STOPPED_AFTER_ONE_TASK", result["status"])
        self.assertEqual(2, calls)

    def test_post_attempt_pre_backend_selection_failure_gets_terminal_outcome(self) -> None:
        import article_loop.m6_smoke as smoke_module
        original = smoke_module._load_selection
        calls = 0

        def change_after_attempt(*args, **kwargs):  # type: ignore[no-untyped-def]
            nonlocal calls
            calls += 1
            if calls == 2:
                raise M6SmokeError("selection changed while the smoke was prepared")
            return original(*args, **kwargs)

        backend = self.backend()
        with mock.patch.object(smoke_module, "_load_selection", side_effect=change_after_attempt):
            result = self.execute_smoke(backend)
        self.assertEqual("FAILED_CLOSED", result["status"])
        self.assertEqual([], backend.calls)
        self.assertTrue((self.attempt / "outcome.json").is_file())
        self.assertEqual(0, result["calls"])

    def test_pre_send_failure_has_no_receipt_or_confirmed_spend(self) -> None:
        backend = self.backend(failure="pre_send_failure")
        result = self.execute_smoke(backend)
        self.assertEqual("FAILED_PRE_SEND", result["status"])
        self.assertFalse(result["receipt_created"])
        receipts = self.attempt / "state/inference" / result["run_id"] / "receipts"
        self.assertEqual([], list(receipts.glob("*.json")))
        events = _budget_events(self.attempt, str(result["run_id"]))
        confirmed_cost = sum(
            int(event["payload"].get("cost_microunits") or 0)  # type: ignore[union-attr]
            for event in events if event["event_type"] == "RECONCILED"
        )
        self.assertEqual(0, confirmed_cost)
        self.assertEqual(1, len(backend.calls))

    def test_post_send_ambiguity_stays_uncertain_without_retry_or_refund(self) -> None:
        backend = self.backend(failure="timeout")
        result = self.execute_smoke(backend)
        self.assertEqual("UNCERTAIN", result["status"])
        events = _budget_events(self.attempt, str(result["run_id"]))
        self.assertEqual("UNCERTAIN", [event["event_type"] for event in events if event["event_type"] in {"RECONCILED", "RELEASED", "UNCERTAIN"}][-1])
        self.assertEqual(1, len(backend.calls))
        kinds = [event["event_type"] for event in events]
        self.assertNotIn("RELEASED", kinds)
        self.assertFalse(result["retry_performed"])
        self.assertFalse(result["refund_performed"])

    def test_existing_attempt_and_m3_evidence_are_not_modified(self) -> None:
        existing = self.attempt_parent / "attempt-aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
        existing.mkdir(); (existing / "marker").write_text("preserve", encoding="utf-8")
        before_existing = _tree_hash(existing)
        before_m3 = _tree_hash(self.m3)
        self.execute_smoke(self.backend())
        completed = _tree_hash(self.attempt)
        with self.assertRaisesRegex(M6SmokeError, "already exists"):
            self.execute_smoke(self.backend())
        self.assertEqual(before_existing, _tree_hash(existing))
        self.assertEqual(before_m3, _tree_hash(self.m3))
        self.assertEqual(completed, _tree_hash(self.attempt))

    def test_frozen_real_attempts_remain_byte_for_byte_unchanged(self) -> None:
        frozen_attempts = (
            ROOT / "runtime/m6-official-smokes/attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67",
            ROOT / "runtime/m6-official-smokes/attempt-ac648a70-42b6-4560-a01b-58402edcdb4d",
        )
        if any(not frozen.is_dir() for frozen in frozen_attempts):
            self.skipTest("local frozen operational evidence is not present")
        before = {frozen: _tree_hash(frozen) for frozen in frozen_attempts}
        names_before = {
            frozen: sorted(item.relative_to(frozen).as_posix() for item in frozen.rglob("*"))
            for frozen in frozen_attempts
        }
        result = self.execute_smoke(self.backend())
        self.assertEqual("STOPPED_AFTER_ONE_TASK", result["status"])
        for frozen in frozen_attempts:
            self.assertEqual(
                names_before[frozen],
                sorted(item.relative_to(frozen).as_posix() for item in frozen.rglob("*")),
            )
            self.assertEqual(before[frozen], _tree_hash(frozen))


class OllamaCompatibilityAuditTests(unittest.TestCase):
    def test_pinned_binary_surface_is_verified_without_server_contact(self) -> None:
        import article_loop.m6_smoke as smoke_module

        with tempfile.TemporaryDirectory() as directory:
            executable = Path(directory) / "ollama-fixture"
            executable.write_text(
                "# /v1/chat/completions\n"
                "# github.com/ollama/ollama/openai.ToChatCompletion\n"
                "# json:\"response_format\"\n"
                "# json:\"json_schema,omitempty\"\n"
                "# json:\"strict,omitempty\"\n"
                "# json:\"schema,omitempty\"\n",
                encoding="utf-8",
            )
            digest = hashlib.sha256(executable.read_bytes()).hexdigest()
            with mock.patch.object(smoke_module, "AUDITED_OLLAMA_SHA256", digest):
                proof = smoke_module.audit_local_ollama_compatibility(
                    "http://127.0.0.1:11434/v1/chat/completions",
                    OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
                    executable=executable,
                )
            self.assertEqual("supported_verified_offline", proof["status"])
            self.assertFalse(proof["server_contacted"])
            self.assertEqual(digest, proof["executable_sha256"])
            with mock.patch.object(smoke_module, "ADDITIONAL_OLLAMA_PROFILES", {digest: "fixture-new"}):
                additional = smoke_module.audit_local_ollama_compatibility(
                    "http://127.0.0.1:11434/v1/chat/completions",
                    OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
                    executable=executable,
                )
            self.assertEqual("fixture-new", additional["implementation_version"])

    def test_missing_or_changed_offline_proof_fails_closed(self) -> None:
        import article_loop.m6_smoke as smoke_module

        with self.assertRaisesRegex(M6SmokeError, "exact /v1/chat/completions"):
            smoke_module.audit_local_ollama_compatibility(
                "http://127.0.0.1:11434/api/chat",
                OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
                executable="/missing-not-reached",
            )
        with tempfile.TemporaryDirectory() as directory:
            executable = Path(directory) / "ollama-changed"
            executable.write_text("changed binary fixture\n", encoding="utf-8")
            with self.assertRaisesRegex(M6SmokeError, "differs"):
                smoke_module.audit_local_ollama_compatibility(
                    "http://127.0.0.1:11434/v1/chat/completions",
                    OPENAI_CHAT_COMPLETIONS_JSON_SCHEMA,
                    executable=executable,
                )


if __name__ == "__main__":
    unittest.main()
