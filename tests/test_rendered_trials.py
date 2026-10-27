"""Independent checks of saved SVG geometry against the common trial input.

No builder, reported check result, or renderer is imported. Axis transforms are
inferred from the SVG's actual numeric ticks, then applied to its drawn marks.
The SVG adapter covers these exports (absolute M/L paths and affine transforms),
not arbitrary SVG. A changed export schema should fail rather than silently skip.
Text anchors/font sizes are useful guards, not full glyph bounds, readability,
screen-reader testing, PDF equivalence, or a substitute for rendered inspection.
"""

from pathlib import Path
import copy
import json
import math
import re
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
TRIAL = ROOT / "docs/trials/bilingual-0.1.0"
BASELINE = TRIAL / "baseline"
SOURCE = json.loads((TRIAL / "inputs/source.json").read_text(encoding="utf-8"))
NS = {"s": "http://www.w3.org/2000/svg"}
HREF = "{http://www.w3.org/1999/xlink}href"
NUMBER = r"[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?"
IDENTITY = (1, 0, 0, 1, 0, 0)


def css(element):
    result = dict(element.attrib)
    for item in element.get("style", "").split(";"):
        if ":" in item:
            key, value = item.split(":", 1)
            result[key.strip()] = value.strip()
    return result


def content(element):
    return "".join(element.itertext()).strip()


def compose(a, b):
    return (
        a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1],
        a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3],
        a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5],
    )


def transform(spec):
    result = IDENTITY
    cursor = 0
    for match in re.finditer(r"([A-Za-z]+)\(([^)]*)\)", spec):
        if spec[cursor:match.start()].strip():
            raise AssertionError(f"Unsupported SVG transform syntax: {spec}")
        name, args = match.groups()
        cursor = match.end()
        values = [float(x) for x in re.findall(NUMBER, args)]
        if name == "translate":
            matrix = (1, 0, 0, 1, values[0], values[1] if len(values) > 1 else 0)
        elif name == "scale":
            matrix = (values[0], 0, 0, values[-1], 0, 0)
        elif name == "rotate":
            angle = math.radians(values[0])
            matrix = (math.cos(angle), math.sin(angle), -math.sin(angle), math.cos(angle), 0, 0)
            if len(values) == 3:
                x, y = values[1:]
                matrix = compose(compose((1, 0, 0, 1, x, y), matrix), (1, 0, 0, 1, -x, -y))
        elif name == "matrix" and len(values) == 6:
            matrix = tuple(values)
        else:
            raise AssertionError(f"Unsupported SVG transform: {name}({args})")
        result = compose(result, matrix)
    if spec[cursor:].strip():
        raise AssertionError(f"Unsupported SVG transform syntax: {spec}")
    return result


class SVG:
    def __init__(self, relative):
        self.root = ET.parse(BASELINE / relative).getroot()
        self.parents = {child: parent for parent in self.root.iter() for child in parent}
        self.ids = {e.get("id"): e for e in self.root.iter() if e.get("id")}
        self.axes = [e for e in self.root.findall(".//s:g", NS) if e.get("id", "").startswith("axes_")]

    def matrix(self, element):
        parent = self.parents.get(element)
        inherited = self.matrix(parent) if parent is not None else IDENTITY
        return compose(inherited, transform(element.get("transform", "")))

    def point(self, element, x=None, y=None):
        x = float(element.get("x", 0)) if x is None else x
        y = float(element.get("y", 0)) if y is None else y
        a, b, c, d, e, f = self.matrix(element)
        return a * x + c * y + e, b * x + d * y + f

    def polyline(self, path):
        tokens = re.findall(NUMBER + r"|[A-Za-z]", path.get("d", ""))
        points, index = [], 0
        while index < len(tokens):
            command = tokens[index]
            index += 1
            if command in ("z", "Z"):
                continue
            if command not in ("M", "L"):
                raise AssertionError(f"Expected absolute polyline, found {command}")
            x, y = map(float, tokens[index:index + 2])
            index += 2
            points.append(self.point(path, x, y))
        return points

    def ticks(self, axis, direction):
        result = []
        for group in axis.findall(".//s:g", NS):
            if not group.get("id", "").startswith(direction + "tick_"):
                continue
            text = group.find(".//s:text", NS)
            mark = group.find(".//s:use", NS)
            if text is not None and mark is not None:
                result.append((float(content(text).replace("−", "-")), self.point(mark)[1 if direction == "y" else 0]))
        if len(result) < 2:
            raise AssertionError(f"Missing numeric {direction} ticks")
        result.sort()
        low, high = result[0], result[-1]
        slope = (high[1] - low[1]) / (high[0] - low[0])
        offset = low[1] - slope * low[0]
        for value, position in result:
            if abs(position - (offset + slope * value)) > 0.00001:
                raise AssertionError("Rendered ticks do not form the expected linear scale")
        return lambda position: (position - offset) / slope

    def data_lines(self, axis):
        return [path for group in axis.findall("s:g", NS)
                if group.get("id", "").startswith("line2d_")
                for path in group.findall("s:path", NS)]


class RenderedTrialTests(unittest.TestCase):
    def test_q_drawn_means_and_intervals_match_source_via_tick_scale(self):
        for language in ("en", "ru"):
            with self.subTest(language=language):
                svg = SVG(f"{language}/q.svg")
                self.assertEqual(len(svg.axes), 1)
                axis = svg.axes[0]
                decode_x = svg.ticks(axis, "x")
                rows = {content(t): svg.point(t)[1] for g in axis.findall(".//s:g", NS)
                        if g.get("id", "").startswith("ytick_") for t in g.findall(".//s:text", NS)}
                self.assertEqual(set(rows), {"A", "B"})
                intervals = [svg.polyline(p) for g in axis.findall("s:g", NS)
                             if g.get("id", "").startswith("LineCollection_") for p in g.findall("s:path", NS)]
                markers = []
                for group in axis.findall("s:g", NS):
                    if group.get("id", "").startswith("line2d_"):
                        for use in group.findall(".//s:use", NS):
                            symbol = svg.ids[use.get(HREF).removeprefix("#")]
                            if re.search(r"[zZ]", symbol.get("d", "")):
                                markers.append(svg.point(use))
                self.assertEqual(len(intervals), 2)
                self.assertEqual(len(markers), 2)
                seen = set()
                for x, y in markers:
                    row = min(rows, key=lambda label: abs(rows[label] - y))
                    self.assertLess(abs(rows[row] - y), 6, "Marker must align with its visible row label")
                    self.assertNotIn(row, seen)
                    seen.add(row)
                    expected = SOURCE["Q"][row]
                    self.assertAlmostEqual(decode_x(x), expected["mean"], delta=0.00001)
                    interval = min(intervals, key=lambda points: abs(points[0][1] - y))
                    self.assertEqual(len(interval), 2)
                    for point, bound in zip(interval, expected["ci95"]):
                        self.assertAlmostEqual(point[1], y, delta=0.00001)
                        self.assertAlmostEqual(decode_x(point[0]), bound, delta=0.00001)

    def test_m_drawn_curves_match_initial_conditions_endpoints_and_equation(self):
        for language in ("en", "ru"):
            with self.subTest(language=language):
                svg = SVG(f"{language}/m.svg")
                axes = [axis for axis in svg.axes if svg.data_lines(axis)]
                curves = []
                for axis in axes:
                    decode_x, decode_y = svg.ticks(axis, "x"), svg.ticks(axis, "y")
                    paths = svg.data_lines(axis)
                    if language == "en":
                        headings = [re.sub(r"\s+", "", content(t)) for g in axis.findall("s:g", NS)
                                    if g.get("id", "").startswith("text_") for t in g.findall(".//s:text", NS)]
                        rates = [float(re.search(r"k=([\d.]+)", heading)[1]) for heading in headings if "k=" in heading]
                        self.assertEqual(len(rates), 1)
                        self.assertEqual(len(paths), 1)
                        rate_by_style = {css(paths[0])["stroke"]: rates[0]}
                    else:
                        legend = next(g for g in axis.findall("s:g", NS) if g.get("id", "").startswith("legend_"))
                        rate_by_style, previous_stroke = {}, None
                        for group in legend:
                            path = group.find("s:path", NS)
                            if path is not None and group.get("id", "").startswith("line2d_"):
                                previous_stroke = css(path)["stroke"]
                            text = group.find("s:text", NS)
                            match = re.search(r"k\s*=\s*([\d,]+)", content(text)) if text is not None else None
                            if match:
                                rate_by_style[previous_stroke] = float(match[1].replace(",", "."))
                    self.assertEqual(len(paths), len(rate_by_style))
                    for path in paths:
                        rate = rate_by_style[css(path)["stroke"]]
                        points = [(decode_x(x), decode_y(y)) for x, y in svg.polyline(path)]
                        curves.append(rate)
                        self.assertAlmostEqual(points[0][0], 0, delta=0.00001)
                        self.assertAlmostEqual(points[0][1], SOURCE["M"]["C0"], delta=0.00001)
                        self.assertAlmostEqual(points[-1][0], max(SOURCE["M"]["times"]), delta=0.00001)
                        for time, value in points:
                            self.assertAlmostEqual(value, SOURCE["M"]["C0"] * math.exp(-rate * time), delta=0.0001)
                        for (t0, c0), (t1, c1) in zip(points, points[1:]):
                            self.assertGreaterEqual(t1, t0)
                            self.assertLessEqual(c1, c0 + 0.00001)
                            # Accurate endpoints alone would allow a misleading straight chord.
                            middle = SOURCE["M"]["C0"] * math.exp(-rate * (t0 + t1) / 2)
                            self.assertAlmostEqual((c0 + c1) / 2, middle, delta=0.15)
                self.assertEqual(sorted(curves), [0, SOURCE["M"]["default_k"], 1])

    def test_m_drawn_observations_preserve_values_and_missing_time(self):
        expected = [(t, value) for t, value in zip(SOURCE["M"]["times"], SOURCE["M"]["illustrative_observations"])
                    if value is not None]
        for language in ("en", "ru"):
            with self.subTest(language=language):
                svg = SVG(f"{language}/m.svg")
                for axis in [a for a in svg.axes if svg.data_lines(a)]:
                    decode_x, decode_y = svg.ticks(axis, "x"), svg.ticks(axis, "y")
                    marks = [svg.point(u) for g in axis.findall("s:g", NS)
                             if g.get("id", "").startswith("PathCollection_") for u in g.findall(".//s:use", NS)]
                    actual = sorted((decode_x(x), decode_y(y)) for x, y in marks)
                    self.assertEqual(len(actual), len(expected), "No observation may be invented at the missing time")
                    for pair, target in zip(actual, expected):
                        for value, wanted in zip(pair, target):
                            self.assertAlmostEqual(value, wanted, delta=0.00001)
                text = " ".join(content(t) for t in svg.root.findall(".//s:text", NS))
                self.assertIn("Missing at 2 h" if language == "en" else "2 ч наблюдение отсутствует", text)

    def test_page_geometry_editable_text_and_nominal_font_floor(self):
        for relative in ("en/q.svg", "ru/q.svg", "en/m.svg", "ru/m.svg",
                         "en-document/document.svg", "ru-document/document.svg"):
            with self.subTest(artifact=relative):
                svg = SVG(relative)
                x0, y0, width, height = map(float, svg.root.get("viewBox").split())
                portrait = "document" in relative
                expected = (210, 297) if portrait else (297, 210)
                self.assertAlmostEqual(width * 25.4 / 72, expected[0], delta=0.001)
                self.assertAlmostEqual(height * 25.4 / 72, expected[1], delta=0.001)
                self.assertFalse(svg.root.findall(".//s:image", NS), "Scientific figures must retain vector/editable content")
                texts = svg.root.findall(".//s:text", NS)
                self.assertGreater(len(texts), 20, "Expected actual editable labels/captions, not metadata or outlined glyphs only")
                for text in texts:
                    x, y = svg.point(text)
                    self.assertTrue(x0 <= x <= x0 + width and y0 <= y <= y0 + height,
                                    f"Text anchor outside page: {content(text)!r}")
                    for part in [text, *text.findall(".//s:tspan", NS)]:
                        size = css(part).get("font-size")
                        if size:
                            self.assertGreaterEqual(float(size.removesuffix("px")), 7,
                                                    "Nominal 7-point floor is a guard, not a readability standard")

    def test_document_mechanism_keeps_three_nodes_and_two_dashed_links(self):
        labels = {
            "en": ("Retrieval", "Evidence available", "Next"),
            "ru": ("Извлечение", "Доступные", "Следующее"),
        }
        for language in ("en", "ru"):
            with self.subTest(language=language):
                svg = SVG(f"{language}-document/document.svg")
                rectangles = []
                for rect in svg.root.findall(".//s:rect", NS):
                    x, y = float(rect.get("x", 0)), float(rect.get("y", 0))
                    w, h = float(rect.get("width")), float(rect.get("height"))
                    points = [svg.point(rect, xx, yy) for xx in (x, x + w) for yy in (y, y + h)]
                    rectangles.append((min(p[0] for p in points), min(p[1] for p in points),
                                       max(p[0] for p in points), max(p[1] for p in points)))
                boxes = []
                for label in labels[language]:
                    text = next(t for t in svg.root.findall(".//s:text", NS) if content(t) == label)
                    x, y = svg.point(text)
                    enclosing = [r for r in rectangles if r[0] <= x <= r[2] and r[1] <= y <= r[3]]
                    self.assertTrue(enclosing, f"Mechanism label lacks its node: {label}")
                    boxes.append(min(enclosing, key=lambda r: (r[2] - r[0]) * (r[3] - r[1])))
                dashed = []
                for element in svg.root.iter():
                    if css(element).get("stroke-dasharray", "none") == "none":
                        continue
                    if element.tag.endswith("}line"):
                        points = [svg.point(element, float(element.get("x" + str(i))), float(element.get("y" + str(i))))
                                  for i in (1, 2)]
                    elif element.tag.endswith("}path"):
                        points = svg.polyline(element)
                    else:
                        continue
                    if len(points) == 2:
                        dashed.append(points)
                for left, right in zip(boxes, boxes[1:]):
                    self.assertLess(left[2], right[0], "Mechanism nodes must remain distinct and ordered")
                    self.assertAlmostEqual(left[1], right[1], delta=1)
                    self.assertAlmostEqual(left[3], right[3], delta=1)
                    connectors = [p for p in dashed if left[2] <= p[0][0] < p[1][0] <= right[0]
                                  and left[1] <= p[0][1] <= left[3] and abs(p[0][1] - p[1][1]) < 0.001]
                    self.assertEqual(len(connectors), 1, "Each proposed mechanism link must retain its dashed status")


class RenderedTrialMutationTests(unittest.TestCase):
    """Retain negative evidence that the artifact checks detect real corruption."""

    def assert_mutation_detected(self, relative, checker_name, mutate):
        target = BASELINE / relative
        original_bytes = target.read_bytes()
        tree = ET.parse(target)
        self.assertGreater(mutate(tree.getroot()), 0, "Mutation must change an actual drawn element")
        original_parse = ET.parse

        def parse_mutated(path, *args, **kwargs):
            if Path(path) == target:
                return copy.deepcopy(tree)
            return original_parse(path, *args, **kwargs)

        result = unittest.TestResult()
        with patch.object(ET, "parse", side_effect=parse_mutated):
            RenderedTrialTests(checker_name).run(result)
        self.assertFalse(result.errors, "Corruption must be detected by a check, not a parser crash")
        self.assertTrue(result.failures, "The existing artifact checker accepted the corruption")
        self.assertEqual(target.read_bytes(), original_bytes, "Saved baseline must remain unchanged")

    def test_shifted_mean_is_detected(self):
        def mutate(root):
            ids = {e.get("id"): e for e in root.iter() if e.get("id")}
            for axis in root.findall(".//s:g", NS):
                if not axis.get("id", "").startswith("axes_"):
                    continue
                for group in axis.findall("s:g", NS):
                    if not group.get("id", "").startswith("line2d_"):
                        continue
                    for use in group.findall(".//s:use", NS):
                        symbol = ids[use.get(HREF).removeprefix("#")]
                        if re.search(r"[zZ]", symbol.get("d", "")):
                            use.set("x", str(float(use.get("x")) + 20))
                            return 1
            return 0

        self.assert_mutation_detected(
            "en/q.svg", "test_q_drawn_means_and_intervals_match_source_via_tick_scale", mutate,
        )

    def test_wrong_initial_condition_is_detected(self):
        def mutate(root):
            for axis in root.findall(".//s:g", NS):
                if not axis.get("id", "").startswith("axes_"):
                    continue
                for group in axis.findall("s:g", NS):
                    path = group.find("s:path", NS)
                    if group.get("id", "").startswith("line2d_") and path is not None:
                        changed, count = re.subn(
                            r"(M\s+" + NUMBER + r"[\s,]+)(" + NUMBER + r")",
                            lambda match: match[1] + str(float(match[2]) + 10), path.get("d"), count=1,
                        )
                        path.set("d", changed)
                        return count
            return 0

        self.assert_mutation_detected(
            "ru/m.svg", "test_m_drawn_curves_match_initial_conditions_endpoints_and_equation", mutate,
        )

    def test_invented_observation_at_missing_time_is_detected(self):
        def mutate(root):
            for axis in root.findall(".//s:g", NS):
                if not axis.get("id", "").startswith("axes_"):
                    continue
                tick_at_two = next(
                    g.find(".//s:use", NS) for g in axis.findall(".//s:g", NS)
                    if g.get("id", "").startswith("xtick_")
                    and content(g.find(".//s:text", NS)) == "2"
                )
                for group in axis.findall("s:g", NS):
                    if group.get("id", "").startswith("PathCollection_"):
                        use = group.find(".//s:use", NS)
                        if use is not None:
                            invented = copy.deepcopy(use)
                            invented.set("x", tick_at_two.get("x"))
                            group.append(invented)
                            return 1
            return 0

        self.assert_mutation_detected(
            "ru/m.svg", "test_m_drawn_observations_preserve_values_and_missing_time", mutate,
        )

    def test_lost_hypothesis_dashes_are_detected(self):
        def mutate(root):
            changed = 0
            for path in root.findall(".//s:path", NS):
                if css(path).get("stroke-dasharray", "none") != "none":
                    path.set("style", re.sub(r"stroke-dasharray\s*:[^;]*;?", "", path.get("style", "")))
                    path.attrib.pop("stroke-dasharray", None)
                    changed += 1
            return changed

        self.assert_mutation_detected(
            "en-document/document.svg", "test_document_mechanism_keeps_three_nodes_and_two_dashed_links", mutate,
        )


if __name__ == "__main__":
    unittest.main()
