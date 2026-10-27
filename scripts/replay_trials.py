#!/usr/bin/env python3
"""Replay saved baseline code in temporary directories; compare PDF render pixels.

Requires the dependencies in docs/trials/bilingual-0.1.0/requirements.txt.
This verifies deterministic visual replay in one environment, not LLM reproducibility.
Run: python scripts/replay_trials.py [--report path.json]
"""
from concurrent.futures import ThreadPoolExecutor
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import fitz

ROOT = Path(__file__).resolve().parents[1]
TRIAL = ROOT / "docs/trials/bilingual-0.1.0"


def pixels(path):
    with fitz.open(path) as document:
        return [hashlib.sha256(page.get_pixmap(
            matrix=fitz.Matrix(96 / 72, 96 / 72), alpha=False
        ).samples).hexdigest() for page in document]


def replay(name, temporary):
    source = TRIAL / "baseline" / name
    destination = temporary / "baseline" / name
    destination.mkdir(parents=True)
    for path in source.glob("*.py"):
        shutil.copy2(path, destination / path.name)
    process = subprocess.run(
        [sys.executable, str(destination / "build.py")],
        capture_output=True, text=True, timeout=60,
    )
    result = {"case": name, "exit_code": process.returncode,
              "stderr": process.stderr, "pdf_visual_replay": {}}
    for original in sorted(source.glob("*.pdf")):
        rebuilt = destination / original.name
        if not rebuilt.exists():
            result["pdf_visual_replay"][original.name] = {"same_pixels_at_96dpi": False}
            continue
        before, after = pixels(original), pixels(rebuilt)
        result["pdf_visual_replay"][original.name] = {
            "same_pixels_at_96dpi": before == after,
            "baseline": before, "rebuilt": after,
            "same_file_bytes": original.read_bytes() == rebuilt.read_bytes(),
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="protogen-replay-") as temporary:
        temporary = Path(temporary)
        shutil.copytree(TRIAL / "inputs", temporary / "inputs")
        with ThreadPoolExecutor(max_workers=4) as pool:
            records = list(pool.map(lambda name: replay(name, temporary),
                                   ["en", "ru", "en-document", "ru-document"]))
    result = {
        "method": "Fresh-directory saved-code replay; PDF pixel comparison at 96 dpi using PyMuPDF. Byte differences may be metadata. This is not fresh LLM generation.",
        "cases": records,
    }
    text = json.dumps(result, indent=2) + "\n"
    if args.report:
        args.report.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0 if all(record["exit_code"] == 0 and record["pdf_visual_replay"]
                    and all(check["same_pixels_at_96dpi"] for check in record["pdf_visual_replay"].values())
                    for record in records) else 1


if __name__ == "__main__":
    raise SystemExit(main())
