"""Exercise the CLI against recorded outcomes, independently of graph construction."""

import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path("skills/protogen/scripts/check_paths.py")
EDGES = [["menu", "left", "L"], ["menu", "right", "R"],
         ["L", "back", "menu"], ["R", "back", "menu"]]
GRAPH = dict(states=["menu", "L", "R", "sent"], start="menu", edges=EDGES,
             require=["L", "R"], forbid=["sent"])


def record(uid, events, broken=False):
    # Two distinct objects deliberately have the same display text.
    objects = {"left": ("L", "Report"), "right": ("R", "Report")}
    steps = []
    for event in events:
        if event == "back":
            state = "menu"
        else:
            state, _ = objects["right" if broken else event]
        steps.append([event, state])
    return {"id": uid, "start": "menu", "steps": steps}


class RunTests(unittest.TestCase):
    def invoke(self, runs=None, *flags, graph=GRAPH, code=0, root=ROOT):
        with tempfile.TemporaryDirectory() as folder:
            graph_path, observations = Path(folder, "g.json"), Path(folder, "r.json")
            graph_path.write_text(json.dumps(graph), encoding="utf-8")
            cmd = [sys.executable, "-I", "-B", str(root / SCRIPT), str(graph_path)]
            if runs is not None:
                raw = runs if isinstance(runs, str) else json.dumps(runs)
                observations.write_text(raw, encoding="utf-8")
                cmd.extend(["--runs", str(observations)])
            p = subprocess.run(cmd + list(flags), capture_output=True, encoding="utf-8")
            self.assertEqual(p.returncode, code, p.stdout + p.stderr)
            return json.loads(p.stderr if code == 2 else p.stdout)

    def test_same_label_wrong_object_then_repair(self):
        for root in (ROOT, ROOT / "locales/ru"):
            flags = ("--cover", *EDGES[0], "--cover", *EDGES[1])
            events = ["left", "back", "right"]
            result = self.invoke([record("r", events, True)], *flags, root=root, code=1)
            self.assertTrue(result["graph_holds"])
            self.assertFalse(result["holds"])
            self.assertEqual(result["runs"]["missing_coverage"], [EDGES[0]])
            self.assertEqual(result["runs"]["mismatches"], [
                dict(run="r", step=1, observed=["menu", "left", "R"], allowed=["L"])])
            repaired = self.invoke([record("r", events)], *flags, root=root)
            self.assertTrue(repaired["holds"])
            self.assertEqual(repaired["runs"]["unseen_in_runs"], [EDGES[3]])

    def test_actual_predecessor_and_unknown_initial_state(self):
        run = dict(id="x", start="other", steps=[["select", "?"], ["back", "menu"]])
        mismatches = self.invoke([run], code=1)["runs"]["mismatches"]
        self.assertEqual([x["step"] for x in mismatches], [0, 1, 2])
        self.assertEqual(mismatches[2]["observed"], ["?", "back", "menu"])

    def test_cover_is_distinct_from_reachability(self):
        runs = [record("1", ["left"]), record("2", ["left", "back"])]
        result = self.invoke(runs, "--expect", *EDGES[1], "--cover", *EDGES[1], code=1)
        self.assertTrue(result["graph_holds"])
        self.assertEqual(result["runs"]["mismatches"], [])
        self.assertEqual(result["runs"]["missing_coverage"], [EDGES[1]])
        self.invoke(runs, "--cover", *EDGES[0], graph=dict(GRAPH, require=[], forbid=[]))

    def test_run_cannot_hide_a_graph_failure(self):
        unsafe = dict(GRAPH, edges=EDGES + [["R", "send", "sent"]])
        result = self.invoke([record("r", ["left"])], graph=unsafe, code=1)
        self.assertTrue(result["runs"]["matches"])
        self.assertEqual(result["counterexample"]["state"], "sent")
        self.assertFalse(result["holds"])

    def test_distinct_runs_and_legal_alternatives(self):
        graph = dict(GRAPH, edges=EDGES + [["menu", "left", "R"]])
        runs = [record(str(i), ["left", "back"] * 2, i) for i in range(2)]
        result = self.invoke(runs, graph=graph)["runs"]
        self.assertEqual((result["runs"], result["steps"]), (2, 8))
        self.assertEqual(result["unseen_in_runs"], [EDGES[1]])

    def test_invalid_input_and_absence_of_runs(self):
        valid = record("x", ["left"])
        for runs in ([], {}, [valid, valid], [dict(valid, extra=0)], [dict(valid, id=" ")],
                     '[{"id":"a","id":"b","start":"menu","steps":[["left","L"]]}]',
                     *([dict(valid, steps=s)] for s in ([], ["ab"], [[1, "b"]], [["a", ""]]))):
            self.assertIn("error", self.invoke(runs, code=2))
        self.invoke(None, "--cover", *EDGES[0], code=2)
        self.invoke([valid], "--cover", "menu", "left", "unknown", code=2)
        self.assertNotIn("runs", self.invoke())

    def test_all_short_recordings(self):
        runs, wrong = [], []
        for i, sequence in enumerate(itertools.product(("left", "right"), repeat=3)):
            events = [event for side in sequence for event in (side, "back")]
            runs.append(record(str(i), events, True))
            wrong.extend((str(i), 2*j+1) for j, side in enumerate(sequence) if side == "left")
        gaps = self.invoke(runs, code=1)["runs"]["mismatches"]
        self.assertEqual([(x["run"], x["step"]) for x in gaps], wrong)
