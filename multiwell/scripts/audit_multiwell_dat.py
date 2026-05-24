#!/usr/bin/env python
"""Audit a MultiWell multiwell.dat file for common structural mistakes."""

from __future__ import annotations

import argparse
import json
import shlex
from pathlib import Path


PRESSURE_UNITS = {"ATM", "BAR", "MCC"}
ENERGY_UNITS = {"CM-1", "KCAL", "KJOU"}
ROT_UNITS = {"AMUA", "GMCM", "CM-1", "MHZ", "GHZ"}
GROUPS = [
    {"REV", "NOREV"},
    {"FAST", "SLOW"},
    {"NOTUN", "TUN"},
    {"NOCENT", "CENT1", "CENT2", "CENTX"},
]
SOURCE_HINTS = {"SUM", "CRP", "ILT", "K", "KE", "K(E)", "RKE"}


def split_line(line: str) -> list[str]:
    return shlex.split(line, posix=False)


def atom(token: str) -> str:
    return token.strip().strip("'\"")


def as_float(token: str) -> float:
    return float(atom(token).replace("D", "E").replace("d", "e"))


def as_int(token: str) -> int:
    return int(float(atom(token)))


def parse_dat(path: Path) -> dict:
    raw_lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    lines = [ln.strip() for ln in raw_lines if ln.strip()]
    issues: list[str] = []
    warnings: list[str] = []
    if not path.read_text(encoding="utf-8", errors="replace").endswith(("\n", "\r\n")):
        warnings.append("File has no trailing newline; FORTRAN READ statements can be sensitive to this.")

    cursor = 0
    if len(lines) < 7:
        raise SystemExit("Input is too short to be a MultiWell data file.")

    title = lines[cursor]
    cursor += 1
    array_line = split_line(lines[cursor])
    cursor += 1
    unit_line = [atom(x).upper() for x in split_line(lines[cursor])]
    cursor += 1
    if len(unit_line) < 3:
        issues.append("Line 3 should contain pressure, energy, and rotational units.")
    else:
        if unit_line[0] not in PRESSURE_UNITS:
            issues.append(f"Unsupported pressure unit {unit_line[0]!r}; MultiWell 2023 accepts ATM, BAR, MCC.")
        if unit_line[1] not in ENERGY_UNITS:
            issues.append(f"Unsupported energy unit {unit_line[1]!r}; expected CM-1, KCAL, or KJOU.")
        if unit_line[2] not in ROT_UNITS:
            issues.append(f"Unsupported rotational unit {unit_line[2]!r}.")

    temps = split_line(lines[cursor])
    cursor += 1
    npres = as_int(split_line(lines[cursor])[0])
    cursor += 1
    pressures = split_line(lines[cursor])
    cursor += 1
    if len(pressures) != npres:
        issues.append(f"Np={npres}, but pressure line contains {len(pressures)} values.")

    counts = split_line(lines[cursor])
    cursor += 1
    nwells, nprods = as_int(counts[0]), as_int(counts[1])

    wells = []
    products = []
    for _ in range(nwells):
        parts = split_line(lines[cursor])
        cursor += 1
        if len(parts) < 7:
            issues.append(f"Well line is short: {parts}")
        wells.append({"index": as_int(parts[0]), "name": atom(parts[1]), "energy": as_float(parts[2])})
    for _ in range(nprods):
        parts = split_line(lines[cursor])
        cursor += 1
        if len(parts) < 3:
            issues.append(f"Product line is short: {parts}")
        products.append({"index": as_int(parts[0]), "name": atom(parts[1]), "energy": as_float(parts[2])})

    species_by_index = {row["index"]: row["name"] for row in wells + products}
    expected = set(range(1, nwells + nprods + 1))
    found = set(species_by_index)
    if found != expected:
        issues.append(f"Species numbering should be contiguous {sorted(expected)}, found {sorted(found)}.")

    collider_line = split_line(lines[cursor])
    cursor += 1
    for _ in range(nwells):
        if cursor >= len(lines):
            issues.append("Missing collision model lines for wells.")
            break
        coll = split_line(lines[cursor])
        cursor += 1
        if len(coll) < 4:
            issues.append(f"Collision parameter line is short: {coll}")
        if cursor >= len(lines):
            issues.append("Missing collision model keyword line, e.g. 'LJ'.")
            break
        model = atom(split_line(lines[cursor])[0]).upper()
        cursor += 1
        if model not in {"LJ", "EXP", "COLL"}:
            warnings.append(f"Unusual collision model keyword {model!r}; verify against the manual.")

    if cursor >= len(lines):
        raise SystemExit("No reaction block found.")
    nrxn = as_int(split_line(lines[cursor])[0])
    cursor += 1
    reactions = []
    for _ in range(nrxn):
        if cursor >= len(lines):
            issues.append(f"NReactions={nrxn}, but the file ended early.")
            break
        parts = split_line(lines[cursor])
        cursor += 1
        if len(parts) < 14:
            issues.append(f"Reaction line is short: {parts}")
            continue
        reactant_idx = as_int(parts[0])
        product_idx = as_int(parts[1])
        ts_name = atom(parts[2])
        e0 = as_float(parts[8])
        keywords = [atom(x).upper() for x in parts[9:]]
        if reactant_idx not in species_by_index:
            issues.append(f"Reaction uses unknown reactant index {reactant_idx}: {parts}")
        if product_idx not in species_by_index:
            issues.append(f"Reaction uses unknown product index {product_idx}: {parts}")
        if e0 < 0:
            issues.append(f"Reaction {reactant_idx}->{product_idx} has negative E0={e0}.")
        for group in GROUPS:
            hits = [kw for kw in keywords if kw in group]
            if len(hits) != 1:
                issues.append(f"Reaction {reactant_idx}->{product_idx} should contain one of {sorted(group)}, found {hits}.")
        if not any(kw in SOURCE_HINTS for kw in keywords):
            warnings.append(f"Reaction {reactant_idx}->{product_idx} has no recognized rate-source keyword in {keywords}.")
        density_candidates = [
            path.parent / f"{ts_name}.dens",
            path.parent / "DensData" / f"{ts_name}.dens",
            path.parent / "vibs" / f"{ts_name}.dens",
        ]
        if "SUM" in keywords and not any(p.exists() for p in density_candidates):
            warnings.append(f"SUM reaction uses TS {ts_name!r}, but no matching .dens file was found near the input.")
        reactions.append(
            {
                "from_index": reactant_idx,
                "to_index": product_idx,
                "from": species_by_index.get(reactant_idx, ""),
                "to": species_by_index.get(product_idx, ""),
                "ts": ts_name,
                "A": as_float(parts[7]),
                "E0": e0,
                "keywords": keywords,
            }
        )

    return {
        "path": str(path),
        "title": title,
        "array_line": array_line,
        "units": unit_line,
        "temperatures": temps,
        "pressures": pressures,
        "collider_line": collider_line,
        "wells": wells,
        "products": products,
        "reactions": reactions,
        "issues": issues,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dat", type=Path, help="Path to multiwell.dat")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of a text report")
    args = parser.parse_args()

    result = parse_dat(args.dat)
    if args.json:
        print(json.dumps(result, indent=2))
        return 1 if result["issues"] else 0

    print(f"MultiWell DAT audit: {result['path']}")
    print(f"Title: {result['title']}")
    print(f"Units: {' '.join(result['units'])}")
    print(f"Wells: {len(result['wells'])}; products: {len(result['products'])}; reactions: {len(result['reactions'])}")
    for rxn in result["reactions"]:
        print(
            f"  {rxn['from_index']:02d}->{rxn['to_index']:02d} "
            f"{rxn['from']} -> {rxn['to']} via {rxn['ts']}: A={rxn['A']:.6g}, E0={rxn['E0']:.6g}, "
            f"keywords={'/'.join(rxn['keywords'])}"
        )
    if result["issues"]:
        print("\nISSUES")
        for msg in result["issues"]:
            print(f"- {msg}")
    if result["warnings"]:
        print("\nWARNINGS")
        for msg in result["warnings"]:
            print(f"- {msg}")
    if not result["issues"] and not result["warnings"]:
        print("\nNo structural issues detected.")
    return 1 if result["issues"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
