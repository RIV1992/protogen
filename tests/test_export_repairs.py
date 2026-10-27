"""Check real recorded exports after a surgical metadata/whitespace repair."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/repair_trial_exports.py"
SPEC = importlib.util.spec_from_file_location("repair_trial_exports", SCRIPT)
REPAIR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REPAIR)
SVG = "{http://www.w3.org/2000/svg}"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
TRIAL = ROOT / "docs/trials/bilingual-0.1.0"
CASES = [(language, figure) for language in ["en", "ru"] for figure in ["q", "m"]]


def drawing_signature(node):
    """Include every visual node, text, attribute and transform, not only numbers."""
    if node.tag in [SVG + name for name in ["metadata", "title", "desc"]]:
        return None
    attrs = dict(node.attrib)
    if node.tag == SVG + "svg":
        for key in ["role", "aria-labelledby", "aria-describedby",
                    "{http://www.w3.org/XML/1998/namespace}lang"]:
            attrs.pop(key, None)
    attrs.pop(XML_SPACE, None)
    children = [signature for child in node
                if (signature := drawing_signature(child)) is not None]
    return (node.tag, sorted(attrs.items()), node.text if node.text and node.text.strip() else None, children)


class ExportRepairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="protogen-export-repair-")
        cls.output = REPAIR.repair_exports(TRIAL, Path(cls.temporary.name))

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def pair(self, language, figure):
        return (TRIAL / "baseline" / language / f"{figure}.svg",
                self.output / language / f"{figure}.svg")

    def test_native_metadata_and_aria_references_in_actual_outputs(self):
        for language, figure in CASES:
            with self.subTest(language=language, figure=figure):
                root = ET.parse(self.pair(language, figure)[1]).getroot()
                self.assertEqual(root.attrib["role"], "img")
                self.assertEqual(root.attrib["{http://www.w3.org/XML/1998/namespace}lang"], language)
                ids = [node.attrib["id"] for node in root.iter() if "id" in node.attrib]
                self.assertEqual(len(ids), len(set(ids)))
                title, description = root.find(SVG + "title"), root.find(SVG + "desc")
                self.assertEqual(root.attrib["aria-labelledby"], title.attrib["id"])
                self.assertEqual(root.attrib["aria-describedby"], description.attrib["id"])
                self.assertEqual(len(root.findall(SVG + "title")), 1)
                self.assertEqual(len(root.findall(SVG + "desc")), 1)
                self.assertGreater(len(title.text), 20)
                self.assertIn("source.json", description.text)
                if figure == "q":
                    for value in ["12", "[10, 14]", "13", "[11, 15]", "+1"]:
                        self.assertIn(value, description.text)
                    self.assertIn("not identified" if language == "en" else "не определены", description.text)
                else:
                    for value in ["80 exp(-kt)", "0, 0.5, 1", "52", "12"]:
                        self.assertIn(value, description.text)
                    self.assertIn("missing" if language == "en" else "пропуск", description.text)
                    self.assertIn("not fitted" if language == "en" else "не подогнан", description.text)

    def test_identical_geometry_visible_text_and_styles(self):
        for language, figure in CASES:
            with self.subTest(language=language, figure=figure):
                before, after = [ET.parse(path).getroot() for path in self.pair(language, figure)]
                self.assertEqual(drawing_signature(before), drawing_signature(after))
                self.assertEqual(["".join(n.itertext()) for n in before.iter(SVG + "text")],
                                 ["".join(n.itertext()) for n in after.iter(SVG + "text")])
                # Matplotlib drawing body must be byte-identical apart from the one whitespace attribute.
                before_raw, after_raw = [path.read_text(encoding="utf-8") for path in self.pair(language, figure)]
                body = lambda raw: raw[raw.index(" <defs>"):].replace(' xml:space="preserve"', "")
                self.assertEqual(body(before_raw), body(after_raw))

    def test_only_recorded_english_legend_gets_preserved_whitespace(self):
        for language, figure in CASES:
            with self.subTest(language=language, figure=figure):
                root = ET.parse(self.pair(language, figure)[1]).getroot()
                preserved = [node for node in root.iter() if XML_SPACE in node.attrib]
                if (language, figure) == ("en", "m"):
                    self.assertEqual(len(preserved), 1)
                    self.assertEqual(preserved[0].attrib[XML_SPACE], "preserve")
                    self.assertEqual(preserved[0].text, REPAIR.LEGEND)
                    self.assertIn("calculations     Open", preserved[0].text)
                else:
                    self.assertEqual(preserved, [])

    def test_pdfs_match_baseline_bytes(self):
        manifest = json.loads((self.output / "manifest.json").read_text())
        for language, figure in CASES:
            original = TRIAL / "baseline" / language / f"{figure}.pdf"
            copy = self.output / language / f"{figure}.pdf"
            self.assertEqual(original.read_bytes(), copy.read_bytes())
            self.assertTrue(manifest["pdf_byte_matches"][f"{language}/{figure}.pdf"]["identical"])

    def test_committed_outputs_are_the_same_repair(self):
        recorded = TRIAL / "post-fix/exports"
        for language, figure in CASES:
            for suffix in ["svg", "pdf"]:
                relative = Path(language) / f"{figure}.{suffix}"
                self.assertEqual((recorded / relative).read_bytes(), (self.output / relative).read_bytes())

    def test_repair_refuses_baseline_destination(self):
        with self.assertRaisesRegex(ValueError, "immutable baseline"):
            REPAIR.repair_exports(TRIAL, TRIAL / "baseline/en")


if __name__ == "__main__":
    unittest.main()
