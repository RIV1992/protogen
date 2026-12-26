"""Test recounting and information loss. Annotations here are synthetic."""
from copy import deepcopy
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/compare_readings.py"
compare = runpy.run_path(str(SCRIPT))["compare"]


def fixture():
    full = dict(title="Reading", rows=[["Low", "2 cm"], ["High", "4 cm"]],
                foot="Units in cm", scores=[1, 1])
    shorter = dict(full, foot="")
    missing = dict(shorter, rows=[["Low", "2 cm"], ["High", "4"]], scores=[1, 0])
    cards = {"original": [full, full], "trim": [shorter, missing]}
    return dict(arms=list(cards), repeats=2,
                tasks={"units": dict(checks=2, critical=[2], cards=cards)})


class EconomyTests(unittest.TestCase):
    def test_savings_do_not_hide_loss_in_one_standalone_row(self):
        data = fixture()
        original = deepcopy(data)
        r = compare(data)
        self.assertEqual(original, data)
        self.assertEqual(r["totals"]["original"]["words"], 20)
        self.assertEqual(r["totals"]["trim"], dict(words=13, rows=4, complete=1,
                         attempts=2, met=3, checks=4, critical_misses=1))
        self.assertEqual(r["failures"], [dict(task="units", arm="trim", attempt=2,
                                               missed=[2], critical=[2])])

    def test_reports_each_task_even_when_totals_tie(self):
        data = fixture()
        other = deepcopy(data["tasks"]["units"])
        cards = other["cards"]
        cards["trim"], cards["original"] = cards["original"], cards["trim"]
        data["tasks"]["reversed"] = other
        r = compare(data)
        self.assertEqual(r["totals"]["original"], r["totals"]["trim"])
        self.assertEqual(r["by_task"]["reversed"]["original"]["critical_misses"], 1)
        self.assertEqual(len(r["failures"]), 2)

    def test_missing_and_invalid_records_are_not_passes(self):
        for change in (
            lambda x: x.update(repeats=True),
            lambda x: x.update(arms=["original", "original"]),
            lambda x: x["tasks"]["units"].update(critical=[0]),
            lambda x: x["tasks"]["units"]["cards"].pop("original"),
            lambda x: x["tasks"]["units"]["cards"]["trim"].pop(),
            lambda x: x["tasks"]["units"]["cards"]["trim"][1].update(scores=[1]),
            lambda x: x["tasks"]["units"]["cards"]["trim"][1].update(scores=[True, 1]),
            lambda x: x["tasks"]["units"]["cards"]["trim"][1].update(rows=[[" ", "cm"]]),
        ):
            data = fixture()
            change(data)
            with self.assertRaises(ValueError):
                compare(data)

    def test_cli_and_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "cards.json"
            for text, expected in ((json.dumps(fixture()), 0), ('{"a":1,"a":2}', 2)):
                path.write_text(text, encoding="utf-8")
                r = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), str(path)],
                                   capture_output=True, text=True, timeout=10)
                self.assertEqual(r.returncode, expected, r.stderr)
                if expected == 0:
                    self.assertEqual(json.loads(r.stdout), compare(fixture()))
                else:
                    self.assertIn("duplicate", json.loads(r.stderr)["error"])

    def test_documented_example_replays_with_the_stated_counts(self):
        doc = (ROOT / "docs/reading-comparison.md").read_text(encoding="utf-8")
        data = json.loads(doc.split("```json\n")[1].split("\n```")[0])
        result = compare(data)
        self.assertEqual(result["totals"]["original"]["words"], 10)
        self.assertEqual(result["totals"]["trim"]["words"], 6)
        self.assertEqual(result["failures"][0]["critical"], [2])

    def test_exported_fragment_cannot_borrow_its_unit_from_a_neighbor(self):
        # Inspect actual output strings separately, before considering the word count.
        path = Path("skills/protogen/scripts/check_exports.py")
        for root in (ROOT, ROOT / "locales/ru"):
            checker = runpy.run_path(str(root / path))
            plan = checker["checklist"]({"pages": [
                {"id": "l", "anchor": "Low", "claims": ["2 cm"]},
                {"id": "h", "anchor": "High", "claims": ["4 cm"]},
            ]})
            def verify(texts):
                return checker["compare"](plan, len(texts), texts.__getitem__)
            self.assertEqual(verify(["Low 2 cm", "High 4 cm"])["status"], "pass")
            lost = verify(["Low 2 cm. Also 4 cm", "High 4"])
            self.assertEqual((lost["status"], lost["id"], lost["reason"]),
                             ("fail", "h", "missing_claim"))

    def test_both_editions_route_local_shortening_and_scope_checks(self):
        for root, route, isolation, exception in [
            (ROOT, "Shorten an explanation", "forwarded", "exception"),
            (ROOT / "locales/ru", "Сократить объяснение", "пересылке", "исключение"),
        ]:
            package = root / "skills/protogen"
            core = (package / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(any(route in line and "](references/writing.md)" in line
                                for line in core.splitlines()))
            for file, phrase in [("writing.md", isolation), ("workflows.md", exception)]:
                self.assertIn(phrase, (package / "references" / file).read_text(encoding="utf-8"))
            self.assertFalse((package / "scripts" / SCRIPT.name).exists())
