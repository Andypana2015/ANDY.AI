#!/usr/bin/env python3
"""Instantiate MESMER XML templates stored in this skill."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


PLACEHOLDER_RE = re.compile(r"\{\{([A-Za-z0-9_]+)(?:\|(.*?))?\}\}")


def default_template_dir() -> Path:
    return Path(__file__).resolve().parents[1] / "assets" / "templates"


def parse_set(values: list[str]) -> dict[str, str]:
    parsed: dict[str, str] = {}
    for item in values:
        if "=" not in item:
            raise ValueError(f"--set must be KEY=VALUE, got {item!r}")
        key, value = item.split("=", 1)
        key = key.strip().upper()
        if not key:
            raise ValueError(f"--set key is empty in {item!r}")
        parsed[key] = value
    return parsed


def render_template(text: str, values: dict[str, str]) -> tuple[str, list[str]]:
    unresolved: list[str] = []

    def replace(match: re.Match[str]) -> str:
        key = match.group(1).upper()
        default = match.group(2)
        if key in values:
            return values[key]
        if default is not None:
            return default
        unresolved.append(key)
        return match.group(0)

    return PLACEHOLDER_RE.sub(replace, text), sorted(set(unresolved))


def find_template(template: str, template_dir: Path) -> Path:
    candidate = Path(template)
    if candidate.exists():
        return candidate
    named = template_dir / template
    if named.exists():
        return named
    if not template.endswith(".xml"):
        named = template_dir / f"{template}.xml"
        if named.exists():
            return named
    raise FileNotFoundError(f"Template not found: {template}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a MESMER XML input from a template.")
    parser.add_argument("template", nargs="?", help="Template name or path")
    parser.add_argument("-o", "--output", help="Output XML path")
    parser.add_argument("--template-dir", type=Path, default=default_template_dir())
    parser.add_argument("--list", action="store_true", help="List available templates")
    parser.add_argument("--title", help="Set TITLE")
    parser.add_argument("--bath-gas", help="Set BATH_GAS")
    parser.add_argument("--temperature", help="Set TEMPERATURE")
    parser.add_argument("--pressure", help="Set PRESSURE")
    parser.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    args = parser.parse_args()

    template_dir = args.template_dir.resolve()
    if args.list:
        for path in sorted(template_dir.glob("*.xml")):
            print(path.name)
        return 0

    if not args.template:
        parser.error("template is required unless --list is used")

    try:
        values = parse_set(args.set)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    for key, attr in {
        "TITLE": args.title,
        "BATH_GAS": args.bath_gas,
        "TEMPERATURE": args.temperature,
        "PRESSURE": args.pressure,
    }.items():
        if attr is not None:
            values[key] = attr

    try:
        template_path = find_template(args.template, template_dir)
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    rendered, unresolved = render_template(template_path.read_text(encoding="utf-8"), values)
    if unresolved:
        print(f"error: unresolved placeholders: {', '.join(unresolved)}", file=sys.stderr)
        return 2

    rendered = rendered.rstrip() + "\n"
    if args.output:
        output = Path(args.output)
        output.write_text(rendered, encoding="utf-8")
        print(output)
    else:
        print(rendered.rstrip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
