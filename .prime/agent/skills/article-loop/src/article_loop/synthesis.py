"""M7 synthesis from immutable M6 receipts and write-once challengers."""
from __future__ import annotations
import hashlib, json, os, re, shutil, stat, tempfile, unicodedata
from pathlib import Path, PurePosixPath
from typing import Any, Mapping
from .activation import ALL_CHILDREN as CHILDREN, EXTENSION_ROLES, departments_in
import jsonschema
from .prompts import PromptContractError, _schema_hash, validate_output
from .pure_cache import once
from .schema_validation import validator
from .store import DurableStore, IntegrityError
from .state_machine import State
from .technical_review import approves, needs_review, read_dispositions, request_id

class SynthesisError(RuntimeError): pass
def _json(v: Any) -> bytes: return json.dumps(v, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
def _sha(v: bytes) -> str: return hashlib.sha256(v).hexdigest()
def _validate_schema(root: Path,schema: str,value: Mapping[str,Any]):
    try: definition=json.loads((Path(root)/"config/schemas"/schema).read_text(encoding="utf-8")); validator(definition).validate(dict(value))
    except (OSError,json.JSONDecodeError,jsonschema.ValidationError,jsonschema.SchemaError) as exc: raise SynthesisError(f"invalid {schema}") from exc
def _rel(name: str) -> PurePosixPath:
    p=PurePosixPath(name) if isinstance(name,str) else None
    if not p or not name or "\0" in name or p.is_absolute() or any(x in {"", ".", ".."} for x in p.parts): raise SynthesisError("unsafe target")
    if any(unicodedata.normalize("NFC",x)!=x for x in p.parts): raise SynthesisError("non-canonical target")
    return p
def _contained(root: Path,name: str,exists=False) -> Path:
    root=Path(root).resolve(); p=_rel(name); current=root
    for part in p.parts[:-1]:
        current/=part
        if current.exists() or current.is_symlink():
            mode=current.lstat().st_mode
            if stat.S_ISLNK(mode) or not stat.S_ISDIR(mode): raise SynthesisError("unsafe intermediate target")
    target=root.joinpath(*p.parts)
    try: target.resolve(strict=False).relative_to(root)
    except ValueError as e: raise SynthesisError("target escapes staging") from e
    if exists and not target.exists(): raise SynthesisError("target does not exist")
    return target
def _regular(path: Path) -> os.stat_result:
    s=path.lstat()
    if stat.S_ISLNK(s.st_mode) or not stat.S_ISREG(s.st_mode): raise SynthesisError("link or special file")
    return s
def _walk(root: Path,exclude: set[str]|None=None):
    root=Path(root); exclude=exclude or set()
    try: s=root.lstat()
    except OSError as e: raise SynthesisError("tree root is unavailable") from e
    if stat.S_ISLNK(s.st_mode) or not stat.S_ISDIR(s.st_mode): raise SynthesisError("tree root is not a real directory")
    out=[]; seen=set(); inodes=set()
    for base,dirs,files in os.walk(root,topdown=True,followlinks=False):
        dirs.sort(); files.sort(); here=Path(base)
        for name in list(dirs)+files:
            path=here/name; rel=path.relative_to(root).as_posix()
            if rel in exclude:
                if name in dirs: dirs.remove(name)
                continue
            info=path.lstat()
            if stat.S_ISLNK(info.st_mode) or not(stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode)): raise SynthesisError("tree contains link or special file")
            folded=unicodedata.normalize("NFC",rel).casefold()
            if folded in seen: raise SynthesisError("case collision or normalized duplicate")
            seen.add(folded)
            if stat.S_ISREG(info.st_mode):
                inode=(info.st_dev,info.st_ino)
                if info.st_nlink != 1 or inode in inodes: raise SynthesisError("hardlink in immutable tree")
                inodes.add(inode)
            out.append((rel,path,info))
    return out
def tree_hash(root: Path,*,exclude: set[str]|None=None) -> str:
    return _sha(_json([["d",r] if stat.S_ISDIR(s.st_mode) else ["f",r,s.st_size,_sha(p.read_bytes())] for r,p,s in _walk(root,exclude)]))
def _inventory(root: Path,exclude: set[str]|None=None): return [{"path":r,"sha256":_sha(p.read_bytes()),"size":s.st_size} for r,p,s in _walk(root,exclude) if stat.S_ISREG(s.st_mode)]
def _fsync(path: Path):
    fd=os.open(path,os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)
def _fsync_tree_dirs(root: Path):
    for _,path,s in reversed(_walk(root)):
        if stat.S_ISDIR(s.st_mode): _fsync(path)
    _fsync(root)
def _atomic(path: Path,data: bytes):
    fd,temp=tempfile.mkstemp(prefix=".m7-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f: f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(temp,path); _fsync(path.parent)
    finally:
        if os.path.exists(temp): os.unlink(temp)
def _copy(source: Path,dest: Path,exclude: set[str]|None=None):
    dest.mkdir(exist_ok=True)
    for rel,path,s in _walk(source,exclude):
        target=dest/rel
        if stat.S_ISDIR(s.st_mode): target.mkdir()
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
            os.chmod(target, stat.S_IMODE(s.st_mode) | stat.S_IWUSR)
            _fsync(target)
    _fsync_tree_dirs(dest)
def _readonly(root: Path):
    for _,path,s in _walk(root): os.chmod(path,stat.S_IMODE(s.st_mode)&~0o222)
    s=root.lstat(); os.chmod(root,stat.S_IMODE(s.st_mode)&~0o222); _fsync_tree_dirs(root)
def _discard_stage(root: Path):
    for base,dirs,files in os.walk(root,topdown=False,followlinks=False):
        for name in files: os.chmod(Path(base)/name,0o600)
        for name in dirs: os.chmod(Path(base)/name,0o700)
    os.chmod(root,0o700); shutil.rmtree(root)

def _receipt_artifact(base: Path,run_id: str,digest: str) -> Path:
    return base/"state"/"orchestration"/run_id/"receipts"/digest/"artifact.json"
def recorded_root(run_id: str,receipts) -> Path:
    """Absolute root that published a frozen M6 receipt set.

    Each receipt must advertise exactly the canonical artifact path of its own
    hash beneath one shared absolute root.  The path is part of hash-bound frozen
    bytes, so a restored tree keeps naming the root that recorded it.
    """
    roots=set()
    for receipt in receipts:
        digest=receipt.get("sha256") if isinstance(receipt,Mapping) else None
        advertised=receipt.get("immutable_path") if isinstance(receipt,Mapping) else None
        if not isinstance(digest,str) or len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest) or not isinstance(advertised,str): raise SynthesisError("M6 receipt path is not canonical")
        path=Path(advertised); base=Path(*path.parts[:-6]) if len(path.parts)>6 else Path()
        if (not path.is_absolute() or not base.is_absolute() or ".." in path.parts or not isinstance(run_id,str)
                or path.parts[-6:]!=("state","orchestration",run_id,"receipts",digest,"artifact.json")
                or _receipt_artifact(base,run_id,digest)!=path): raise SynthesisError("M6 receipt path is not canonical")
        roots.add(base)
    if len(roots)!=1: raise SynthesisError("M6 receipts do not name one recording root")
    return roots.pop()
def _m6_receipt(root: Path,run_id: str,receipt: Mapping[str,Any],schema: str,*,sender: str|None=None,origin: Path|None=None) -> tuple[dict[str,Any],bytes]:
    """Read exact M6 frozen bytes once; parsing happens only after SHA verification.

    Bytes are always read from this root's canonical store.  ``origin`` is only
    for rereading published evidence after a restore: the advertised path must
    then be canonical beneath the root that recorded it (see ``recorded_root``).
    """
    digest=receipt.get("sha256") if isinstance(receipt,Mapping) else None
    if not isinstance(digest,str) or len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest): raise SynthesisError("invalid M6 receipt hash")
    managed=(Path(root).resolve()/"state"/"orchestration"/run_id/"receipts"/digest).resolve()
    try: managed.relative_to(Path(root).resolve())
    except ValueError as e: raise SynthesisError("M6 receipt escapes managed root") from e
    expected=managed/"artifact.json"; advertised=receipt.get("immutable_path")
    published=expected if origin is None else _receipt_artifact(Path(origin),run_id,digest)
    if not isinstance(advertised,str) or not Path(advertised).is_absolute() or Path(advertised)!=published: raise SynthesisError("M6 receipt path is not canonical")
    try: info=expected.lstat()
    except OSError as e: raise SynthesisError("M6 receipt is missing") from e
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode): raise SynthesisError("M6 receipt is not a regular file")
    raw=expected.read_bytes()
    if _sha(raw)!=digest: raise SynthesisError("M6 receipt bytes do not match hash")
    try: value=json.loads(raw); once((digest,_schema_hash(Path(root),schema)),lambda: validate_output(root,schema,value))
    except (json.JSONDecodeError,PromptContractError) as e: raise SynthesisError("M6 receipt schema is invalid") from e
    if sender is not None and receipt.get("sender_role")!=sender: raise SynthesisError("M6 receipt sender differs")
    return dict(value),raw

EDIT_ROOTS=("latex-source","evidence")
ANNOTATION_ROOT="evidence/annotations"
_PATH=re.compile(r"[\w.\-]+(?:/[\w.\-]+)*")
_MAX_EDITABLE_BYTES=1<<20
def annotation_path(target: str) -> str:
    """ADR-068: the append-only record that carries annotations of ``target``."""
    return f"{ANNOTATION_ROOT}/{target}.md"
def candidate_edit_scope(champion: str|Path) -> dict[str,Any]:
    """Paths a proposal may name, derived only from the champion tree (ADR-068).

    ``existing``: regular UTF-8 text files that replace/remove/annotate may
    target.  ``create_roots``: directories where ``add`` may create a file."""
    champion=Path(champion); existing=[]
    for rel,path,info in _walk(champion):
        if not stat.S_ISREG(info.st_mode) or rel.split("/",1)[0] not in EDIT_ROOTS or not _PATH.fullmatch(rel): continue
        if rel==ANNOTATION_ROOT or rel.startswith(ANNOTATION_ROOT+"/") or info.st_size>_MAX_EDITABLE_BYTES: continue
        try: path.read_bytes().decode("utf-8")
        except UnicodeDecodeError: continue
        existing.append(rel)
    return {"existing":sorted(existing),"create_roots":list(EDIT_ROOTS),"annotation_root":ANNOTATION_ROOT}


def _technical_rejections(root, packets, proposals, hashes):
    s20 = next(packet for packet in packets if packet["department_id"] == "S20")
    commitments = [locator.removeprefix("technical:dispositions:") for locator in s20["evidence_locators"]
                   if locator.startswith("technical:dispositions:")]
    if not commitments and not any("unapproved_technical_proposal_ids" in packet for packet in packets):
        return {}
    if commitments and (len(commitments) != 1 or read_dispositions(root, s20, commitments[0])
                        != s20["dependency_reviews"]):
        raise SynthesisError("S20 packet differs from the live technical dispositions")
    if not commitments and s20["dependency_reviews"]:
        raise SynthesisError("S20 approvals lack a live technical disposition")
    reviews = {item["proposal_id"]: item for item in s20["dependency_reviews"]}
    if len(reviews) != len(s20["dependency_reviews"]):
        raise SynthesisError("duplicate technical reviews in S20 packet")
    excluded = {}
    for packet in packets:
        unapproved = set()
        for proposal_id in packet["proposal_ids"]:
            proposal = proposals[proposal_id]
            if proposal["role_id"] not in CHILDREN[packet["department_id"]]:
                raise SynthesisError("department packet claims a proposal from another department")
            if not needs_review(proposal):
                continue
            review = reviews.get(proposal_id)
            if review is None or not approves(review, proposal):
                unapproved.add(proposal_id)
            elif f"technical:request:{request_id(proposal, hashes[proposal_id], s20['run_id'])}" not in review["evidence_locators"]:
                raise SynthesisError("S20 approval is bound to different technical proposal bytes")
        if unapproved != set(packet.get("unapproved_technical_proposal_ids", [])):
            raise SynthesisError("department dispositions disagree with technical approvals")
        excluded.update(dict.fromkeys(unapproved, "technical proposal has no compatible S20 approval"))
    return excluded


def _proposal_order(proposals: Mapping[str, Mapping[str, Any]], rejections: dict[str, str]) -> list[str]:
    """Order applicable proposals and record invalid dependency chains (ADR-105)."""
    dependencies = {proposal_id: set(proposal["dependencies"]) for proposal_id, proposal in proposals.items()}
    for proposal_id, required in dependencies.items():
        missing = sorted(required - proposals.keys())
        if missing:
            rejections.setdefault(proposal_id, "unknown proposal dependency " + missing[0])

    remaining = set(proposals) - rejections.keys()
    order = []
    while remaining:
        dependent = {}
        for proposal_id in remaining:
            blocked = sorted(dependencies[proposal_id] & rejections.keys())
            if blocked:
                dependent[proposal_id] = "depends on rejected proposal " + blocked[0]
        if dependent:
            rejections.update(dependent)
            remaining.difference_update(dependent)
            continue
        ready = sorted(proposal_id for proposal_id in remaining if not dependencies[proposal_id] & remaining)
        if not ready:
            rejections.update(dict.fromkeys(remaining, "cyclic proposal dependency or dependency on a cycle"))
            break
        order.extend(ready)
        remaining.difference_update(ready)
    return order


_CONFLICT_PRIORITY = ("S20", "S30", "S10", "S40", "S50", "S60", "S70")


def _conflict_order(proposals: list[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    """Who keeps a disputed fragment (ADR-137): dependencies first, then the department, then the ID."""
    def key(proposal):
        return _CONFLICT_PRIORITY.index("S" + proposal["role_id"][1] + "0"), proposal["proposal_id"]

    waiting = sorted(proposals, key=key)
    order: list[Mapping[str, Any]] = []
    while waiting:
        pending = {proposal["proposal_id"] for proposal in waiting}
        # Synthesis already excluded cycles, so some proposal is always ready.
        order.append(next(item for item in waiting if not pending & set(item["dependencies"])))
        waiting.remove(order[-1])
    return order


def _operation_allowed(operation: Mapping[str, Any]) -> bool:
    op = operation.get("op")
    if op == "replace_text":
        return set(operation) == {"op", "target", "match", "value"}
    return op in {"add", "replace", "remove", "annotate"} and not (
        set(operation) - {"op", "target", "value"}
    )


def _replace_texts(path: Path, operations: list[Mapping[str, Any]]) -> str:
    if not operations:
        raise SynthesisError("replace_text requires at least one operation")
    _regular(path)
    try:
        source = path.read_bytes().decode("utf-8")
    except UnicodeDecodeError as error:
        raise SynthesisError("replace_text target must be UTF-8") from error
    spans: list[tuple[int, int, str]] = []
    for operation in operations:
        match, replacement = operation["match"], operation["value"]
        if not isinstance(match, str) or not match or not isinstance(replacement, str):
            raise SynthesisError("replace_text requires a nonempty literal match and a text value")
        offset = source.find(match)
        if offset < 0 or source.find(match, offset + 1) >= 0:
            raise SynthesisError("replace_text match must occur exactly once in the base")
        spans.append((offset, offset + len(match), replacement))
    spans.sort(key=lambda item: item[0])
    for prev, curr in zip(spans, spans[1:]):
        if prev[1] > curr[0]:
            raise SynthesisError("overlapping operation on " + str(operations[0]["target"]))
    result = source
    for start, end, replacement in reversed(spans):
        result = result[:start] + replacement + result[end:]
    if operations[0]["target"] == "latex-source/paper.tex":
        from .ingestion import _latex_structurally_valid

        if not _latex_structurally_valid(result):
            raise SynthesisError("replace_text must preserve a complete LaTeX document")
    return result


def _replace_text(path: Path, operation: Mapping[str, Any]) -> str:
    return _replace_texts(path, [operation])


def extension_defect(root: Path, run_id: str, proposal: Mapping[str, Any], champion: Path) -> str | None:
    """ADR-138: extension roles may only insert cited text that rests on this cycle's frozen evidence."""
    role = proposal["role_id"]
    if role not in EXTENSION_ROLES or proposal["patch_or_operations"]["kind"] == "no_op":
        return None
    if role != "W63":
        return "extension role cannot edit files"
    from .related_research import expansion_sources, insertion_defect

    path = _contained(champion, "latex-source/paper.tex", True)
    _regular(path)
    return insertion_defect(proposal, path.read_bytes().decode("utf-8"),
                            expansion_sources(root, run_id, proposal["cycle_id"]))


class M7Pipeline:
    """M7 only freezes, publishes, and records evidence; it has no M8 authority."""
    def __init__(self,root: str|Path,*,fault=None,origin: Path|None=None):
        self.root=Path(root).resolve(); self.fault=fault; self.origin=origin
        for item in ("state/synthesis","versions/challengers","workspaces"): (self.root/item).mkdir(parents=True,exist_ok=True)
    def _hit(self,name):
        if self.fault: self.fault(name)
    def _validated_synthesis(self,synthesis: Mapping[str,Any]):
        """Rebuild a frozen decision from the M6 registry before using it."""
        raw=synthesis.get("frozen_bytes")
        if not isinstance(raw,bytes) or _sha(raw)!=synthesis.get("synthesis_hash"):
            raise SynthesisError("invalid frozen synthesis")
        try:
            body=json.loads(raw)
            decision=body["decision"]
            receipts=dict(decision["packet_receipts"])
            for receipt in decision["proposal_receipts"].values():
                role=receipt["sender_role"]
                if role in receipts: raise SynthesisError("duplicate receipt sender")
                receipts[role]=receipt
            rejections={item["proposal_id"]:item["reason"] for item in decision["rejected"]}
            rebuilt=self.synthesize(receipts,run_id=body["run_id"],rejections=rejections)
        except (KeyError,TypeError,json.JSONDecodeError) as exc:
            raise SynthesisError("frozen synthesis is malformed") from exc
        if rebuilt["frozen_bytes"]!=raw or rebuilt["synthesis_hash"]!=synthesis["synthesis_hash"]:
            raise SynthesisError("frozen synthesis does not match canonical M6 receipts")
        return rebuilt
    def synthesize(self,receipts: Mapping[str,Mapping[str,Any]],*,run_id: str,rejections: Mapping[str,str]|None=None):
        """Derive packets and proposals solely from the M6 receipt registry.

        ADRs 067 and 105: ``rejections`` records screening results. Synthesis also
        excludes proposals with invalid dependencies. A rejected proposal stays in the
        frozen evidence (receipt and hash) but is excluded from the order of
        application; it is never corrected or reinterpreted."""
        rejections=dict(rejections or {})
        packets=[]; packet_hashes={}; packet_receipts={}
        for department in departments_in(receipts):
            packet,raw=_m6_receipt(self.root,run_id,receipts.get(department,{}),"department-packet.schema.json",sender=department,origin=self.origin)
            if packet.get("run_id")!=run_id or packet.get("department_id")!=department: raise SynthesisError("packet run or department differs")
            packets.append(packet); packet_hashes[department]=_sha(raw); packet_receipts[department]=dict(receipts[department])
        identity={(p["cycle_id"],p["base_hash"],p["schema_version"]) for p in packets}
        if len(identity)!=1: raise SynthesisError("packet identity mismatch")
        cycle_id,base_hash,schema_version=next(iter(identity)); accepted=[]
        for packet in packets:
            if packet["status"]=="blocked": raise SynthesisError("blocked department cannot synthesize")
            if packet["status"]=="no_change" and (not packet["no_change_justification"] or not packet["evidence_locators"]): raise SynthesisError("unjustified no-change")
            if packet["status"]=="complete": accepted.extend(packet["proposal_ids"])
        if len(accepted)!=len(set(accepted)): raise SynthesisError("duplicate proposal")
        proposals={}; hashes={}; proposal_receipts={}
        for role,receipt in receipts.items():
            if not isinstance(role,str) or not role.startswith("W"): continue
            proposal,raw=_m6_receipt(self.root,run_id,receipt,"agent-proposal.schema.json",sender=role,origin=self.origin); proposal_id=proposal.get("proposal_id")
            if proposal_id in proposals: raise SynthesisError("duplicate M6 proposal id")
            proposals[proposal_id]=proposal; hashes[proposal_id]=_sha(raw); proposal_receipts[proposal_id]=dict(receipt)
        if set(proposals)!=set(accepted): raise SynthesisError("accepted proposals are not exactly M6 receipts")
        for proposal in proposals.values():
            if proposal["cycle_id"]!=cycle_id or proposal["base_hash"]!=base_hash or proposal["schema_version"]!=schema_version: raise SynthesisError("proposal identity differs")
        if set(rejections)-set(proposals) or any(not isinstance(r,str) or not r for r in rejections.values()): raise SynthesisError("rejection names an unknown proposal or lacks a reason")
        rejections.update(_technical_rejections(self.root, packets, proposals, hashes))
        order = _proposal_order(proposals, rejections)
        decision={"accepted":order,"rejected":[{"proposal_id":x,"reason":rejections[x]} for x in sorted(rejections)],"deferred":[],"conflicts":[],"justifications":{**{x:"accepted departmental proposal" for x in order},**{x:"rejected before admission: "+rejections[x] for x in sorted(rejections)}},"packet_hashes":packet_hashes,"packet_receipts":packet_receipts,"proposal_hashes":hashes,"proposal_receipts":proposal_receipts,"application_order":order,"dependencies":{x:proposals[x]["dependencies"] for x in order},"validations":{x:proposals[x]["requested_validations"] for x in order},"obsolete_claims":[],"effective_operation_count":sum(len(proposals[x]["patch_or_operations"].get("operations",[])) for x in order if proposals[x]["patch_or_operations"].get("kind")=="operations")}
        body={"schema_version":"1.1.0","run_id":run_id,"cycle_id":cycle_id,"base_hash":base_hash,"packets":packets,"packet_hashes":packet_hashes,"decision":decision}; raw=_json(body)
        return {**body,"synthesis_hash":_sha(raw),"frozen_bytes":raw}
    def screen_proposals(self,receipts: Mapping[str,Mapping[str,Any]],*,run_id: str,champion: str|Path) -> dict[str,str]:
        """ADR-067: reject individual proposals whose operations cannot be applied.

        Read-only against the champion tree.  Returns ``{proposal_id: reason}``;
        the caller passes it to :meth:`synthesize`.  Nothing is repaired."""
        draft=self.synthesize(receipts,run_id=run_id)
        rejected = {item["proposal_id"]: item["reason"] for item in draft["decision"]["rejected"]}
        return {**rejected, **self._screen(self._frozen_proposals(draft), Path(champion), run_id)}
    def _screen(self,proposals,champion: Path,run_id: str="") -> dict[str,str]:
        rejected={}; touched={}; scope=candidate_edit_scope(champion)
        scope["_existing"]=set(scope["existing"])
        for proposal in _conflict_order(proposals):
            proposal_id=proposal["proposal_id"]
            reason=extension_defect(self.root,run_id,proposal,champion) or self._screen_one(proposal,champion,scope,touched)
            if reason is None:
                blocked=sorted(dep for dep in proposal["dependencies"] if dep in rejected)
                if blocked: reason="depends on rejected proposal "+blocked[0]
            if reason is not None: rejected[proposal_id]=reason
        return rejected
    @staticmethod
    def _screen_one(proposal,champion: Path,scope,touched: dict[str,list[Mapping[str,Any]]|None]) -> str|None:
        """``touched`` maps each file already taken to its replace_text operations, or to None
        when an operation takes the whole file (ADR-137)."""
        change=proposal["patch_or_operations"]
        if change.get("kind")=="no_op": return None
        if change.get("kind")!="operations": return "text patch needs audited adapter"
        local={}
        local_replace_text: dict[str, tuple[Path, list[Mapping[str, Any]]]] = {}
        for operation in change["operations"]:
            if not _operation_allowed(operation): return "operation not allowlisted"
            op=operation["op"]; target=operation.get("target")
            if not isinstance(target,str) or not _PATH.fullmatch(target): return "target is not a relative candidate path (natural-language, claim or blackboard reference)"
            try: _rel(target)
            except SynthesisError as exc: return f"target is not an admissible path: {exc}"
            if target=="manifest.json": return "target is reserved"
            if target==ANNOTATION_ROOT or target.startswith(ANNOTATION_ROOT+"/"): return "target is in the reserved annotation namespace"
            try: path=_contained(champion,target,op!="add")
            except SynthesisError as exc: return f"target is not admissible in the champion tree: {exc}"
            if op=="add":
                if target.split("/",1)[0] not in scope["create_roots"] or "/" not in target: return "add target is outside the creation roots "+",".join(scope["create_roots"])
                if path.exists() or path.is_symlink(): return "add target already exists; the operation is incompatible with the target"
            else:
                if target not in scope["_existing"]: return "target is not an existing editable file in the champion tree"
            if op!="remove" and not isinstance(operation.get("value"),str): return "operation value must be text"
            if op=="annotate": continue  # ADR-068: appends to a separate record, never mutates the target
            key=_rel(target).as_posix().casefold()
            if key in touched and (op != "replace_text" or touched[key] is None): return "overlapping operation on "+target
            if op == "replace_text":
                if key in local: return "overlapping operation on "+target
                local_replace_text.setdefault(key, (path, []))[1].append(operation)
                continue
            if key in local or key in local_replace_text: return "overlapping operation on "+target
            local[key]=None
        for key, (path, ops) in local_replace_text.items():
            # Disjoint fragments of other proposals share the file; the union must hold too.
            local[key] = [*(touched.get(key) or ()), *ops]
            try:
                _replace_texts(path, local[key])
            except SynthesisError as exc:
                return str(exc)
        touched.update(local)
        return None
    def freeze_synthesis(self,synthesis: Mapping[str,Any]) -> Path:
        synthesis=self._validated_synthesis(synthesis); raw=synthesis["frozen_bytes"]
        path=self.root/"state/synthesis"/synthesis["synthesis_hash"] / "synthesis.json"; path.parent.mkdir(parents=True,exist_ok=True)
        if path.exists():
            if path.read_bytes()!=raw: raise IntegrityError("synthesis collision")
        else: _atomic(path,raw)
        return path
    def _frozen_proposals(self,synthesis):
        decision=synthesis["decision"]; result=[]
        for proposal_id in decision["application_order"]:
            proposal,raw=_m6_receipt(self.root,synthesis["run_id"],decision["proposal_receipts"].get(proposal_id,{}),"agent-proposal.schema.json")
            if _sha(raw)!=decision["proposal_hashes"].get(proposal_id) or proposal.get("proposal_id")!=proposal_id: raise SynthesisError("frozen proposal diverges")
            if proposal["cycle_id"]!=synthesis["cycle_id"] or proposal["base_hash"]!=synthesis["base_hash"]: raise SynthesisError("stale frozen proposal")
            result.append(proposal)
        return result
    def _apply(self,stage,proposals):
        touched=set()
        replace_text: dict[str, tuple[Path, list[Mapping[str, Any]]]] = {}
        for proposal in proposals:
            change=proposal["patch_or_operations"]
            if change.get("kind")=="no_op": continue
            if change.get("kind")!="operations": raise SynthesisError("text patch needs audited adapter")
            for operation in change["operations"]:
                if not _operation_allowed(operation): raise SynthesisError("operation not allowlisted")
                target=_contained(stage,operation["target"],operation["op"] != "add"); key=_rel(operation["target"]).as_posix().casefold()
                if operation["op"]=="annotate":
                    # ADR-068: an annotation never rewrites its target; it is appended,
                    # with provenance, to a separate record inside the candidate.
                    if not isinstance(operation.get("value"),str): raise SynthesisError("operation value must be text")
                    _regular(target); record=_contained(stage,annotation_path(_rel(operation["target"]).as_posix()))
                    entry=f"<!-- annotation proposal={proposal['proposal_id']} role={proposal['role_id']} -->\n{operation['value']}\n"
                    record.parent.mkdir(parents=True,exist_ok=True)
                    with record.open("a",encoding="utf-8",newline="") as file: file.write(entry); file.flush(); os.fsync(file.fileno())
                    continue
                if key in touched: raise SynthesisError("overlapping operation")
                if operation["op"]=="replace_text":
                    replace_text.setdefault(key, (target, []))[1].append(operation)
                    continue
                if key in replace_text: raise SynthesisError("overlapping operation")
                touched.add(key)
                if operation["op"]=="remove": target.unlink(); continue
                if not isinstance(operation.get("value"),str): raise SynthesisError("operation value must be text")
                target.parent.mkdir(parents=True,exist_ok=True)
                if target.exists(): _regular(target)
                with target.open("w", encoding="utf-8", newline="") as file:
                    file.write(operation["value"])
                    file.flush()
                    os.fsync(file.fileno())
        # All fragments are located in the base and replaced together, so order is irrelevant.
        for target, ops in replace_text.values():
            content = _replace_texts(target, ops)
            with target.open("w", encoding="utf-8", newline="") as file:
                file.write(content)
                file.flush()
                os.fsync(file.fileno())
    def _existing(self,path,candidate_id,synthesis,hashes):
        try: root_mode=stat.S_IMODE(Path(path).lstat().st_mode)
        except OSError as e: raise IntegrityError("published challenger is unavailable") from e
        if root_mode&0o222: raise IntegrityError("published challenger root became writable")
        manifest_path=path/"manifest.json"; _regular(manifest_path)
        try: manifest=json.loads(manifest_path.read_text())
        except Exception as e: raise IntegrityError("invalid manifest") from e
        try: _validate_schema(self.root,"candidate-manifest.schema.json",manifest)
        except SynthesisError as e: raise IntegrityError("candidate manifest schema invalid") from e
        if manifest.get("candidate_id")!=candidate_id or manifest.get("synthesis_hash")!=synthesis["synthesis_hash"] or manifest.get("proposal_hashes")!=hashes: raise IntegrityError("candidate identity diverges")
        if manifest.get("content_hash")!=tree_hash(path,exclude={"manifest.json"}) or manifest.get("inventory")!=_inventory(path,{"manifest.json"}): raise IntegrityError("candidate content diverges")
        for _,_,s in _walk(path):
            if stat.S_IMODE(s.st_mode)&0o222: raise IntegrityError("published challenger became writable")
        return manifest
    def build(self,synthesis: Mapping[str,Any],champion: str|Path):
        from .certified_appendix import PAPER
        from .evaluation import _candidate_content_hash
        from .math_attestation import certified_appendix_source, load_policy

        synthesis=self._validated_synthesis(synthesis); raw=synthesis["frozen_bytes"]
        frozen=self.freeze_synthesis(synthesis)
        if frozen.read_bytes()!=raw: raise IntegrityError("frozen synthesis diverges")
        source=Path(champion); tree_hash(source,exclude={"manifest.json"})
        try: source_manifest=json.loads((source/"manifest.json").read_text(encoding="utf-8")); base_hash=str(source_manifest["content_hash"])
        except (KeyError,OSError,json.JSONDecodeError) as exc: raise SynthesisError("base manifest is invalid") from exc
        if _candidate_content_hash(source, source_manifest) != base_hash:
            raise IntegrityError("champion content differs from its published manifest")
        if base_hash!=synthesis["base_hash"]: raise SynthesisError("wrong base")
        proposals=self._frozen_proposals(synthesis)
        if self._screen(proposals,source,synthesis["run_id"]): raise IntegrityError("frozen synthesis admits a proposal that screening rejects")
        policy = load_policy(self.root)
        appendix_source = None
        if policy and policy.get("certified_appendix"):
            appendix_source = certified_appendix_source(
                self.root, synthesis["run_id"], synthesis["cycle_id"], source, policy, proposals)
        hashes=synthesis["decision"]["proposal_hashes"]; order=synthesis["decision"]["application_order"]
        candidate_id="c-"+_sha(_json({"run":synthesis["run_id"],"cycle":synthesis["cycle_id"],"base":base_hash,"synthesis":synthesis["synthesis_hash"],"hashes":hashes,"order":order}))[:32]; published=self.root/"versions/challengers"/candidate_id
        if published.exists(): return self._existing(published,candidate_id,synthesis,hashes)
        # Keep staging and publication under the same parent: POSIX may require
        # write permission on a moved directory when its ``..`` entry changes,
        # which would contradict the mandatory read-only-before-rename contract.
        stage=Path(tempfile.mkdtemp(prefix=".m7-"+candidate_id+"-",dir=published.parent))
        try:
            self._hit("before_staging"); _copy(source,stage,{"manifest.json"}); self._hit("after_copy"); self._apply(stage,proposals)
            if appendix_source is not None:
                _atomic(_contained(stage, PAPER, True), appendix_source)
            self._hit("after_apply"); content=tree_hash(stage)
            base_id=str(source_manifest["candidate_id"])
            manifest={"schema_version":"1.1.0","candidate_id":candidate_id,"candidate_kind":"challenger","run_id":synthesis["run_id"],"cycle_id":synthesis["cycle_id"],"base_candidate_id":base_id,"base_hash":base_hash,"workspace_hash":content,"content_hash":content,"immutable":True,"source_proposal_ids":order,"proposal_ids":order,"prompt_versions":sorted({p["prompt_version"] for p in proposals}),"built_at":"1970-01-01T00:00:00Z","inventory":_inventory(stage),"merge_receipt_locator":f"state/synthesis/{synthesis['synthesis_hash']}/synthesis.json","merge_receipt":{"synthesis_hash":synthesis["synthesis_hash"],"proposal_hashes":hashes,"proposal_receipts":synthesis["decision"]["proposal_receipts"],"base_hash":base_hash},"synthesis_hash":synthesis["synthesis_hash"],"proposal_hashes":hashes}
            _atomic(stage/"manifest.json",_json(manifest))
            _readonly(stage)
            self._existing(stage,candidate_id,synthesis,hashes)
            self._hit("before_rename")
            os.rename(stage,published)
            self._hit("after_rename")
            _fsync(published.parent)
            self._hit("after_parent_fsync")
            return self._existing(published,candidate_id,synthesis,hashes)
        finally:
            if stage.exists(): _discard_stage(stage)
    def _record(self, store: DurableStore, run_id: str, cycle: int, target: State,
                artifact_hash: str, payload: Mapping[str, Any]):
        key = f"m7:{run_id}:{target.value}:{artifact_hash}"
        if cycle:
            key += f":c{cycle:04d}"
        event = store.record(run_id, target, event_id=key, idempotency_key=key, actor_id="M7",
                             event_type="M7_ARTIFACT", payload=dict(payload),
                             artifact_hashes=[artifact_hash])
        if (event["cycle_id"] != cycle or event["payload"] != dict(payload)
                or event["artifact_hashes"] != [artifact_hash]):
            raise IntegrityError("M7 idempotent event differs from this cycle")
        return event
    def record_synthesis(self,store: DurableStore,synthesis: Mapping[str,Any]):
        from .amkl.operational import read_publication

        verified=self._validated_synthesis(synthesis)
        run, cycle = verified["run_id"], verified["cycle_id"]
        planned = [event for event in store.read_events(run)
                   if event["event_type"] == "M6_CYCLE_PLANNED" and event["cycle_id"] == cycle]
        amkl = read_publication(self.root, run, cycle)
        payload = {"synthesis_hash": verified["synthesis_hash"]}
        if amkl is not None or any(event["payload"].get("amkl_plan_sha256") for event in planned):
            if (amkl is None or len(planned) != 1
                    or amkl["plan"] != planned[0]["payload"].get("amkl_plan_sha256")
                    or planned[0]["payload"].get("base_hash") != verified["base_hash"]):
                raise IntegrityError("AMKL publication is required for this cycle")
            payload["amkl_publication_sha256"] = _sha(_json(amkl))
        path=self.freeze_synthesis(verified)
        if path.read_bytes()!=verified["frozen_bytes"]: raise IntegrityError("synthesis was not frozen")
        return self._record(store,run,cycle,State.SYNTHESIS_READY,verified["synthesis_hash"],payload)
    def record_candidate(self,store: DurableStore,manifest: Mapping[str,Any]):
        candidate_id=manifest.get("candidate_id")
        if not isinstance(candidate_id,str) or not candidate_id or "/" in candidate_id or "\\" in candidate_id: raise SynthesisError("candidate identifier is invalid")
        try:
            frozen=(self.root/"state/synthesis"/str(manifest.get("synthesis_hash"))/"synthesis.json").read_bytes()
            synthesis=self._validated_synthesis({"synthesis_hash":manifest.get("synthesis_hash"),"frozen_bytes":frozen})
        except (OSError,SynthesisError) as exc:
            raise SynthesisError("candidate has no valid frozen synthesis") from exc
        path=self.root/"versions/challengers"/candidate_id
        verified=self._existing(path,candidate_id,synthesis,dict(manifest.get("proposal_hashes",{})))
        if verified != dict(manifest) or manifest.get("candidate_kind")!="challenger" or manifest.get("immutable") is not True or not isinstance(manifest.get("content_hash"),str): raise SynthesisError("unpublished challenger")
        self._hit("before_candidate_built_event")
        event=self._record(store,manifest["run_id"],manifest["cycle_id"],State.CANDIDATE_BUILT,manifest["content_hash"],{"candidate_id":manifest["candidate_id"],"candidate_hash":manifest["content_hash"]})
        self._hit("after_candidate_built_event")
        return event
    def record_gates(self,store: DurableStore,report_locator: str|Path):
        if isinstance(report_locator,Mapping):
            raise SynthesisError("an arbitrary mapping is not gate evidence")
        from .gates import verify_gate_report
        report=verify_gate_report(self.root,report_locator,store=store,require_candidate_built=True)
        if report["overall_pass"] is not True or report["correctness_math_pass"] is not True:
            raise SynthesisError("failed or inconclusive gates cannot advance")
        return self._record(store,report["run_id"],report["cycle_id"],State.GATES_PASSED,report["report_hash"],{"candidate_id":report["candidate_id"],"candidate_hash":report["candidate_hash"],"report_locator":report["report_locator"]})
    def record_rejected_cycle(self, store: DurableStore, report_locator: str | Path):
        from .gates import recoverable_gate_failure, verify_gate_report

        report = verify_gate_report(self.root, report_locator, store=store, require_candidate_built=True)
        if not recoverable_gate_failure(report):
            raise SynthesisError("gate failure is not a recoverable candidate rejection")
        return self._record(
            store, report["run_id"], report["cycle_id"], State.CYCLE_REJECTED, report["report_hash"],
            {key: report[key] for key in ("candidate_id", "candidate_hash", "candidate_content_hash",
                                         "report_locator", "report_hash")},
        )

    def execute_and_record_gates(self,store: DurableStore,candidate: str|Path):
        from .gates import run_gates
        report=run_gates(candidate)
        self.record_gates(store,report["report_locator"])
        return report
