#!/usr/bin/env python3
"""Plan isolated AMKL condition attempts and export paired metrics.

``plan`` writes, for one condition, problem and seed, the frozen inputs of an
attempt: AMKL settings, attested mathematical policy, manuscript and plan.
It never runs a model. ``isolation`` checks that planned attempts differ only
in their condition. ``metrics`` turns audited attempt rows into per-condition
totals and paired contrasts in original units.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from typing import Any, Iterable, Mapping, Sequence
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / ".prime/agent/skills/article-loop/src"
for path in (SRC, ROOT / "scripts"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import amkl_corpus  # noqa: E402
from article_loop.claim_source import single_file_source_hash  # noqa: E402

PROTOCOL = ROOT / "experiments/amkl-protocol-v2/protocol.json"
_HUMAN = re.compile(r"human:[A-Za-z0-9][A-Za-z0-9_.@-]{0,127}\Z")
_UNITS = ("inference_calls", "input_tokens", "output_tokens", "lean_inspection_ms",
          "lean_verification_ms", "inference_generation_seconds", "inference_review_seconds")
STATUSES = ("promoted", "rejected", "gates_failed", "interrupted", "not_started")


class ExperimentError(RuntimeError):
    """The experiment plan or its evidence is inconsistent."""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def load_protocol(path: Path = PROTOCOL) -> dict[str, Any]:
    protocol = json.loads(path.read_text(encoding="utf-8"))
    manifest = sha256((amkl_corpus.CORPUS / amkl_corpus.MANIFEST).read_bytes())
    if protocol["corpus"]["manifest_sha256"] != manifest:
        raise ExperimentError("protocol is bound to another corpus manifest")
    if set(protocol["conditions"]) != {"A", "B", "C"}:
        raise ExperimentError("protocol must define conditions A, B and C")
    return protocol


def label(protocol: Mapping[str, Any], condition: str, problem: str, seed: int) -> str:
    return f"{protocol['protocol_id']}/{condition}/{problem}/s{seed}"


def attempt_id(protocol: Mapping[str, Any], condition: str, problem: str, seed: int) -> str:
    """Deterministic runner identity (``attempt-<uuid>``) for one planned cell."""
    return "attempt-" + str(uuid.uuid5(uuid.NAMESPACE_URL, "loop-primer:" + label(protocol, condition, problem, seed)))


def chain_sources(protocol: Mapping[str, Any], condition: str, problem: str, seed: int) -> set[str]:
    """Attempts whose library a cell may import: same condition and seed, earlier problems."""
    order = protocol["corpus"]["problem_order"]
    return {attempt_id(protocol, condition, earlier, seed) for earlier in order[:order.index(problem)]}


_TEX = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "$": r"\$", "&": r"\&",
        "#": r"\#", "^": r"\textasciicircum{}", "_": r"\_", "%": r"\%", "~": r"\textasciitilde{}"}


def _tex(text: str) -> str:
    return "".join(_TEX.get(char, char) for char in text)


def manuscript(problem: Mapping[str, Any]) -> str:
    """A one-theorem manuscript whose claim is the public informal statement."""
    return "\n".join([
        r"\documentclass{article}",
        r"\usepackage[utf8]{inputenc}",
        r"\usepackage[T1]{fontenc}",
        r"\usepackage{amsmath,amssymb,amsthm}",
        r"\DeclareUnicodeCharacter{00B7}{\ensuremath{\cdot}}",
        r"\DeclareUnicodeCharacter{00B2}{\ensuremath{^2}}",
        r"\DeclareUnicodeCharacter{2026}{\ensuremath{\ldots}}",
        r"\DeclareUnicodeCharacter{2212}{\ensuremath{-}}",
        r"\DeclareUnicodeCharacter{2200}{\ensuremath{\forall}}",
        r"\DeclareUnicodeCharacter{2264}{\ensuremath{\leq}}",
        r"\newtheorem{theorem}{Teorema}",
        r"\title{" + _tex(problem["title"]) + "}",
        r"\author{Corpus AMKL v1, problema " + _tex(problem["id"]) + "}",
        r"\date{}",
        r"\begin{document}",
        r"\maketitle",
        r"\begin{theorem}\label{thm:main}",
        _tex(problem["statement"]),
        r"\end{theorem}",
        r"\noindent Enunciado Lean registrado: \texttt{" + _tex(problem["lean_statement"]) + "}",
        r"\end{document}",
        "",
    ])


def compile_manuscript(source: str, destination: Path) -> None:
    """Compile with pdflatex reproducibly and store paper.tex in source.zip."""
    if shutil.which("pdflatex") is None:
        raise ExperimentError("pdflatex is unavailable")
    destination.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory() as work:
        tex = Path(work) / "paper.tex"
        tex.write_text(source, encoding="utf-8")
        env = {**os.environ, "SOURCE_DATE_EPOCH": "0", "FORCE_SOURCE_DATE": "1"}
        result = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-no-shell-escape", "paper.tex"],
            cwd=work, env=env, capture_output=True, text=True, timeout=120,
        )
        if result.returncode != 0:
            raise ExperimentError("manuscript does not compile")
        shutil.copyfile(Path(work) / "paper.pdf", destination / "artigo.pdf")
    info = zipfile.ZipInfo("paper.tex", date_time=(1980, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    with zipfile.ZipFile(destination / "source.zip", "w") as archive:
        archive.writestr(info, source.encode("utf-8"))


def claim_anchor(problem: Mapping[str, Any]) -> dict[str, Any]:
    excerpt = _tex(problem["statement"])
    before, separator, after = manuscript(problem).partition("\n" + excerpt + "\n")
    if not separator or "\n" + excerpt + "\n" in after:
        raise ExperimentError("the generated manuscript claim is not uniquely anchored")
    return {"path": "latex-source/paper.tex", "line": before.count("\n") + 2, "excerpt": excerpt}


def settings_document(protocol: Mapping[str, Any], condition: str, problem: Mapping[str, Any],
                      lean_toolchain: Path, transfer: Mapping[str, Any] | None, *, seed: int) -> dict[str, Any]:
    controlled = protocol["controlled"]
    spec = protocol["conditions"][condition]
    if transfer is not None and not spec["chain"]:
        raise ExperimentError("the baseline condition cannot import a library")
    value = {
        "version": 1, "mode": spec["mode"], "lean_toolchain": str(lean_toolchain),
        "environment_sha256": controlled["environment_sha256"],
        "timeout_seconds": controlled["lean_timeout_seconds"], "imports": [], "import_roots": [],
        "targets": [{"worker": controlled["target_worker"], "claim": "$source",
                     "statement": problem["lean_statement"]}],
        "reductions": [
            {**{key: value for key, value in route.items() if key != "premise_problems"},
             "goal": problem["lean_statement"], "claim": "$source",
             "premise_sources": [amkl_corpus.producer_view(key)["lean_statement"]
                                 for key in route["premise_problems"]]}
            for route in protocol.get("reductions", {}).get(problem["id"], ())
        ] if spec["adaptive"] else [],
        "source_claim": {"text": problem["statement"], "type": controlled["claim_type"],
                         "location": {"page": 1, "section": "thm:main", "source_anchor": claim_anchor(problem)},
                         "evidence": ["page:1"]},
    }
    if protocol["version"] >= 2:
        value["experiment"] = {
            "protocol": protocol["protocol_id"], "protocol_sha256": sha256(canonical(protocol)),
            "condition": condition, "problem": problem["id"], "seed": seed,
            "order": protocol["corpus"]["problem_order"], "cycles": controlled["amkl_cycles"],
        }
    if transfer is not None:
        value["transfer"] = dict(transfer)
    return value


def policy_document(protocol: Mapping[str, Any], problem: Mapping[str, Any], reviewer: str) -> dict[str, Any]:
    if not isinstance(reviewer, str) or _HUMAN.fullmatch(reviewer) is None:
        raise ExperimentError("the formalization fidelity reviewer must be an identified human")
    return {
        "version": 1, "mode": "attested",
        "environment_sha256": protocol["controlled"]["environment_sha256"],
        "formalizations": [{"claim_text": problem["statement"], "claim_type": protocol["controlled"]["claim_type"],
                            "statement": problem["lean_statement"], "fidelity_reviewer": reviewer,
                            "source_anchor": claim_anchor(problem),
                            "source_sha256": [single_file_source_hash("paper.tex", manuscript(problem).encode("utf-8"))]}],
        "human_reviewers": [], "programs": [],
    }


def transfer_seed(attempt: Path, run_id: str, cycle: int) -> dict[str, Any]:
    """Pin the library of a finished attempt through its M13 audit."""
    from article_loop.amkl.operational import RunSettings
    from article_loop.delivery import DeliveryError, verify_delivery

    settings = RunSettings.from_project(attempt)
    if settings is None or not settings.mode.library:
        raise ExperimentError("a transfer needs a completed library condition")
    if settings.experiment is not None and cycle != settings.experiment.cycles - 1:
        raise ExperimentError("a transfer needs the final scheduled cycle")
    try:
        audit = verify_delivery(attempt, run_id, cycle_id=cycle)
    except DeliveryError as error:
        raise ExperimentError("the transfer source did not pass M13") from error
    published = audit["routed_inference"]["amkl_cycle"]
    return {"attempt": attempt.name, "run": run_id, "cycle": cycle,
            "event_tip_sha256": audit["event_tip_sha256"],
            "root": published["publication_root"] or published["input_root"]}


def plan(protocol: Mapping[str, Any], *, condition: str, problem_id: str, seed: int,
         reviewer: str, lean_toolchain: Path, out: Path, transfer: Mapping[str, Any] | None = None,
         compile_pdf: bool = True) -> dict[str, Any]:
    if condition not in protocol["conditions"]:
        raise ExperimentError("unknown condition")
    if seed not in protocol["seeds"]["sampling"]:
        raise ExperimentError("seed is not declared by the protocol")
    if problem_id not in protocol["corpus"]["problem_order"]:
        raise ExperimentError("problem is not part of the protocol order")
    if transfer is not None and transfer.get("attempt") not in chain_sources(protocol, condition, problem_id, seed):
        raise ExperimentError("a chain may only import an earlier attempt of its own condition and seed")
    if transfer is not None and protocol["version"] >= 2 and transfer.get("cycle") != protocol["controlled"]["amkl_cycles"] - 1:
        raise ExperimentError("a transfer needs the final scheduled cycle")
    problem = amkl_corpus.producer_view(problem_id)
    if out.exists():
        raise ExperimentError("plan destination already exists")
    out.mkdir(parents=True)
    settings = settings_document(protocol, condition, problem, lean_toolchain, transfer, seed=seed)
    policy = policy_document(protocol, problem, reviewer)
    (out / "amkl.json").write_bytes(canonical(settings))
    (out / "math-policy.json").write_bytes(canonical(policy))
    source = manuscript(problem)
    (out / "paper.tex").write_text(source, encoding="utf-8")
    manuscript_files = {}
    if compile_pdf:
        compile_manuscript(source, out / "source")
        manuscript_files = {name: sha256((out / "source" / name).read_bytes())
                            for name in ("artigo.pdf", "source.zip")}
    index = protocol["seeds"]["sampling"].index(seed)
    document = {
        "version": 1, "protocol_id": protocol["protocol_id"],
        "protocol_sha256": sha256(canonical(protocol)),
        "corpus_manifest_sha256": protocol["corpus"]["manifest_sha256"],
        "condition": condition, "mode": protocol["conditions"][condition]["mode"],
        "problem": problem_id, "position": protocol["corpus"]["problem_order"].index(problem_id),
        "seed": seed, "jury_order_seed": protocol["seeds"]["jury_order"][index],
        "attempt_id": attempt_id(protocol, condition, problem_id, seed),
        "label": label(protocol, condition, problem_id, seed),
        "chain_sources": sorted(chain_sources(protocol, condition, problem_id, seed))
        if protocol["conditions"][condition]["chain"] else [],
        "controlled": json.loads(json.dumps(protocol["controlled"])),
        "amkl_settings_sha256": sha256(canonical(settings)),
        "math_policy_sha256": sha256(canonical(policy)),
        "statement_sha256": sha256(problem["lean_statement"].encode("utf-8")),
        "manuscript_tex_sha256": sha256(source.encode("utf-8")),
        "manuscript_files": manuscript_files,
        "transfer": dict(transfer) if transfer is not None else None,
        "prepare_command": [
            ".venv/bin/python", "scripts/local_loopback_full_cycle.py", "prepare",
            "--producer-model", "<produtor>", "--juror-model", "<jurado>",
            "--attempt-id", attempt_id(protocol, condition, problem_id, seed),
            "--amkl-config", str(out / "amkl.json"), "--amkl-cycles",
            str(protocol["controlled"]["amkl_cycles"]), "--math-policy", str(out / "math-policy.json"),
            "--source-dir", str(out / "source"),
        ],
    }
    (out / "plan.json").write_bytes(canonical(document))
    return document


def check_isolation(plans: Sequence[Mapping[str, Any]], protocol: Mapping[str, Any]) -> dict[str, Any]:
    """Planned attempts may differ only in condition, mode and chain inputs."""
    if not plans:
        raise ExperimentError("no plans to compare")
    shared = ("protocol_sha256", "corpus_manifest_sha256", "controlled")
    for key in shared:
        if len({json.dumps(item[key], sort_keys=True) for item in plans}) != 1:
            raise ExperimentError(f"controlled field differs between plans: {key}")
    ids = [item["attempt_id"] for item in plans]
    if len(ids) != len(set(ids)):
        raise ExperimentError("two plans share an attempt identity")
    by_pair: dict[tuple[str, int], dict[str, Mapping[str, Any]]] = {}
    for item in plans:
        if (item["protocol_sha256"] != sha256(canonical(protocol))
                or item["controlled"] != protocol["controlled"]
                or item["corpus_manifest_sha256"] != protocol["corpus"]["manifest_sha256"]):
            raise ExperimentError("plan controls differ from the protocol")
        if item["condition"] == "A" and item["transfer"] is not None:
            raise ExperimentError("the baseline condition imports a library")
        if item["attempt_id"] != attempt_id(protocol, item["condition"], item["problem"], item["seed"]):
            raise ExperimentError("plan attempt identity differs from its protocol cell")
        if item["mode"] != protocol["conditions"][item["condition"]]["mode"]:
            raise ExperimentError("plan mode differs from its condition")
        if item["transfer"] is not None and item["transfer"]["attempt"] not in chain_sources(
                protocol, item["condition"], item["problem"], item["seed"]):
            raise ExperimentError("a chain imports a library from another condition or seed")
        pair = by_pair.setdefault((item["problem"], item["seed"]), {})
        if item["condition"] in pair:
            raise ExperimentError("duplicate condition for one problem and seed")
        pair[item["condition"]] = item
    for (problem, seed), conditions in by_pair.items():
        for key in ("statement_sha256", "manuscript_tex_sha256", "math_policy_sha256", "jury_order_seed"):
            if len({item[key] for item in conditions.values()}) != 1:
                raise ExperimentError(f"{problem}/s{seed}: {key} differs between conditions")
    return {"plans": len(plans), "pairs": len(by_pair),
            "complete_pairs": sum(set(value) == {"A", "B", "C"} for value in by_pair.values())}


def row_from_audit(plan_doc: Mapping[str, Any], status: str, audit: Mapping[str, Any] | None,
                   ledger_usage: Mapping[str, int] | None = None) -> dict[str, Any]:
    """Project one attempt into one row; each audited operation counts once."""
    if status not in STATUSES:
        raise ExperimentError("unknown attempt status")
    usage = {unit: 0 for unit in _UNITS}
    costs: dict[str, int] = {}
    certified = reused = False
    unreported = 0
    if audit is not None:
        routed = audit["routed_inference"]
        for cycle in routed.get("amkl_operation_costs", []):
            usage["inference_calls"] += cycle["inference_calls"]
            usage["input_tokens"] += cycle["tokens"]["input_tokens"]["reported"]
            usage["output_tokens"] += cycle["tokens"]["output_tokens"]["reported"]
            unreported += cycle["tokens"]["input_tokens"]["unreported_calls"]
            for unit in ("lean_inspection_ms", "lean_verification_ms",
                         "inference_generation_seconds", "inference_review_seconds"):
                usage[unit] += cycle[unit]
            for currency, value in cycle["cost_microunits_by_currency"].items():
                costs[currency] = costs.get(currency, 0) + value
        statement = plan_doc["statement_sha256"]
        for cycle in routed.get("amkl_target_cycles", []):
            for target in cycle["targets"]:
                if sha256(target["statement"].encode("utf-8")) == statement and target["certificates"]:
                    certified = True
                    reused = reused or any(item["dependencies"] for item in target["certificates"])
    elif ledger_usage is not None:
        usage["inference_calls"] = int(ledger_usage.get("calls", 0))
        usage["input_tokens"] = int(ledger_usage.get("input_tokens", 0))
        usage["output_tokens"] = int(ledger_usage.get("output_tokens", 0))
    return {
        "attempt_id": plan_doc["attempt_id"], "condition": plan_doc["condition"],
        "problem": plan_doc["problem"], "position": plan_doc["position"], "seed": plan_doc["seed"],
        "status": status, "audited": audit is not None, "certified": certified,
        "reused_library_lemma": reused, "usage": usage, "cost_microunits_by_currency": costs,
        "calls_without_reported_tokens": unreported,
    }


def _ratio(numerator: int | float, denominator: int) -> dict[str, Any]:
    return {"numerator": numerator, "denominator": denominator,
            "value": numerator / denominator if denominator else None}


def summarize(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Per-condition totals and paired contrasts in original units."""
    keys = [(row["condition"], row["problem"], row["seed"]) for row in rows]
    if len(keys) != len(set(keys)):
        raise ExperimentError("one attempt is counted twice")
    conditions: dict[str, Any] = {}
    for condition in sorted({row["condition"] for row in rows}):
        selected = sorted((row for row in rows if row["condition"] == condition),
                          key=lambda row: (row["seed"], row["position"]))
        solved = sum(row["certified"] for row in selected)
        totals = {unit: sum(row["usage"][unit] for row in selected) for unit in _UNITS}
        currencies = sorted({c for row in selected for c in row["cost_microunits_by_currency"]})
        money = {c: sum(row["cost_microunits_by_currency"].get(c, 0) for row in selected) for c in currencies}
        cumulative = []
        running = {unit: 0 for unit in _UNITS}
        running_solved = 0
        for row in selected:
            running = {unit: running[unit] + row["usage"][unit] for unit in _UNITS}
            running_solved += row["certified"]
            cumulative.append({"attempt_id": row["attempt_id"], "certified_so_far": running_solved,
                               "usage_so_far": dict(running)})
        conditions[condition] = {
            "attempts": len(selected),
            "status_counts": {status: sum(row["status"] == status for row in selected) for status in STATUSES},
            "certified_rate": _ratio(solved, len(selected)),
            "certified_with_library_reuse": _ratio(sum(row["reused_library_lemma"] for row in selected), solved),
            "usage_totals": totals, "cost_microunits_by_currency": money,
            "usage_per_certified_objective": {unit: _ratio(value, solved) for unit, value in totals.items()},
            "amortization": cumulative,
            "unaudited_attempts": sum(not row["audited"] for row in selected),
        }
    contrasts = {}
    index = {(row["condition"], row["problem"], row["seed"]): row for row in rows}
    for left, right in (("B", "A"), ("C", "B"), ("C", "A")):
        pairs = sorted({(p, s) for c, p, s in index if c == left} & {(p, s) for c, p, s in index if c == right})
        differences = []
        for problem, seed in pairs:
            a, b = index[(left, problem, seed)], index[(right, problem, seed)]
            differences.append({
                "problem": problem, "seed": seed,
                "certified": int(a["certified"]) - int(b["certified"]),
                "usage": {unit: a["usage"][unit] - b["usage"][unit] for unit in _UNITS},
            })
        contrasts[f"{left}-{right}"] = {
            "pairs": len(pairs),
            "certified_difference": _ratio(sum(item["certified"] for item in differences), len(pairs)),
            "usage_difference_totals": {unit: sum(item["usage"][unit] for item in differences) for unit in _UNITS},
            "rows": differences,
        }
    return {"conditions": conditions, "contrasts": contrasts,
            "note": "Unidades originais; nenhum total soma unidades diferentes. Tentativas interrompidas, "
                    "rejeitadas e bloqueadas por gate entram no denominador."}


def _plans(paths: Iterable[Path]) -> list[dict[str, Any]]:
    return [json.loads((path / "plan.json").read_text(encoding="utf-8")) for path in paths]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    planned = sub.add_parser("plan")
    planned.add_argument("--condition", required=True, choices=("A", "B", "C"))
    planned.add_argument("--problem", required=True)
    planned.add_argument("--seed", type=int, required=True)
    planned.add_argument("--fidelity-reviewer", required=True)
    planned.add_argument("--lean", type=Path, required=True)
    planned.add_argument("--out", type=Path, required=True)
    planned.add_argument("--transfer-attempt", type=Path)
    planned.add_argument("--transfer-run")
    planned.add_argument("--transfer-cycle", type=int)
    planned.add_argument("--no-pdf", action="store_true")
    isolation = sub.add_parser("isolation")
    isolation.add_argument("plans", nargs="+", type=Path)
    metrics = sub.add_parser("metrics")
    metrics.add_argument("rows", type=Path, help="JSON list of rows produced by row_from_audit")
    args = parser.parse_args(argv)
    try:
        protocol = load_protocol()
        if args.command == "plan":
            transfer = None
            if args.transfer_attempt is not None:
                if args.transfer_run is None or args.transfer_cycle is None:
                    raise ExperimentError("a transfer needs its attempt, run and cycle")
                transfer = transfer_seed(args.transfer_attempt, args.transfer_run, args.transfer_cycle)
            result: Any = plan(protocol, condition=args.condition, problem_id=args.problem,
                               seed=args.seed, reviewer=args.fidelity_reviewer,
                               lean_toolchain=args.lean, out=args.out, transfer=transfer,
                               compile_pdf=not args.no_pdf)
        elif args.command == "isolation":
            result = check_isolation(_plans(args.plans), protocol)
        else:
            result = summarize(json.loads(args.rows.read_text(encoding="utf-8")))
    except (ExperimentError, amkl_corpus.CorpusError) as error:
        print(f"amkl_experiment: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
