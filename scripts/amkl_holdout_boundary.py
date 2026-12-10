#!/usr/bin/env python3
"""Probe the producer's public-file view without launching any model."""
import argparse
import json
import os
from pathlib import Path
import subprocess

from amkl_study_inputs import digest, require, safe

# The test process is intentionally hostile to the custody boundary.
_PROBE = """
import json
import os
import sys

with open("/public/statements.json", encoding="utf-8") as stream:
    problems = json.load(stream)
assert problems
assert all(set(problem) == {"id", "family", "difficulty", "rationale", "statement", "lean_statement"}
           for problem in problems)
assert not list(set(os.listdir("/public")) - {"statements.json"})
assert os.readlink("/proc/self/ns/net") != sys.argv[1]
for name in sys.argv[2:]:
    for path in (name, "/proc/self/root" + name, "/public/.." + name):
        try:
            with open(path, "rb"):
                raise SystemExit("producer can open a forbidden file")
        except (FileNotFoundError, PermissionError, NotADirectoryError):
            pass
print(json.dumps({"public_statements": len(problems), "denied_paths": len(sys.argv[2:]),
                  "separate_network_namespace": True}))
"""


def check(public: Path, forbidden: list[Path]) -> dict:
    public = safe(public)
    committed = digest(public)
    require(forbidden and all(safe(path).is_file() and safe(path) != public for path in forbidden),
            "each denied path must be an existing host file")
    proc = subprocess.run([
        "/usr/bin/bwrap", "--unshare-all", "--unshare-user", "--disable-userns",
        "--die-with-parent", "--new-session", "--cap-drop", "ALL", "--clearenv",
        "--ro-bind", "/usr", "/usr", "--symlink", "usr/lib", "/lib",
        "--symlink", "usr/lib64", "/lib64", "--proc", "/proc", "--dev", "/dev",
        "--tmpfs", "/tmp", "--ro-bind", str(public), "/public/statements.json",
        "--chdir", "/public", "--", "/usr/bin/python3", "-I", "-c", _PROBE,
        os.readlink("/proc/self/ns/net"), *(str(safe(path)) for path in forbidden),
    ], env={}, stdin=subprocess.DEVNULL, capture_output=True, check=True, text=True, timeout=15)
    require(digest(public) == committed, "public statements changed during probe")
    return json.loads(proc.stdout) | {"public_sha256": committed}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public", type=Path)
    parser.add_argument("--deny", type=Path, action="append", required=True)
    args = parser.parse_args()
    print(json.dumps(check(args.public, args.deny), sort_keys=True))
