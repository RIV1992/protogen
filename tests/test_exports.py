"""Standalone export checks against expectations fixed independently of the PDF."""
import importlib.util
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = (ROOT / "skills/protogen", ROOT / "locales/ru/skills/protogen")
SCRIPT = "scripts/check_exports.py"
CHECK = runpy.run_path(str(EDITIONS[0] / SCRIPT))
PLAN = {"pages": [
    {"id": "base", "anchor": "Base case", "claims": ["+5 000 €"]},
    {"id": "loss", "anchor": "Loss scenario", "claims": ["−15 000 €", "No payout"]},
]}
BASE = "Base case\nNet result +5 000 €"
LOSS = "Loss scenario\nNet result −15 000 €\nNo payout"


def compare(*texts, plan=PLAN):
    return CHECK["compare"](CHECK["checklist"](plan), len(texts), texts.__getitem__)


def cli(folder, plan, code, package=EDITIONS[0], isolated=False):
    expected = folder / "expected.json"
    expected.write_text(plan if isinstance(plan, str) else json.dumps(plan), encoding="utf-8")
    flags = ["-S"] if isolated else []
    result = subprocess.run([sys.executable, "-I", "-B", *flags, SCRIPT,
                             expected, folder / "file.pdf"], cwd=package, capture_output=True,
                            encoding="utf-8", timeout=15)
    if result.returncode != code:
        raise AssertionError((result.returncode, result.stdout, result.stderr))
    report = json.loads(result.stdout)
    if report["status"] != ("pass", "fail", "unverified")[code]:
        raise AssertionError(report)
    return report


class ChecklistTests(unittest.TestCase):
    def test_packages_and_documented_examples(self):
        self.assertEqual((EDITIONS[0] / SCRIPT).read_bytes(), (EDITIONS[1] / SCRIPT).read_bytes())
        for package in EDITIONS:
            guide = (package / "references/quality.md").read_text(encoding="utf-8")
            self.assertIn(f"](../{SCRIPT})", guide)
            self.assertIn(f"python3 -I -B {SCRIPT} expected.json file.pdf", guide)
            plan = json.loads(re.search(r"```json\n(.*?)\n```", guide, re.S)[1])
            pages = (BASE, LOSS) if package == EDITIONS[0] else (
                "Базовый сценарий\nЧистый результат +5 000 €",
                "Сценарий убытка\nЧистый результат −15 000 €\nВыплаты нет",
            )
            self.assertEqual(compare(*pages, plan=plan)["status"], "pass")

    def test_pages_are_ordered_complete_and_distinct(self):
        cases = [
            ([BASE], 2, "loss", "page_count"),
            ([LOSS], 1, "base", "page_anchor"),
            ([BASE, LOSS, LOSS], 3, None, "page_count"),
            ([BASE, BASE], 2, "loss", "page_anchor"),
            ([LOSS, BASE], 1, "base", "page_anchor"),
            ([BASE + "\nLoss scenario", LOSS], 1, "base", "page_anchor"),
            ([BASE, LOSS + "\nLoss scenario"], 2, "loss", "page_anchor"),
        ]
        for pages, number, uid, reason in cases:
            with self.subTest(pages=pages):
                result = compare(*pages)
                self.assertEqual((result["status"], result["reason"], result["page"], result["id"]),
                                 ("fail", reason, number, uid))

    def test_each_claim_belongs_to_its_own_page(self):
        for changed in ("15 000 €", "−115 000 €", "−15 000 $", ""):
            with self.subTest(changed=changed):
                result = compare(BASE + "\n−15 000 €", f"Loss scenario\n{changed}\nNo payout\nPRIVATE")
                self.assertEqual(result["reason"], "missing_claim")
                self.assertEqual(result["expected"], "−15 000 €")
                self.assertEqual(result["actual"], {"matches": 0})
                self.assertNotIn("PRIVATE", json.dumps(result))
        self.assertEqual(compare(BASE, LOSS.replace("No payout", "Payout"))["expected"], "No payout")

    def test_number_boundaries_and_whitespace(self):
        self.assertEqual(compare(BASE, "Loss\nscenario −15\u202f000\xa0€ No  payout")["status"], "pass")
        changes = {
            "15 €": ("115 €", "0.15 €", "0,15 €", "−15 €", "- 15 €", "−\xa015 €", "15 €/h"),
            "15": ("150", "15,5", "15.5", "15 000"),
            "15 mg": ("15 mg/L", "15 mgx"),
        }
        for expected, replacements in changes.items():
            plan = {"pages": [{"id": "test", "anchor": "Test", "claims": [expected]}]}
            self.assertEqual(compare("Test " + expected, plan=plan)["status"], "pass")
            for actual in replacements:
                with self.subTest(actual=actual):
                    self.assertEqual(compare("Test " + actual, plan=plan)["reason"], "missing_claim")

    def test_unavailable_page_stays_unverified(self):
        for text in ("", "  \n", "\ufffd"):
            result = compare(BASE, text)
            self.assertEqual((result["status"], result["page"], result["id"]),
                             ("unverified", 2, "loss"))

    def test_invalid_or_empty_expectations_cannot_pass(self):
        first, second = PLAN["pages"]
        for item in ({"id": "base"}, {"anchor": "Base\xa0case"}, {"claims": []},
                     {"claims": "text"}, {"claims": [1]}, {"claims": [" "]}, {"extra": 1}):
            with self.subTest(item=item), self.assertRaises(ValueError):
                CHECK["checklist"]({"pages": [first, second | item]})
        with tempfile.TemporaryDirectory() as folder:
            for bad in ({"pages": []}, "{", '{"pages":[],"pages":[]}'):
                self.assertEqual(cli(Path(folder), bad, 2)["reason"], "invalid_checklist")

    def test_without_site_packages(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(cli(Path(folder), PLAN, 2, isolated=True)["reason"], "reader_unavailable")


@unittest.skipUnless(importlib.util.find_spec("pymupdf"), "optional PyMuPDF reader")
class PdfTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def export(self, texts, hidden=False):
        import pymupdf
        with pymupdf.open() as doc:
            for text in texts:
                page = doc.new_page()
                if text is None:
                    # The page contains a raster image only.
                    page.insert_image(page.rect, pixmap=doc[0].get_pixmap())
                    continue
                writer = pymupdf.TextWriter(page.rect)
                for i, line in enumerate(text.splitlines()):
                    writer.append((40, 40 + i * 22), line)
                writer.write_text(page, render_mode=3 if hidden else 0)
            doc.save(str(self.folder / "file.pdf"))

    def test_cli_with_real_pdf_copies(self):
        for pages, code, reason in (
            ([BASE, LOSS], 0, None),
            ([BASE, BASE], 1, "page_anchor"),
            ([LOSS, BASE], 1, "page_anchor"),
            ([BASE, "Loss scenario\nNo payout"], 1, "missing_claim"),
            ([BASE, LOSS.replace("€", "$")], 1, "missing_claim"),
            ([BASE, None], 2, "unreadable_text_layer"),
        ):
            with self.subTest(pages=pages):
                self.export(pages)
                report = cli(self.folder, PLAN, code)
                self.assertEqual(report.get("reason"), reason)
                if code == 0:
                    self.assertEqual(cli(self.folder, PLAN, 0, EDITIONS[1]), report)

    def test_hidden_text_demonstrates_scope_limit(self):
        self.export([BASE, LOSS], hidden=True)
        self.assertEqual(cli(self.folder, PLAN, 0)["scope"], "pdf_text_layer_only")

    def test_malformed_pdf(self):
        (self.folder / "file.pdf").write_bytes(b"%PDF-1.7\ntruncated")
        self.assertEqual(cli(self.folder, PLAN, 2)["reason"], "pdf_read_error")


if __name__ == "__main__":
    unittest.main()
