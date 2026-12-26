"""Portable tools: exercise the installed entry points and independent small oracles."""

from fractions import Fraction
import importlib.util
from itertools import permutations, product
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
EDITIONS = (ROOT / "skills/protogen", ROOT / "locales/ru/skills/protogen")


def load(name):
    spec = importlib.util.spec_from_file_location(name, EDITIONS[0] / "scripts" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    # Tests must leave the installable tree byte-for-byte unchanged.
    with patch.object(sys, "dont_write_bytecode", True):
        spec.loader.exec_module(module)
    return module


def cli(package, tool, *args):
    return subprocess.run([sys.executable, "-I", "-B", "scripts/" + tool + ".py", *args],
                          cwd=package, capture_output=True, text=True, encoding="utf-8", timeout=10)


class Packages(unittest.TestCase):
    def test_tools_identical_and_reachable_from_method_only(self):
        for name, method in (("check_paths", "workflows"), ("check_mark", "quantitative")):
            rel = f"scripts/{name}.py"
            self.assertEqual((EDITIONS[0] / rel).read_bytes(), (EDITIONS[1] / rel).read_bytes())
            for package in EDITIONS:
                core = (package / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn(f"](references/{method}.md)", core)
                self.assertNotIn(rel, core)
                ref = (package / f"references/{method}.md").read_text(encoding="utf-8")
                self.assertIn(f"](../{rel})", ref)

    def test_documented_examples_and_negative_control(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "example.json"
            for package in EDITIONS:
                refs = package / "references"
                text = (refs / "workflows.md").read_text(encoding="utf-8")
                graph = json.loads(re.search(r"```json\n(.*?)\n```", text, re.S)[1])
                for code in (0, 1):
                    file.write_text(json.dumps(graph), encoding="utf-8")
                    proc = cli(package, "check_paths", file)
                    self.assertEqual(proc.returncode, code, proc.stderr)
                    result = json.loads(proc.stdout)
                    self.assertEqual(result["holds"], code == 0)
                    if code:
                        self.assertEqual(result["counterexample"]["path"], graph["edges"])
                    else:
                        graph["edges"].append([graph["require"][0], "extra", graph["forbid"][0]])
                text = (refs / "quantitative.md").read_text(encoding="utf-8")
                args = re.search(r"`python3 -I scripts/check_mark.py ([^`]+)`", text)[1].split()
                proc = cli(package, "check_mark", *args)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertEqual(json.loads(proc.stdout)["readings_match"], [True])


class Reachability(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paths = load("check_paths")

    def test_each_three_state_graph_against_simple_path_enumeration(self):
        # A shortest witness has no repeated vertex. Enumerate rather than traverse.
        states = ["a", "b", "c"]
        edges = list(product(states, repeat=2))
        for mask in range(1 << len(edges)):
            pairs = {edge for i, edge in enumerate(edges) if mask & (1 << i)}
            graph = dict(states=states, start="a", require=["b"], forbid=["c"],
                         edges=[[a, "step", b] for a, b in sorted(pairs)])
            got = self.paths.check(graph)
            lengths = {"a": 0}
            for size in (2, 1):
                for tail in permutations(["b", "c"], size):
                    if all(edge in pairs for edge in zip(("a",) + tail, tail)):
                        lengths[tail[-1]] = size
            self.assertEqual(set(got["reachable"]), set(lengths), mask)
            self.assertEqual(got["missing_required"], [] if "b" in lengths else ["b"])
            self.assertEqual(got["holds"], "b" in lengths and "c" not in lengths)
            if "c" in lengths:
                path = got["counterexample"]["path"]
                self.assertEqual(len(path), lengths["c"])
                current = "a"
                for edge in path:
                    self.assertIn(edge, graph["edges"])
                    self.assertEqual(edge[0], current)
                    current = edge[2]
                self.assertEqual(current, "c")
            else:
                self.assertIsNone(got["counterexample"])

    def test_already_prohibited_and_another_hit(self):
        graph = dict(states=["a", "b", "c"], start="a", require=["b"], forbid=["a", "c"],
                     edges=[["a", "try", "b"], ["b", "try", "c"]])
        got = self.paths.check(graph)
        self.assertEqual(got["counterexample"], {"state": "a", "path": []})
        self.assertEqual(got["reached_forbidden"], ["a", "c"])

    def test_unreachable_goal_is_a_failure_even_without_a_prohibited_path(self):
        got = self.paths.check(dict(states=["a", "b"], start="a", require=["b"],
                                    forbid=[], edges=[]))
        self.assertFalse(got["holds"])
        self.assertEqual(got["missing_required"], ["b"])
        self.assertIsNone(got["counterexample"])

    def test_ambiguous_and_unknown_inputs_do_not_pass(self):
        valid = dict(states=["a", "b"], start="a", require=["b"], forbid=[], edges=[])
        for change in ({"start": "x"}, {"states": ["a", "a", "b"]}, {"require": []},
                       {"forbid": ["b"]}, {"forbid": ["x"]}, {"edges": [["a", "go", "x"]]},
                       {"edges": [["a", "b"]]}, {"edges": [["a", "", "b"]]},
                       {"edges": [["a", True, "b"]]}, {"require": "b"}, {"typo": 0}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.paths.check(valid | change)

    def test_duplicate_json_key_is_an_input_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "example.json"
            file.write_text('{"states":["x"],"start":"x","edges":[],"require":["x"],'
                            '"forbid":["x"],"forbid":[]}', encoding="utf-8")
            proc = cli(EDITIONS[0], "check_paths", file)
            self.assertEqual(proc.returncode, 2)
            self.assertIn("duplicate field", proc.stderr)
            self.assertFalse(proc.stdout)


class Readback(unittest.TestCase):
    def test_measurement_and_text_have_independent_failure_modes(self):
        for pos, readings, code in (("87.5", ["7", "7"], 0), ("87.5", ["8", "7"], 1),
                                     ("100", ["7"], 1), ("100", ["8"], 1)):
            with self.subTest(position=pos, readings=readings):
                proc = cli(EDITIONS[0], "check_mark", "--tick", "0", "0", "--tick", "8", "100",
                           "--value", "7", "--at", pos, "--tolerance", "0.1",
                           *[arg for x in readings for arg in ("--read", x)])
                self.assertEqual(proc.returncode, code, proc.stderr)
                data = json.loads(proc.stdout)
                self.assertEqual(data["within_tolerance"], pos == "87.5")
                self.assertEqual(data["readings_match"], [x == "7" for x in readings])

    def test_inverted_axis_with_offset_and_boundary_of_tolerance(self):
        tool = load("check_mark")
        ticks = [(Fraction(x), Fraction(y)) for x, y in ((-10, 300), (10, 100), (0, 200))]
        for value in range(-10, 11):
            correct = 200 - 10 * value
            for error in ("-0.50001", "-0.5", "0", "0.5", "0.50001"):
                got = tool.measure(ticks, Fraction(value), Fraction(correct) + Fraction(error),
                                   Fraction("0.5"), [])
                self.assertEqual(got["within_tolerance"], abs(Fraction(error)) <= Fraction("0.5"))
                self.assertEqual(got["readings_match"], [])
                self.assertEqual(Fraction(got["expected_position"]), correct)

    def test_bad_calibration_or_nonfinite_input_is_not_a_comparison(self):
        for extra in ([], ["--tick", "0", "5"], ["--tick", "5", "0"],
                      ["--tick", "2", "2"], ["--tick", "10", "10", "--tick", "5", "7"],
                      ["--tick", "10", "10", "--read", "NaN"], ["--tick", "10", "Infinity"]):
            proc = cli(EDITIONS[0], "check_mark", "--value", "5", "--at", "5",
                       "--tolerance", "0.1", "--tick", "0", "0", *extra)
            self.assertEqual(proc.returncode, 2)
            self.assertFalse(proc.stdout)

    def test_invalid_tolerance(self):
        tool = load("check_mark")
        for tol in (-1, 50):
            with self.assertRaises(ValueError):
                tool.measure([(0, 0), (1, 100)], 1, 100, tol, [])


if __name__ == "__main__":
    unittest.main()
