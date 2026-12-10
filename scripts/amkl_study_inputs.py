"""Material inputs shared by AMKL registration and the offline runner."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import stat

from article_loop.inference import GENERATION_CONTRACT


class StudyError(ValueError):
    """A study input or evidence violates the registration."""


def require(condition, message):
    if not condition:
        raise StudyError(message)


def safe(path: Path) -> Path:
    path = path.absolute()
    require(path == path.resolve(), f"unsafe path: {path.name}")
    return path


def digest(path: Path, *, max_bytes: int = 1 << 30) -> str:
    path = safe(path)
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        info = os.fstat(stream.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= max_bytes,
                f"unsafe file: {path.name}")
        result = hashlib.file_digest(stream, "sha256").hexdigest()
        end = os.fstat(stream.fileno())
        require((info.st_size, info.st_mtime_ns, info.st_ctime_ns)
                == (end.st_size, end.st_mtime_ns, end.st_ctime_ns), f"changed file: {path.name}")
        return result


def tree(root: Path, names: tuple[str, ...], *, code: bool = False) -> dict[str, str]:
    result = {}

    def walk(path):
        path = safe(path)
        if path.is_dir():
            for entry in sorted(path.iterdir()):
                if code and entry.name == "__pycache__" and not entry.is_symlink():
                    continue
                walk(entry)
            return
        require(path.suffix in {".py", ".lean", ".js", ".css", ".html"} if code
                else path.suffix in {".yaml", ".json", ".md", ".tex", ".pdf", ".zip"}
                or path.name == ".gitkeep", f"unexpected study input: {path.name}")
        result[path.relative_to(root).as_posix()] = digest(path)

    root = safe(root)
    for name in names:
        walk(root / name)
    return result


def implementation(root: Path) -> dict[str, str]:
    return tree(root, (
        ".prime/agent/skills/article-loop/src/article_loop",
        "scripts/amkl_experiment.py", "scripts/amkl_corpus.py", "scripts/amkl_study.py",
        "scripts/amkl_study_metrics.py", "scripts/amkl_study_inputs.py",
        "scripts/local_loopback_full_cycle.py",
    ), code=True)


def attempt_inputs(attempt: Path) -> dict[str, str]:
    names = ("config", "prompts", "input/inbox")
    if (attempt / "docs").exists() or (attempt / "docs").is_symlink():
        names += (GENERATION_CONTRACT.as_posix(),)
    return tree(attempt, names)


def pristine(attempt: Path) -> None:
    for name in ("state", "versions", "artifacts", "reports", "workspaces", "control"):
        path = safe(attempt / name)
        require(path.is_dir() and not any(path.iterdir()), f"pre-existing attempt state: {name}")
    require({item.name for item in safe(attempt / "input").iterdir()} == {"inbox"},
            "unexpected pre-existing input directories")
    if "docs" in {entry.name for entry in attempt.iterdir()}:
        require(list(safe(attempt / "docs").iterdir()) == [attempt / GENERATION_CONTRACT.parent]
                and list(safe(attempt / GENERATION_CONTRACT.parent).iterdir()) == [attempt / GENERATION_CONTRACT],
                "unexpected pre-existing docs")
    require(set(p.name for p in attempt.iterdir()) <= {
        "state", "versions", "artifacts", "reports", "workspaces", "control",
        "config", "prompts", "input", "run-plan.json", "execution.lock", "docs",
    }, "unexpected pre-existing attempt files")
