#!/usr/bin/env python3
"""Summarize MESMER stdout/log/XML text files."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


ERROR_RE = re.compile(r"\b(error|fatal|failed|invalid|exception|schema validation)\b", re.I)
WARNING_RE = re.compile(r"\b(warning|warn)\b", re.I)
KINETIC_RE = re.compile(r"(rate coefficient|phenomenological|eigenvalue|chebyshev|plog|sink flux|species profile)", re.I)


def collect(lines: list[str], regex: re.Pattern[str], limit: int) -> list[str]:
    found: list[str] = []
    for line in lines:
        if regex.search(line):
            stripped = line.strip()
            if stripped and stripped not in found:
                found.append(stripped)
        if len(found) >= limit:
            break
    return found


def summarize_file(path: Path, limit: int) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    return {
        "file": str(path),
        "line_count": len(lines),
        "errors": collect(lines, ERROR_RE, limit),
        "warnings": collect(lines, WARNING_RE, limit),
        "kinetic_lines": collect(lines, KINETIC_RE, limit),
        "contains_mesmer_root": "<me:mesmer" in text,
        "contains_rate_keyword": bool(KINETIC_RE.search(text)),
    }


def print_text(summary: dict[str, Any]) -> None:
    print(f"File: {summary['file']}")
    print(f"Lines: {summary['line_count']}")
    print(f"Contains MESMER XML root: {summary['contains_mesmer_root']}")
    print(f"Contains kinetic keywords: {summary['contains_rate_keyword']}")
    for key, label in (("errors", "Errors"), ("warnings", "Warnings"), ("kinetic_lines", "Kinetic lines")):
        values = summary[key]
        print(f"{label}: {len(values)}")
        for value in values:
            print(f"  {value}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Summarize MESMER text outputs.")
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--limit", type=int, default=30)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    summaries = [summarize_file(path, args.limit) for path in args.files]
    if args.json:
        print(json.dumps(summaries if len(summaries) > 1 else summaries[0], indent=2))
    else:
        for index, summary in enumerate(summaries):
            if index:
                print()
            print_text(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
