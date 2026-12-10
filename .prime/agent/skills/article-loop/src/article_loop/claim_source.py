"""Locate reviewed claim excerpts in the effective manuscript source."""

from hashlib import sha256
from pathlib import Path
from typing import Any, Mapping

from .synthesis import IntegrityError, SynthesisError, _contained, _json, _regular, tree_hash


def single_file_source_hash(filename: str, content: bytes) -> str:
    """Identity of a planned source directory with a single file, in tree_hash format."""
    return sha256(_json([["f", filename, len(content), sha256(content).hexdigest()]])).hexdigest()


def valid_anchor(anchor: Any) -> bool:
    return (
        isinstance(anchor, Mapping) and set(anchor) == {"path", "line", "excerpt"}
        and isinstance(anchor["path"], str) and 0 < len(anchor["path"]) <= 512
        and type(anchor["line"]) is int and 0 < anchor["line"] <= 1_048_576
        and isinstance(anchor["excerpt"], str) and 0 < len(anchor["excerpt"]) <= 16_384
        and bool(anchor["excerpt"].strip())
    )


def source_directory(version: Path) -> str:
    return "latex-source" if (version / "latex-source").is_dir() else "source"


def anchor_present(version: Path, anchor: Any) -> bool:
    if not valid_anchor(anchor):
        return False
    location = anchor["path"]
    if source_directory(version) == "latex-source":
        if not location.startswith("latex-source/"):
            return False
    elif location != "source/reconstructed.tex":
        return False
    try:
        path = _contained(version, location, True)
        if (path.relative_to(version).as_posix() != location or path.suffix != ".tex"
                or _regular(path).st_size > 1_048_576):
            return False
        text = path.read_bytes().decode("utf-8")
    except (SynthesisError, FileNotFoundError, UnicodeError):
        return False
    start = 0
    for _ in range(anchor["line"] - 1):
        end = text.find("\n", start)
        if end < 0:
            return False
        start = end + 1
    excerpt = anchor["excerpt"]
    return text.find(excerpt) == start and text.find(excerpt, start + 1) < 0


def version_pair(root: Path, manifest: Mapping[str, Any]) -> tuple[Path, Path]:
    from .evaluation import _candidate_content_hash
    from .gates import _read_json

    previous = _contained(root, f"versions/champion/{manifest['base_candidate_id']}", True)
    candidate = _contained(root, f"versions/challengers/{manifest['candidate_id']}", True)
    base, _ = _read_json(previous / "manifest.json")
    if (base.get("candidate_id") != manifest["base_candidate_id"]
            or base.get("content_hash") != manifest["base_hash"]
            or _candidate_content_hash(previous, base) != manifest["base_hash"]):
        raise IntegrityError("claim source champion differs from the challenger base")
    return previous, candidate


# ADR-070: the rule `reviewed_sources` enforces, stated once for the contract shown to agents.
CERTIFICATION_BINDING = (
    "A Lean certification attaches to the registered claim only if the candidate source tree "
    "is human-approved and no other file differs from the champion: any added, replaced, "
    "removed or annotated file makes the candidate uncertifiable (`correctness_math` fails, "
    "the cycle is rejected). Roles needing no file change use `no_op`.",
)


def reviewed_sources(root: Path, manifest: Mapping[str, Any], anchor: Any,
                     source_hashes: list[str]) -> bool:
    previous, candidate = version_pair(root, manifest)
    if not (anchor_present(previous, anchor) and anchor_present(candidate, anchor)):
        return False
    source = source_directory(previous)
    if source != source_directory(candidate):
        return False
    # The policy covers the entire source tree, including includes and macros.
    # A modification outside that tree can also change how the article is read.
    exclude = {"manifest.json", source}
    if tree_hash(previous, exclude=exclude) != tree_hash(candidate, exclude=exclude):
        return False
    return all(tree_hash(version / source) in source_hashes for version in (previous, candidate))
