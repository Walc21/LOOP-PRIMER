"""Register and inspect a material A/B/C census without contacting a model."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

import yaml

import amkl_experiment as exp
import local_loopback_full_cycle as runner
from amkl_study_inputs import attempt_inputs, digest, implementation, pristine, require, safe, tree
from article_loop.amkl.operational import RunSettings
from article_loop.amkl.transfer import transfer_audit_scope
from article_loop.inference import GENERATION_CONTRACT, load_generation_contract
from article_loop.inference_providers import amkl_inference_policy
from article_loop.math_attestation import POLICY_PATH, canonical as policy_bytes, validate_policy

CONDITIONS = ("A", "B", "C")
SOURCES = {"artigo.pdf": runner.PDF_RELATIVE.as_posix(), "source.zip": runner.ZIP_RELATIVE.as_posix()}


def read(path, *, expected=None):
    actual = digest(path)
    require(expected is None or actual == expected, f"registered document digest differs: {path.name}")
    require(path.stat().st_size <= 4 * 1024 * 1024, f"document exceeds bound: {path.name}")
    data = path.read_bytes()
    require(exp.sha256(data) == actual, f"document changed: {path.name}")
    return json.loads(data)


def protocol_for(tier, study_id, seeds):
    base = exp.load_protocol()
    require(tier in base["budgets"] and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,31}", study_id),
            "invalid study identifier or tier")
    tier_config = base["budgets"][tier]
    base_seeds = base["seeds"]["sampling"]
    require(len(seeds) == len(set(seeds)) == tier_config["seeds"]
            and all(type(seed) is int and seed in base_seeds for seed in seeds),
            "replica labels differ from the declared tier")
    base["protocol_id"] += "-" + study_id
    base["corpus"]["problem_order"] = tier_config["problems"]
    base["seeds"]["jury_order"] = [base["seeds"]["jury_order"][base_seeds.index(seed)] for seed in seeds]
    base["seeds"]["sampling"] = seeds
    return base


def verify_corpus():
    corpus = exp.amkl_corpus
    manifest = read(corpus.CORPUS / corpus.MANIFEST)
    for name in (corpus.PUBLIC, "schemas/problems.schema.json"):
        require(digest(corpus.CORPUS / name) == manifest["files"][name],
                "public corpus bytes differ from the registered corpus")


def compiled_selection(raw, *, direct_start=False):
    contract_hash = load_generation_contract(runner.ROOT)[1] if isinstance(raw, dict) and "generation" in raw else None
    routing, scope = amkl_inference_policy(raw, contract_sha256=contract_hash, direct_start=direct_start)
    require("generation_budget" not in scope, "material studies use the registered protocol budget")
    require(scope["modality"] == "local" and all(
        target["serving"]["local_digest"] and target["provider"] == "ollama"
        for target in routing["targets"].values()), "material studies require pinned local Ollama targets")
    return routing, scope


def common_inputs(routing):
    names = ("config", "prompts")
    if "generation" in routing:
        names += (GENERATION_CONTRACT.as_posix(),)
    return tree(runner.ROOT, names)


def model_material(store, manifests, routing):
    """Rehash the manifest and every referenced content-addressed model blob."""
    require(isinstance(manifests, dict) and set(manifests) == routing["targets"].keys(),
            "every target requires a model manifest in the serving store")
    store = safe(store)
    checked = {}
    for target, manifest in manifests.items():
        relative = Path(manifest)
        require(len(relative.parts) > 1 and relative.parts[0] == "manifests" and ".." not in relative.parts,
                "invalid model manifest locator")
        file = safe(store / relative)
        expected = routing["targets"][target]["serving"]["local_digest"]
        description = read(file, expected=expected)
        require(isinstance(description["layers"], list) and 0 < len(description["layers"]) <= 128,
                "invalid model layer census")
        for descriptor in [description["config"], *description["layers"]]:
            algorithm, colon, sha = descriptor["digest"].partition(":")
            size = descriptor["size"]
            require(algorithm == "sha256" and colon and re.fullmatch(r"[a-f0-9]{64}", sha)
                    and type(size) is int and 0 <= size <= 1 << 40, "invalid model blob descriptor")
            blob = safe(store / "blobs" / f"sha256-{sha}")
            require(blob.stat().st_size == size, "model blob size differs")
            if sha not in checked:
                require(digest(blob, max_bytes=size) == sha, "model blob digest differs")
                checked[sha] = size
            require(checked[sha] == size, "inconsistent model blob descriptor")
    return {"store": str(store), "manifests": manifests, "blobs": checked}


def limits(protocol, *, direct_start=False):
    controlled = protocol["controlled"]
    budget = controlled["per_attempt_limits"]
    return {**{name: budget[name] for name in ("max_wall_seconds", "max_tokens", "max_concurrency", "max_retries")},
            "max_calls": budget["max_model_calls"], "max_cycles": controlled["amkl_cycles"],
            "external_cost_microunits": None if direct_start else 0}


def register(directory, *, tier, study_id, seeds, inference, reviewer, lean,
             model_store, model_manifests, fidelity_sources=None):
    verify_corpus()
    protocol = protocol_for(tier, study_id, seeds)
    routing, _ = compiled_selection(inference, direct_start=True)
    material = model_material(model_store, model_manifests, routing)
    order = protocol["corpus"]["problem_order"]
    fidelity_sources = {} if fidelity_sources is None else fidelity_sources
    require(isinstance(fidelity_sources, dict) and set(fidelity_sources) <= set(order) and all(
        isinstance(hashes, list) and len(hashes) <= 15 and len(set(hashes)) == len(hashes)
        and all(re.fullmatch(r"[a-f0-9]{64}", value) for value in hashes)
        for hashes in fidelity_sources.values()), "invalid reviewed source hashes")
    lean = safe(lean)
    problem = exp.amkl_corpus.producer_view(order[0])
    exp.policy_document(protocol, problem, reviewer)
    settings = exp.settings_document(protocol, "A", problem, lean, None, seed=seeds[0])
    RunSettings.from_document(settings).verifier()
    directory = safe(directory)
    require(not directory.exists(), "registration destination exists")
    stage = Path(tempfile.mkdtemp(prefix=".amkl-registration-", dir=directory.parent))
    try:
        sources = {}
        (stage / "sources").mkdir()
        (stage / "admissions").mkdir()
        (stage / "execution.lock").touch(exist_ok=False)
        for problem_id in order:
            problem = exp.amkl_corpus.producer_view(problem_id)
            source = exp.manuscript(problem)
            subdir = stage / "sources" / problem_id
            exp.compile_manuscript(source, subdir)
            sources[problem_id] = {name: digest(subdir / name) for name in SOURCES}
        registration = {
            "version": 2, "tier": tier, "study_id": study_id, "protocol": protocol,
            "inference": inference, "reviewer": reviewer, "lean": str(lean),
            "model_material": material,
            "implementation": exp.sha256(runner._canonical(implementation(runner.ROOT))),
            "common": common_inputs(routing),
            "sources": sources, "initial_library": None,
            "fidelity_sources": fidelity_sources,
            "execution_order": execution_order(protocol),
        }
        runner._atomic_json(stage / "registration.json", registration)
        for folder, _, files in os.walk(stage, topdown=False):
            for name in files:
                with (Path(folder) / name).open("rb") as stream:
                    os.fsync(stream.fileno())
            runner._fsync_directory(Path(folder))
        require(not directory.exists(), "registration destination already exists")
        os.replace(stage, directory)
        runner._fsync_directory(directory.parent)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return {"registration_sha256": digest(directory / "registration.json"), "cells": len(cells(protocol))}


def execution_order(protocol):
    """Rotate the order of whole arms across paired replica blocks."""
    result = []
    for block, seed in enumerate(protocol["seeds"]["sampling"]):
        shift = block % len(CONDITIONS)
        for condition in CONDITIONS[shift:] + CONDITIONS[:shift]:
            for problem in protocol["corpus"]["problem_order"]:
                result.append(exp.attempt_id(protocol, condition, problem, seed))
    return result


def cells(protocol):
    return {exp.attempt_id(protocol, condition, problem, seed): (condition, problem, seed)
            for seed in protocol["seeds"]["sampling"]
            for condition in CONDITIONS
            for problem in protocol["corpus"]["problem_order"]}


@contextmanager
def census_lock(directory):
    path = safe(directory / "execution.lock")
    digest(path)
    with path.open("rb") as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ValueError("an experiment attempt is still in progress") from error
        yield


class Study:
    def __init__(self, directory, sealed, attempts):
        self.directory = safe(directory)
        self.attempts = safe(attempts)
        self.sealed = sealed
        path = directory / "registration.json"
        self.doc = read(path, expected=sealed)
        require(digest(path) == sealed and self.doc["version"] in (1, 2), "registration changed during read")
        self.direct_start = self.doc["version"] == 2
        self.protocol = self.doc["protocol"]
        require(self.protocol == protocol_for(self.doc["tier"], self.doc["study_id"],
                                              self.protocol["seeds"]["sampling"])
                and self.doc["execution_order"] == execution_order(self.protocol)
                and self.doc["initial_library"] is None, "registration differs from protocol")
        verify_corpus()
        self.selection = compiled_selection(self.doc["inference"], direct_start=self.direct_start)
        require(self.doc["common"] == common_inputs(self.selection[0]), "common configuration changed")
        require(self.doc["implementation"] == exp.sha256(runner._canonical(implementation(runner.ROOT))),
                "registered implementation changed")
        material = self.doc["model_material"]
        require(material == model_material(Path(material["store"]), material["manifests"], self.selection[0]),
                "registered model material changed")
        require(set(self.doc["sources"]) == set(self.protocol["corpus"]["problem_order"]),
                "source census differs")
        for problem_id, files in self.doc["sources"].items():
            actual = tree(directory / "sources" / problem_id, tuple(SOURCES))
            require(actual == files, f"registered sources changed: {problem_id}")
        self.cells = cells(self.protocol)
        self.admissions = safe(directory / "admissions")
        self.pins = {}

    def source(self, condition, problem, seed):
        order = self.protocol["corpus"]["problem_order"]
        position = order.index(problem)
        if condition == "A" or position == 0:
            return None
        prior = exp.attempt_id(self.protocol, condition, order[position - 1], seed)
        if prior not in self.pins:
            from amkl_study_metrics import observe

            path = safe(self.attempts / prior)
            plan, settings = self.check(path, self.cells[prior])
            self.pins[prior] = observe(path, plan, settings, self.admissions / f"{prior}.json")["terminal_pin"]
        pin = self.pins[prior]
        require(pin is not None, "immediate transfer predecessor has no final material delivery")
        return pin

    def documents(self, cell):
        condition, problem_id, seed = cell
        problem = exp.amkl_corpus.producer_view(problem_id)
        settings = exp.settings_document(self.protocol, condition, problem, Path(self.doc["lean"]),
                                         self.source(condition, problem_id, seed), seed=seed)
        policy = exp.policy_document(self.protocol, problem, self.doc["reviewer"])
        sources = policy["formalizations"][0]["source_sha256"]
        sources.extend(digest for digest in self.doc["fidelity_sources"].get(problem_id, []) if digest not in sources)
        return settings, policy

    def read_plan(self, attempt):
        plan = read(attempt / "run-plan.json")
        require(plan["attempt_id"] == attempt.name and plan["experiment"]["registration"] == self.sealed,
                "attempt identity or registration differs")
        return plan

    def check(self, attempt, cell):
        plan = self.read_plan(attempt)
        _, problem, _ = cell
        settings, policy = self.documents(cell)
        parsed = RunSettings.from_document(settings)
        parsed.verifier()
        budget = limits(self.protocol, direct_start=self.direct_start)
        approval = ("run-command:" if self.direct_start else "human-authorized:") + attempt.name
        with tempfile.TemporaryDirectory(prefix="amkl-controls-") as scratch:
            temp = Path(scratch)
            (temp / "config").mkdir()
            shutil.copyfile(runner.ROOT / "config/budgets.yaml", temp / "config/budgets.yaml")
            config_hash, routing_hash = runner._configure(
                temp, None, None, approval, max_calls=budget["max_calls"],
                max_cycles=budget["max_cycles"], selection=self.selection,
            )
        math_hash = exp.sha256(policy_bytes(validate_policy(policy)))
        expected = {**self.doc["common"], "config/budgets.yaml": config_hash,
                    "config/amkl.json": exp.sha256(runner._canonical(settings) + b"\n"),
                    str(POLICY_PATH): math_hash,
                    **{path: self.doc["sources"][problem][name] for name, path in SOURCES.items()}}
        actual = attempt_inputs(attempt)
        require(expected == actual == plan["experiment"]["inputs"], "effective attempt files differ")
        routing, scope = self.selection
        require(plan["experiment"]["implementation"] == self.doc["implementation"]
                and plan["limits"] == budget and plan["authorization_reference"] == approval
                and plan["inference_selection"] == scope
                and plan["models"] == {key: value["model"] for key, value in routing["targets"].items()}
                and plan["execution"] == {"departments": {d: "routed" for d in runner.DEPARTMENTS},
                                           "backend": "catalog", "remote_allowed": False,
                                           "paid_allowed": False, "fallback": None}
                and plan["config_sha256"] == config_hash and plan["routing_policy_sha256"] == routing_hash
                and plan["amkl_policy_sha256"] == parsed.fingerprint
                and plan["math_evidence_policy_sha256"] == math_hash, "effective plan controls differ")
        for key, relative in (("source", runner.PDF_RELATIVE), ("source_zip", runner.ZIP_RELATIVE)):
            require(plan[key] == {"relative_path": relative.as_posix(), "sha256": expected[relative.as_posix()],
                                  "size_bytes": (attempt / relative).stat().st_size}, f"{key} identity differs")
        return plan, parsed

    def prepare(self, cell):
        require(self.direct_start, "new attempts require a direct-start study registration")
        ident = exp.attempt_id(self.protocol, *cell)
        require(self.cells.get(ident) == cell, "cell is outside the registered census")
        require(self.attempts == runner.ROOT / runner.RUNTIME_RELATIVE, "runner uses a fixed attempt namespace")
        settings, policy = self.documents(cell)
        with tempfile.TemporaryDirectory(prefix="amkl-prepare-") as scratch:
            temp = Path(scratch)
            for name, value in (("amkl", settings), ("policy", policy), ("inference", self.doc["inference"])):
                (temp / f"{name}.json").write_bytes(exp.canonical(value))
            prepared = runner.prepare(attempt_id=ident, amkl_config=temp / "amkl.json",
                                      math_policy=temp / "policy.json", inference_config=temp / "inference.json",
                                      amkl_cycles=limits(self.protocol)["max_cycles"],
                                      source_dir=self.directory / "sources" / cell[1],
                                      experiment_registration=self.sealed)
        attempt = self.attempts / ident
        self.check(attempt, cell)
        pristine(attempt)
        return {"attempt_id": ident, "plan_sha256": prepared["plan_sha256"]}

    def collect(self):
        from amkl_study_metrics import observe

        order = self.protocol["corpus"]["problem_order"]
        families = {pid: exp.amkl_corpus.producer_view(pid)["family"] for pid in order}
        rows = []
        observed_order = []
        require(self.admissions.is_dir() and all(
            path.suffix == ".json" and path.stem in self.cells for path in self.admissions.iterdir()),
            "admission journal contains a cell outside the registered census")
        with census_lock(self.directory), transfer_audit_scope():
            self.pins.clear()
            for ident in self.doc["execution_order"]:
                condition, problem, seed = self.cells[ident]
                attempt = safe(self.attempts / ident)
                admission = safe(self.admissions / f"{ident}.json")
                if attempt.exists():
                    plan, settings = self.check(attempt, (condition, problem, seed))
                    metrics = observe(attempt, plan, settings, admission)
                else:
                    require(not admission.exists(), "registered admission is missing its attempt directory")
                    metrics = observe(None, None, None)
                self.pins[ident] = metrics["terminal_pin"]
                if metrics["started_at"] is not None:
                    observed_order.append(metrics["started_at"])
                rows.append({"attempt_id": ident, "condition": condition, "problem": problem,
                             "family": families[problem], "seed": seed, "flow": seed,
                             "position": order.index(problem), **metrics})
        require(observed_order == sorted(set(observed_order)), "observed execution order differs")
        return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    reg = commands.add_parser("register")
    reg.add_argument("directory", type=Path)
    reg.add_argument("--tier", required=True)
    reg.add_argument("--study-id", required=True)
    reg.add_argument("--seed", required=True, type=int, action="append")
    reg.add_argument("--inference", required=True, type=Path)
    reg.add_argument("--model-store", required=True, type=Path)
    reg.add_argument("--model-manifests", required=True, type=Path)
    reg.add_argument("--reviewer", required=True)
    reg.add_argument("--lean", required=True, type=Path)
    reg.add_argument("--fidelity-sources", type=Path)
    for name in ("prepare-cell", "isolation", "metrics"):
        sub = commands.add_parser(name)
        sub.add_argument("directory", type=Path)
        sub.add_argument("--registration-sha256", required=True)
        sub.add_argument("--attempts", type=Path, default=runner.ROOT / runner.RUNTIME_RELATIVE)
        if name == "prepare-cell":
            sub.add_argument("--condition", choices=CONDITIONS, required=True)
            sub.add_argument("--problem", required=True)
            sub.add_argument("--seed", type=int, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "register":
            digest(args.inference)
            result = register(args.directory, tier=args.tier, study_id=args.study_id, seeds=args.seed,
                              inference=yaml.safe_load(args.inference.read_bytes()), reviewer=args.reviewer,
                              lean=args.lean, model_store=args.model_store, model_manifests=read(args.model_manifests),
                              fidelity_sources=read(args.fidelity_sources) if args.fidelity_sources else None)
        else:
            study = Study(args.directory, args.registration_sha256, args.attempts)
            if args.command == "prepare-cell":
                result = study.prepare((args.condition, args.problem, args.seed))
            else:
                from amkl_study_metrics import summarize_census

                summary = summarize_census(study.collect(), study.cells)
                result = summary if args.command == "metrics" else {
                    key: summary[key] for key in ("cells", "flows", "status_counts", "materially_checked",
                                                  "material_triplets")}
    except (RuntimeError, ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as error:
        print(f"amkl_study: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
