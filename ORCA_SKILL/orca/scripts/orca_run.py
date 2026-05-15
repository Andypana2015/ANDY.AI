#!/usr/bin/env python3
"""Run an ORCA input file with safe subprocess arguments."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def resolve_orca(executable: str) -> str | None:
    path = Path(executable)
    if path.exists():
        return str(path)
    return shutil.which(executable)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run ORCA and redirect output to a .out file.")
    parser.add_argument("input", type=Path, help="ORCA .inp file")
    parser.add_argument("--orca", default="orca", help="ORCA executable or full path")
    parser.add_argument("--out", type=Path, help="Output .out path")
    parser.add_argument("--cwd", type=Path, help="Working directory")
    parser.add_argument("--dry-run", action="store_true", help="Print the command only")
    parser.add_argument("--timeout", type=int, help="Timeout in seconds")
    args = parser.parse_args()

    inp = args.input
    if not inp.exists():
        print(f"error: input file not found: {inp}", file=sys.stderr)
        return 2

    out = args.out or inp.with_suffix(".out")
    cwd = args.cwd
    command = [args.orca, str(inp)]

    if args.dry_run:
        print("Command:", " ".join(command))
        print("Output:", out)
        if cwd:
            print("Working directory:", cwd)
        return 0

    orca = resolve_orca(args.orca)
    if orca is None:
        print(f"error: ORCA executable not found: {args.orca}", file=sys.stderr)
        return 2
    command = [orca, str(inp)]

    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", errors="replace") as handle:
        try:
            completed = subprocess.run(
                command,
                cwd=str(cwd) if cwd else None,
                stdout=handle,
                stderr=subprocess.STDOUT,
                timeout=args.timeout,
                check=False,
            )
        except subprocess.TimeoutExpired:
            print(f"error: ORCA timed out after {args.timeout} seconds", file=sys.stderr)
            return 124

    print(out)
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
