"""Compare a standalone PDF's text layer with a pre-layout JSON checklist."""

import json
from pathlib import Path
import re
import sys
import unicodedata


def unique_fields(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("duplicate key")
    return result


def normalized(value):
    return " ".join(unicodedata.normalize("NFC", value).split())


def label(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("expected nonempty text")
    value.encode("utf-8")
    return normalized(value)


def checklist(data):
    if not isinstance(data, dict) or set(data) != {"pages"}:
        raise ValueError("expected pages")
    if not isinstance(data["pages"], list) or not data["pages"]:
        raise ValueError("empty checklist")
    pages, ids, anchors = [], set(), set()
    for item in data["pages"]:
        if not isinstance(item, dict) or set(item) != {"id", "anchor", "claims"}:
            raise ValueError("expected id, anchor, claims")
        uid, anchor = label(item["id"]), label(item["anchor"])
        if uid in ids or anchor in anchors:
            raise ValueError("duplicate id or anchor")
        ids.add(uid)
        anchors.add(anchor)
        if not isinstance(item["claims"], list) or not item["claims"]:
            raise ValueError("expected claims")
        pages.append((uid, anchor, [label(c) for c in item["claims"]]))
    return pages


def pattern(phrase):
    """Match literal text, keeping signs, decimal parts and units attached."""
    left, right = r"(?<!\w)", r"(?!\w)"
    if phrase[0].isdigit() or phrase[0] in "+-−€$£₽":
        left += r"(?<![+−±–—-])(?<![+−±–—-] )(?<!\d[.,'’])"
        if re.match(r"\d{3}(?!\d)", phrase):
            left += r"(?<!\d )"  # tail of a grouped number
    if phrase[-1].isdigit():
        right += r"(?![.,'’]\d| \d{3}(?!\d))"
    if any(c.isdigit() for c in phrase):
        right += r"(?![/⁄%‰])"
    return re.compile(left + re.escape(phrase) + right)


def issue(status, reason, expected, actual, page=None, uid=None):
    return dict(status=status, reason=reason, page=page, id=uid,
                expected=expected, actual=actual)


def compare(pages, count, extract):
    """Read each page separately. Never include extracted prose in diagnostics."""
    anchors = {name: pattern(name) for _, name, _ in pages}
    for number, (uid, anchor, claims) in enumerate(pages, 1):
        if number > count:
            return issue("fail", "page_count", len(pages), count, number, uid)
        try:
            text = normalized(extract(number - 1))
        except Exception:
            return issue("unverified", "extraction_error", "text", None, number, uid)
        if not text or "\ufffd" in text:
            return issue("unverified", "unreadable_text_layer", "text", None, number, uid)
        found = {name: hits for name, regex in anchors.items()
                 if (hits := len(regex.findall(text)))}
        if found != {anchor: 1}:
            return issue("fail", "page_anchor", {anchor: 1}, found, number, uid)
        for claim in claims:
            if not pattern(claim).search(text):
                return issue("fail", "missing_claim", claim, {"matches": 0}, number, uid)
    if count > len(pages):
        return issue("fail", "page_count", len(pages), count, len(pages) + 1)
    return dict(status="pass", pages=count, claims=sum(len(p[2]) for p in pages))


def check_pdf(pages, path):
    try:
        import pymupdf
    except (ImportError, OSError):
        return issue("unverified", "reader_unavailable", "PyMuPDF", None)
    try:
        pymupdf.TOOLS.mupdf_display_errors(False)
        pymupdf.TOOLS.mupdf_display_warnings(False)
        with pymupdf.open(path) as doc:
            if not doc.is_pdf or doc.needs_pass:
                return issue("unverified", "unsupported_input", "readable PDF", None)
            return compare(pages, len(doc), lambda i: doc[i].get_text())
    except Exception:
        return issue("unverified", "pdf_read_error", "readable PDF", None)


def run(args):
    if len(args) != 2:
        return issue("unverified", "usage", "expected.json file.pdf", None)
    try:
        raw = Path(args[0]).read_text(encoding="utf-8")
        pages = checklist(json.loads(raw, object_pairs_hook=unique_fields))
    except (OSError, ValueError, RecursionError):
        return issue("unverified", "invalid_checklist", "valid expected.json", None)
    return check_pdf(pages, args[1])


if __name__ == "__main__":
    result = run(sys.argv[1:])
    result["scope"] = "pdf_text_layer_only"
    print(json.dumps(result, ensure_ascii=False))
    sys.exit({"pass": 0, "fail": 1, "unverified": 2}[result["status"]])
