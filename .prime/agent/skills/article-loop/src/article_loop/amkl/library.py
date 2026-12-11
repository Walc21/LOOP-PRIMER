"""Immutable AMKL objects, proof admission and versioned publication."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import asdict, dataclass
import fcntl
import json
import os
from pathlib import Path
import re
import stat
import time
from typing import Any, Callable, Mapping, Sequence

from ..store import DurableStore, IntegrityError, StopRequested
from .verification import (
    AMKLError, LeanVerifier, Proof, ProofRejected, VerificationUnavailable,
    canonical, identity, require_hash,
)


_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
_MAX_BATCH = 32
_MAX_RECORDS = 10_000
_MAX_BYTES = 4_194_304


@dataclass(frozen=True)
class Candidate:
    proof: Proof
    dependencies: tuple[str, ...]
    origin: Mapping[str, Any]
    review: Mapping[str, Any]

    def document(self, environment: str) -> dict[str, Any]:
        core = self.proof.core(environment, self.dependencies)
        return {
            "lemma": identity(core), "core": core, "proof": self.proof.term,
            "origin": dict(self.origin), "review": dict(self.review),
        }


@dataclass(frozen=True)
class View:
    root: str | None
    lemmas: Mapping[str, Mapping[str, Any]]


class Library:
    """One durable stream per operator-selected library and logical environment."""

    def __init__(self, project: Path, library_id: str, verifier: LeanVerifier):
        if not isinstance(library_id, str) or not _TOKEN.fullmatch(library_id):
            raise AMKLError("invalid library identifier")
        if type(verifier) is not LeanVerifier:
            raise AMKLError("library requires the real Lean verifier")
        self.project = project.absolute()
        if self.project != self.project.resolve() or not self.project.is_dir():
            raise AMKLError("invalid AMKL project directory")
        self.verifier = verifier
        self.environment = verifier.context_id
        self.directory = Path("state", "amkl", library_id, self.environment)
        self._durable = DurableStore(self.project, read_only=True)

    def _path(self, relative: Path, *, create: bool = False) -> Path:
        current = self.project
        for name in relative.parts[:-1]:
            current = current / name
            if create:
                try:
                    current.mkdir(mode=0o700)
                except FileExistsError:
                    pass
                else:
                    self._durable._fsync_directory(current.parent)
            try:
                mode = current.lstat().st_mode
            except FileNotFoundError:
                if create:
                    raise
                continue
            if not stat.S_ISDIR(mode):
                raise IntegrityError("AMKL directory is not a real directory")
        result = current / relative.name
        try:
            mode = result.lstat().st_mode
        except FileNotFoundError:
            return result
        if not stat.S_ISREG(mode):
            raise IntegrityError("AMKL file is not a regular file")
        return result

    def _read(self, relative: Path) -> dict[str, Any] | None:
        path = self._path(self.directory / relative)
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except FileNotFoundError:
            return None
        with os.fdopen(fd, "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise IntegrityError("AMKL evidence is not a regular file")
            data = stream.read(_MAX_BYTES + 1)
        if len(data) > _MAX_BYTES:
            raise IntegrityError("AMKL evidence exceeds the object limit")
        try:
            document = json.loads(data)
            if not isinstance(document, dict) or canonical(document) != data:
                raise IntegrityError("AMKL evidence is not a canonical object")
        except (UnicodeError, ValueError, RecursionError) as error:
            raise IntegrityError("AMKL object is malformed") from error
        return document

    def _write(self, relative: Path, value: dict[str, Any], *, immutable: bool = True) -> None:
        if immutable:
            old = self._read(relative)
            if old is not None:
                if canonical(old) != canonical(value):
                    raise IntegrityError("immutable AMKL object conflicts")
                return
        path = self._path(self.directory / relative, create=True)
        data = canonical(value)
        if len(data) > _MAX_BYTES:
            raise AMKLError("AMKL object exceeds the storage limit")
        self._durable._atomic_bytes(path, data)

    def _put(self, kind: str, value: dict[str, Any]) -> str:
        digest = identity(value)
        self._write(Path(kind, digest + ".json"), value)
        return digest

    def _get(self, kind: str, digest: str) -> dict[str, Any]:
        require_hash(digest)
        value = self._read(Path(kind, digest + ".json"))
        if value is None or identity(value) != digest:
            raise IntegrityError("AMKL object missing or digest differs")
        return value

    @contextmanager
    def _lock(self):
        path = self._path(self.directory / "lock", create=True)
        fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise IntegrityError("AMKL lock is not a regular file")
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            os.close(fd)

    def active_root(self) -> str | None:
        value = self._read(Path("active.json"))
        if value is None:
            return None
        if set(value) != {"root"}:
            raise IntegrityError("invalid AMKL active pointer")
        require_hash(value["root"])
        return value["root"]

    def require_running(self) -> None:
        stop = self.project / "control" / "STOP"
        if stop.exists() or stop.is_symlink():
            raise StopRequested("control/STOP blocks AMKL publication")

    def history(self, root: str | None) -> list[tuple[str, dict[str, Any]]]:
        chain = {}
        while root is not None:
            if root in chain or len(chain) >= _MAX_RECORDS:
                raise IntegrityError("invalid AMKL root ancestry")
            document = self._get("roots", root)
            if (set(document) != {
                    "version", "parent", "environment", "attempt", "base", "accepted",
                    "removed", "receipts", "revision_queue",
                } or document["version"] != 1 or document["environment"] != self.environment):
                raise IntegrityError("invalid AMKL root manifest")
            require_hash(document["attempt"])
            self._get("attempts", document["attempt"])
            for field in ("accepted", "removed", "receipts"):
                values = document[field]
                if not isinstance(values, list) or len(set(values)) != len(values):
                    raise IntegrityError("AMKL root has duplicate or malformed references")
                for value in values:
                    require_hash(value)
            chain[root] = document
            root = document["parent"]
        return list(reversed(chain.items()))

    def view(self, root: str | None) -> View:
        records: dict[str, dict[str, Any]] = {}
        names: set[str] = set()
        attempts = set()
        ancestry = {None}
        for digest, publication in self.history(root):
            if publication["base"] not in ancestry or publication["attempt"] in attempts:
                raise IntegrityError("AMKL publication is outside its base or repeats an attempt")
            ancestry.add(digest)
            attempts.add(publication["attempt"])
            removals = set(publication["removed"])
            if not removals <= records.keys():
                raise IntegrityError("AMKL root revokes an unavailable record")
            for removed in removals:
                names.remove(records.pop(removed)["core"]["name"])
            if removals and any(removals.intersection(record["core"]["dependencies"])
                                for record in records.values()):
                raise IntegrityError("AMKL revocation leaves broken dependencies")

            admitted_by_receipt = {}
            for receipt_id in publication["receipts"]:
                receipt = self._get("receipts", receipt_id)
                if receipt["attempt"] != publication["attempt"]:
                    raise IntegrityError("AMKL receipt belongs to a different attempt")
                submission = self._get("submissions", receipt["submission"])
                if submission["lemma"] != receipt["lemma"]:
                    raise IntegrityError("AMKL receipt belongs to a different lemma")
                if receipt["status"] == "certified":
                    formal = receipt["formal"]
                    core = submission["core"]
                    require_hash(formal["type_sha256"])
                    if (identity(core) != receipt["lemma"]
                            or identity({"term": submission["proof"]}) != core["proof_sha256"]
                            or submission["review"].get("approved") is not True
                            or formal["name"] != core["name"]
                            or not set(formal["axioms"]) <= self.verifier.allowed_axioms):
                        raise IntegrityError("AMKL certification evidence differs")
                    admitted_by_receipt[receipt["lemma"]] = formal

            for added in publication["accepted"]:
                if added in records or added not in admitted_by_receipt:
                    raise IntegrityError("AMKL lemma has no unique admission")
                core = self._get("lemmas", added)
                proof = self._get("proofs", core["proof_sha256"])
                if (core["environment"] != self.environment or core["name"] in names
                        or not set(core["dependencies"]) <= records.keys()):
                    raise IntegrityError("AMKL library is not closed by dependencies")
                formal = admitted_by_receipt[added]
                actual = sorted(records[lemma]["core"]["name"]
                                for lemma in core["dependencies"])
                if actual != formal["dependencies"]:
                    raise IntegrityError("AMKL receipt disagrees with direct dependencies")
                records[added] = {"core": core, "proof": proof["term"],
                                  "type_sha256": formal["type_sha256"]}
                names.add(core["name"])
            if len(records) > _MAX_RECORDS:
                raise IntegrityError("AMKL view exceeds the record limit")
        return View(root, records)

    def active_view(self) -> View:
        return self.view(self.active_root())

    def _install_seed(self, source: Library, root: str, guard: Callable[[], None]) -> None:
        """Stage a previously audited view before the initial active pointer."""
        if source.project == self.project or source.environment != self.environment:
            raise IntegrityError("AMKL seed has an incompatible origin")
        source.view(root)
        with self._lock():
            self.require_running()
            guard()
            active = self.active_root()
            if active == root:
                self.view(root)
                return
            if active is not None:
                raise IntegrityError("AMKL transfer expects an empty destination")
            copied = set()

            def copy(kind, digest):
                if (kind, digest) not in copied:
                    guard()
                    self._put(kind, source._get(kind, digest))
                    copied.add((kind, digest))

            for identifier, manifest in source.history(root):
                copy("attempts", manifest["attempt"])
                for receipt in manifest["receipts"]:
                    copy("receipts", receipt)
                    copy("submissions", source._get("receipts", receipt)["submission"])
                for lemma in manifest["accepted"]:
                    copy("lemmas", lemma)
                    copy("proofs", source._get("lemmas", lemma)["proof_sha256"])
                copy("roots", identifier)
            self.view(root)
            self.require_running()
            guard()
            self._write(Path("active.json"), {"root": root}, immutable=False)

    @staticmethod
    def _proof(record: Mapping[str, Any]) -> Proof:
        return Proof(record["core"]["name"], record["core"]["statement"], record["proof"])

    @staticmethod
    def ancestors(records: Mapping[str, Mapping[str, Any]], requested: Sequence[str]) -> list[str]:
        needed = set()
        pending = list(requested)
        while pending:
            lemma = pending.pop()
            if lemma not in records:
                raise AMKLError("lemma does not resolve in the authorized view")
            if lemma not in needed:
                needed.add(lemma)
                pending.extend(records[lemma]["core"]["dependencies"])
        # View order is already topological, including records added earlier in a batch.
        return [lemma for lemma in records if lemma in needed]

    def _certify(self, item: dict[str, Any], eligible: Mapping[str, Mapping[str, Any]],
                 deadline: float) -> dict[str, Any]:
        core = item["core"]
        closure = self.ancestors(eligible, core["dependencies"])
        if len(closure) >= _MAX_BATCH:
            raise VerificationUnavailable("dependency closure exceeds the Lean task limit")
        supporting = [self._proof(eligible[lemma]) for lemma in closure]
        result = self.verifier.verify(
            [*supporting, Proof(core["name"], core["statement"], item["proof"])],
            deadline_seconds=deadline - time.monotonic(),
        )
        by_name = {eligible[lemma]["core"]["name"]: lemma for lemma in closure}
        for lemma, actual in zip(closure, result[:-1], strict=True):
            expected = eligible[lemma]
            if (actual.type_sha256 != expected["type_sha256"]
                    or sorted(by_name[name] for name in actual.dependencies)
                    != expected["core"]["dependencies"]):
                raise IntegrityError("AMKL dependency replay differs from prior certification")
        formal = asdict(result[-1])
        observed = sorted(by_name[name] for name in formal["dependencies"])
        if observed != core["dependencies"]:
            raise ProofRejected(
                "declared dependencies differ from those extracted by Lean",
                diagnostics=({"category": "dependency_mismatch", "detail": "declared_vs_observed"},),
            )
        return formal

    def _recover(self, attempt: str, parent: str | None,
                 guard: Callable[[], None]) -> dict[str, Any] | None:
        prepared_path = Path("transactions", attempt, (parent or "initial") + ".json")
        prepared = self._read(prepared_path)
        if prepared is None:
            return None
        root = prepared.get("root")
        manifest = self._get("roots", root)
        if manifest["parent"] != parent or manifest["attempt"] != attempt:
            raise IntegrityError("prepared AMKL publication identity differs")
        self.view(root)
        self.require_running()
        guard()
        if self.active_root() != parent:
            raise IntegrityError("AMKL active root changed during publication")
        self._write(Path("active.json"), {"root": root}, immutable=False)
        return {"root": root, **manifest}

    def _publish(self, manifest: dict[str, Any], guard: Callable[[], None]) -> dict[str, Any]:
        root = self._put("roots", manifest)
        pending = Path("transactions", manifest["attempt"],
                       (manifest["parent"] or "initial") + ".json")
        self._write(pending, {"root": root})
        result = self._recover(manifest["attempt"], manifest["parent"], guard)
        if result is None:
            raise IntegrityError("cannot recover newly staged AMKL publication")
        return result

    def admit(self, *, base: str | None, candidates: Sequence[Candidate],
              authority: Mapping[str, Any], wall_seconds: int, guard: Callable[[], None],
              retain: bool = True) -> dict[str, Any]:
        """Certify topologically and stage results. Cycle callers supply current authorization."""
        if type(wall_seconds) is not int or not 1 <= wall_seconds <= 3600:
            raise AMKLError("AMKL verification budget must be 1–3600 seconds")
        if not 1 <= len(candidates) <= _MAX_BATCH or type(retain) is not bool:
            raise AMKLError("invalid AMKL batch size or retention policy")
        if not retain and (base is not None or any(item.dependencies for item in candidates)):
            raise AMKLError("baseline certification cannot consume library lemmas")
        if base is not None:
            require_hash(base)
        inputs = [candidate.document(self.environment) for candidate in candidates]
        batch = {identity(item): item for item in inputs}
        if len(batch) != len(inputs):
            raise AMKLError("duplicate AMKL submission")
        request = {
            "version": 1, "base": base, "environment": self.environment,
            "items": sorted(batch), "authority": dict(authority), "wall_seconds": wall_seconds,
            "retain": retain,
        }
        self.require_running()
        guard()
        with self._lock():
            self.require_running()
            guard()
            attempt = self._put("attempts", request)
            parent = self.active_root()
            chain = self.history(parent)
            for root, old in chain:
                if old["attempt"] == attempt:
                    self.view(root)
                    self._durable._fsync_directory(self._path(self.directory / "active.json").parent)
                    return {"root": root, **old}
            if base is not None and base not in {root for root, _ in chain}:
                raise AMKLError("batch base is outside the active library history")
            recovered = self._recover(attempt, parent, guard)
            if recovered is not None:
                return recovered
            active = self.view(parent).lemmas
            pinned = self.view(base).lemmas
            eligible = {lemma: record for lemma, record in pinned.items() if lemma in active}
            accepted, receipts = self._process(batch, attempt, parent, eligible, active, wall_seconds,
                                               guard, retain)
            return self._publish({
                "version": 1, "parent": parent, "environment": self.environment,
                "attempt": attempt, "base": base, "accepted": accepted, "removed": [],
                "receipts": receipts, "revision_queue": [],
            }, guard)

    def _process(self, batch: dict[str, dict[str, Any]], attempt: str, parent: str | None,
                 eligible: dict[str, Mapping[str, Any]], active: Mapping[str, Mapping[str, Any]],
                 wall_seconds: int, guard: Callable[[], None], retain: bool
                 ) -> tuple[list[str], list[str]]:
        deadline = time.monotonic() + wall_seconds
        accepted, receipts = [], []
        known = dict(active)
        names = {record["core"]["name"]: lemma for lemma, record in active.items()}
        outcomes = {}
        while batch:
            ready = sorted((item["lemma"], key) for key, item in batch.items()
                           if set(item["core"]["dependencies"]) <= eligible.keys())
            if not ready:
                reasons = self._blocked_reasons(batch, eligible, outcomes)
                for key, item in sorted(batch.items()):
                    receipts.append(self._receipt(item, key, attempt, "blocked", reasons[key], None))
                break
            _, key = ready[0]
            item = batch.pop(key)
            lemma, core = item["lemma"], item["core"]
            self.require_running()
            guard()
            receipt, result = self._stage_result(item, key, attempt, parent, eligible, names, deadline)
            status, formal = result["status"], result["formal"]
            outcomes.setdefault(lemma, set()).add(status)
            if status == "certified" and retain:
                artifact = {"term": item["proof"]}
                if self._put("proofs", artifact) != core["proof_sha256"]:
                    raise IntegrityError("AMKL proof identity differs")
                self._write(Path("lemmas", lemma + ".json"), core)
                record = {"core": core, "proof": artifact["term"], "type_sha256": formal["type_sha256"]}
                eligible[lemma] = record
                names[core["name"]] = lemma
                if lemma not in known:
                    known[lemma] = record
                    accepted.append(lemma)
            receipts.append(receipt)
        return accepted, receipts

    def _stage_result(self, item, key, attempt, parent, eligible, names, deadline):
        # The attempt already binds base, environment, authority and all submissions.
        # The parent and pinned dependency receipts make stage reuse deterministic.
        core = item["core"]
        closure = self.ancestors(eligible, core["dependencies"])
        binding = {"attempt": attempt, "submission": key, "parent": parent,
                   "dependencies": [[lemma, eligible[lemma]["type_sha256"]] for lemma in closure]}
        stage = Path("stages", attempt, parent or "initial", key + ".json")
        prior = self._read(stage)
        if prior is None:
            status, reason, formal = "certified", None, None
            if item["review"].get("approved") is not True:
                status, reason = "rejected", "scope_mismatch"
            elif core["name"] in names and names[core["name"]] != item["lemma"]:
                status, reason = "rejected", "name_conflict"
            else:
                try:
                    formal = self._certify(item, eligible, deadline)
                except ProofRejected as error:
                    status, reason = "rejected", str(error)
                except VerificationUnavailable:
                    status, reason = "pending", "verification_unavailable_or_limit"
            result = {"status": status, "reason": reason, "formal": formal}
            digest = self._put("stage-results", {"binding": binding, "result": result})
            self._write(stage, {"sha256": digest})
        else:
            if set(prior) != {"sha256"}:
                raise IntegrityError("AMKL stage binding differs")
            evidence = self._get("stage-results", prior["sha256"])
            if set(evidence) != {"binding", "result"} or evidence["binding"] != binding:
                raise IntegrityError("AMKL stage binding differs")
            result = evidence["result"]
            if (not isinstance(result, dict) or set(result) != {"status", "reason", "formal"}
                    or result["status"] not in {"certified", "rejected", "pending"}
                    or (result["status"] == "certified") != isinstance(result["formal"], dict)):
                raise IntegrityError("AMKL staged result is malformed")
            formal = result["formal"]
            if formal is not None and (
                    set(formal) != {"name", "type_sha256", "axioms", "dependencies", "receipt_sha256"}
                    or item["review"].get("approved") is not True
                    or formal["name"] != core["name"]
                    or not set(formal["axioms"]) <= self.verifier.allowed_axioms
                    or formal["dependencies"] != sorted(eligible[lemma]["core"]["name"]
                                                         for lemma in core["dependencies"])):
                raise IntegrityError("AMKL staged certification differs from its submission")
            if formal is not None:
                require_hash(formal["type_sha256"])
            self._durable._fsync_directory(self._path(self.directory / stage).parent)
        return self._receipt(item, key, attempt, **result), result

    @staticmethod
    def _blocked_reasons(batch, eligible, outcomes):
        dependencies = {item["lemma"]: set(item["core"]["dependencies"]) - eligible.keys()
                        for item in batch.values()}
        causes = {}
        for lemma, required in dependencies.items():
            external = required - dependencies.keys()
            if external - outcomes.keys():
                causes[lemma] = "dependency_missing"
            elif any("rejected" in outcomes[key] and "pending" not in outcomes[key] for key in external):
                causes[lemma] = "dependency_rejected"
            elif external:
                causes[lemma] = "dependency_unavailable"
            elif lemma in required or Library._reaches_lemma(dependencies, required, lemma):
                causes[lemma] = "dependency_cycle"
        return {key: causes.get(item["lemma"], "dependency_blocked") for key, item in batch.items()}

    @staticmethod
    def _reaches_lemma(graph, pending, goal):
        seen, work = set(), list(pending)
        while work:
            node = work.pop()
            if node == goal:
                return True
            if node not in seen:
                seen.add(node)
                work.extend(graph.get(node, ()))
        return False

    def revoke(self, *, base: str, lemmas: Sequence[str], reason: str,
               authority: Mapping[str, Any], guard: Callable[[], None]) -> dict[str, Any]:
        """Retire a dependency-closed set in a new root and retain its prior history."""
        require_hash(base)
        if not lemmas or len(lemmas) > _MAX_BATCH or not isinstance(reason, str) or not reason.strip():
            raise AMKLError("revocation requires lemma identities and a reason")
        for lemma in lemmas:
            require_hash(lemma)
        request = {
            "version": 1, "base": base, "environment": self.environment,
            "revoke": sorted(set(lemmas)), "reason": reason, "authority": dict(authority),
        }
        self.require_running()
        guard()
        with self._lock():
            self.require_running()
            guard()
            attempt = self._put("attempts", request)
            parent = self.active_root()
            history = self.history(parent)
            for root, old in history:
                if old["attempt"] == attempt:
                    self.view(root)
                    return {"root": root, **old}
            if parent != base:
                raise AMKLError("revocation must target the active view")
            recovered = self._recover(attempt, parent, guard)
            if recovered is not None:
                return recovered
            active = self.view(parent).lemmas
            removed = set(lemmas)
            if not removed <= active.keys():
                raise AMKLError("revocation target is absent")
            for lemma, record in active.items():
                if removed.intersection(record["core"]["dependencies"]):
                    removed.add(lemma)
            review_queue = []
            for _, root in history:
                for receipt_id in root["receipts"]:
                    receipt = self._get("receipts", receipt_id)
                    if receipt["status"] == "certified" and receipt["lemma"] in removed:
                        submission = self._get("submissions", receipt["submission"])
                        review_queue.append({
                            "lemma": receipt["lemma"], "receipt": receipt_id,
                            "origin": submission["origin"],
                        })
            return self._publish({
                "version": 1, "parent": parent, "environment": self.environment,
                "attempt": attempt, "base": base, "accepted": [], "removed": sorted(removed),
                "receipts": [], "revision_queue": review_queue,
            }, guard)

    def _receipt(self, item: dict[str, Any], key: str, attempt: str, status: str,
                 reason: str | None, formal: dict[str, Any] | None) -> str:
        if self._put("submissions", item) != key:
            raise IntegrityError("AMKL submission identity differs")
        return self._put("receipts", {
            "version": 1, "attempt": attempt, "submission": key, "lemma": item["lemma"],
            "status": status, "reason": reason, "formal": formal,
        })
