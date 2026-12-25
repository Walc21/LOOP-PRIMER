"""ADR-068: deterministic scientific brief appended to routed worker prompts.

The brief is a pure function of frozen inputs: the attempt's mathematical
evidence policy (registered claims, source anchors and approved formal
specifications), the role configuration, the activation mode, the prior AMKL
publication and the champion tree.  It states objectives and the output
contract; it never carries results, strategies or lemmas.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

import yaml

from .claim_source import CERTIFICATION_BINDING
from .inference import agent_proposal_model_schema, load_requested_output_schema, supports_replace_text
from .math_attestation import load_policy
from .pure_cache import yaml_load
from .schema_contract import describe_schema, example_skeleton
from .synthesis import ANNOTATION_ROOT, candidate_edit_scope

_MAX_LISTED_PATHS = 200


def _role(root: Path, role_id: str) -> Mapping[str, Any]:
    try:
        value = yaml_load((root / "config" / "roles" / f"{role_id}.yaml").read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return {}
    return value if isinstance(value, dict) else {}


def champion_tree(root: Path, base_hash: str) -> Path | None:
    """The published champion whose manifest content hash is ``base_hash``."""
    directory = root / "versions" / "champion"
    if not directory.is_dir():
        return None
    for candidate in sorted(directory.iterdir()):
        manifest = candidate / "manifest.json"
        if candidate.is_symlink() or not manifest.is_file() or manifest.is_symlink():
            continue
        try:
            if json.loads(manifest.read_text(encoding="utf-8")).get("content_hash") == base_hash:
                return candidate
        except (OSError, ValueError):
            continue
    return None


def _objective(policy: Mapping[str, Any] | None) -> list[str]:
    lines = ["# Scientific objective (frozen, deterministic)"]
    items = (policy or {}).get("formalizations") or []
    if not items:
        lines.append("No registered scientific objective is frozen for this attempt; "
                     "stay within the editorial scope of your role.")
        return lines
    if policy.get("certified_appendix"):
        lines.append("The proved manuscript contains the literal Lean statement bound to this attempt. "
                     "The appendix extends the note with the three kernel-certified declarations.")
    else:
        lines.append("Each objective is stated by the manuscript and bound to a human-approved "
                     "formal specification; a specification is not a result.")
    for index, item in enumerate(items, 1):
        anchor = item.get("source_anchor") or {}
        lines.append(f"## Objective {index} ({item.get('claim_type')})")
        lines.append("Manuscript statement: " + str(item.get("claim_text")))
        if anchor:
            lines.append(f"Source anchor: {anchor.get('path')}:{anchor.get('line')}")
        lines.append("Approved formal specification (Lean):\n" + str(item.get("statement")))
    lines.append("Only a Lean kernel certification counts as mathematical evidence; "
                 "agreement among agents, jurors or text is not evidence.")
    return lines


def _responsibility(root: Path, role_id: str, mode: str, *, manuscript_review: bool = False) -> list[str]:
    from .amkl.operational import _PRODUCERS, _REVIEWERS

    config = _role(root, role_id)
    lines = ["# Your responsibility",
             f"Role {role_id}: {config.get('name', role_id)} "
             f"(department: {config.get('department', 'n/a')}); activation mode {mode}.",
             f"Specialty: {config.get('responsibility', 'n/a')}"]
    if manuscript_review:
        lines.append(
            "Direct manuscript review mode: work directly on the manuscript in "
            "`latex-source/paper.tex` within your specialty and cite the text that supports "
            "any mathematical claim, proof step or objection. There is no separate "
            "pre-registered claim list beyond the ingest provenance claim, and "
            "`blackboard:source` does not list pre-extracted claims: treat `latex-source/paper.tex` "
            "itself as your complete authorized input. Propose concrete conservative improvements "
            "with `replace_text` (or `no_op` if nothing in your specialty requires editing). "
            "Do NOT set `input_return` merely because only a provenance claim exists in the "
            "blackboard or because no separate claim list was assigned."
        )
    elif role_id in _PRODUCERS:
        lines.append(
            "You are a formal production role: investigate the objective (and any target "
            "assigned in your AMKL view), formulate intermediate and partial results and "
            "lemmas, and attempt proofs, submitted as Lean proof terms in `lean_proofs` for "
            "kernel checking. Certification is a consequence of this production and "
            "verification, never a precondition. A manuscript without a proof is an "
            "investigation task, not a reason to abstain; the instruction not to infer "
            "absent content concerns the manuscript's text, not formulating new "
            "statements. Work on a concrete obligation; if one route stalls, try a different "
            "one in this call. Use prior formal history to avoid repeating failed approaches. "
            "In `scope`, summarize what the submitted lemma closes, the remaining obstacle "
            "and a checkable next step. If no proof is ready, submit an empty list; report "
            "the obstacle without claiming an unverified result.")
    elif role_id in _REVIEWERS:
        lines.append("You review formal and mathematical material submitted by the "
                     "production roles; you do not replace their work.")
    else:
        lines.append("Your contribution is limited to your specialty. Do not invent "
                     "mathematical results; report objections you can locate in the text.")
    return lines


def _state(root: Path, run_id: str, cycle: int, objectives: int) -> list[str]:
    lines = ["# State", f"Cycle {cycle}."]
    previous = None
    if cycle:
        try:
            from .amkl.operational import read_publication

            previous = read_publication(root, run_id, cycle - 1)
        except Exception:  # the state is informative; absence is reported, not hidden
            previous = None
    if previous is None:
        lines.append("No earlier published cycle; your AMKL view is the record of the library.")
    else:
        lines.append(f"Previous cycle published {len(previous.get('admitted', ()))} admitted "
                     f"lemma(s) and {len(previous.get('investigations', ()))} recorded "
                     "investigation(s); see your AMKL view for details.")
    if objectives:
        lines.append(f"Unresolved: {objectives} objective(s) lack a Lean certification "
                     "unless your AMKL view shows one.")
    return lines


def _contract(scope: Mapping[str, Any] | None, certified: bool = False, *,
              localized: bool = False) -> list[str]:
    lines = [
        "# Operations and `target`",
        "`target` is a path in the candidate tree taken from the lists below, never a "
        "sentence, reference, claim identifier or blackboard locator. replace, remove and "
        "annotate need an existing editable file (annotate keeps it intact and appends your "
        f"note to `{ANNOTATION_ROOT}/<target>.md`; never use add, replace, replace_text or "
        f"remove on any path under `{ANNOTATION_ROOT}/`); add needs a new path under a creation "
        "root. `unified_diff` is rejected. An invalid operation rejects the whole proposal.",
    ]
    if localized:
        lines.append(
            "For a localized edit, use `replace_text` on an existing editable file. "
            "Copy the exact, unique source fragment into `match` and put only the new "
            "fragment in `value`. Extend the literal fragment with surrounding text "
            "if it occurs more than once. You may submit multiple non-overlapping "
            "`replace_text` operations on the same file within one proposal. "
            "`replace` overwrites the whole file: its `value` for paper.tex must be a "
            "complete LaTeX document, including the preamble and document environment."
        )
    if certified:
        lines.insert(1, "Certification binding: " + " ".join(CERTIFICATION_BINDING))
    if scope is None:
        lines.append("No champion tree is available; propose no file operations.")
        return lines
    existing = scope["existing"]
    lines.append("Creation roots: " + ", ".join(f"`{item}/`" for item in scope["create_roots"]) + ".")
    shown = existing[:_MAX_LISTED_PATHS]
    lines.append("Existing editable files:" + ("" if shown else " none."))
    lines.extend(f"- {item}" for item in shown)
    if len(existing) > len(shown):
        lines.append(f"- ... {len(existing) - len(shown)} more omitted")
    return lines


def _review_contract(root: Path, role_id: str, run_id: str, cycle: int) -> list[str]:
    schema = agent_proposal_model_schema(root, role_id, run_id, cycle)["properties"].get("scope_reviews")
    if not schema:
        return []
    focus = []
    if (load_policy(root) or {}).get("certified_appendix"):
        focus = [
            "For W31, verify the exact match with the literal Lean proposition in the article. "
            "For W32 and W33, verify the match with the registered auxiliary target in your AMKL view "
            "and its mathematical relation to the proposition. These are proposed extensions. "
            "The absence of an auxiliary target verbatim from the article is expected and is not "
            "a reason to reject it. Reject mismatched hypotheses, conclusions or scope."
        ]
    return ["# Scope decisions (mandatory field `scope_reviews`)", *focus,
            "One entry for each extract id below, from your AMKL view: `verdict` is `approve` "
            "(statement and hypotheses correspond exactly to what the extract claims to be), "
            "`reject` (they do not) or `abstain` (you cannot judge), plus a short `reason`. "
            "Approving a scope is not certifying a proof and not solving the problem; nothing "
            "obliges approval. Decisions written anywhere else are not read.",
            *("- " + item for item in schema["required"])]


def _payload_contract(root: Path, role_id: str, run_id: str | None = None, cycle: int | None = None) -> list[str]:
    try:
        payload = agent_proposal_model_schema(root, role_id, run_id, cycle)
        canonical = load_requested_output_schema(root, "agent-proposal.schema.json")
        # Fields come from the validator's payload schema; each field's bounds come from
        # the canonical schema, which also applies (the payload view omits large bounds).
        typed = {"scope_reviews", "technical_reviews", "affected_claims", "input_return"}
        schema = {**payload, "properties": {
            name: payload["properties"][name] if name in typed else canonical["properties"][name]
            for name in payload["properties"]}}
    except Exception:  # the validator would reject the same condition before any call
        return ["# Output payload contract", "The payload schema is unavailable; emit no payload."]
    lines = ["# Output payload contract (derived from the validator's schema)",
             "One JSON object, checked against this schema. Any violation rejects the whole "
             "answer (kept as a failure of your role, budget consumed, no repair or retry).",
             *describe_schema(schema),
             "Every `max length` is a hard limit in characters; a length-limited field holds a "
             "short label, not an explanation."]
    item = (schema["properties"].get("lean_proofs") or {}).get("items")
    if isinstance(item, Mapping):
        lines += ["Skeleton of one `lean_proofs` item (placeholders):",
                  json.dumps(example_skeleton(item), ensure_ascii=False, separators=(",", ":"))]
    return lines


def _admission_rules(root: Path, run_id: str, role_id: str) -> list[str]:
    """ADR-070: relational rules of formal admission, with directly reusable identifiers."""
    from .amkl.evidence import LINKED_FIELDS
    from .amkl.operational import _PRODUCERS

    if role_id not in _PRODUCERS:
        return []
    lines = ["# Admission rules for `lean_proofs` (provenance is not relaxed)",
             "Each proof must have " + " and ".join(
                 f"`{field}` exactly equal to one element of `{target}`" for field, target in LINKED_FIELDS)
             + " of the same proposal. Otherwise it is ineligible, never sent to the Lean "
             "kernel, and not corrected for you."]
    try:
        from .blackboard import Blackboard

        claims = sorted(Blackboard(root).claims(run_id))
    except Exception:
        claims = []
    if claims:
        lines.append("Claim identifiers (use exactly in `affected_claims` and `lean_proofs[].claim`; "
                     "reusable locator form `blackboard:<identifier>`):")
        lines.extend(f"- {claim}" for claim in claims)
    return lines


def _assignment(root: Path, role_id: str) -> list[str]:
    """ADR-070: the principal objective of a role holding a registered formal target."""
    try:
        from .amkl.operational import RunSettings

        targets = [item for item in RunSettings.from_project(root).targets if item.get("worker") == role_id]
    except Exception:
        return []
    if not targets:
        return []
    return ["Assigned target: your principal objective is to prove your assigned Lean statement in the AMKL view. "
            "Submit its proof as a `lean_proofs` item with the registered statement and claim. "
            "Keep supporting lemmas separate and explain which obligation each closes. "
            "If the target remains open, report it explicitly in `scope`."]


def _no_op_only(root: Path, role_id: str) -> bool:
    """True when the validator's schema leaves this role no file operation (ADR-073)."""
    try:
        field = agent_proposal_model_schema(root, role_id)["properties"]["patch_or_operations"]
    except Exception:  # an unavailable schema is reported by the payload contract
        return False
    return "oneOf" not in field


def _no_op_contract(proofs: bool = False) -> list[str]:
    where = ("Your lemmas, proofs, generalizations and findings go in `lean_proofs`, `scope`, "
             "`evidence_locators` and the other fields; never in a file operation. " if proofs else
             "Your findings, objections and validation requests go in the other fields. ")
    return ["# Operations",
            "Your role proposes no file operation: `patch_or_operations` must be `no_op` with a "
            "justification. " + where + "Certification binding: " + " ".join(CERTIFICATION_BINDING)]


def compile_brief(root: str | Path, task: Mapping[str, Any], *,
                  schema_in_transport: bool = False) -> str:
    from .gates import manuscript_review_enabled

    root = Path(root)
    manuscript_review = manuscript_review_enabled(root)
    role_id = str(task["role_id"])
    policy = load_policy(root)
    objectives = len((policy or {}).get("formalizations") or [])
    tree = champion_tree(root, str(task["base_hash"]))
    scope = candidate_edit_scope(tree) if tree is not None else None
    sections = [
        [] if manuscript_review else _objective(policy),
        _responsibility(root, role_id, str(task.get("activation_mode", "RUN")), manuscript_review=manuscript_review),
        [] if manuscript_review else _state(root, str(task["run_id"]), int(task["cycle_id"]), objectives),
        [] if manuscript_review else _assignment(root, role_id),
        [] if manuscript_review else _admission_rules(root, str(task["run_id"]), role_id),
        _review_contract(root, role_id, str(task["run_id"]), int(task["cycle_id"])),
        [] if schema_in_transport else _payload_contract(
            root, role_id, str(task["run_id"]), int(task["cycle_id"])
        ),
        _no_op_contract(role_id in {"W31", "W32", "W33"}) if _no_op_only(root, role_id) else _contract(
            scope, bool(objectives),
            localized=supports_replace_text(load_requested_output_schema(root, "agent-proposal.schema.json")),
        ),
    ]
    return "\n\n# Scientific brief (deterministic; contains no results)\n" + "\n\n".join("\n".join(part) for part in sections if part) + "\n"
