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
import string
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
SKILL = Path("skills/protogen")
LINK = re.compile(r"!?\[[^\]\n]*\]\(")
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
    value = value.split(" #", 1)[0].rstrip()
    if value.lower() in {"null", "~", "true", "false"}:
        raise ValueError("metadata values must be text; quote null and boolean words")
    return value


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


def link_targets(text: str):
    """Read inline destinations and reference definitions, not full Markdown.

    Inline destinations may use angle brackets, escaped punctuation, and balanced
    parentheses. Titles after a destination are not part of the file path.
    """
    for match in LINK.finditer(text):
        start = match.end()
        while start < len(text) and text[start] in " \t":
            start += 1
        if start == len(text):
            continue
        if text[start] == "<":
            end = start + 1
            while end < len(text) and text[end] not in ">\n":
                end += 2 if text[end] == "\\" else 1
            if end < len(text) and text[end] == ">":
                yield text[start + 1:end]
            continue
        end, depth = start, 0
        while end < len(text):
            char = text[end]
            if char == "\\" and end + 1 < len(text):
                end += 2
                continue
            if char == "(":
                depth += 1
            elif char == ")":
                if depth == 0:
                    break
                depth -= 1
            elif char.isspace():
                break
            end += 1
        if end < len(text) and depth == 0:
            yield text[start:end]
    for target in DEFINITION.findall(text):
        yield target[1:-1] if target.startswith("<") else target


def validate(root: Path) -> list[str]:
    try:
        root = root.resolve()
        package = (root / SKILL).resolve()
    except (OSError, RuntimeError) as error:
        return [f"{SKILL}: invalid package directory: {error}"]
    errors: list[str] = []
    if not package.is_relative_to(root):
        return [f"{SKILL}: package directory escapes the validation root"]

    def read(relative: str) -> str | None:
        try:
            path = package / relative
            if not path.resolve().is_relative_to(package):
                raise ValueError("file escapes the installed package")
            text = path.read_text(encoding="utf-8")
            if not text.strip():
                raise ValueError("file is empty")
            return text
        except (OSError, UnicodeError, ValueError, RuntimeError) as error:
            errors.append(f"{relative}: {error}")
            return None

    core = read("SKILL.md")
    if core is not None:
        try:
            fields = frontmatter(core)
            if fields.get("name") != "protogen":
                errors.append("SKILL.md: name must be protogen")
            description = fields.get("description", "")
            if not description.strip():
                errors.append("SKILL.md: description is required")
            elif len(description) > 1024:
                errors.append("SKILL.md: description exceeds 1024 characters")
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
            if not re.search(r"(?<![\w$-])\$protogen(?![\w$-])", fields.get("default_prompt", "")):
                errors.append("agents/openai.yaml: default_prompt must invoke $protogen")
        except ValueError as error:
            errors.append(f"agents/openai.yaml: {error}")

    for path in sorted(package.rglob("*")):
        relative = path.relative_to(package)
        try:
            resolved = path.resolve(strict=path.is_symlink())
        except (OSError, RuntimeError) as error:
            errors.append(f"{relative}: invalid package symlink: {error}")
            continue
        if not resolved.is_relative_to(package):
            errors.append(f"{relative}: package entry escapes the installed package")
            continue
        if path.is_symlink() and path.readlink().is_absolute():
            errors.append(f"{relative}: nonportable absolute symlink")
            continue
        if not path.is_file():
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
        for raw in link_targets(prose):
            target = re.sub(r"\\([" + re.escape(string.punctuation) + r"])", r"\1", raw)
            try:
                parsed = urlsplit(target)
            except ValueError as error:
                errors.append(f"{relative}: invalid link target {target!r}: {error}")
                continue
            if parsed.scheme.lower() == "file" or re.match(r"^[A-Za-z]:[\\/]", target):
                errors.append(f"{relative}: nonportable local link: {target}")
                continue
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            try:
                resolved = (path.parent / unquote(parsed.path)).resolve()
            except (OSError, RuntimeError, ValueError) as error:
                errors.append(f"{relative}: invalid local link {target!r}: {error}")
                continue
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
