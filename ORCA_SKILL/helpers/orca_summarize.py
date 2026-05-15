#!/usr/bin/env python3
"""Summarize key status lines from ORCA .out files."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


ENERGY_RE = re.compile(r"FINAL SINGLE POINT ENERGY\s+(-?\d+(?:\.\d+)?)")
IMAG_RE = re.compile(r"(-?\d+(?:\.\d+)?)\s+cm\*\*-1\s+\*\*\*imaginary mode\*\*\*", re.I)
ERROR_HINT_RE = re.compile(
    r"(INPUT ERROR|ERROR:|FATAL|ABORT|Please increase MaxCore|CANNOT OPEN|UNKNOWN|not converg|failed|missing|no orbitals found)",
    re.I,
)


def collect_matching_lines(text: str, regex: re.Pattern[str], limit: int = 20) -> list[str]:
    lines: list[str] = []
    for line in text.splitlines():
        if regex.search(line):
            cleaned = line.strip()
            if cleaned and cleaned not in lines:
                lines.append(cleaned)
        if len(lines) >= limit:
            break
    return lines


def summarize(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="replace")
    energies = [float(match.group(1)) for match in ENERGY_RE.finditer(text)]
    imaginary = [float(match.group(1)) for match in IMAG_RE.finditer(text)]
    normal = "ORCA TERMINATED NORMALLY" in text

    scf_failed = re.search(r"SCF (?:DID NOT CONVERGE|NOT CONVERGED)|SCF.*failed", text, re.I) is not None
    scf_converged = re.search(r"SCF CONVERGED|SCF.*CONVERGENCE.*achieved", text, re.I) is not None
    opt_converged = re.search(r"THE OPTIMIZATION HAS CONVERGED|OPTIMIZATION RUN DONE", text, re.I) is not None
    ts_converged = re.search(r"THE TS OPTIMIZATION HAS CONVERGED", text, re.I) is not None
    neb_converged = re.search(r"THE NEB OPTIMIZATION HAS CONVERGED", text, re.I) is not None

    return {
        "file": str(path),
        "terminated_normally": normal,
        "final_single_point_energy": energies[-1] if energies else None,
        "all_final_single_point_energies": energies,
        "scf_converged": scf_converged,
        "scf_failed": scf_failed,
        "optimization_converged": opt_converged,
        "ts_optimization_converged": ts_converged,
        "neb_converged": neb_converged,
        "imaginary_frequencies_cm-1": imaginary,
        "error_hints": collect_matching_lines(text, ERROR_HINT_RE),
    }


def print_text(summary: dict[str, Any]) -> None:
    print(f"File: {summary['file']}")
    print(f"Terminated normally: {summary['terminated_normally']}")
    print(f"Final single point energy: {summary['final_single_point_energy']}")
    print(f"SCF converged: {summary['scf_converged']}")
    if summary["scf_failed"]:
        print("SCF failed: True")
    if summary["optimization_converged"]:
        print("Optimization converged: True")
    if summary["ts_optimization_converged"]:
        print("TS optimization converged: True")
    if summary["neb_converged"]:
        print("NEB converged: True")
    imag = summary["imaginary_frequencies_cm-1"]
    print(f"Imaginary frequencies: {len(imag)}")
    if imag:
        print("  " + ", ".join(str(value) for value in imag))
    hints = summary["error_hints"]
    if hints:
        print("Error/warning hints:")
        for line in hints:
            print(f"  {line}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Summarize ORCA output files.")
    parser.add_argument("outputs", nargs="+", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    summaries = [summarize(path) for path in args.outputs]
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
