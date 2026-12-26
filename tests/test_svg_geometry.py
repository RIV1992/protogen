"""Check only local, synthetic inline SVG. No supplied pages or scripts are loaded."""

import os
from pathlib import Path
import unittest

try:
    from playwright.sync_api import Error, sync_playwright
except ImportError:
    sync_playwright = None


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path("skills/protogen/scripts/check_svg.js")
MAP = {"svg": "#map", "nodes": ["a", "b", "c"], "edges": [{"id": "ab", "from": "a", "to": "b"}]}
LINE = '<line id="ab" x1="20" y1="30" x2="100" y2="30" class="link"/>'
BLOCK = '<rect id="c" x="55" y="46" width="10" height="10"/>'


class PackageTests(unittest.TestCase):
    def test_both_editions_ship_the_same_checker_and_link_it(self):
        checker = (ROOT / SCRIPT).read_bytes()
        self.assertTrue(checker)
        for package in (ROOT, ROOT / "locales/ru"):
            self.assertEqual((package / SCRIPT).read_bytes(), checker)
            guide = package / "skills/protogen/references/mechanisms.md"
            self.assertIn("](../scripts/check_svg.js)", guide.read_text(encoding="utf-8"))


@unittest.skipUnless(sync_playwright, "optional Playwright browser tests")
class GeometryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = (ROOT / SCRIPT).read_text(encoding="utf-8")
        playwright = sync_playwright().start()
        cls.addClassCleanup(playwright.stop)
        executable = os.environ.get("PROTOGEN_CHROMIUM")
        try:
            browser = playwright.chromium.launch(executable_path=executable)
        except Error as error:
            if not executable and "Executable doesn't exist" in str(error):
                raise unittest.SkipTest("optional Playwright Chromium not installed") from error
            raise
        cls.addClassCleanup(browser.close)
        cls.page = browser.new_page(offline=True, java_script_enabled=False)

    def check(self, edge=LINE, node=BLOCK, css="", spec=MAP):
        self.page.set_content(f"""
            <style>.link {{stroke: black; stroke-width: 2}} {css}</style>
            <svg id="map" width="300" height="180" viewBox="0 0 120 72">
              <g transform="translate(0 3)">
                <rect id="a" x="4" y="20" width="16" height="20"/>
                <rect id="b" x="100" y="20" width="16" height="20"/>
                {edge}{node}
              </g>
            </svg>""")
        before = self.page.content()
        result = self.page.evaluate(self.js, spec)
        self.assertEqual(before, self.page.content())
        return result

    def test_style_movement_and_repair(self):
        attr = LINE.replace('class="link"', 'stroke="black" stroke-width="2"')
        for edge in (LINE, attr):
            with self.subTest(edge=edge):
                self.assertEqual(self.check(edge), {"status": "pass", "issues": []})
                moved = self.check(edge, css="#c {transform: translateY(-20px)}")
                self.assertEqual(moved, {"status": "fail", "issues": [
                    {"id": "ab", "node": "c", "segment": 1, "reason": "intersects unrelated node box"}
                ]})
                self.assertEqual(self.check(edge, css="#c {transform: translateY(0)}")["status"], "pass")

    def test_scaled_stroke_and_css_override(self):
        css = "svg {transform: scale(.7)} #c {y: 32px}"
        self.assertEqual(self.check(css=css)["status"], "pass")
        self.assertEqual(self.check(css=css + ".link {stroke-width: 6}")["status"], "fail")

    def test_polyline_checks_segments_in_order_and_accepts_a_detour(self):
        route = '<polyline id="ab" points="20,30 20,50 100,50 100,30" fill="none" class="link"/>'
        conflict = self.check(route)
        self.assertEqual(conflict["status"], "fail")
        self.assertEqual(conflict["issues"][0]["segment"], 2)
        self.assertEqual(self.check(route.replace(",50", ",62"))["status"], "pass")

    def test_node_label_is_part_of_the_group(self):
        node = '<g id="c"><rect x="55" y="46" width="10" height="10"/>'
        node += '<text x="54" y="33" font-size="12">C</text></g>'
        self.assertEqual(self.check(node=node)["status"], "fail")
        self.assertEqual(self.check(node=node.replace('y="33"', 'y="56"'))["status"], "pass")

    def test_wrong_target_and_reversed_endpoints(self):
        edge = LINE.replace('x2="100" y2="30"', 'x2="55" y2="50"')
        result = self.check(edge)
        self.assertEqual(result["status"], "fail")
        self.assertIn({"id": "ab", "node": "b", "reason": "end misses target"}, result["issues"])
        reverse = dict(MAP, edges=[{"id": "ab", "from": "b", "to": "a"}])
        result = self.check(spec=reverse)
        self.assertEqual([item["node"] for item in result["issues"]], ["b", "a"])

    def test_missing_ambiguous_hidden_and_unsupported_geometry(self):
        for config, expected in (
            ({"node": ""}, "c"), ({"edge": ""}, "ab"), ({"node": BLOCK * 2}, "c"),
            ({"css": "#c {display: none}"}, "c"), ({"css": ".link {stroke: none}"}, "ab"),
            ({"edge": '<path id="ab" d="M20,30 Q50,5 100,30" class="link"/>'}, "ab"),
            ({"edge": LINE.replace('x2="100"', 'x2="20"')}, "ab"),
            ({"spec": dict(MAP, svg="#missing")}, "#missing"),
            ({"spec": dict(MAP, nodes=["a", "b", "b"])}, "b"),
            ({"spec": dict(MAP, edges=[{"id": "ab", "from": "a", "to": "z"}])}, "ab"),
        ):
            with self.subTest(config=config):
                result = self.check(**config)
                self.assertEqual(result["status"], "unverified")
                self.assertEqual(result["issues"][0]["id"], expected)
                self.assertTrue(result["issues"][0]["reason"])


if __name__ == "__main__":
    unittest.main()
