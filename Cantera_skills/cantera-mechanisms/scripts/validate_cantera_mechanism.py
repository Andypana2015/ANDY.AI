#!/usr/bin/env python3
"""Validate and summarize a Cantera mechanism file."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
import sys


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Load a Cantera mechanism and run compact sanity checks."
    )
    parser.add_argument("mechanism", type=Path, help="Path to a Cantera YAML mechanism")
    parser.add_argument(
        "-p",
        "--phase",
        help="Phase name to load. Omit only for single-phase/default mechanisms.",
    )
    parser.add_argument(
        "-T",
        "--temperature",
        type=float,
        help="Temperature in K for rate evaluation.",
    )
    parser.add_argument(
        "-P",
        "--pressure",
        type=float,
        help="Pressure in Pa for rate evaluation.",
    )
    parser.add_argument(
        "-X",
        "--composition",
        help='Mole fraction composition, for example "H2:2,O2:1,N2:3.76".',
    )
    parser.add_argument(
        "--show-reactions",
        type=int,
        default=0,
        help="Print the first N reaction equations.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit nonzero for duplicate equations not marked duplicate.",
    )
    return parser.parse_args()


def import_cantera():
    try:
        import cantera as ct
        import numpy as np
    except ImportError as exc:
        print(
            "ERROR: Cantera is not importable in this Python environment. "
            "Install/activate Cantera before validating mechanisms.",
            file=sys.stderr,
        )
        raise SystemExit(2) from exc
    return ct, np


def load_solution(ct, mechanism: Path, phase: str | None):
    if not mechanism.exists():
        print(f"ERROR: mechanism not found: {mechanism}", file=sys.stderr)
        raise SystemExit(2)
    try:
        if phase:
            return ct.Solution(str(mechanism), phase)
        return ct.Solution(str(mechanism))
    except Exception as exc:
        print(f"ERROR: Cantera failed to load the mechanism: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


def apply_state(ct, gas, temperature, pressure, composition):
    if temperature is None and pressure is None and composition is None:
        return

    temperature = gas.T if temperature is None else temperature
    pressure = gas.P if pressure is None else pressure

    try:
        if composition is None:
            gas.TP = temperature, pressure
        else:
            gas.TPX = temperature, pressure, composition
    except Exception as exc:
        print(f"ERROR: failed to set requested state: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


def check_finite(np, name: str, values) -> list[str]:
    arr = np.asarray(values, dtype=float)
    if arr.size == 0:
        return []
    if not np.all(np.isfinite(arr)):
        return [f"{name} contains non-finite values"]
    return []


def duplicate_equation_warnings(gas) -> list[str]:
    equations = gas.reaction_equations()
    reactions = gas.reactions()
    by_equation: dict[str, list[int]] = defaultdict(list)
    for index, equation in enumerate(equations):
        by_equation[equation].append(index)

    warnings: list[str] = []
    for equation, indices in by_equation.items():
        if len(indices) < 2:
            continue
        marked = [bool(getattr(reactions[i], "duplicate", False)) for i in indices]
        if not all(marked):
            one_based = ", ".join(str(i + 1) for i in indices)
            warnings.append(
                f"duplicate equation not fully marked duplicate at reactions {one_based}: {equation}"
            )
    return warnings


def main() -> int:
    args = parse_args()
    ct, np = import_cantera()
    gas = load_solution(ct, args.mechanism, args.phase)
    apply_state(ct, gas, args.temperature, args.pressure, args.composition)

    issues: list[str] = []
    issues.extend(check_finite(np, "forward_rate_constants", gas.forward_rate_constants))
    issues.extend(check_finite(np, "net_rates_of_progress", gas.net_rates_of_progress))
    issues.extend(check_finite(np, "net_production_rates", gas.net_production_rates))

    duplicate_warnings = duplicate_equation_warnings(gas)
    if args.strict:
        issues.extend(duplicate_warnings)

    print(f"Cantera version: {ct.__version__}")
    print(f"Mechanism: {args.mechanism}")
    print(f"Phase: {gas.name}")
    print(f"Thermo model: {getattr(gas, 'thermo_model', 'unknown')}")
    print(f"Kinetics model: {getattr(gas, 'kinetics_model', 'unknown')}")
    print(f"Elements: {gas.n_elements}")
    print(f"Species: {gas.n_species}")
    print(f"Reactions: {gas.n_reactions}")
    print(f"State: T={gas.T:.6g} K, P={gas.P:.6g} Pa")

    if args.show_reactions:
        print("Reaction sample:")
        for index, equation in enumerate(gas.reaction_equations()[: args.show_reactions], 1):
            print(f"  {index}: {equation}")

    for warning in duplicate_warnings:
        print(f"WARNING: {warning}")

    if issues:
        for issue in issues:
            print(f"ERROR: {issue}", file=sys.stderr)
        return 1

    print("Validation: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
