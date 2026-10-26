"""Exercise package failures, not the scientific judgments in the skill."""

import importlib.util
from pathlib import Path
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate.py"
SPEC = importlib.util.spec_from_file_location("protogen_validate", SCRIPT)
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


class PackageValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.package = self.root / "skills/protogen"
        (self.package / "agents").mkdir(parents=True)
        self.core = self.package / "SKILL.md"
        self.core.write_text(
            '---\nname: protogen\ndescription: >-\n  Explain scientific theories.\n'
            '  Use for scientific visualization.\n---\n\n# Протоген\n', encoding="utf-8"
        )
        (self.package / "agents/openai.yaml").write_text(
            'interface:\n  display_name: "Протоген"\n'
            '  short_description: "Scientific visualization"\n'
            '  default_prompt: "Use $protogen for this theory."\n', encoding="utf-8"
        )

    def errors(self):
        return "\n".join(VALIDATOR.validate(self.root))

    def append(self, text):
        self.core.write_text(self.core.read_text(encoding="utf-8") + text, encoding="utf-8")

    def test_valid_package_with_internal_reference(self):
        (self.package / "references").mkdir()
        (self.package / "references/model.md").write_text("# Model\n", encoding="utf-8")
        self.append("[Model](references/model.md)\n")
        self.assertEqual([], VALIDATOR.validate(self.root))

    def test_missing_description(self):
        self.core.write_text("---\nname: protogen\n---\n# Протоген\n", encoding="utf-8")
        self.assertIn("description is required", self.errors())

    def test_broken_reference(self):
        self.append("[Model](references/missing.md)\n")
        self.assertIn("broken local link", self.errors())

    def test_reference_cannot_escape_installed_package(self):
        (self.root / "README.md").write_text("Repository only", encoding="utf-8")
        self.append("[Instructions](../../README.md)\n")
        self.assertIn("link escapes installed package", self.errors())

    def test_symlink_cannot_bypass_package_boundary(self):
        (self.root / "outside.md").write_text("Outside package", encoding="utf-8")
        (self.package / "linked.md").symlink_to(self.root / "outside.md")
        self.append("[Outside](linked.md)\n")
        self.assertIn("escapes", self.errors())

    def test_agent_prompt_must_match_skill(self):
        path = self.package / "agents/openai.yaml"
        path.write_text(path.read_text(encoding="utf-8").replace("$protogen", "$another"), encoding="utf-8")
        self.assertIn("must invoke $protogen", self.errors())

    def test_localized_display_name_keeps_the_skill_identity(self):
        path = self.package / "agents/openai.yaml"
        original = path.read_text(encoding="utf-8")
        for name, valid in [("Protogen", True), ("Протоген", True), ("Another skill", False), ("", False)]:
            with self.subTest(name=name):
                path.write_text(original.replace('"Протоген"', f'"{name}"'), encoding="utf-8")
                errors = self.errors()
                self.assertEqual(valid, "display_name" not in errors, errors)

    def test_no_scaffold_or_private_identifiers(self):
        self.append("TODO: resolve libfile_0123456789abcdef.\n")
        errors = self.errors()
        self.assertIn("TODO placeholder", errors)
        self.assertIn("private path or identifier", errors)


if __name__ == "__main__":
    unittest.main()
