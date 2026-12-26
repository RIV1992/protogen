#!/usr/bin/env python3
"""Validate a portable or platform copy of Protogen with Python's standard library.

Checks structure and references, not scientific accuracy, visual quality, or STE
conformance. The metadata parser supports only the YAML subset used here.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import string
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
SKILL = Path("skills/protogen")
PORTABLE_FILES = {
    "SKILL.md", "agents/openai.yaml", "scripts/check_mark.py", "scripts/check_paths.py", "scripts/check_exports.py", "scripts/check_svg.js",
    *(f"references/{name}.md" for name in (
        "arguments", "concepts", "mechanisms", "media", "models", "quality",
        "quantitative", "selection", "sources", "time-series", "workflows", "writing",
    )),
}
ICON = "assets/icon.svg"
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
    if value.startswith("#"):
        return ""
    if value.startswith(("[", "{", "&", "*", "!", "|", ">")):
        raise ValueError("only scalar text metadata is supported")
    value = re.split(r"\s+#", value, maxsplit=1)[0].rstrip()
    if re.search(r":(?:\s|$)|^[-?](?:\s|$)", value):
        raise ValueError("nested metadata is not supported")
    if value.lower() in {"null", "~", "true", "false"}:
        raise ValueError("metadata values must be text; quote null and boolean words")
    return value


def mapping(lines: list[str]) -> dict[str, str]:
    """Read a flat YAML mapping with block scalars and wrapped plain text."""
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
            if not fields[key] or value.startswith(('"', "'")):
                continue
            # Only adjacent indented lines can continue a plain scalar. A comment
            # ends it. Never fold a nested field or a list into the prompt.
            while index < len(lines) and lines[index].startswith("  "):
                tail = lines[index].strip()
                if not tail or tail.startswith("#") or re.search(r"\s+#", value):
                    break
                if tail.startswith(('"', "'")) or "\t" in lines[index]:
                    raise ValueError(f"unsupported metadata continuation: {tail!r}")
                fields[key] += " " + scalar(tail)
                value = tail
                index += 1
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


def interface(text: str, *, platform: bool | None = None) -> dict[str, str]:
    """Read either card. Package validation specifies which form is expected."""
    sections: dict[str, list[str]] = {}
    section = None
    for line in text.splitlines():
        if line in {"interface:", "policy:"}:
            section = line[:-1]
            if section in sections:
                raise ValueError(f"duplicate metadata section: {section}")
            sections[section] = []
        elif section and (not line.strip() or line.startswith("  ")):
            sections[section].append(line[2:])
        elif line.strip() and not line.lstrip().startswith("#"):
            raise ValueError(f"unsupported card line: {line!r}")
    if "interface" not in sections:
        raise ValueError("agents/openai.yaml needs an interface mapping")
    fields = mapping(sections["interface"])
    allowed = {"display_name", "short_description", "default_prompt"}
    if platform is None:
        platform = "policy" in sections
    if platform:
        for key in ("icon_small", "icon_large"):
            if fields.get(key) != ICON:
                raise ValueError(f"{key} must point to {ICON}")
            allowed.add(key)
        validate_policy(sections.get("policy", []))
    elif "policy" in sections:
        raise ValueError("policy belongs to the platform card")
    if extra := fields.keys() - allowed:
        raise ValueError(f"unexpected interface fields: {sorted(extra)}")
    return fields


def validate_policy(lines: list[str]) -> None:
    """Check the platform's product list and boolean, independent of product names."""
    products: set[str] = set()
    in_products = seen_products = seen_implicit = False
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line == "products:" and not seen_products:
            in_products = seen_products = True
        elif in_products and (item := re.fullmatch(r"(?:  )?- ([a-z][a-z0-9_-]*)", line)):
            if item[1] in products:
                raise ValueError("duplicate product in policy")
            products.add(item[1])
        elif not seen_implicit and re.fullmatch(r"allow_implicit_invocation: (true|false)", line):
            in_products = False
            seen_implicit = True
        else:
            raise ValueError(f"unsupported policy line: {line!r}")
    if not products or not seen_implicit:
        raise ValueError("platform policy needs products and allow_implicit_invocation")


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


def validate(root: Path, *, platform: bool = False) -> list[str]:
    """Validate a portable project root or the platform skill directory itself."""
    try:
        root = root.resolve()
        package = root if platform else (root / SKILL).resolve()
    except (OSError, RuntimeError) as error:
        return [f"{SKILL}: invalid package directory: {error}"]
    errors: list[str] = []
    if not package.is_relative_to(root):
        return [f"{SKILL}: package directory escapes the validation root"]
    expected = PORTABLE_FILES | {ICON} if platform else PORTABLE_FILES
    files: set[str] = set()

    def read(relative: str) -> str | None:
        try:
            path = package / relative
            if not path.resolve().is_relative_to(package):
                raise ValueError("file escapes the installed package")
            if not path.is_file():
                raise ValueError("expected a regular file")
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
            fields = interface(metadata, platform=platform)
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
        if path.is_dir() and not path.is_symlink():
            continue
        if not path.is_file():
            errors.append(f"{relative}: unexpected package entry")
            continue
        files.add(relative.as_posix())
        if relative.as_posix() not in expected:
            errors.append(f"{relative}: unexpected package file")
            continue
        text = read(relative.as_posix())
        if text is None:
            continue
        if relative.as_posix() == ICON:
            try:
                if ElementTree.fromstring(text).tag not in {"svg", "{http://www.w3.org/2000/svg}svg"}:
                    errors.append(f"{relative}: expected an SVG icon")
            except ElementTree.ParseError as error:
                errors.append(f"{relative}: invalid SVG: {error}")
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
    errors.extend(f"{name}: missing package file" for name in sorted(expected - files))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--root", type=Path, default=ROOT, help="directory containing skills/protogen")
    source.add_argument("--platform", type=Path, metavar="DIR",
                        help="platform skill directory containing SKILL.md, its card and icon")
    args = parser.parse_args()
    errors = validate(args.platform, platform=True) if args.platform else validate(args.root)
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        return 1
    print("Package checks passed. Scientific and visual quality require separate review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
