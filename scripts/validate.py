#!/usr/bin/env python3
"""Validate Protogen's portable package with Python's standard library.

Checks structure and references, not scientific accuracy, visual quality, or STE
conformance. The metadata parser supports the scalar YAML subset used here.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
SKILL = Path("skills/protogen")
LINK = re.compile(r"!?\[[^\]\n]*\]\(\s*(<[^>\n]+>|[^)\n]+)\s*\)")
DEFINITION = re.compile(r"^\s{0,3}\[[^\]\n]+\]:\s*(<[^>\n]+>|\S+)", re.M)
PRIVATE = re.compile(
    r"sandbox:/|/(?:workspace|Users)/|/root/\.codex/|"
    r"\blibfile_[A-Za-z0-9_]+|\bfile_[0-9a-f]{16,}|"
    r"\bskill-[0-9a-f]{24,}|<OWNER>|YOUR_GITHUB_USERNAME"
)


def scalar(value: str) -> str:
    """Read plain, JSON-style double-quoted, or YAML single-quoted text."""
    value = value.strip()
    if value.startswith('"'):
        parsed = json.loads(value)
        if not isinstance(parsed, str):
            raise ValueError("metadata values must be strings")
        return parsed
    if value.startswith("'"):
        if not value.endswith("'") or len(value) < 2:
            raise ValueError("unclosed quoted metadata value")
        return value[1:-1].replace("''", "'")
    if value.startswith(("[", "{", "&", "*", "!")):
        raise ValueError("only scalar text metadata is supported")
    return value.split(" #", 1)[0].rstrip()


def mapping(lines: list[str]) -> dict[str, str]:
    """Read a flat YAML mapping, including indented block scalar values."""
    fields: dict[str, str] = {}
    index = 0
    while index < len(lines):
        line = lines[index]
        index += 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_-]*):\s*(.*)", line)
        if not match:
            raise ValueError(f"unsupported metadata line: {line!r}")
        key, value = match.groups()
        if key in fields:
            raise ValueError(f"duplicate metadata field: {key}")
        if value in {">", ">-", ">+", "|", "|-", "|+"}:
            block = []
            while index < len(lines) and (not lines[index].strip() or lines[index].startswith(" ")):
                block.append(lines[index].strip())
                index += 1
            fields[key] = (" " if value.startswith(">") else "\n").join(block).strip()
        else:
            fields[key] = scalar(value)
    return fields


def frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError("SKILL.md must start with YAML frontmatter")
    try:
        end = lines.index("---", 1)
    except ValueError as error:
        raise ValueError("SKILL.md frontmatter is not closed") from error
    return mapping(lines[1:end])


def interface(text: str) -> dict[str, str]:
    lines = text.splitlines()
    try:
        start = lines.index("interface:") + 1
    except ValueError as error:
        raise ValueError("agents/openai.yaml needs an interface mapping") from error
    block = []
    for line in lines[start:]:
        if line.strip() and not line.startswith("  "):
            break
        block.append(line[2:] if line.startswith("  ") else line)
    return mapping(block)


def without_fences(text: str) -> str:
    result, fence = [], ""
    for line in text.splitlines():
        match = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if match:
            marker = match.group(1)
            if not fence:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = ""
            result.append("")
        else:
            result.append("" if fence else line)
    return "\n".join(result)


def validate(root: Path) -> list[str]:
    package = (root / SKILL).resolve()
    errors: list[str] = []

    def read(relative: str) -> str | None:
        try:
            text = (package / relative).read_text(encoding="utf-8")
            if not text.strip():
                raise ValueError("file is empty")
            return text
        except (OSError, UnicodeError, ValueError) as error:
            errors.append(f"{relative}: {error}")
            return None

    core = read("SKILL.md")
    if core is not None:
        try:
            fields = frontmatter(core)
            if fields.get("name") != "protogen":
                errors.append("SKILL.md: name must be protogen")
            if not fields.get("description", "").strip():
                errors.append("SKILL.md: description is required")
            if set(fields) - {"name", "description"}:
                errors.append("SKILL.md: unexpected frontmatter fields")
        except ValueError as error:
            errors.append(f"SKILL.md: {error}")

    metadata = read("agents/openai.yaml")
    if metadata is not None:
        try:
            fields = interface(metadata)
            if fields.get("display_name") not in {"Protogen", "Протоген"}:
                errors.append("agents/openai.yaml: display_name must be Protogen or Протоген")
            if not fields.get("short_description", "").strip():
                errors.append("agents/openai.yaml: short_description is required")
            if not re.search(r"\$protogen\b", fields.get("default_prompt", "")):
                errors.append("agents/openai.yaml: default_prompt must invoke $protogen")
        except ValueError as error:
            errors.append(f"agents/openai.yaml: {error}")

    for path in sorted(package.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(package)
        if not path.resolve().is_relative_to(package):
            errors.append(f"{relative}: package file escapes the installed package")
            continue
        if path.suffix not in {".md", ".yaml", ".yml", ".json", ".txt", ".py"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            errors.append(f"{relative}: {error}")
            continue
        if re.search(r"\bTODO\b", text):
            errors.append(f"{relative}: unresolved TODO placeholder")
        if PRIVATE.search(text):
            errors.append(f"{relative}: fixed private path or identifier")
        if path.suffix != ".md":
            continue
        prose = without_fences(text)
        for raw in LINK.findall(prose) + DEFINITION.findall(prose):
            target = raw.strip()
            target = target[1:target.index(">")] if target.startswith("<") else re.split(r"\s+[\"']", target, 1)[0]
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            resolved = (path.parent / unquote(parsed.path)).resolve()
            if not resolved.is_relative_to(package):
                errors.append(f"{relative}: link escapes installed package: {target}")
            elif not resolved.exists():
                errors.append(f"{relative}: broken local link: {target}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    errors = validate(args.root)
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        return 1
    print("Package checks passed. Scientific and visual quality require separate review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
