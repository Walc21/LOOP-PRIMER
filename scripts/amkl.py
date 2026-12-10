#!/usr/bin/env python3
"""Inspect AMKL evidence and preview ablation modes without starting a cycle."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / ".prime/agent/skills/article-loop/src"))

from article_loop.activation import ActivationPlanner, PlanningLimits
from article_loop.blackboard import Impact
from article_loop.amkl.library import Library
from article_loop.amkl.metrics import library_counts
from article_loop.amkl.search import Mode, impacted, plan_cycle, read_reduction
from article_loop.amkl.timing import read_timing
from article_loop.amkl.verification import AMKLError, LeanVerifier
from article_loop.delivery import DeliveryError, verify_amkl_gate_checkpoint, verify_delivery
from article_loop.store import StoreError


def parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--project", type=Path, default=PROJECT)
    cli.add_argument("--lean-toolchain", type=Path)
    cli.add_argument("--import-module", action="append", default=[])
    cli.add_argument("--import-root", action="append", type=Path, default=[])
    cli.add_argument("--library-id")
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("status")
    audit = commands.add_parser("audit", help="Reaudit a completed AMKL cycle without calling a model or Lean")
    audit.add_argument("--run-id", required=True)
    audit.add_argument("--cycle", type=int, required=True)
    audit.add_argument("--gate-checkpoint", action="store_true",
                       help="Audit formal evidence from a terminal M7 gate failure")
    timing = commands.add_parser("timing", help="Read phase timings from a terminal local attempt")
    timing.add_argument("--run-id", required=True)
    preview = commands.add_parser("plan")
    preview.add_argument("--mode", type=Mode, choices=list(Mode), required=True)
    preview.add_argument("--cycle", type=int, required=True)
    preview.add_argument("--available-seconds", type=int, default=0)
    preview.add_argument("--max-active-roles", type=int, default=21, choices=range(1, 22))
    preview.add_argument("--role", action="append", default=[])
    preview.add_argument("--claim", action="append", default=[])
    preview.add_argument("--reduction", action="append", default=[])
    preview.add_argument("--since")
    preview.add_argument("--coverage", action="store_true")
    return cli


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command in {"audit", "timing"}:
            if args.lean_toolchain or args.library_id or args.import_module or args.import_root:
                raise AMKLError("inspection uses only the run's frozen policy")
            if args.command == "timing":
                payload = read_timing(args.project, args.run_id)
            else:
                inspect = verify_amkl_gate_checkpoint if args.gate_checkpoint else verify_delivery
                payload = inspect(args.project, args.run_id, cycle_id=args.cycle)
                if "amkl_condition" not in payload["routed_inference"]:
                    raise AMKLError("the audited cycle uses no AMKL policy")
            print(json.dumps(payload, indent=2, ensure_ascii=False))
            return 0
        if args.lean_toolchain is None or args.library_id is None:
            raise AMKLError("status and plan require --lean-toolchain and --library-id")
        verifier = LeanVerifier(args.lean_toolchain, imports=args.import_module,
                                import_roots=args.import_root)
        library = Library(args.project, args.library_id, verifier)
        if args.command == "status":
            view = library.active_view()
            payload = {
                "environment": verifier.environment, "environment_sha256": verifier.context_id,
                "root": view.root, "active_lemmas": len(view.lemmas),
                "admission": library_counts(library, view.root),
            }
        else:
            if args.available_seconds < 0:
                raise AMKLError("available wall-time must be nonnegative")
            if any(role not in {f"W{i}{j}" for i in range(1, 6) for j in range(1, 4)}
                   for role in args.role):
                raise AMKLError("plan requires known specialist roles")
            root = library.active_root() if args.mode.library else None
            if args.mode.library:
                library.view(root)
            if (args.reduction or args.since or args.coverage) and not args.mode.adaptive:
                raise AMKLError("reduction events are inputs to the complete mode")
            events = impacted(library, root, since=args.since, routes=[
                read_reduction(library, digest) for digest in args.reduction
            ], coverage=args.coverage) if args.mode.adaptive else []
            m5 = ActivationPlanner(PlanningLimits(max_active_per_cycle=args.max_active_roles))
            plan, decisions = plan_cycle(
                args.mode, m5, cycle_id=args.cycle,
                impact=Impact(tuple(args.claim), (), (), (), tuple(args.role), 0),
                events=events, available_seconds=args.available_seconds,
            )
            payload = {
                "mode": args.mode.value, "features": {
                    "library": args.mode.library, "adaptive_activation": args.mode.adaptive,
                }, "environment_sha256": verifier.context_id, "root": root,
                "plan": plan.activation_map(), "adaptive_decisions": decisions,
                "execution": "preview",
            }
    except (OSError, ValueError, StoreError, DeliveryError, KeyError, TypeError) as error:
        print(json.dumps({"status": "error", "reason": str(error)}, ensure_ascii=False),
              file=sys.stderr)
        return 1
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
