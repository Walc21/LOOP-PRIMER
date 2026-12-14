"""Run-bound AMKL planning, frozen task views and verification dispatch."""

from __future__ import annotations

from contextlib import contextmanager, nullcontext
from dataclasses import dataclass, replace
import fcntl
import json
import os
from pathlib import Path
import re
import stat
import time
from typing import Any, Callable, Mapping, Sequence

from .. import albert
from ..activation import ActivationPlanner
from ..blackboard import Blackboard, Impact
from ..budget import BudgetLedger, BudgetStateError
from ..ingestion import _directory_hash
from ..state_machine import CYCLE_BOUNDARIES, State
from ..store import DurableStore, IntegrityError
from ..synthesis import _contained, tree_hash
from .evidence import (
    SCOPE_PREFIX, bind_extract, make_review, no_review_proposal, producer_extracts, scope_decisions,
)
from .formal_execution import FormalExecution
from .formal_receipts import read_receipt
from .library import Library, View
from .search import (
    Mode, Reduction, check_application, composition, impacted, plan_cycle, read_reduction,
    record_investigation, record_reduction, retrieve,
)
from .transfer import ExperimentCell, TransferSeed
from .verification import (
    AMKLError, LeanVerifier, Proof, ProofRejected, VerificationUnavailable, audit_verifier, canonical, identity,
    require_hash, verifier_rules,
)


_PRODUCERS = ("W31", "W32", "W33")
_REVIEWERS = ("W21", "W22")
_FORMAL_DEPARTMENT_ORDER = ("S30", "S10", "S40", "S50", "S20")
_RUN_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
_LIMIT = 524288
_APPLICATION_LIMIT = 2
_APPLICATION_SECONDS = 5
FORMAL_REPLACEMENT_COUNT = 3
MAX_FORMAL_REVISIONS = FORMAL_REPLACEMENT_COUNT
_REPLACEMENT_STRATEGIES = (
    "Use direct applications of Lean core theorems or equality eliminators with explicit arguments.",
    "Use bounded simplification with the default normalizing lemmas and a small set of relevant rules. "
    "Avoid `simp only` on self-applicable equations and avoid repeatedly rewriting the same subterm.",
    "Prove intermediate equalities with typed `have` declarations, then compose them explicitly "
    "with congruence or transitivity. Use goal rewrites only when needed.",
)


class AMKLTargetSubmissionMissing(AMKLError):
    """A registered target has no eligible proof submission from its assigned worker."""


class AMKLCooperationRejected(AMKLError):
    """At least one required cooperative target was excluded from formal publication."""


def _read(path: Path, *, sealed: bool = False) -> dict[str, Any]:
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > _LIMIT:
            raise AMKLError("AMKL cycle document is unsafe or exceeds its size limit")
        data = stream.read(_LIMIT + 1)
    if len(data) > _LIMIT:
        raise AMKLError("AMKL cycle document exceeds its size limit")
    value = json.loads(data)
    if not isinstance(value, dict) or (sealed and canonical(value) != data):
        raise AMKLError("invalid AMKL cycle document")
    return value


def _location(root: Path, run: str, cycle: int, name: str) -> Path:
    if not isinstance(run, str) or not _RUN_ID.fullmatch(run) or type(cycle) is not int or cycle < 0:
        raise AMKLError("invalid formal cycle identity")
    return _contained(root, f"state/formal/{run}/cycles/c{cycle:04d}/{name}")


def formal_revision_chain(root: Path, run: str, cycle: int, role: str) -> dict[str, Any] | None:
    if role not in _PRODUCERS:
        return None
    path = _location(root, run, cycle, f"revisions-{role}.json")
    return _read(path, sealed=True) if path.exists() or path.is_symlink() else None


def producer_assistance(root: Path, run: str, cycle: int) -> dict[str, Any] | None:
    path = _location(root, run, cycle, "producer-assistance.json")
    return _read(path, sealed=True) if path.exists() or path.is_symlink() else None


def _freeze(root: Path, path: Path, value: dict[str, Any]) -> str:
    durable = DurableStore(root, read_only=True)
    data = canonical(value)
    if len(data) > _LIMIT:
        raise AMKLError("AMKL cycle document exceeds its size limit")
    for parent in reversed(path.parent.relative_to(root).parents):
        directory = root / parent
        if directory != root:
            _ensure_directory(durable, directory)
    _ensure_directory(durable, path.parent)
    if path.exists() or path.is_symlink():
        if canonical(_read(path, sealed=True)) != data:
            raise IntegrityError("immutable AMKL cycle document differs")
    else:
        durable._atomic_bytes(path, data)
    return identity(value)


def _ensure_directory(durable: DurableStore, path: Path) -> None:
    try:
        path.mkdir(mode=0o700)
    except FileExistsError:
        if path.is_symlink() or not path.is_dir():
            raise IntegrityError("AMKL cycle directory is unsafe")
    else:
        durable._fsync_directory(path.parent)


@dataclass(frozen=True)
class RunSettings:
    mode: Mode
    toolchain: Path
    environment: str
    timeout: int
    imports: tuple[str, ...]
    import_roots: tuple[Path, ...]
    targets: tuple[dict[str, str], ...]
    reductions: tuple[Reduction, ...]
    source_claim: Mapping[str, Any] | None
    transfer: TransferSeed | None
    experiment: ExperimentCell | None
    fingerprint: str

    @classmethod
    def from_document(cls, value: Mapping[str, Any]) -> RunSettings:
        required = {"version", "mode", "lean_toolchain", "environment_sha256", "timeout_seconds",
                    "imports", "import_roots", "targets", "reductions"}
        if set(value) - {"source_claim", "transfer", "experiment"} != required or value["version"] != 1:
            raise AMKLError("invalid AMKL settings")
        require_hash(value["environment_sha256"])
        if (type(value["timeout_seconds"]) is not int
                or not 5 <= value["timeout_seconds"] <= 120):
            raise AMKLError("invalid formal timeout")
        for key in ("imports", "import_roots", "targets", "reductions"):
            if not isinstance(value[key], list) or len(value[key]) > 16:
                raise AMKLError("invalid AMKL settings list")
        targets = []
        for target in value["targets"]:
            if (not isinstance(target, dict) or set(target) != {"worker", "claim", "statement"}
                    or target["worker"] not in _PRODUCERS or not isinstance(target["claim"], str)
                    or not target["claim"] or len(target["claim"]) > 128
                    or not isinstance(target["statement"], str) or not target["statement"]
                    or len(target["statement"].encode("utf-8")) > 16_384):
                raise AMKLError("invalid configured formal target")
            targets.append(dict(target))
        reductions = []
        for item in value["reductions"]:
            if not isinstance(item, dict) or not isinstance(item.get("premises"), list):
                raise AMKLError("invalid configured proof reduction")
            selectors = ("premises", "applications", "premise_sources")
            if any(key in item and not isinstance(item[key], list) for key in selectors):
                raise AMKLError("invalid AMKL premise applications")
            reductions.append(Reduction(**{**item, **{key: tuple(item.get(key, ())) for key in selectors}}))
        source_claim = value.get("source_claim")
        if source_claim is not None:
            if (not isinstance(source_claim, dict)
                    or set(source_claim) != {"text", "type", "location", "evidence"}
                    or not all(isinstance(source_claim[field], str) and source_claim[field].strip()
                               for field in ("text", "type"))
                    or len(source_claim["text"]) > 16_384
                    or not isinstance(source_claim["location"], dict)
                    or not isinstance(source_claim["evidence"], list)
                    or not source_claim["evidence"]
                    or any(not isinstance(item, str) or not item for item in source_claim["evidence"])):
                raise AMKLError("invalid source claim for AMKL tasks")
        mode = Mode(value["mode"])
        transfer = TransferSeed.from_document(value["transfer"]) if "transfer" in value else None
        if transfer is not None and not mode.library:
            raise AMKLError("baseline cannot import a transfer view")
        experiment = ExperimentCell.from_document(value["experiment"]) if "experiment" in value else None
        if experiment is not None:
            expected = {"A": Mode.BASELINE, "B": Mode.PARTIAL, "C": Mode.COMPLETE}
            if (mode != expected[experiment.condition]
                    or transfer is not None and (transfer.attempt not in experiment.predecessors()
                                                or transfer.cycle != experiment.cycles - 1)):
                raise AMKLError("AMKL settings differ from the experiment cell")
        return cls(mode, Path(value["lean_toolchain"]), value["environment_sha256"],
                   value["timeout_seconds"], tuple(value["imports"]),
                   tuple(Path(root) for root in value["import_roots"]), tuple(targets),
                   tuple(reductions), source_claim, transfer, experiment, identity(value))

    @classmethod
    def from_project(cls, root: Path) -> RunSettings | None:
        path = _contained(root, "config/amkl.json")
        if not path.exists() and not path.is_symlink():
            return None
        return cls.from_document(_read(path))

    def verifier(self) -> LeanVerifier:
        verifier = audit_verifier(self.toolchain, self.imports, self.import_roots, self.timeout)
        return verifier.for_environment(self.environment)


def library_id(run: str, settings: RunSettings) -> str:
    return "run-" + identity([run, settings.fingerprint])[:32]


def cycle_binding(root: Path, run: str, cycle: int, *,
                  activation_sha256: str | None = None) -> dict[str, Any] | None:
    settings = RunSettings.from_project(root)
    if settings is None:
        path = _location(root, run, cycle, "plan.json")
        if path.exists() or path.is_symlink():
            raise IntegrityError("AMKL cycle plan exists without its authorized configuration")
        return None
    plan = _read(_location(root, run, cycle, "plan.json"), sealed=True)
    if (plan.get("version") not in (1, 2, 3, 4)
            or plan.get("policy") != settings.fingerprint or plan.get("run") != run
            or plan.get("cycle") != cycle or plan.get("mode") != settings.mode.value
            or plan.get("environment") != settings.environment
            or (activation_sha256 is not None and plan.get("activation") != activation_sha256)):
        raise IntegrityError("M6 activation differs from its AMKL cycle plan")
    return plan


def _champion(root: Path, *, run: str) -> tuple[str, str]:
    pointer = _contained(root, "versions/champion/current.json")
    current = _read(pointer) if pointer.exists() or pointer.is_symlink() else None
    name = current["candidate_id"] if current is not None else "v0000"
    if not isinstance(name, str) or not re.fullmatch(r"v[0-9]{4,}", name):
        raise AMKLError("invalid AMKL champion identity")
    directory = _contained(root, f"versions/champion/{name}/manifest.json").parent
    manifest = _read(directory / "manifest.json")
    content = _directory_hash if name == "v0000" else tree_hash
    digest = content(directory, exclude={"manifest.json"})
    if (manifest.get("candidate_id") != name or manifest.get("run_id") != run
            or manifest.get("content_hash") != digest
            or (current is not None and current["content_hash"] != digest)):
        raise IntegrityError("AMKL champion bytes differ from the published version")
    return name, digest


def _producer_material(orchestrator, state, plan, rejected=None):
    material = []
    for role in _PRODUCERS:
        if role not in state["receipts"]:
            continue
        proposal = json.loads(orchestrator._frozen_receipt(state["run_id"], state["receipts"][role]))
        for extract in producer_extracts(proposal, state, plan["input_root"], plan["environment"],
                                         [] if rejected is None else rejected):
            material.append((proposal, extract))
    identities = [identity(extract) for _, extract in material]
    if len(identities) != len(set(identities)):
        raise AMKLError("duplicate AMKL extract in the cycle")
    return material


def cycle_reviews(orchestrator, state, plan):
    attestations = []
    for role in _REVIEWERS:
        envelope = state["receipts"].get(role)
        if envelope is None:
            return []
        proposal = json.loads(orchestrator._frozen_receipt(state["run_id"], envelope))
        attestations.append((scope_decisions(proposal, root=orchestrator.root), proposal["affected_claims"]))
    result = []
    for _, extract in _producer_material(orchestrator, state, plan):
        key = identity(extract)
        first, second = [values.get(key) if extract["claim"] in claims else None
                         for values, claims in attestations]
        if type(first) is bool and first is second:
            result.append((extract, make_review(extract, first)))
    return result


def _rules(root):
    settings = RunSettings.from_project(root)
    return verifier_rules(settings.toolchain, settings.imports,
                          allows_kernel_decide=settings.verifier().allows_kernel_decide)


def review_view(root, run, cycle, role):
    """The frozen scope-review view of W21/W22, or None when it has not been written."""
    path = _location(Path(root), run, cycle, role + ".json")
    if not path.is_file():
        return None
    document = _read(path, sealed=True)
    return document if "extracts" in document else None


def task_view(orchestrator, state, role, plan):
    root, run, cycle = orchestrator.root, state["run_id"], state["cycle_id"]
    if role in _PRODUCERS:
        path = _location(root, run, cycle, role + ".json")
        document = _read(path, sealed=True)
        digest = identity(document)
        if digest != plan["views"][role]:
            raise IntegrityError("AMKL producer view differs from the cycle plan")
    elif role in _REVIEWERS:
        from ..math_attestation import load_policy

        # ADR-069: a producer whose answer was rejected (FAILED) will never deliver a
        # proposal; its dependency is settled, not pending.
        if any(state["activation"][worker] != "FREEZE" and worker not in state["receipts"]
               and state["children"].get(worker, {}).get("status") != "FAILED"
               for worker in _PRODUCERS):
            raise AMKLError("scope review must follow the frozen producer proposals")
        path = _location(root, run, cycle, role + ".json")
        rejected = []
        material = _producer_material(orchestrator, state, plan, rejected)
        document = {
            "purpose": "Review statement-to-source correspondence and hypotheses independently.",
            "format": 'scope_reviews: {"<id>": {"verdict": "approve|reject|abstain", "reason": "..."}}',
            "instructions": "Answer every extract id in scope_reviews. Abstain, with the reason, "
                            "when you cannot judge. Approve only exact scope.",
            "extracts": [
                {"id": identity(extract), **{key: extract[key] for key in
                 ("role", "claim", "locator", "name", "statement")}}
                for _, extract in material
            ],
            "ineligible_extracts": rejected,
            "claims": sorted(
                {item["claim"] for item in plan.get("targets", ())}
                | {claim for role_id in _PRODUCERS if role_id in state["receipts"]
                   for claim in json.loads(orchestrator._frozen_receipt(
                       run, state["receipts"][role_id]))["affected_claims"]}),
            "verifier_rules": _rules(orchestrator.root),
        }
        if role == "W22" and albert.configured(root) is not None:
            manuscript_claim = plan.get("source_claim")
            if not isinstance(manuscript_claim, str):
                raise IntegrityError("ALBERT's manuscript scope is missing from the AMKL plan")
            document["claims"] = [manuscript_claim]
        if (load_policy(root) or {}).get("certified_appendix"):
            document["purpose"] = "Review the base claim and the registered extensions independently."
            document["instructions"] = (
                "Compare W31 to the manuscript's literal Lean claim. Compare helpers W32 and W33 "
                "to their registered extensions below. An extension may be new to the manuscript; "
                "evaluate its exact hypotheses, conclusion and relation to the base claim."
            )
            document["registered_targets"] = plan["targets"]
        digest = _freeze(root, path, document)
    else:
        return None
    return f"readonly:amkl:{digest}:{path}"


def task_history(orchestrator, state, role):
    """Freeze a bounded projection of the worker's own completed receipts."""
    root, run, cycle = orchestrator.root, state["run_id"], state["cycle_id"]
    rows = []
    for previous in sorted(map(int, state["receipts_by_cycle"])):
        if previous >= cycle:
            break
        receipt = state["receipts_by_cycle"][str(previous)].get(role)
        if receipt is not None:
            rows.append({"cycle_id": previous, "receipt_sha256": receipt["sha256"],
                         "activation_mode": state["activation_by_cycle"][str(previous)][role]})
    path = _location(root, run, cycle, f"history-{role}.json")
    digest = _freeze(root, path, {"version": 1, "run_id": run, "cycle_id": cycle,
                                 "role_id": role, "receipts": rows[-8:]})
    return f"readonly:history:sha256:{digest}:{path}"


def _application_command(library, view, goal, term, lemma):
    closure = library.ancestors(view.lemmas, [lemma])
    if len(closure) >= 32 or any(view.lemmas[key]["core"]["name"] == "AMKL.Application"
                                  for key in closure):
        return None
    proofs = [library._proof(view.lemmas[key]) for key in closure]
    proofs.append(Proof("AMKL.Application", goal, term))
    return identity([library.verifier._command("amkl_verify", proof.name, proof.statement, proof.term)
                     for proof in proofs])


def _application_outcome(receipt, view, lemma, type_key):
    if receipt["outcome"] != "verified":
        return receipt["outcome"]
    result = receipt["results"][-1]
    if (result["dependencies"] != [view.lemmas[lemma]["core"]["name"]]
            or result["type_sha256"] != type_key):
        return "rejected"
    return "verified"


def _assigned_route(library, view, route, decision):
    proof, dependencies = composition(
        library, view, route, decision, "AMKL.Reduction" + route.route_id[:16]
    )
    reduction = route.reduction
    return {
        "goal": reduction.goal, "premises": list(reduction.premises),
        "conditional_proof": reduction.conditional_proof, "claim": reduction.claim,
        "matching": decision["matching"], "route": decision["route"],
        "reason": decision["reason"], "candidate": {
            "name": proof.name, "statement": proof.statement, "proof": proof.term,
            "dependencies": list(dependencies),
        },
    }


def _attempt_notes(materials, items):
    for _, extract in materials:
        digest = identity(extract)
        receipt, status = items.get(digest, (None, "unreviewed"))
        outcome = {
            "certified": "verified", "rejected": "failed", "pending": "blocked",
            "blocked": "blocked", "unreviewed": "open",
        }[status]
        if status == "certified" and extract["statement"].lstrip().startswith("¬"):
            outcome = "refuted"
        yield extract, {
            "phase": "attempt", "extract": digest, "receipt": receipt,
            "role": extract["role"], "claim": extract["claim"],
        }, outcome


class OperationalAMKL:
    """Canonical AMKL coordinator for the normal M5/M6/M7 entry points."""

    def __init__(self, ledger: BudgetLedger, settings: RunSettings, cycle_id: int,
                 guard: Callable[[], None], *, phase=nullcontext, material_timing: bool = False):
        self.ledger, self.settings, self.cycle = ledger, settings, cycle_id
        self.root, self.run, self.guard = ledger.root, ledger.run_id, guard
        self.phase = phase
        self.material_timing = material_timing
        loaded = RunSettings.from_project(self.root)
        if loaded is None or loaded.fingerprint != settings.fingerprint:
            raise AMKLError("AMKL settings differ from the execution root")
        if settings.experiment is not None and (
                self.root.name != settings.experiment.attempt_id(settings.experiment.problem)
                or cycle_id >= settings.experiment.cycles):
            raise AMKLError("AMKL execution differs from the experiment cell")
        if settings.transfer is not None and settings.experiment is None and cycle_id != 0:
            raise AMKLError("AMKL transfer uses a single cycle in a new attempt")
        authorization = ledger._state_locked()["authorization"] or {}
        if authorization.get("formal_policy_sha256") != settings.fingerprint:
            raise AMKLError("AMKL execution has no matching authorization")
        dispatcher = FormalExecution(ledger, cycle_id=cycle_id, policy_sha256=settings.fingerprint,
                                     guard=self._guard)
        verifier = settings.verifier().budgeted(dispatcher)
        self.library = Library(self.root, library_id(self.run, settings), verifier)

    def _guard(self):
        self.guard()
        self.library.require_running()
        ledger_state = self.ledger.status(read_only=True)
        if ledger_state["state"] != "RUNNING":
            raise BudgetStateError("AMKL cannot publish while the budget is paused or stopped")
        self.ledger._check_deadline()
        current = DurableStore(self.root, read_only=True).snapshot(self.run)
        if current["state"] in {State.PAUSED, State.TECHNICAL_FAILURE, State.FINALIZED}:
            raise BudgetStateError("AMKL cannot publish in the current scientific state")

    @contextmanager
    def _cycle_lock(self):
        path = _contained(self.root, f"state/budgets/amkl-{self.run}-{self.cycle}.lock")
        fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NONBLOCK | os.O_NOFOLLOW, 0o600)
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise IntegrityError("unsafe AMKL cycle lock")
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            os.close(fd)

    def prepare(self, orchestrator, *, impact: Impact, planner: ActivationPlanner,
                history: Mapping[str, Mapping[str, Any]] | None = None):
        with self._cycle_lock():
            return self._prepare(orchestrator, impact, planner, history)

    def _prepare(self, orchestrator, impact, planner, history):
        from ..claim_revalidation import require_promoted_claims

        self._guard()
        mode, cycle = self.settings.mode, self.cycle
        canonical_state = DurableStore(self.root, read_only=True).snapshot(self.run)
        prior_ok = (cycle == 0 and canonical_state["state"] == State.SOURCE_READY
                    or canonical_state["state"] in CYCLE_BOUNDARIES
                    and canonical_state["cycle_id"] + 1 == cycle)
        path = _location(self.root, self.run, cycle, "plan.json")
        if path.exists() or path.is_symlink():
            plan = cycle_binding(self.root, self.run, cycle)
            require_promoted_claims(self.root, self.run, cycle, plan["champion"], {
                item["claim"] for item in plan.get("targets", ())
            })
            return self._install_activation(orchestrator, plan)
        if not prior_ok:
            raise AMKLError("AMKL planning requires source ready or a completed prior cycle")
        champion, base_hash = _champion(self.root, run=self.run)
        source_claims = tuple(impact.claims)
        uses_albert = albert.configured(self.root) is not None
        needs_source = (uses_albert or any(item["claim"] == "$source" for item in self.settings.targets)
                        or any(item.claim == "$source" for item in self.settings.reductions))
        if needs_source and len(source_claims) != 1:
            raise AMKLError("the configured source selector requires exactly one input claim")
        targets = tuple({**item, "claim": source_claims[0] if item["claim"] == "$source" else item["claim"]}
                        for item in self.settings.targets)
        reductions = tuple(replace(item, claim=source_claims[0]) if item.claim == "$source" else item
                           for item in self.settings.reductions)
        claims = Blackboard(self.root).claims(self.run)
        required_claims = {item["claim"] for item in targets} | {item.claim for item in reductions}
        if uses_albert:
            registered = claims.get(source_claims[0], {})
            if (registered.get("text") != albert.SOURCE_CLAIM or registered.get("type") != "provenance"
                    or registered.get("dependencies")):
                raise IntegrityError("ALBERT's manuscript scope differs from the registered claim")
            required_claims.add(source_claims[0])
        if any(claim not in claims or claims[claim]["source_hash"] != base_hash
               for claim in required_claims):
            raise AMKLError("AMKL targets must refer to claims in the current champion")
        require_promoted_claims(self.root, self.run, cycle, champion, required_claims)
        transfer = self.settings.transfer
        initial_root = None
        prior = cycle_binding(self.root, self.run, cycle - 1) if cycle else None
        view = View(None, {})
        if mode.library:
            with self.phase("retrieval"):
                if transfer is not None and cycle == 0:
                    source = transfer.verified_library(self.root, self.settings)
                    if transfer.root is not None:
                        self.library._install_seed(source, transfer.root, self._guard)
                    initial_root = transfer.root
                view = self.library.active_view()
                previous = read_publication(self.root, self.run, cycle - 1) if cycle else None
                expected_root = (previous["publication_root"] or prior["input_root"]) if previous else initial_root
                if view.root != expected_root:
                    raise IntegrityError("AMKL active root is outside the preceding published cycle")
        route_ids = []
        initial_roles = {*impact.roles, *(target["worker"] for target in targets)}
        if cycle and self.ledger.context_only:
            previous = orchestrator._state(self.run)["children_by_cycle"].get(str(cycle - 1), {})
            initial_roles.update(role for role, child in previous.items()
                                 if role.startswith("W") and child["status"] == "FAILED")
        if uses_albert or initial_roles.intersection(_PRODUCERS) or (mode.adaptive and reductions):
            initial_roles.update(_REVIEWERS)
        impact = Impact(tuple(sorted({*impact.claims, *(target["claim"] for target in targets)})),
                        impact.sections, impact.equations, impact.references,
                        tuple(sorted(initial_roles)), impact.severity)
        target_types = ()
        if targets:
            with self.phase("verification"):
                target_types = self.library.verifier.type_keys([item["statement"] for item in targets])
        targets = tuple({**item, "type_sha256": key}
                        for item, key in zip(targets, target_types, strict=True))
        routine = planner.plan(cycle_id=cycle, impact=impact, history=history)
        active = {entry.role_id for entry in routine.entries if entry.mode != "FREEZE"}
        if active.intersection(_PRODUCERS) and not set(_REVIEWERS) <= active:
            # M5 may add a focal worker or reactivate a department by age.
            # Feed the corresponding review dependency back into M5.
            impact = replace(impact, roles=tuple(sorted({*impact.roles, *_REVIEWERS})))
            routine = planner.plan(cycle_id=cycle, impact=impact, history=history)
        routine_seconds = routine.activation_map()["budget"]["wall_time_seconds"]

        def surplus():
            available = self.ledger.status(read_only=True)["available"]["wall_time_seconds"]
            if available is None and self.ledger.context_only:
                return sum(max(item.estimate_seconds, routine_seconds) for item in reductions) + _APPLICATION_SECONDS + 122
            if type(available) is not int:
                raise AMKLError("AMKL requires a finite planning balance")
            return max(0, available - routine_seconds)

        reads, events, probes, investigations = [], [], {}, []
        coverage = mode.adaptive and cycle % 2 == 1
        if mode.adaptive and reductions:
            prior_routes = {read_reduction(self.library, key).reduction: key
                            for key in prior["reductions"]} if prior else {}
            for reduction in reductions:
                key = prior_routes.get(reduction)
                if key is None:
                    with self.phase("verification"):
                        key = record_reduction(
                            self.library, reduction, wall_seconds=3 * self.settings.timeout,
                            origin={"run": self.run, "cycle": cycle}, guard=self._guard,
                        )
                route_ids.append(key)
                reads.append(read_reduction(self.library, key))

            def probe(goal, term, lemma, type_key):
                digest = _application_command(self.library, view, goal, term, lemma)
                if digest is None:
                    return False
                if digest not in probes:
                    if (len(probes) >= _APPLICATION_LIMIT
                            or surplus() < _APPLICATION_SECONDS + 2 + 120):
                        return False
                    with self.phase("verification"):
                        try:
                            formal = check_application(self.library, view, goal, term, [lemma],
                                                       wall_seconds=_APPLICATION_SECONDS)
                            outcome = "verified" if formal["type_sha256"] == type_key else "rejected"
                        except ProofRejected:
                            outcome = "rejected"
                        except VerificationUnavailable:
                            outcome = "unavailable"
                    probes[digest] = outcome
                    investigations.append(self._investigation(
                        view.root, goal, term, {"input_sha256": digest, "lemma": lemma,
                                               "phase": "application"},
                        {"verified": "verified", "rejected": "failed", "unavailable": "blocked"}[outcome],
                    ))
                return probes[digest] == "verified"

            with self.phase("reactivation" if self.material_timing else "retrieval"):
                # Prior knowledge must be newly visible or reached by periodic coverage.
                events = impacted(self.library, view.root, since=prior["input_root"] if prior else None,
                                  routes=reads, coverage=coverage, probe=probe)

        planning_surplus = surplus()
        with self.phase("reactivation") if self.material_timing and mode.adaptive and reductions else nullcontext():
            activation, choices = plan_cycle(mode, planner, cycle_id=cycle, impact=impact,
                                             events=events, available_seconds=planning_surplus, history=history)
        for route in reads:
            reduction = route.reduction
            investigations.append(self._investigation(
                view.root, reduction.goal, reduction.conditional_proof,
                {"phase": "hypothesis", "route": route.route_id, "role": reduction.worker,
                 "claim": reduction.claim},
                "open" if any(choice["route"] == route.route_id for choice in choices) else "blocked",
            ))
        with self.phase("retrieval" if mode.library else "planning"):
            views = self._producer_views(view, choices, reads, targets, prior)
        raw = activation.activation_map()
        plan = {
            "version": 4, "policy": self.settings.fingerprint, "mode": mode.value,
            "run": self.run, "cycle": cycle, "environment": self.settings.environment,
            "input_root": view.root, "champion": champion, "base_hash": base_hash,
            "activation": identity(raw), "activation_map": raw, "adaptive": choices,
            "reductions": route_ids, "views": views, "profile": self.ledger.profile,
            "targets": list(targets), "application_probes": probes,
            "coverage": coverage, "investigations": investigations,
            "premise_events": events, "planning_surplus_seconds": planning_surplus,
            "source_claim": source_claims[0] if needs_source else None,
        }
        self._guard()
        _freeze(self.root, path, plan)
        return self._install_activation(orchestrator, plan)

    def _install_activation(self, orchestrator, plan):
        if plan["activation"] != identity(plan["activation_map"]):
            raise IntegrityError("AMKL activation map changed")
        with orchestrator._lock(self.run):
            path = _contained(self.root, f"state/blackboard/{self.run}/activation-c{self.cycle:04d}.json")
            _freeze(self.root, path, plan["activation_map"])
        return plan

    def _investigation(self, root, goal, strategy, origin, outcome):
        return record_investigation(
            self.library, goal=goal, strategy=strategy[:4096], root=root, outcome=outcome,
            wall_seconds=0, origin={"run": self.run, "cycle": self.cycle, **origin},
            guard=self._guard,
        )

    def _producer_views(self, view, choices, routes, targets, prior):
        known_routes = {route.route_id: route for route in routes}
        previous = (read_publication(self.root, self.run, self.cycle - 1)
                    if prior and self.settings.mode.library else None)
        history = [self.library._get("investigations", key)
                   for key in previous.get("investigations", ())] if previous else []
        views = {}
        for role in _PRODUCERS:
            role_targets = [target for target in targets if target["worker"] == role]
            relevant = set()
            if view.lemmas and role_targets:
                for item in role_targets:
                    relevant.update(retrieve(view, statement=item["statement"], type_sha256=item["type_sha256"], limit=3))
            assigned = []
            for item in choices:
                if item["worker"] != role:
                    continue
                assigned.append(_assigned_route(self.library, view, known_routes[item["route"]], item))
                relevant.update(item["matching"])
            lemmas = [{"id": key, **view.lemmas[key]["core"]} for key in sorted(relevant)]
            document = {
                "purpose": "Supply a Lean proof term for scoped candidate claims.",
                "format": '{"claim":"<claim>","locator":"<source locator>",'
                          '"name":"AMKL.<simple name>","statement":"<Lean proposition>",'
                          '"proof":"<Lean proof term>","dependencies":["<library lemma id>"]}',
                "instructions": "Put each proof as one object in the lean_proofs field, or [] when "
                                "you have none. Also list its source locator in evidence_locators "
                                "and its claim in affected_claims. A referenced lemma "
                                "must appear in the proof or type. Continue the ordinary proposal. "
                                "When assigned a ready reduction, address that obligation first and "
                                "submit its candidate or explain why it does not fit the claim. "
                                "Investigation history is observational and has no proof authority.",
                "investigation_history": [
                    {key: entry[key] for key in ("goal", "outcome", "strategy")}
                    for entry in history if entry["origin"]["role"] == role
                ][:3],
                "root": view.root, "environment": self.settings.environment, "targets": role_targets,
                "ready_reductions": assigned, "library_lemmas": lemmas,
                "verifier_rules": verifier_rules(
                    self.settings.toolchain, self.settings.imports,
                    allows_kernel_decide=self.library.verifier.allows_kernel_decide,
                ),
            }
            views[role] = _freeze(self.root, _location(self.root, self.run, self.cycle, role + ".json"),
                                  json.loads(canonical(document)))
        return views

    def _check_target_submissions(self, orchestrator, state):
        plan = cycle_binding(self.root, self.run, self.cycle, activation_sha256=state["activation_hash"])
        if not plan["targets"]:
            return
        self._guard()
        material = _producer_material(orchestrator, state, plan, rejected=[])
        inspected_types: dict[str, str | None] = {}
        checks = []
        for target in plan["targets"]:
            options = [extract for _, extract in material
                       if extract["role"] == target["worker"] and extract["claim"] == target["claim"]]
            match = next((extract for extract in options
                          if extract["statement"].strip() == target["statement"].strip()), None)
            if match is None:
                # Check an equivalent declaration type without certifying any proof term.
                for extract in options:
                    statement = extract["statement"]
                    if statement not in inspected_types:
                        try:
                            key, = self.library.verifier.type_keys([statement])
                        except ProofRejected:
                            key = None
                        inspected_types[statement] = key
                    if inspected_types[statement] == target["type_sha256"]:
                        match = extract
                        break
            checks.append({"worker": target["worker"], "claim": target["claim"],
                           "type_sha256": target["type_sha256"],
                           "extract_sha256": identity(match) if match is not None else None})
        path = _location(self.root, self.run, self.cycle, "target-submissions.json")
        self._guard()
        _freeze(self.root, path, {"version": 1, "plan": identity(plan), "targets": checks})
        missing = [f"{check['worker']}/{check['claim']}" for check in checks if check["extract_sha256"] is None]
        if missing:
            raise AMKLTargetSubmissionMissing(
                "no eligible proof submitted for the registered target(s): " + ", ".join(missing)
                + f"; see {path.relative_to(self.root).as_posix()}"
            )

    @staticmethod
    def _format_diagnostic_guidance(diagnostics: Sequence[Mapping[str, str]]) -> str:
        """Translate bounded Lean diagnostics into actionable grammar/elaboration guidance."""
        notes: list[str] = []
        seen: set[str] = set()
        for item in diagnostics:
            category = item.get("category", "")
            detail = item.get("detail", "")
            if category == "unsupported_syntax":
                if detail == "Lean.Parser.Tactic.location":
                    note = ("Unsupported syntax `Lean.Parser.Tactic.location` (`rw ... at ...` is "
                            "rejected by the pinned grammar; rewrite the goal instead, including "
                            "backward rewrites `rw [← ...]`, or use `Eq.mp`/`Eq.subst`).")
                elif "calc" in detail.lower():
                    note = (f"Unsupported syntax `{detail}` (`calc` is outside the pinned grammar; "
                            "use `have`, `rw`, `exact`, or `Eq.trans`).")
                elif "simpa" in detail.lower():
                    note = (f"Unsupported syntax `{detail}` (`simpa` is outside the pinned grammar; "
                            "use `simp [...]`, `rw`, or `exact`).")
                elif any(tok in detail.lower() for tok in ("induction", "cases", "rcases", "obtain", "match")):
                    note = (f"Unsupported syntax `{detail}` (outside the pinned grammar; use explicit "
                            "recursors/eliminators such as `List.rec`, `Nat.rec`, `Exists.elim`, "
                            "`And.elim`, or `Or.elim`).")
                else:
                    note = f"Unsupported syntax `{detail}` (not in the pinned allowlist)."
            elif category == "parse_error":
                note = "Lean failed to parse the submitted proof or statement syntax."
            elif category == "resource_limit":
                note = (f"Lean exceeded its `{detail}` limit. Avoid looping rewrites such as "
                        "`simp only` with self-applicable equations; prefer `simp [...]` with default "
                        "normalizing lemmas or explicit `have`/`Eq.trans` steps.")
            elif category == "unknown_identifier":
                note = (f"Unknown identifier `{detail}` (only Lean core prelude and listed imports "
                        "are available; no Mathlib).")
            elif category == "rewrite_failed":
                note = ("Lean `rw` failed to find a matching pattern in the goal. Note that repeating "
                        "the same lemma in `rw [L, L]` can rewrite the left-hand side twice if it "
                        "still matches; pass explicit arguments, use `have`/`Eq.trans`, or use `simp [...]`.")
            elif category == "unsolved_goals":
                note = "Lean tactics left unsolved goals; close every subgoal explicitly."
            elif category == "type_mismatch":
                note = ("Lean reported a type mismatch between the proof term and the assigned "
                        "statement; check argument order, binder types, and target equality.")
            elif category == "tactic_failed":
                note = f"Lean tactic failed (`{detail}`); try a different tactic or explicit term."
            elif category == "incomplete_term":
                note = "Proof term was incomplete (`sorry`, metavariable, or free variable)."
            elif category == "not_a_proposition":
                note = "Declared statement does not elaborate to a closed `Prop`."
            elif category == "kernel_rejected":
                note = "The Lean kernel rejected the elaborated declaration."
            elif category == "auxiliary_disallowed":
                note = "Proof referenced a disallowed auxiliary declaration."
            elif category == "warning_as_error":
                note = (f"Disallowed Lean warning `{detail}` treated as error (only "
                        "`linter.unusedSimpArgs` is permitted; remove unused variables/binders).")
            elif category == "axiom_policy":
                note = "Proof used an axiom outside the allowed standard axiom policy."
            elif category == "dependency_mismatch":
                note = ("Declared `dependencies` did not match the exact certified `AMKL.*` theorems "
                        "referenced by the Lean proof term.")
            else:
                note = f"Lean elaboration error (`{detail or category}`)."
            if note not in seen:
                seen.add(note)
                notes.append(note)
        return " ".join(notes)

    def _formal_feedback(self, plan, state, role, document, *, helpers, reject_entire_proposal=False):
        """Check a draft's obligation without publishing it as an M6 proposal."""
        extracts = producer_extracts(document, state, plan["input_root"], plan["environment"], rejected=[])
        targets = {(item["claim"], item["type_sha256"]) for item in plan["targets"] if item["worker"] == role}
        certified = set()
        rejected_by_lean = False
        rejected_diagnostics: list[dict[str, str]] = []
        wrong_dependency_extracts = False
        wrong_target_certified = False
        matching = None
        view = self.library.active_view()
        if view.root != plan["input_root"]:
            raise IntegrityError("formal revision reads outside the frozen library view")
        pending = {record["lemma"]: record for record in helpers.values()} if role == "W31" else {}
        eligible = {**view.lemmas, **pending}
        for item in extracts:
            proof = Proof(item["name"], item["statement"], item["proof"])
            dependencies = set(item["dependencies"])
            if not pending.keys() <= dependencies <= eligible.keys():
                wrong_dependency_extracts = True
                continue
            core = proof.core(plan["environment"], item["dependencies"])
            try:
                checked = self.library._certify({"core": core, "proof": item["proof"]}, eligible,
                                                time.monotonic() + self.settings.timeout)
            except ProofRejected as error:
                rejected_by_lean = True
                rejected_diagnostics.extend(error.diagnostics)
                continue
            certification = (item["claim"], checked["type_sha256"])
            certified.add(certification)
            if certification in targets:
                matching = {"lemma": identity(core), "core": core, "proof": item["proof"],
                            "type_sha256": checked["type_sha256"],
                            "formal_receipt_sha256": checked["receipt_sha256"]}
            elif targets:
                wrong_target_certified = True
            if not reject_entire_proposal and ((targets and targets <= certified) or not targets):
                return None, matching
        if reject_entire_proposal and not rejected_by_lean and certified and targets <= certified:
            return None, matching
        if targets:
            if rejected_by_lean:
                detail = self._format_diagnostic_guidance(rejected_diagnostics)
                if detail:
                    return (f"Lean rejected a submitted term and the registered goal remains uncertified. "
                            f"{detail} Replace the term."), None
                return "Lean rejected a submitted term and the registered goal remains uncertified. Replace the term.", None
            if wrong_target_certified:
                return ("Lean certified a submitted term, but its claim or proposition type did not "
                        "match your exact assigned statement. Submit a complete proof for the exact "
                        "registered statement in lean_proofs."), None
            if wrong_dependency_extracts:
                if pending:
                    return ("A submitted candidate was skipped because its dependencies did not declare "
                            "all assigned helper lemma IDs (or referenced an unknown ID). Declare both "
                            "assigned lemma IDs in dependencies and use both theorem names in the proof term."), None
                return ("A submitted candidate was skipped because its dependencies referenced an "
                        "unavailable lemma ID. Leave dependencies empty unless referencing an admitted "
                        "library lemma ID."), None
            if pending:
                return "The assigned goal still lacks a certified proof. Use both assigned dependencies in the new term.", None
            return ("The assigned goal still lacks a certified proof. Submit a complete candidate for the exact "
                    "registered statement in lean_proofs so the local verifier can check it."), None
        if rejected_by_lean:
            detail = self._format_diagnostic_guidance(rejected_diagnostics)
            if detail:
                return f"No scoped lemma passed Lean. {detail} Submit a checked step that removes a concrete obstacle.", None
        return "No scoped lemma passed Lean. Submit a checked step that removes a concrete obstacle.", None

    def _refine_producer(self, runtime, state, plan, request, outcome, limit, *, live, allow_test_doubles,
                         helpers=None):
        from ..inference import prompt_digest
        from .timing import plan_digest

        if limit == FORMAL_REPLACEMENT_COUNT:
            return self._replace_producer(runtime, state, plan, request, outcome, live=live,
                                          allow_test_doubles=allow_test_doubles, helpers=helpers)

        role = request.role_id
        drafts = []
        history: list[str] = []
        path = _location(self.root, self.run, self.cycle, f"revisions-{role}.json")
        for round_number in range(limit + 1):
            self._guard()
            receipt = outcome["receipt"]
            if receipt is None:
                raise AMKLError("formal revision requires an accepted inference receipt")
            document = runtime.store.output_for_receipt(receipt)["document"]
            with self.phase("verification"):
                feedback, matching = self._formal_feedback(plan, state, role, document, helpers=helpers or {})
            if feedback is None:
                if helpers is not None:
                    if matching is None:
                        raise IntegrityError(f"{role} lacks its assigned certification")
                    helpers[role] = {**matching, "output_sha256": receipt["output_sha256"]}
                if drafts:
                    _freeze(self.root, path, {"version": 1, "plan": plan_digest(self.root),
                                              "role": role, "drafts": drafts, "final": receipt["receipt_hash"]})
                return outcome
            drafts.append(receipt["receipt_hash"])
            history.append(f"- Attempt {round_number + 1} (receipt {receipt['receipt_hash']}): {feedback}")
            if round_number == limit:
                _freeze(self.root, path, {"version": 1, "plan": plan_digest(self.root),
                                          "role": role, "drafts": drafts, "final": None})
                raise AMKLTargetSubmissionMissing(f"{role} exhausted {limit} formal revisions: {feedback}")
            runtime.ledger.assert_new_inference_permitted()
            if runtime.ledger.status(read_only=True)["open_reservations"]:
                raise BudgetStateError("formal revision requires settled reservations")
            prior_section = ""
            if len(history) > 1:
                prior_section = (
                    "\n# Prior formal rejection diagnostics\n"
                    "Do not repeat the failure modes already rejected in earlier attempts:\n"
                    + "\n".join(history[:-1]) + "\n"
                )
            prompt = (request.prompt + f"\n\n# Formal revision {round_number + 1}\n"
                      f"Previous receipt: {receipt['receipt_hash']}. {feedback}\n"
                      + prior_section +
                      "Return a fresh, complete proposal with all required fields, including "
                      "requested_validations, and a proof term in lean_proofs for the assigned goal. "
                      "Use only the pinned grammar (`verifier_rules` is a closed allowlist: `rw` works "
                      "on the goal including `←`, while `rw ... at ...`, `calc`, `simpa`, `induction`, "
                      "`cases`, and `match` are rejected). Prefer explicit theorem and eliminator "
                      "applications when a tactic is unavailable. Try a materially different proof approach.\n")
            revised = replace(request, prompt=prompt,
                              prompt_hash=prompt_digest(prompt, request.system_prompt),
                              estimate_tokens=max(request.estimate_tokens, (len(prompt.encode()) + 3) // 4))
            outcome = runtime.execute(revised, live=live, allow_test_doubles=allow_test_doubles)

    def _replace_producer(self, runtime, state, plan, request, initial, *, live, allow_test_doubles, helpers):
        """Review one bounded batch before selecting a replacement for a rejected proposal."""
        from ..inference import prompt_digest
        from .timing import plan_digest

        role = request.role_id

        def review(outcome):
            self._guard()
            receipt = outcome["receipt"]
            if receipt is None:
                raise AMKLError("formal replacement requires an accepted inference receipt")
            document = runtime.store.output_for_receipt(receipt)["document"]
            with self.phase("verification"):
                feedback, matching = self._formal_feedback(
                    plan, state, role, document, helpers=helpers, reject_entire_proposal=True,
                )
            return receipt, feedback, matching

        def accept(outcome, receipt, matching):
            if matching is None:
                raise IntegrityError(f"{role} lacks its assigned certification")
            helpers[role] = {**matching, "output_sha256": receipt["output_sha256"]}
            return outcome

        initial_receipt, feedback, matching = review(initial)
        if feedback is None:
            return accept(initial, initial_receipt, matching)

        balance = runtime.ledger.status(read_only=True)["balance"]
        remaining = balance.get("max_calls")
        if remaining is not None and remaining < FORMAL_REPLACEMENT_COUNT:
            raise BudgetStateError("formal replacement batch requires three available calls")
        proposals = [initial_receipt["receipt_hash"]]
        diagnostics = [feedback]
        selected = None
        for index, strategy in enumerate(_REPLACEMENT_STRATEGIES, 1):
            self._guard()
            runtime.ledger.assert_new_inference_permitted()
            if runtime.ledger.status(read_only=True)["open_reservations"]:
                raise BudgetStateError("formal replacement requires settled reservations")
            prompt = (
                request.prompt + f"\n\n# Fresh formal proposal {index} of {FORMAL_REPLACEMENT_COUNT}\n"
                "Replace the discarded proposal with an independent, complete scientific proposal. "
                "Keep the exact assigned statement, claim, and required helper dependencies. "
                "Return one complete proof term in lean_proofs and follow the output schema and "
                "the closed verifier_rules grammar. " + strategy +
                "\nAvoid these known rejection modes:\n- " + "\n- ".join(dict.fromkeys(diagnostics))
            )
            revised = replace(request, prompt=prompt, prompt_hash=prompt_digest(prompt, request.system_prompt),
                              estimate_tokens=max(request.estimate_tokens, (len(prompt.encode()) + 3) // 4))
            outcome = runtime.execute(revised, live=live, allow_test_doubles=allow_test_doubles)
            receipt, feedback, matching = review(outcome)
            proposals.append(receipt["receipt_hash"])
            if feedback is not None:
                diagnostics.append(feedback)
            elif selected is None:
                selected = outcome, receipt, matching

        _freeze(self.root, _location(self.root, self.run, self.cycle, f"revisions-{role}.json"), {
            "version": 2, "plan": plan_digest(self.root), "role": role, "proposals": proposals,
            "final": selected[1]["receipt_hash"] if selected is not None else None,
        })
        if selected is None:
            raise AMKLTargetSubmissionMissing(
                f"{role} exhausted three replacement proposals: {diagnostics[-1]}")
        return accept(*selected)

    async def dispatch(self, orchestrator, controller, runtime, *, live: bool,
                       allow_test_doubles: bool = False, require_target_submission: bool = False,
                       formal_revisions: int = 0, formal_cooperation: bool = False):
        """Run the existing routed M6 admission with the producer/reviewer dependency."""
        from ..math_attestation import load_policy
        from ..inference import InferenceSchemaRejected
        from ..execution import WorkerPrerequisiteDiscarded
        from ..technical_review import freeze_requests

        if runtime.ledger is not self.ledger:
            raise AMKLError("Lean and inference must share the same budget ledger")
        if formal_revisions == FORMAL_REPLACEMENT_COUNT and not formal_cooperation:
            raise AMKLError("formal replacement batches require verified cooperation")
        if any(controller.policy.layer(role) != "routed" for role in _FORMAL_DEPARTMENT_ORDER):
            raise AMKLError("operational AMKL requires routed departments")
        with self.phase("planning"):
            state = await orchestrator.run_cycle(run_id=self.run, cycle_id=self.cycle,
                                                 allow_test_doubles=allow_test_doubles)
        if state["paused"]:
            raise BudgetStateError("M5 paused the AMKL cycle")
        orchestrator.begin_worker_phase(self.run)
        state = await orchestrator.status(self.run)
        formal_plan = cycle_binding(self.root, self.run, self.cycle, activation_sha256=state["activation_hash"])
        champion = self.root / "versions" / "champion" / formal_plan["champion"]
        helpers = {} if formal_cooperation else None
        certified_appendix = (load_policy(self.root) or {}).get("certified_appendix", False)

        context_only = getattr(getattr(runtime, "registry", None), "context_only", False)

        def refine_producer(current, request, outcome):
            if context_only:
                receipt = outcome["receipt"]
                document = runtime.store.output_for_receipt(receipt)["document"]
                with self.phase("verification"):
                    feedback, matching = self._formal_feedback(
                        formal_plan, current, request.role_id, document, helpers=helpers or {})
                if feedback is not None:
                    if outcome["reconciled"]["status"] != "RECONCILED":
                        raise BudgetStateError("formal proposal has unresolved consumption")
                    raise InferenceSchemaRejected(
                        "submitted proof failed formal verification", call_id=receipt["call_id"],
                        receipt_id=receipt["receipt_id"], response_hash=receipt["response_hash"])
                if helpers is not None:
                    helpers[request.role_id] = {**matching, "output_sha256": receipt["output_sha256"]}
                return outcome
            return self._refine_producer(runtime, current, formal_plan, request, outcome,
                                         formal_revisions, live=live, allow_test_doubles=allow_test_doubles,
                                         helpers=helpers)

        def producer_context(current, role):
            from .proof_support import load_proof_support

            appendix_context = ""
            if certified_appendix:
                assigned = [{"claim": item["claim"], "statement": item["statement"]}
                            for item in formal_plan["targets"] if item["worker"] == role]
                appendix_context = (
                    "# Certified appendix\n"
                    "Keep the original claim and proof distinct from new contributions. "
                    "Use descriptive Lean declaration names under AMKL without role IDs or version labels. "
                    "The appendix is generated from certified proof terms.\n\n"
                    "# Exact Lean assignment for this role\n"
                    "The claim identifies the source. In lean_proofs, use the assigned statement below, "
                    "which may differ from the statement in the source manuscript.\n"
                    + canonical(assigned).decode("utf-8") + "\n\n")
                if role in {"W32", "W33"}:
                    scope = (
                        "Explain how the generalization extends the original hypotheses." if role == "W32"
                        else "Explain the application or boundary case made possible by the assigned result."
                    )
                    return appendix_context + (
                        "Submit a complete Lean proof candidate for your exact assigned statement in "
                        "lean_proofs. The local Lean verifier checks it after your response. "
                        "An untested but complete proof term is a candidate for checking, and a plan "
                        "in scope alone cannot be checked. Use only the closed allowlist in "
                        "verifier_rules (`rw` rewrites the goal only, including `←`; `rw ... at ...`, "
                        "`calc`, `simpa`, `induction`, `cases`, and `match` are rejected; avoid looping "
                        "`simp only` rewrites). Try a direct application of available Lean core theorems "
                        "before reconstructing a proof from witnesses. " + scope
                    )

            if role == "W32":
                support = load_proof_support(self.root, role)
                if support is not None:
                    return ("# Checked local steps for the W32 enumeration\n"
                            f"Frozen support SHA-256: {identity(support)}.\n"
                            "The coordinate bounds are already checked as amklBounds. The finite list, "
                            "filter, no-duplicate and coverage proof are checked as amklEnumerate, "
                            "which takes that bound and yields your assigned enumeration. Submit the "
                            "registered W32 statement with proof `by exact amklEnumerate amklBounds`. "
                            "These are local bindings supplied during composition. Leave dependencies empty "
                            "and use the authorized claim and locator. Do not submit the bounds alone.")
                return ("Prove your assigned statement in the AMKL view. Explain how the "
                        "generalization relates to the manuscript and where its hypotheses apply.")
            if role == "W33":
                support = load_proof_support(self.root, role)
                if support is not None:
                    return ("# Checked local steps for the W33 maximum\n"
                            f"Frozen support SHA-256: {identity(support)}.\n"
                            "The local term amklMaximum proves a maximum is attained in any nonempty list. "
                            "The local term amklTies proves the filter at that value lists exactly all ties "
                            "without duplicates. Submit the complete registered W33 statement using this term.\n"
                            "```lean\nby\n  intro L score hL hne\n"
                            "  exact Exists.elim (amklMaximum L score hne) (fun m hm =>\n"
                            "    ⟨m, hm.1, hm.2, amklTies L score m hL⟩)\n```\n"
                            "Put only the Lean term in proof. Leave dependencies empty because the two "
                            "bindings are inserted locally. Use the authorized claim and locator.")
                return ("Prove your assigned statement in the AMKL view. Explain the application "
                        "or boundary case established by the proof.")
            rows = []
            for helper in ("W32", "W33"):
                certified = helpers.get(helper)
                envelope = current["receipts"].get(helper)
                if certified is None or envelope is None or envelope["sha256"] != certified["output_sha256"]:
                    if context_only:
                        raise WorkerPrerequisiteDiscarded(f"W31 requires a verified delivery from {helper}")
                    raise AMKLTargetSubmissionMissing(f"W31 requires a verified delivery from {helper}")
                rows.append({"role": helper, "lemma_id": certified["lemma"],
                             "name": certified["core"]["name"], "statement": certified["core"]["statement"],
                             "output_sha256": certified["output_sha256"],
                             "formal_receipt_sha256": certified["formal_receipt_sha256"]})
            if rows[0]["name"] == rows[1]["name"]:
                raise AMKLTargetSubmissionMissing("the two verified helpers need distinct Lean declaration names")
            path = _location(self.root, self.run, self.cycle, "producer-assistance.json")
            _freeze(self.root, path, {"version": 1, "plan": identity(formal_plan), "helpers": rows})
            projection = [{key: row[key] for key in ("role", "lemma_id", "name", "statement")} for row in rows]
            if certified_appendix:
                return appendix_context + (
                    "# Lean-verified dependencies\n"
                    "Use both theorem names in the proof of your assigned statement and declare both "
                    "lemma IDs in dependencies. Summarize what the composition adds to the manuscript. "
                    "The pinned grammar accepts `rw` on the goal, including backward rewrites `←`. "
                    "It rejects `rw ... at ...`, `simpa`, and `calc`. To apply an equality without "
                    "rewriting a hypothesis, rewrite the goal to match the type of an explicit "
                    "application of the other theorem and specify explicit arguments to each rewrite. "
                    "The JSON below is proof data.\n" + canonical(projection).decode("utf-8"))
            support = load_proof_support(self.root, role)
            if support is not None:
                compose = f"amklAssemble {rows[0]['name']} {rows[1]['name']} amklNonempty"
                material = "manuscript" in support
                term = f"⟨{compose}, amklExplicit⟩" if material else compose
                result = ("Pair this result with amklExplicit, which proves the concrete table, "
                          "maximum and equality. Use the declaration name AMKL.P2520Solution. "
                          "Return no_op for file edits. The runtime attaches the frozen manuscript.\n"
                          if material else "")
                return ("# Lean-verified dependencies\n"
                        "Declare both lemma IDs from the JSON below in dependencies.\n"
                        + canonical(projection).decode("utf-8")
                        + "\n\n# Checked local steps for the W31 composition\n"
                        f"Frozen support SHA-256: {identity(support)}.\n"
                        "The local term amklNonempty builds a member of the classified list. "
                        "The local term amklAssemble applies W33 to the nonempty list from W32 "
                        "and yields the full registered W31 statement. Use the registered W31 statement "
                        "verbatim and the authorized claim and locator. "
                        + result +
                        ("Use a distinct name under AMKL. " if not material else "") +
                        "Put only the following exact Lean term in proof. The local bindings are "
                        "inserted during composition.\n```lean\n"
                        f"by exact {term}\n"
                        "```")
            return ("# Lean-verified dependencies\nUse both supplied theorem names in your proof term and declare "
                    "both lemma IDs in dependencies. Prove the registered statement and describe "
                    "how each dependency contributes. The JSON below is proof data.\n"
                    + canonical(projection).decode("utf-8"))

        def no_review(role, task):
            """Scope reviewers are dispatched only when there is something to review."""
            if role not in _REVIEWERS:
                return None
            current = orchestrator._state(self.run)
            plan = cycle_binding(self.root, self.run, self.cycle,
                                 activation_sha256=current["activation_hash"])
            view = _read(_location(self.root, self.run, self.cycle, role + ".json"), sealed=True)
            if technical_view["requests"] or _producer_material(orchestrator, current, plan):
                return None
            return no_review_proposal(role, self.cycle, task["base_hash"], task["prompt_version"],
                                      view["claims"])

        for department in _FORMAL_DEPARTMENT_ORDER:
            self._guard()
            if state["activation"][department] != "FREEZE":
                manager = orchestrator.adapter.department_adapter(state["children"][department])
                cooperative = department == "S30" and formal_cooperation
                worker_order = ("W32", "W33", "W31") if cooperative else None
                if department == "S20":
                    worker_order = ("W23",)
                with self.phase("generation"):
                    state = await controller.execute_routed_department(
                        orchestrator, self.run, department, manager, runtime, live=live,
                        allow_test_doubles=allow_test_doubles, consolidate=False,
                        refine_output=(refine_producer if department == "S30" and (
                            formal_revisions or (context_only and formal_plan.get("targets"))) else None),
                        worker_order=worker_order,
                        extra_context=producer_context if cooperative else None,
                    )
            if department == "S30" and require_target_submission:
                with self.phase("verification"):
                    self._check_target_submissions(orchestrator, state)
        with self.phase("review"):
            technical_view = freeze_requests(orchestrator, state, champion)
            if state["activation"]["S20"] != "FREEZE":
                manager = orchestrator.adapter.department_adapter(state["children"]["S20"])
                state = await controller.execute_routed_department(
                    orchestrator, self.run, "S20", manager, runtime, live=live,
                    allow_test_doubles=allow_test_doubles, consolidate=False,
                    local_output=no_review, worker_order=_REVIEWERS,
                )
            state = await controller.close_routed_departments(
                orchestrator, self.run, champion, guard=self._guard)
        with self.phase("verification"):
            publication = self.publish(orchestrator)
        if helpers is not None and not context_only:
            admitted = set(publication["admitted"])
            excluded = [role for role in _PRODUCERS if helpers.get(role, {}).get("lemma") not in admitted]
            if excluded:
                path = _location(self.root, self.run, self.cycle, "publication.json")
                raise AMKLCooperationRejected(
                    "required cooperative proof not admitted after scope review and Lean verification: "
                    + ", ".join(excluded) + f"; see {path.relative_to(self.root).as_posix()}"
                )
        return state, publication

    def publish(self, orchestrator):
        with self._cycle_lock():
            return self._publish(orchestrator)

    def _publish(self, orchestrator):
        self._guard()
        state = orchestrator._state(self.run)
        if set(state["receipts"]) & {"S30", "S20"} != {"S30", "S20"}:
            raise AMKLError("formal branch requires frozen producer and scope department packets")
        plan = cycle_binding(self.root, self.run, self.cycle,
                             activation_sha256=state["activation_hash"])
        if (state["cycle_id"] != self.cycle or state["base_hash"] != plan["base_hash"]
                or state["amkl_plan_sha256"] != identity(plan)):
            raise AMKLError("formal dispatch is outside the admitted M6 cycle")
        path = _location(self.root, self.run, self.cycle, "publication.json")
        if path.exists() or path.is_symlink():
            return _read(path, sealed=True)
        materials = _producer_material(orchestrator, state, plan)
        reviewed = cycle_reviews(orchestrator, state, plan)
        candidates = [bind_extract(
            orchestrator, run_id=self.run, cycle_id=self.cycle, base_root=plan["input_root"],
            environment=plan["environment"], extract=extract, review=review,
        ) for extract, review in reviewed]
        authority = {"run": self.run, "cycle": self.cycle, "plan": identity(plan)}
        wall_seconds = min(3600, len(candidates) * (self.settings.timeout + 5))
        request = {
            "version": 1, "base": plan["input_root"], "environment": self.settings.environment,
            "items": sorted(identity(candidate.document(self.settings.environment)) for candidate in candidates),
            "authority": authority, "wall_seconds": wall_seconds,
            "retain": self.settings.mode.library,
        }

        def guard_published_root():
            self._guard()
            if not self.settings.mode.library:
                return
            active = self.library.active_root()
            if active == plan["input_root"]:
                return
            history = self.library.history(active)
            if not candidates or not history or history[-1][1]["attempt"] != identity(request):
                raise IntegrityError("AMKL root changed outside the authorized cycle publication")

        check = self.library.admit(
            base=plan["input_root"], candidates=candidates,
            authority=authority, wall_seconds=wall_seconds,
            guard=guard_published_root, retain=self.settings.mode.library,
        ) if candidates else None
        payload = {
            "version": 1, "run": self.run, "cycle": self.cycle, "plan": identity(plan),
            "input_root": plan["input_root"], "publication_root": check["root"] if check else None,
            "admitted": check["accepted"] if check else [], "receipts": check["receipts"] if check else [],
            "extracts": sorted(identity(extract) for _, extract in materials),
            "unreviewed": sorted(set(identity(extract) for _, extract in materials)
                                 - {identity(extract) for extract, _ in reviewed}),
            "library": self.library.directory.as_posix(),
        }
        if plan["version"] >= 4 and self.settings.mode.library:
            items = {}
            for receipt in payload["receipts"]:
                entry = self.library._get("receipts", receipt)
                extract = self.library._get("submissions", entry["submission"])["origin"]["extract"]
                items[extract] = (receipt, entry["status"])
            payload["investigations"] = [
                self._investigation(plan["input_root"], extract["statement"], extract["proof"], origin, outcome)
                for extract, origin, outcome in _attempt_notes(materials, items)
            ]
        guard_published_root()
        if self.ledger.status(read_only=True)["open_reservations"]:
            raise BudgetStateError("AMKL publication requires all budget reservations to be settled")
        _freeze(self.root, path, payload)
        return payload


def locally_skipped_review(root: Path, run: str, cycle: int, proposal: Mapping[str, Any]) -> bool:
    """Recompute that a reviewer receipt is the local no-object outcome, for M13."""
    from ..gates import manuscript_review_enabled
    from ..technical_review import empty_review_proposal, request_view

    role = proposal.get("role_id")
    if role in _REVIEWERS and manuscript_review_enabled(root):
        view = request_view(root, run, cycle)
        return (view is not None and view["requests"] == [] and proposal == empty_review_proposal(
            role, cycle, proposal["base_hash"], proposal["prompt_version"]))
    path = _location(root, run, cycle, role + ".json") if role in _REVIEWERS else None
    if path is None or not path.exists():
        return False
    view = _read(path, sealed=True)
    return view.get("extracts") == [] and proposal == no_review_proposal(
        role, cycle, proposal.get("base_hash"), proposal.get("prompt_version"), view.get("claims", ()))


def read_publication(root: Path, run: str, cycle: int) -> dict[str, Any] | None:
    plan = cycle_binding(root, run, cycle)
    if plan is None:
        return None
    path = _location(root, run, cycle, "publication.json")
    result = _read(path, sealed=True)
    if result["plan"] != identity(plan) or result["run"] != run or result["cycle"] != cycle:
        raise IntegrityError("AMKL publication lost its M6 plan binding")
    return result


def _audit_targets(settings, plan, claims, views, formal_receipts):
    if plan["version"] == 1:
        return None
    targets = plan["targets"]
    if not isinstance(targets, list) or len(targets) != len(settings.targets):
        raise IntegrityError("AMKL target list differs from configured targets")
    source_claims = set()
    for configured, target in zip(settings.targets, targets, strict=True):
        if (set(target) != {"worker", "claim", "statement", "type_sha256"}
                or target["worker"] != configured["worker"]
                or target["statement"] != configured["statement"]
                or target["claim"] not in claims
                or claims[target["claim"]]["source_hash"] != plan["base_hash"]):
            raise IntegrityError("AMKL target scope differs from its policy and base")
        if configured["claim"] == "$source":
            source_claims.add(target["claim"])
        elif target["claim"] != configured["claim"]:
            raise IntegrityError("AMKL target claim differs from policy")
        require_hash(target["type_sha256"])
    if len(source_claims) > 1 or any(view["targets"] != [target for target in targets if target["worker"] == role]
                                   for role, view in views.items()):
        raise IntegrityError("AMKL target assignments differ from frozen views")
    if targets:
        commands = [LeanVerifier._command("amkl_inspect", f"AMKL.Inspect{i}", target["statement"])
                    for i, target in enumerate(targets)]
        inspections = [item for item in formal_receipts if item["cycle_id"] == plan["cycle"]
                       and item["outcome"] == "verified" and item["request"]["purpose"] == "inspect"
                       and item["request"]["environment"] == settings.environment
                       and item["request"]["input_sha256"] == identity(commands)]
        if (len(inspections) != 1 or [item["type_sha256"] for item in inspections[0]["results"]]
                != [target["type_sha256"] for target in targets]):
            raise IntegrityError("AMKL configured targets lack reconciled type evidence")
    return [{**target, "certificates": []} for target in targets]


def verify_publication(root: Path, run: str, cycle: int, *, plan_sha256: str,
                       publication_sha256: str, formal_items: list[Mapping[str, Any]]) -> tuple[dict, list | None]:
    from ..claim_revalidation import require_promoted_claims
    from ..orchestrator import Orchestrator

    settings = RunSettings.from_project(root)
    plan = cycle_binding(root, run, cycle)
    publication = read_publication(root, run, cycle)
    if (settings is None or plan is None or publication is None
            or identity(plan) != plan_sha256 or identity(publication) != publication_sha256):
        raise IntegrityError("durable AMKL cycle commitments differ")
    if publication["input_root"] != plan["input_root"]:
        raise IntegrityError("AMKL publication uses a different initial view")
    cell = settings.experiment
    if cell is not None and (root.name != cell.attempt_id(cell.problem) or not 0 <= cycle < cell.cycles):
        raise IntegrityError("AMKL publication differs from the experiment cell")
    if settings.mode.library:
        transfer = settings.transfer
        initial_root = None
        if transfer is not None and cycle == 0:
            transfer.verified_library(root, settings)
            initial_root = transfer.root
        if transfer is not None and cycle and settings.experiment is None:
            raise IntegrityError("unscoped AMKL transfer cannot use later cycles")
        prior = cycle_binding(root, run, cycle - 1) if cycle else None
        previous = read_publication(root, run, cycle - 1) if cycle else None
        expected_root = (previous["publication_root"] or prior["input_root"]) if previous else initial_root
        if plan["input_root"] != expected_root:
            raise IntegrityError("AMKL view is not the preceding audited publication")
    if set(plan["views"]) != set(_PRODUCERS):
        raise IntegrityError("AMKL cycle is missing producer views")
    views = {role: _read(_location(root, run, cycle, role + ".json"), sealed=True) for role in _PRODUCERS}
    if {role: identity(view) for role, view in views.items()} != plan["views"]:
        raise IntegrityError("audited AMKL producer view differs")
    library = Library(root, library_id(run, settings), settings.verifier())
    if settings.transfer is not None and settings.transfer.root is not None:
        if settings.transfer.root not in {key for key, _ in library.history(library.active_root())}:
            raise IntegrityError("AMKL transfer seed was not installed")
        library.view(settings.transfer.root)
    if library.directory.as_posix() != publication["library"]:
        raise IntegrityError("AMKL cycle names a different library")
    if not settings.mode.library and (plan["input_root"] is not None or publication["admitted"]):
        raise IntegrityError("baseline exposed or retained a library")
    if not settings.mode.adaptive and plan["adaptive"]:
        raise IntegrityError("non-adaptive condition changed activation")
    formal_receipts = [read_receipt(root, run, item["receipt_id"]) for item in formal_items
                       if item["cycle_id"] <= cycle and item["status"] == "RECONCILED"]
    targets = _audit_targets(settings, plan, Blackboard(root).claims(run), views, formal_receipts)
    require_promoted_claims(root, run, cycle, plan["champion"], {
        item["claim"] for item in targets or ()
    })
    if settings.mode.adaptive:
        routes = [read_reduction(library, reduction_id) for reduction_id in plan["reductions"]]
        modern = plan["version"] >= 4
        if modern:
            source = plan["source_claim"]
            expected = [replace(item, claim=source) if item.claim == "$source" else item
                        for item in settings.reductions]
            claims = Blackboard(root).claims(run)
            if ([route.reduction for route in routes] != expected
                    or any(item.claim not in claims or claims[item.claim]["source_hash"] != plan["base_hash"]
                           for item in expected)
                    or any(target["claim"] != source for configured, target in
                           zip(settings.targets, plan["targets"], strict=True) if configured["claim"] == "$source")
                    or plan["coverage"] != (cycle % 2 == 1)):
                raise IntegrityError("AMKL reduction scope or coverage differs from policy")
            require_promoted_claims(root, run, cycle, plan["champion"], {item.claim for item in expected})
        for reduction_id, route in zip(plan["reductions"], routes, strict=True):
            origin = library._get("reductions", reduction_id)["origin"]
            recorded_cycle = origin.get("cycle") if modern else 0
            if modern and (origin.get("run") != run or type(recorded_cycle) is not int
                           or not 0 <= recorded_cycle <= cycle):
                raise IntegrityError("AMKL reduction was checked outside the run and cycle")
            reduction = route.reduction
            condition = library.verifier._command(
                "amkl_verify", "AMKL.Conditional", reduction.conditional_type(),
                reduction.conditional_proof)
            inspect = [
                library.verifier._command("amkl_inspect", f"AMKL.Inspect{index}", statement)
                for index, statement in enumerate((*reduction.premises, reduction.goal))
            ]
            condition_receipts = [item for item in formal_receipts if item["cycle_id"] == recorded_cycle
                                  and item["outcome"] == "verified"
                                  and item["request"]["environment"] == settings.environment
                                  and item["request"]["input_sha256"] == identity([condition])]
            type_receipts = [item for item in formal_receipts if item["cycle_id"] == recorded_cycle
                             and item["outcome"] == "verified"
                             and item["request"]["environment"] == settings.environment
                             and item["request"]["input_sha256"] == identity(inspect)]
            if (len(condition_receipts) != 1 or len(type_receipts) != 1
                    or condition_receipts[0]["request"]["purpose"] != "verify"
                    or type_receipts[0]["request"]["purpose"] != "inspect"
                    or condition_receipts[0]["results"][0]["type_sha256"] != route.type_sha256
                    or tuple(item["type_sha256"] for item in type_receipts[0]["results"][:-1])
                    != route.premise_keys):
                raise IntegrityError("AMKL reduction is missing its checked formal evidence")
        prior = cycle_binding(root, run, cycle - 1) if cycle else None
        probe, coverage = None, False
        if modern:
            pinned = library.view(plan["input_root"])
            probes = plan["application_probes"]
            coverage = plan["coverage"]
            if not isinstance(probes, dict) or len(probes) > _APPLICATION_LIMIT:
                raise IntegrityError("AMKL explored beyond its application limit")
            used = set()
            operations = {item["request"]["input_sha256"]: item for item in formal_receipts
                          if item["cycle_id"] == cycle and item["request"]["purpose"] == "verify"}

            def probe(goal, term, lemma, type_key):
                digest = _application_command(library, pinned, goal, term, lemma)
                if digest not in probes:
                    return False
                formal = operations.get(digest)
                if (formal is None or formal["request"]["environment"] != settings.environment
                        or _application_outcome(formal, pinned, lemma, type_key) != probes[digest]):
                    raise IntegrityError("AMKL premise application lacks reconciled kernel evidence")
                used.add(digest)
                return probes[digest] == "verified"

        impact_events = impacted(library, plan["input_root"],
                                 since=prior["input_root"] if prior else None, routes=routes,
                                 coverage=coverage, probe=probe)
        if modern and (used != probes.keys() or impact_events != plan["premise_events"]):
            raise IntegrityError("AMKL impact events differ from the planned search")
        by_route = {event["route"]: event for event in impact_events}
        workers, families, periodic = set(), set(), 0
        active = {entry["role_id"] for entry in plan["activation_map"]["roles"]
                  if entry["mode"] != "FREEZE"}
        for decision in plan["adaptive"]:
            expected = by_route.get(decision["route"])
            reason = "periodic_coverage" if decision.get("periodic") else "all_checked_premises_available"
            if (expected is None or expected["pending"]
                    or any(decision.get(key) != value for key, value in expected.items())
                    or decision.get("reason") != reason):
                raise IntegrityError("AMKL adaptive activation differs from certified impact")
            if modern:
                worker, family = decision["worker"], decision["family"]
                periodic += int(decision["periodic"])
                if (worker not in active or worker in workers or family in families or periodic > 1
                        or decision["reserved_estimate_seconds"] < decision["estimate_seconds"]):
                    raise IntegrityError("AMKL assignment exceeds its plan constraints")
                workers.add(worker)
                families.add(family)
        if modern:
            if sum(item["reserved_estimate_seconds"] for item in plan["adaptive"]) > plan["planning_surplus_seconds"]:
                raise IntegrityError("AMKL agenda exceeds the planning surplus")
            by_id = {route.route_id: route for route in routes}
            for role, view in views.items():
                if view["ready_reductions"] != [
                        _assigned_route(library, pinned, by_id[item["route"]], item)
                        for item in plan["adaptive"] if item["worker"] == role]:
                    raise IntegrityError("AMKL producer work differs from its adaptive decision")
            for key in plan["investigations"]:
                note = library._get("investigations", key)
                if (note["root"] != pinned.root or note["origin"]["run"] != run
                        or note["origin"]["cycle"] != cycle):
                    raise IntegrityError("AMKL exploration memory differs from its cycle")
    orchestrator = Orchestrator(root)
    state = orchestrator._state(run)
    historic = {**state, "cycle_id": cycle, "base_hash": plan["base_hash"],
                "children": state["children_by_cycle"][str(cycle)],
                "receipts": state["receipts_by_cycle"][str(cycle)]}
    m6_plan, = [event["payload"] for event in orchestrator._events(run)
                if event["event_type"] == "PLAN" and event["payload"]["cycle_id"] == cycle]
    if (m6_plan["activation_hash"] != plan["activation"]
            or m6_plan["amkl_plan_sha256"] != plan_sha256
            or m6_plan["base_hash"] != plan["base_hash"]):
        raise IntegrityError("M6 journal differs from the audited AMKL plan")
    reviewed = {identity(extract): review for extract, review in cycle_reviews(orchestrator, historic, plan)}
    materials = _producer_material(orchestrator, historic, plan)
    observed = sorted(identity(extract) for _, extract in materials)
    if publication["extracts"] != observed or publication["unreviewed"] != sorted(set(observed) - reviewed.keys()):
        raise IntegrityError("AMKL publication omitted or substituted frozen extracts")
    s20 = historic["receipts"]["S20"]
    packet = json.loads(orchestrator._frozen_receipt(run, s20))
    for review in reviewed.values():
        if "amkl:review:" + identity(review) not in packet["evidence_locators"]:
            raise IntegrityError("scope agreement is absent from the frozen S20 packet")
    if plan["version"] >= 4 and settings.mode.library:
        items = {}
        for receipt in publication["receipts"]:
            entry = library._get("receipts", receipt)
            extract = library._get("submissions", entry["submission"])["origin"]["extract"]
            items[extract] = (receipt, entry["status"])
        notes = [library._get("investigations", key) for key in publication["investigations"]]
        if notes != [{
                "version": 1, "environment": settings.environment, "root": plan["input_root"],
                "goal": extract["statement"], "strategy": extract["proof"][:4096], "outcome": outcome,
                "wall_seconds": 0, "origin": {"run": run, "cycle": cycle, **origin},
        } for extract, origin, outcome in _attempt_notes(materials, items)]:
            raise IntegrityError("AMKL investigation memory differs from frozen evidence")
    root_id = publication["publication_root"]
    if root_id is None:
        if publication["admitted"] or publication["receipts"] or reviewed:
            raise IntegrityError("AMKL receipt coverage differs from the published root")
        return publication, targets
    view = library.view(root_id)
    manifest = library.history(root_id)[-1][1]
    authorization = library._get("attempts", manifest["attempt"])["authority"]
    if (authorization != {"run": run, "cycle": cycle, "plan": plan_sha256}
            or manifest["base"] != plan["input_root"]
            or manifest["accepted"] != publication["admitted"]
            or manifest["receipts"] != publication["receipts"]
            or root_id not in {key for key, _ in library.history(library.active_root())}):
        raise IntegrityError("AMKL root and manuscript cycle disagree")
    available = {item["formal_receipt_sha256"]: item for item in formal_items
                 if item["cycle_id"] == cycle and item["status"] == "RECONCILED"}
    matched = set()
    for receipt_id in manifest["receipts"]:
        entry = library._get("receipts", receipt_id)
        submission = library._get("submissions", entry["submission"])
        extract_id = submission["origin"]["extract"]
        review = reviewed.get(extract_id)
        if (review is None or extract_id in matched or entry["lemma"] != review["lemma"]
                or submission["review"]["decision"] != identity(review)):
            raise IntegrityError("AMKL receipt has no unique admitted scope review")
        matched.add(extract_id)
        if entry["status"] != "certified":
            continue
        proof_result = entry["formal"]
        budget_item = available.get(proof_result["receipt_sha256"])
        if budget_item is None:
            raise IntegrityError("AMKL certification lacks a reconciled Lean operation")
        receipt = read_receipt(root, run, budget_item["receipt_id"])
        closure = library.ancestors(view.lemmas, submission["core"]["dependencies"])
        proofs = [library._proof(view.lemmas[key]) for key in closure] + [library._proof(submission)]
        commands = [library.verifier._command("amkl_verify", proof.name, proof.statement, proof.term)
                    for proof in proofs]
        result = {key: value for key, value in proof_result.items() if key != "receipt_sha256"}
        if (receipt["outcome"] != "verified" or receipt["request"]["purpose"] != "verify"
                or receipt["request"]["environment"] != settings.environment
                or receipt["request"]["input_sha256"] != identity(commands)
                or receipt["results"][-1] != result):
            raise IntegrityError("Lean proof receipt differs from the admitted proof")
        for target in targets or ():
            origin = submission["origin"]
            if (target["type_sha256"] == result["type_sha256"] and target["claim"] == origin["claim"]
                    and target["worker"] == origin["role"]):
                target["certificates"].append({"receipt": receipt_id, "lean": receipt["receipt_id"],
                                               "lemma": entry["lemma"], "dependencies": closure})
    if matched != reviewed.keys():
        raise IntegrityError("AMKL publication is missing a reviewed extract receipt")
    assistance = producer_assistance(root, run, cycle)
    if assistance is not None:
        if (set(assistance) != {"version", "plan", "helpers"} or assistance["version"] != 1
                or assistance["plan"] != plan_sha256
                or [row.get("role") for row in assistance["helpers"]] != ["W32", "W33"]):
            raise IntegrityError("formal handoff differs from its frozen cycle")
        helper_ids = set()
        for row in assistance["helpers"]:
            role, lemma = row["role"], row["lemma_id"]
            record = view.lemmas.get(lemma)
            if (record is None or record["core"]["name"] != row["name"]
                    or record["core"]["statement"] != row["statement"]
                    or historic["receipts"][role]["sha256"] != row["output_sha256"]):
                raise IntegrityError("formal handoff differs from admitted helper")
            if not any(certificate["lemma"] == lemma
                       and read_receipt(root, run, certificate["lean"])["sha256"] == row["formal_receipt_sha256"]
                       for target in targets if target["worker"] == role for certificate in target["certificates"]):
                raise IntegrityError("formal handoff lacks a matching Lean certificate")
            helper_ids.add(lemma)
        if len(helper_ids) != 2 or not any(helper_ids <= set(certificate["dependencies"])
                                           for target in targets if target["worker"] == "W31"
                                           for certificate in target["certificates"]):
            raise IntegrityError("W31 certificate does not depend on both verified helpers")
    return publication, targets
