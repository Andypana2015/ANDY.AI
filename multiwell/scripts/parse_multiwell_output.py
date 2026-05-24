#!/usr/bin/env python
"""Extract the canonical rate table from multiwell.out/rate/flux files."""

from __future__ import annotations

import argparse
import csv
import re
import shlex
import sys
from pathlib import Path


LABEL_RE = re.compile(r"\b\d{2}-->\d{2}\b")


def atom(token: str) -> str:
    return token.strip().strip("'\"")


def split_line(line: str) -> list[str]:
    return shlex.split(line, posix=False)


def parse_dat_map(path: Path) -> dict[str, tuple[str, str]]:
    lines = [ln.strip() for ln in path.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
    cursor = 0
    cursor += 1  # title
    cursor += 1  # arrays
    cursor += 1  # units
    cursor += 1  # temps
    npres = int(float(atom(split_line(lines[cursor])[0])))
    cursor += 1
    cursor += 1  # pressure line
    counts = split_line(lines[cursor])
    cursor += 1
    nwells, nprods = int(float(atom(counts[0]))), int(float(atom(counts[1])))
    names: dict[int, str] = {}
    for _ in range(nwells + nprods):
        parts = split_line(lines[cursor])
        cursor += 1
        names[int(float(atom(parts[0])))] = atom(parts[1])
    cursor += 1  # collider
    for _ in range(nwells):
        cursor += 2
    nrxn = int(float(atom(split_line(lines[cursor])[0])))
    cursor += 1
    mapping: dict[str, tuple[str, str]] = {}
    for _ in range(nrxn):
        parts = split_line(lines[cursor])
        cursor += 1
        i = int(float(atom(parts[0])))
        j = int(float(atom(parts[1])))
        keywords = {atom(x).upper() for x in parts[9:]}
        mapping[f"{i:02d}-->{j:02d}"] = (names.get(i, ""), names.get(j, ""))
        if "REV" in keywords:
            mapping[f"{j:02d}-->{i:02d}"] = (names.get(j, ""), names.get(i, ""))
    return mapping


def tokens_after_colon(line: str) -> list[str]:
    return line.split(":", 1)[1].split() if ":" in line else []


def parse_rate_table(path: Path) -> list[dict[str, str]]:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    start = None
    for idx, line in enumerate(lines):
        if "REACTION RATE CONSTANTS" in line and "Canonical" in line:
            start = idx
            break
    if start is None:
        raise SystemExit(f"No canonical reaction-rate table found in {path}")

    labels: list[str] = []
    rows: dict[str, list[str]] = {}
    for line in lines[start : start + 80]:
        found = LABEL_RE.findall(line)
        if found:
            labels = found
            continue
        stripped = line.strip()
        for key in ["TS_Name", "Eo(kcal)", "k(inf)", "A(inf)", "E(inf)kcal", "WARNING!!!"]:
            if stripped.startswith(key):
                rows[key] = tokens_after_colon(stripped)
    if not labels:
        raise SystemExit(f"Found rate-table heading in {path}, but no reaction labels.")

    out = []
    for idx, label in enumerate(labels):
        rec = {"label": label}
        for key, values in rows.items():
            rec[key] = values[idx] if idx < len(values) else ""
        out.append(rec)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="multiwell.out, multiwell.rate, or multiwell.flux")
    parser.add_argument("--dat", type=Path, help="Optional matching multiwell.dat for species-name mapping")
    args = parser.parse_args()

    records = parse_rate_table(args.output)
    mapping = parse_dat_map(args.dat) if args.dat else {}
    fields = ["label", "from", "to", "TS_Name", "Eo(kcal)", "k(inf)", "A(inf)", "E(inf)kcal", "WARNING!!!"]
    writer = csv.DictWriter(sys.stdout, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for rec in records:
        src, dst = mapping.get(rec["label"], ("", ""))
        row = {
            "label": rec["label"],
            "from": src,
            "to": dst,
            "TS_Name": rec.get("TS_Name", ""),
            "Eo(kcal)": rec.get("Eo(kcal)", ""),
            "k(inf)": rec.get("k(inf)", ""),
            "A(inf)": rec.get("A(inf)", ""),
            "E(inf)kcal": rec.get("E(inf)kcal", ""),
            "WARNING!!!": rec.get("WARNING!!!", ""),
        }
        writer.writerow(row)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
