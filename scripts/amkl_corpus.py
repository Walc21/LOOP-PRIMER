#!/usr/bin/env python3
"""Validate, certify and freeze the AMKL mathematical corpus.

The public file holds statements, environments and success criteria. The
reserved file holds reference proofs, which must never reach producer
agents. ``check`` is offline and fast; ``validate`` runs the real Lean
verifier of the AMKL on every statement and reference route.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / ".prime/agent/skills/article-loop/src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

CORPUS = ROOT / "experiments/amkl-corpus-v1"
PUBLIC = "public/problems.json"
RESERVED = "reserved/reference-solutions.json"
VALIDATION = "validation/lean-core-v4.28.0-phase-01.json"
MANIFEST = "MANIFEST.json"
FROZEN = ("README.md", "schemas/problems.schema.json",
          "schemas/reference-solutions.schema.json", PUBLIC, RESERVED,
          "validation/lean-core-v4.28.0.json", VALIDATION)


class CorpusError(RuntimeError):
    """The corpus is malformed, inconsistent or not certified."""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _dump(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def load(corpus: Path = CORPUS) -> tuple[dict[str, Any], dict[str, Any]]:
    public = _json(corpus / PUBLIC)
    reserved = _json(corpus / RESERVED)
    jsonschema.validate(public, _json(corpus / "schemas/problems.schema.json"))
    jsonschema.validate(reserved, _json(corpus / "schemas/reference-solutions.schema.json"))
    return public, reserved


def check_structure(public: dict[str, Any], reserved: dict[str, Any], *,
                    public_text: str | None = None) -> dict[str, Any]:
    """Check identities, dependency order, route coherence and separation."""
    if public["corpus_id"] != reserved["corpus_id"]:
        raise CorpusError("public and reserved files name different corpora")
    problems = public["problems"]
    by_id: dict[str, dict[str, Any]] = {}
    declarations: set[str] = set()
    environments = {json.dumps(p["logical_environment"], sort_keys=True) for p in problems}
    if len(environments) != 1:
        raise CorpusError("all problems of one corpus share one logical environment")
    for problem in problems:
        pid = problem["id"]
        if pid in by_id or problem["declaration"] in declarations:
            raise CorpusError(f"duplicate problem identity: {pid}")
        for dependency in problem["dependencies"]:
            if dependency not in by_id:
                raise CorpusError(f"{pid} depends on an unknown or later problem: {dependency}")
        if problem["dependencies"] and "direct" in problem["structure"] and len(problem["structure"]) == 1:
            raise CorpusError(f"{pid} has dependencies but is marked only as direct")
        by_id[pid] = problem
        declarations.add(problem["declaration"])
    solutions = {item["problem"]: item["routes"] for item in reserved["solutions"]}
    if set(solutions) - set(by_id):
        raise CorpusError("reserved solutions name unknown problems")
    terms: list[str] = []
    for pid, problem in by_id.items():
        routes = solutions.get(pid, [])
        if problem["eligibility"]["status"] == "eligible" and not routes:
            raise CorpusError(f"eligible problem lacks a reference solution: {pid}")
        names = [route["route"] for route in routes]
        if len(names) != len(set(names)):
            raise CorpusError(f"duplicate reference route for {pid}")
        if len(routes) > 1 and "alternative_routes" not in problem["structure"]:
            raise CorpusError(f"{pid} has several routes but is not marked alternative_routes")
        for route in routes:
            final = route["declarations"][-1]
            if final["name"] != problem["declaration"] or final["statement"] != problem["lean_statement"]:
                raise CorpusError(f"{pid} route {route['route']} does not prove the registered statement")
            used = [] if route["route"] == "direct" else route["route"][4:].split(",")
            if route["route"] == "direct" and len(route["declarations"]) != 1:
                raise CorpusError(f"direct route of {pid} must be one declaration")
            if any(item not in problem["dependencies"] for item in used):
                raise CorpusError(f"{pid} route uses an undeclared dependency")
            lemmas = {item["name"]: item["statement"] for item in route["declarations"][:-1]}
            expected = {by_id[item]["declaration"]: by_id[item]["lean_statement"] for item in used}
            if lemmas != expected:
                raise CorpusError(f"{pid} route lemmas differ from the registered dependencies")
            terms.extend(item["term"] for item in route["declarations"])
    if public_text is not None:
        for term in terms:
            if term in public_text:
                raise CorpusError("a reference proof term appears in the public corpus")
    return {"problems": len(by_id), "eligible": sum(p["eligibility"]["status"] == "eligible" for p in problems),
            "routes": sum(len(r) for r in solutions.values())}


def manifest(corpus: Path = CORPUS) -> dict[str, Any]:
    files = {}
    for relative in FROZEN:
        path = corpus / relative
        if not path.is_file() or path.is_symlink():
            raise CorpusError(f"frozen corpus file is missing: {relative}")
        files[relative] = sha256(path.read_bytes())
    return {"version": 1, "corpus_id": _json(corpus / PUBLIC)["corpus_id"], "files": files}


def check(corpus: Path = CORPUS) -> dict[str, Any]:
    public, reserved = load(corpus)
    summary = check_structure(public, reserved,
                              public_text=(corpus / PUBLIC).read_text(encoding="utf-8"))
    recorded = _json(corpus / MANIFEST)
    if recorded != manifest(corpus):
        raise CorpusError("corpus bytes differ from MANIFEST.json")
    validation = _json(corpus / VALIDATION)
    if (validation.get("public_sha256") != recorded["files"][PUBLIC]
            or validation.get("reserved_sha256") != recorded["files"][RESERVED]
            or validation.get("environment_sha256")
            != public["problems"][0]["logical_environment"]["environment_sha256"]):
        raise CorpusError("validation report is not bound to the frozen corpus")
    eligible = {p["id"] for p in public["problems"] if p["eligibility"]["status"] == "eligible"}
    certified = {pid: set(item["routes"]) for pid, item in validation["problems"].items()
                 if all(route["status"] == "certified" for route in item["routes"].values())}
    expected = {item["problem"]: {route["route"] for route in item["routes"]}
                for item in reserved["solutions"] if item["problem"] in eligible}
    if certified != expected or set(validation["problems"]) != eligible:
        raise CorpusError("an eligible problem lacks certification of every reference route")
    return summary | {"manifest": "ok", "validation": "bound"}


def validate(toolchain: Path, corpus: Path = CORPUS, *, write: bool = False) -> dict[str, Any]:
    """Certify every statement and reference route with the AMKL verifier."""
    from article_loop.amkl.verification import AMKLError, LeanVerifier, Proof, ProofRejected

    public, reserved = load(corpus)
    check_structure(public, reserved, public_text=(corpus / PUBLIC).read_text(encoding="utf-8"))
    environment = public["problems"][0]["logical_environment"]
    verifier = LeanVerifier(toolchain, imports=tuple(environment["imports"]), timeout=60)
    try:
        verifier = verifier.for_environment(environment["environment_sha256"])
    except AMKLError as error:
        raise CorpusError("local Lean environment differs from the corpus environment") from error
    problems = [p for p in public["problems"] if p["eligibility"]["status"] == "eligible"]
    statements = [p["lean_statement"] for p in problems]
    types: list[str] = []
    for start in range(0, len(statements), 32):
        types.extend(verifier.type_keys(statements[start:start + 32]))
    solutions = {item["problem"]: item["routes"] for item in reserved["solutions"]}
    allowed = set(environment["allowed_axioms"])
    report: dict[str, Any] = {}
    for problem, type_sha256 in zip(problems, types):
        routes = {}
        for route in solutions[problem["id"]]:
            declarations = [Proof(item["name"], item["statement"], item["term"])
                            for item in route["declarations"]]
            try:
                results = verifier.verify(declarations)
            except ProofRejected as error:
                routes[route["route"]] = {"status": "rejected", "reason": str(error)}
                continue
            final = results[-1]
            names = {item.name for item in declarations[:-1]}
            status = "certified"
            if (final.type_sha256 != type_sha256 or not set(final.axioms) <= allowed
                    or not set(final.dependencies) <= names):
                status = "mismatch"
            routes[route["route"]] = {
                "status": status, "axioms": sorted(final.axioms),
                "dependencies": sorted(final.dependencies),
                "type_sha256": final.type_sha256,
            }
        report[problem["id"]] = {
            "statement_sha256": sha256(problem["lean_statement"].encode("utf-8")),
            "type_sha256": type_sha256, "routes": routes,
        }
    document = {
        "version": 1, "corpus_id": public["corpus_id"],
        "environment_sha256": verifier.context_id,
        "public_sha256": sha256((corpus / PUBLIC).read_bytes()),
        "reserved_sha256": sha256((corpus / RESERVED).read_bytes()),
        "problems": report,
    }
    if write:
        (corpus / VALIDATION).write_bytes(_dump(document))
    return document


def producer_view(problem_id: str, corpus: Path = CORPUS) -> dict[str, Any]:
    """Return the public fields of one problem; it never reads reserved data."""
    public = _json(corpus / PUBLIC)
    jsonschema.validate(public, _json(corpus / "schemas/problems.schema.json"))
    for problem in public["problems"]:
        if problem["id"] == problem_id:
            return problem
    raise CorpusError("unknown corpus problem")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="offline structure, separation and manifest check")
    run = sub.add_parser("validate", help="certify the corpus with the real Lean verifier")
    run.add_argument("--lean", type=Path, required=True)
    run.add_argument("--write", action="store_true")
    sub.add_parser("freeze", help="write MANIFEST.json from the current bytes")
    view = sub.add_parser("view", help="print the public record of one problem")
    view.add_argument("problem")
    args = parser.parse_args(argv)
    try:
        if args.command == "check":
            result: Any = check()
        elif args.command == "validate":
            document = validate(args.lean, write=args.write)
            result = {pid: {route: item["status"] for route, item in value["routes"].items()}
                      for pid, value in document["problems"].items()}
            if any(status != "certified" for routes in result.values() for status in routes.values()):
                print(json.dumps(result, ensure_ascii=False, indent=2))
                return 1
        elif args.command == "freeze":
            public, reserved = load()
            check_structure(public, reserved, public_text=(CORPUS / PUBLIC).read_text(encoding="utf-8"))
            (CORPUS / MANIFEST).write_bytes(_dump(manifest()))
            result = {"frozen": True}
        else:
            result = producer_view(args.problem)
    except (CorpusError, jsonschema.ValidationError) as error:
        print(f"amkl_corpus: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
