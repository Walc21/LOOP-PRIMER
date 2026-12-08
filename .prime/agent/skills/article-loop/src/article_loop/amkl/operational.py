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
from typing import Any, Callable, Mapping

from ..activation import ActivationPlanner
from ..blackboard import Blackboard, Impact
from ..budget import BudgetLedger, BudgetStateError
from ..ingestion import _directory_hash
from ..state_machine import State
from ..store import DurableStore, IntegrityError
from ..synthesis import _contained, tree_hash
from .evidence import EXTRACT_PREFIX, SCOPE_PREFIX, bind_extract, make_review, producer_extracts, scope_decisions
from .formal_execution import FormalExecution
from .formal_receipts import read_receipt
from .library import Library, View
from .search import Mode, Reduction, impacted, plan_cycle, read_reduction, record_reduction, retrieve
from .transfer import TransferSeed
from .verification import AMKLError, LeanVerifier, canonical, identity, require_hash


_PRODUCERS = ("W31", "W32", "W33")
_REVIEWERS = ("W21", "W22")
_RUN_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
_LIMIT = 524288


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
    fingerprint: str

    @classmethod
    def from_document(cls, value: Mapping[str, Any]) -> RunSettings:
        required = {"version", "mode", "lean_toolchain", "environment_sha256", "timeout_seconds",
                    "imports", "import_roots", "targets", "reductions"}
        if set(value) - {"source_claim", "transfer"} != required or value["version"] != 1:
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
            reductions.append(Reduction(**{**item, "premises": tuple(item["premises"])}))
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
        return cls(mode, Path(value["lean_toolchain"]), value["environment_sha256"],
                   value["timeout_seconds"], tuple(value["imports"]),
                   tuple(Path(root) for root in value["import_roots"]), tuple(targets),
                   tuple(reductions), source_claim, transfer, identity(value))

    @classmethod
    def from_project(cls, root: Path) -> RunSettings | None:
        path = _contained(root, "config/amkl.json")
        if not path.exists() and not path.is_symlink():
            return None
        return cls.from_document(_read(path))

    def verifier(self) -> LeanVerifier:
        result = LeanVerifier(self.toolchain, imports=self.imports, import_roots=self.import_roots,
                              timeout=self.timeout)
        if result.context_id != self.environment:
            raise AMKLError("configured Lean environment differs from its verified fingerprint")
        return result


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
    if (plan.get("version") not in (1, 2, 3)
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


def _producer_material(orchestrator, state, plan):
    material = []
    for role in _PRODUCERS:
        if role not in state["receipts"]:
            continue
        proposal = json.loads(orchestrator._frozen_receipt(state["run_id"], state["receipts"][role]))
        for extract in producer_extracts(proposal, state, plan["input_root"], plan["environment"]):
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
        attestations.append((scope_decisions(proposal), proposal["affected_claims"]))
    result = []
    for _, extract in _producer_material(orchestrator, state, plan):
        key = identity(extract)
        first, second = [values.get(key) if extract["claim"] in claims else None
                         for values, claims in attestations]
        if type(first) is bool and first is second:
            result.append((extract, make_review(extract, first)))
    return result


def task_view(orchestrator, state, role, plan):
    root, run, cycle = orchestrator.root, state["run_id"], state["cycle_id"]
    if role in _PRODUCERS:
        path = _location(root, run, cycle, role + ".json")
        document = _read(path, sealed=True)
        digest = identity(document)
        if digest != plan["views"][role]:
            raise IntegrityError("AMKL producer view differs from the cycle plan")
    elif role in _REVIEWERS:
        if any(state["activation"][worker] != "FREEZE" and worker not in state["receipts"]
               for worker in _PRODUCERS):
            raise AMKLError("scope review must follow the frozen producer proposals")
        path = _location(root, run, cycle, role + ".json")
        document = {
            "purpose": "Review statement-to-source correspondence and hypotheses independently.",
            "format": SCOPE_PREFIX + '{"extract":"<id>","approved":true}',
            "instructions": "Use evidence_locators for the encoded scope decision. "
                            "Include the same claim in affected_claims. Approve only exact scope.",
            "extracts": [{"id": identity(extract), **extract}
                         for _, extract in _producer_material(orchestrator, state, plan)],
        }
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


class OperationalAMKL:
    """Canonical AMKL coordinator for the normal M5/M6/M7 entry points."""

    def __init__(self, ledger: BudgetLedger, settings: RunSettings, cycle_id: int,
                 guard: Callable[[], None], *, phase=nullcontext):
        self.ledger, self.settings, self.cycle = ledger, settings, cycle_id
        self.root, self.run, self.guard = ledger.root, ledger.run_id, guard
        self.phase = phase
        loaded = RunSettings.from_project(self.root)
        if loaded is None or loaded.fingerprint != settings.fingerprint:
            raise AMKLError("AMKL settings differ from the execution root")
        if settings.transfer is not None and cycle_id != 0:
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
                    or canonical_state["state"] == State.CYCLE_COMPLETE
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
        needs_source = any(item["claim"] == "$source" for item in self.settings.targets) or any(
            item.claim == "$source" for item in self.settings.reductions)
        if needs_source and len(source_claims) != 1:
            raise AMKLError("the configured source selector requires exactly one input claim")
        targets = tuple({**item, "claim": source_claims[0] if item["claim"] == "$source" else item["claim"]}
                        for item in self.settings.targets)
        reductions = tuple(replace(item, claim=source_claims[0]) if item.claim == "$source" else item
                           for item in self.settings.reductions)
        claims = Blackboard(self.root).claims(self.run)
        required_claims = {item["claim"] for item in targets} | {item.claim for item in reductions}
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
                if transfer is not None:
                    source = transfer.verified_library(self.root, self.settings.environment)
                    self.library._install_seed(source, transfer.root, self._guard)
                    initial_root = transfer.root
                view = self.library.active_view()
                previous = read_publication(self.root, self.run, cycle - 1) if cycle else None
                expected_root = (previous["publication_root"] or prior["input_root"]) if previous else initial_root
                if view.root != expected_root:
                    raise IntegrityError("AMKL active root is outside the preceding published cycle")
        route_ids, events = [], []
        if mode.adaptive:
            if prior:
                route_ids = prior["reductions"]
            elif reductions:
                with self.phase("verification"):
                    route_ids = [record_reduction(
                        self.library, reduction, wall_seconds=3 * self.settings.timeout,
                        origin={"run": self.run, "cycle": cycle}, guard=self._guard,
                    ) for reduction in reductions]
            with self.phase("retrieval"):
                events = impacted(self.library, view.root, since=prior["input_root"] if prior else None,
                                  routes=[read_reduction(self.library, key) for key in route_ids])
        configured_roles = {target["worker"] for target in targets}
        active_roles = {*impact.roles, *configured_roles}
        if configured_roles or active_roles.intersection(_PRODUCERS) or events:
            active_roles.update(_REVIEWERS)
        common_claims = {target["claim"] for target in targets}
        impact = Impact(tuple(sorted({*impact.claims, *common_claims})), impact.sections,
                        impact.equations, impact.references, tuple(sorted(active_roles)),
                        impact.severity)
        target_types = ()
        if targets:
            with self.phase("verification"):
                target_types = self.library.verifier.type_keys([item["statement"] for item in targets])
        available = self.ledger.status(read_only=True)["available"]["wall_time_seconds"]
        if type(available) is not int:
            raise AMKLError("AMKL requires a finite planning balance")
        activation, choices = plan_cycle(mode, planner, cycle_id=cycle, impact=impact,
                                         events=events, available_seconds=available, history=history)
        targets = tuple({**item, "type_sha256": key}
                        for item, key in zip(targets, target_types, strict=True))
        with self.phase("retrieval" if mode.library else "planning"):
            views = self._producer_views(view, choices, route_ids, targets)
        raw = activation.activation_map()
        plan = {
            "version": 3, "policy": self.settings.fingerprint, "mode": mode.value,
            "run": self.run, "cycle": cycle, "environment": self.settings.environment,
            "input_root": view.root, "champion": champion, "base_hash": base_hash,
            "activation": identity(raw), "activation_map": raw, "adaptive": choices,
            "reductions": route_ids, "views": views, "profile": self.ledger.profile,
            "targets": list(targets),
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

    def _producer_views(self, view, choices, route_ids, targets):
        known_routes = {}
        if choices:
            for reduction_id in route_ids:
                route = read_reduction(self.library, reduction_id)
                known_routes[route.route_id] = route.reduction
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
                route = known_routes[item["route"]]
                assigned.append({"goal": route.goal, "premises": route.premises,
                                 "conditional_proof": route.conditional_proof,
                                 "claim": route.claim, "matching": item["matching"]})
                relevant.update(item["matching"])
            lemmas = [{"id": key, **view.lemmas[key]["core"]} for key in sorted(relevant)]
            document = {
                "purpose": "Supply a Lean proof term for scoped candidate claims.",
                "format": EXTRACT_PREFIX + '{"claim":"<claim>","locator":"<source locator>",'
                          '"name":"AMKL.<simple name>","statement":"<Lean proposition>",'
                          '"proof":"<Lean proof term>","dependencies":["<library lemma id>"]}',
                "instructions": "Place the encoded extract in evidence_locators. Also include the "
                                "source locator and affected claim independently. A referenced lemma "
                                "must appear in the proof or type. Continue the ordinary proposal.",
                "root": view.root, "environment": self.settings.environment, "targets": role_targets,
                "ready_reductions": assigned, "library_lemmas": lemmas,
            }
            views[role] = _freeze(self.root, _location(self.root, self.run, self.cycle, role + ".json"),
                                  json.loads(canonical(document)))
        return views

    async def dispatch(self, orchestrator, controller, runtime, *, live: bool,
                       allow_test_doubles: bool = False):
        """Run the existing routed M6 admission with the producer/reviewer dependency."""
        if runtime.ledger is not self.ledger:
            raise AMKLError("Lean and inference must share the same budget ledger")
        departments = ("S30", "S20", "S10", "S40", "S50")
        if any(controller.policy.layer(role) != "routed" for role in departments):
            raise AMKLError("operational AMKL requires routed departments")
        with self.phase("planning"):
            state = await orchestrator.run_cycle(run_id=self.run, cycle_id=self.cycle,
                                                 allow_test_doubles=allow_test_doubles)
        if state["paused"]:
            raise BudgetStateError("M5 paused the AMKL cycle")
        for department in departments:
            self._guard()
            if state["activation"][department] == "FREEZE":
                await orchestrator.publish_frozen_department(self.run, department)
                state = await orchestrator.status(self.run)
                continue
            manager = orchestrator.adapter.department_adapter(state["children"][department])
            with self.phase("review" if department == "S20" else "generation"):
                state = await controller.execute_routed_department(
                    orchestrator, self.run, department, manager, runtime, live=live,
                    allow_test_doubles=allow_test_doubles, consolidate=department != "S30",
                )
                if department == "S20" and state["activation"]["S30"] != "FREEZE":
                    producer = orchestrator.adapter.department_adapter(state["children"]["S30"])
                    state = await orchestrator.consolidate_department(self.run, "S30", adapter=producer)
        with self.phase("verification"):
            publication = self.publish(orchestrator)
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
        guard_published_root()
        if self.ledger.status(read_only=True)["open_reservations"]:
            raise BudgetStateError("AMKL publication requires all budget reservations to be settled")
        _freeze(self.root, path, payload)
        return payload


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
    if settings.mode.library:
        transfer = settings.transfer
        initial_root = None
        if transfer is not None:
            if cycle != 0:
                raise IntegrityError("AMKL transfer cannot use later cycles")
            transfer.verified_library(root, settings.environment)
            initial_root = transfer.root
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
    if settings.transfer is not None:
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
        for route in routes:
            reduction = route.reduction
            condition = library.verifier._command(
                "amkl_verify", "AMKL.Conditional", reduction.conditional_type(),
                reduction.conditional_proof)
            inspect = [
                library.verifier._command("amkl_inspect", f"AMKL.Inspect{index}", statement)
                for index, statement in enumerate((*reduction.premises, reduction.goal))
            ]
            condition_receipts = [item for item in formal_receipts if item["cycle_id"] == 0
                                  and item["outcome"] == "verified"
                                  and item["request"]["environment"] == settings.environment
                                  and item["request"]["input_sha256"] == identity([condition])]
            type_receipts = [item for item in formal_receipts if item["cycle_id"] == 0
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
        impact_events = impacted(library, plan["input_root"],
                                 since=prior["input_root"] if prior else None, routes=routes)
        by_route = {event["route"]: event for event in impact_events}
        for decision in plan["adaptive"]:
            expected = by_route.get(decision["route"])
            if (expected is None or expected["pending"]
                    or any(decision.get(key) != value for key, value in expected.items())
                    or decision.get("reason") != "all_checked_premises_available"):
                raise IntegrityError("AMKL adaptive activation differs from certified impact")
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
    observed = sorted(identity(extract) for _, extract in _producer_material(orchestrator, historic, plan))
    if publication["extracts"] != observed or publication["unreviewed"] != sorted(set(observed) - reviewed.keys()):
        raise IntegrityError("AMKL publication omitted or substituted frozen extracts")
    s20 = historic["receipts"]["S20"]
    packet = json.loads(orchestrator._frozen_receipt(run, s20))
    for review in reviewed.values():
        if "amkl:review:" + identity(review) not in packet["evidence_locators"]:
            raise IntegrityError("scope agreement is absent from the frozen S20 packet")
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
    return publication, targets
