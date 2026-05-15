#!/usr/bin/env python3
"""Lightweight MESMER XML validation without external dependencies."""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


CML_NS = "http://www.xml-cml.org/schema"
ME_NS = "http://www.chem.leeds.ac.uk/mesmer"
NS = {"cml": CML_NS, "me": ME_NS}


def tag(local: str, namespace: str = CML_NS) -> str:
    return f"{{{namespace}}}{local}"


def local_name(element: ET.Element) -> str:
    return element.tag.rsplit("}", 1)[-1]


def find_child(root: ET.Element, local: str, namespace: str | None = None) -> ET.Element | None:
    for child in root:
        if local_name(child) == local and (namespace is None or child.tag.startswith(f"{{{namespace}}}")):
            return child
    return None


def molecule_ids(molecule_list: ET.Element | None) -> set[str]:
    ids: set[str] = set()
    if molecule_list is None:
        return ids
    for molecule in molecule_list.findall(f".//{tag('molecule')}"):
        mol_id = molecule.attrib.get("id")
        if mol_id:
            ids.add(mol_id)
    return ids


def molecule_refs(root: ET.Element) -> list[tuple[str, str]]:
    refs: list[tuple[str, str]] = []
    for molecule in root.findall(f".//{tag('molecule')}"):
        ref = molecule.attrib.get("ref")
        if ref:
            refs.append((ref, local_name(molecule)))
    return refs


def validate(path: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    text = path.read_text(encoding="utf-8", errors="replace")

    if "{{" in text or "}}" in text:
        errors.append("unresolved template placeholder remains")
    if "TODO" in text:
        warnings.append("TODO marker remains")

    try:
        tree = ET.ElementTree(ET.fromstring(text))
    except ET.ParseError as exc:
        return [f"XML parse error: {exc}"], warnings

    root = tree.getroot()
    if local_name(root) != "mesmer":
        errors.append(f"root element is {local_name(root)!r}, expected 'mesmer'")
    if not root.tag.startswith(f"{{{ME_NS}}}"):
        warnings.append("root does not use the MESMER namespace from local examples")

    molecule_list = find_child(root, "moleculeList", CML_NS)
    reaction_list = find_child(root, "reactionList", CML_NS)
    conditions = find_child(root, "conditions", ME_NS)
    control = find_child(root, "control", ME_NS)

    if molecule_list is None:
        errors.append("missing moleculeList")
    if reaction_list is None:
        errors.append("missing reactionList")
    if conditions is None:
        errors.append("missing me:conditions")
    if control is None:
        warnings.append("missing me:control")

    ids = molecule_ids(molecule_list)
    if not ids:
        errors.append("no molecule id values found")

    missing_refs = sorted({ref for ref, _ in molecule_refs(root) if ref not in ids})
    for ref in missing_refs:
        errors.append(f"molecule ref has no matching id: {ref}")

    if conditions is not None:
        bath = conditions.find("me:bathGas", NS)
        pts = conditions.findall(".//me:PTpair", NS)
        if bath is None or not (bath.text or "").strip():
            errors.append("me:conditions has no bath gas")
        if not pts:
            errors.append("me:conditions has no me:PTpair")

    if reaction_list is not None:
        reactions = reaction_list.findall(f".//{tag('reaction')}")
        if not reactions:
            errors.append("reactionList has no reaction elements")
        for reaction in reactions:
            rid = reaction.attrib.get("id", "<unnamed>")
            method = reaction.find("me:MCRCMethod", NS)
            ts = reaction.find("me:transitionState", NS)
            if method is not None and method.attrib.get("name") == "RRKM" and ts is None:
                errors.append(f"RRKM reaction {rid} has no me:transitionState")
            if not reaction.findall(f"{tag('reactant')}"):
                errors.append(f"reaction {rid} has no reactant")
            if not reaction.findall(f"{tag('product')}"):
                errors.append(f"reaction {rid} has no product")

    if re.search(r"\b1\.0\s+0\.5\s+0\.3\b|500\s+750\s+1000", text):
        warnings.append("default placeholder molecular data may still be present")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate MESMER XML structure.")
    parser.add_argument("xml", type=Path)
    args = parser.parse_args()

    errors, warnings = validate(args.xml)
    for warning in warnings:
        print(f"warning: {warning}")
    for error in errors:
        print(f"error: {error}", file=sys.stderr)

    if errors:
        return 1
    print("MESMER XML validation checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
