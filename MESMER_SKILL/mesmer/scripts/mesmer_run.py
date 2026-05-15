#!/usr/bin/env python3
"""Run MESMER with safe subprocess arguments."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


LOCAL_MESMER = Path(r"C:\Mesmer-7.1\Mesmer.exe")


def resolve_mesmer(executable: str) -> str | None:
    path = Path(executable)
    if path.exists():
        return str(path)
    found = shutil.which(executable)
    if found:
        return found
    if executable.lower() in {"mesmer", "mesmer.exe"} and LOCAL_MESMER.exists():
        return str(LOCAL_MESMER)
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Run MESMER on an XML input.")
    parser.add_argument("xml", type=Path, help="MESMER XML input file")
    parser.add_argument("--mesmer", default="mesmer", help="MESMER executable or full path")
    parser.add_argument("--stdout", type=Path, help="File for captured stdout/stderr")
    parser.add_argument("--cwd", type=Path, help="Working directory; defaults to XML parent")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--timeout", type=int, help="Timeout in seconds")
    args = parser.parse_args()

    xml_path = args.xml
    if not xml_path.exists():
        print(f"error: XML file not found: {xml_path}", file=sys.stderr)
        return 2

    cwd = args.cwd or xml_path.resolve().parent
    stdout_path = args.stdout or xml_path.with_suffix(".stdout.txt")

    exe_for_display = args.mesmer
    command_display = [exe_for_display, xml_path.name if cwd == xml_path.resolve().parent else str(xml_path)]
    if args.dry_run:
        print("Command:", " ".join(command_display))
        print("Working directory:", cwd)
        print("Stdout:", stdout_path)
        return 0

    mesmer = resolve_mesmer(args.mesmer)
    if mesmer is None:
        print(f"error: MESMER executable not found: {args.mesmer}", file=sys.stderr)
        return 2

    command = [mesmer, xml_path.name if cwd == xml_path.resolve().parent else str(xml_path)]
    stdout_path.parent.mkdir(parents=True, exist_ok=True)
    with stdout_path.open("w", encoding="utf-8", errors="replace") as handle:
        try:
            completed = subprocess.run(
                command,
                cwd=str(cwd),
                stdout=handle,
                stderr=subprocess.STDOUT,
                timeout=args.timeout,
                check=False,
            )
        except subprocess.TimeoutExpired:
            print(f"error: MESMER timed out after {args.timeout} seconds", file=sys.stderr)
            return 124

    print(stdout_path)
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
