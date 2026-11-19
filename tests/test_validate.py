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

    def test_null_and_boolean_metadata_require_quotes(self):
        for value in ["null", "Null", "NULL", "~", "true", "false", "True", "False"]:
            with self.subTest(value=value):
                self.core.write_text(
                    f"---\nname: protogen\ndescription: {value}\n---\n# Protogen\n", encoding="utf-8"
                )
                self.assertIn("metadata values must be text", self.errors())
                self.core.write_text(
                    f'---\nname: protogen\ndescription: "{value}"\n---\n# Protogen\n', encoding="utf-8"
                )
                self.assertEqual([], VALIDATOR.validate(self.root))

    def test_boolean_interface_text_is_rejected(self):
        path = self.package / "agents/openai.yaml"
        path.write_text(
            path.read_text(encoding="utf-8").replace('"Scientific visualization"', "false"),
            encoding="utf-8",
        )
        self.assertIn("metadata values must be text", self.errors())

    def test_broken_reference(self):
        self.append("[Model](references/missing.md)\n")
        self.assertIn("broken local link", self.errors())

    def test_parentheses_escapes_and_titles_in_local_links(self):
        (self.package / "references").mkdir()
        (self.package / "references/model(1).md").write_text("# Model\n", encoding="utf-8")
        (self.package / "references/nested((1)).md").write_text("# Model\n", encoding="utf-8")
        (self.package / "references/with space.md").write_text("# Model\n", encoding="utf-8")
        self.append(
            '[Model](references/model(1).md "Title")\n'
            '[Nested](references/nested((1)).md)\n'
            '[Escaped](references/model\\(1\\).md)\n'
            '[Space](<references/with space.md> "Title")\n'
            '[Reference][model]\n[model]: references/model(1).md "Title"\n'
        )
        self.assertEqual([], VALIDATOR.validate(self.root))

    def test_missing_parenthesized_destination_is_still_checked(self):
        self.append("[Model](references/missing(1).md)\n")
        self.assertIn("broken local link: references/missing(1).md", self.errors())

    def test_file_uris_and_windows_paths_are_not_portable(self):
        original = self.core.read_text(encoding="utf-8")
        for target in ["file:///tmp/private.csv", "file:relative.csv", "C:\\data\\private.csv", "C:/data/private.csv"]:
            with self.subTest(target=target):
                self.core.write_text(original + f"\n[Data]({target})\n", encoding="utf-8")
                self.assertIn("nonportable local link", self.errors())

    def test_remote_urls_and_fragments_remain_allowed(self):
        self.append(
            "[Remote](https://example.org/source(1)?q=2#section)\n"
            "[Same page](#section)\n[Network](//example.org/source)\n"
        )
        self.assertEqual([], VALIDATOR.validate(self.root))

    def test_malformed_url_returns_an_error_without_crashing(self):
        self.append("[Source](http://[)\n[Model](missing.md)\n")
        errors = self.errors()
        self.assertIn("invalid link target", errors)
        self.assertIn("broken local link: missing.md", errors)

    def test_reference_cannot_escape_installed_package(self):
        (self.root / "README.md").write_text("Repository only", encoding="utf-8")
        self.append("[Instructions](../../README.md)\n")
        self.assertIn("link escapes installed package", self.errors())

    def test_symlink_cannot_bypass_package_boundary(self):
        (self.root / "outside.md").write_text("Outside package", encoding="utf-8")
        (self.package / "linked.md").symlink_to(self.root / "outside.md")
        self.append("[Outside](linked.md)\n")
        self.assertIn("escapes", self.errors())

    def test_unreferenced_directory_symlink_cannot_escape(self):
        outside = self.root / "outside"
        outside.mkdir()
        (outside / "source.md").write_text("Outside package", encoding="utf-8")
        (self.package / "assets").symlink_to(outside, target_is_directory=True)
        self.assertIn("assets: package entry escapes", self.errors())

    def test_broken_and_cyclic_symlinks_are_rejected(self):
        (self.package / "lost.csv").symlink_to("missing.csv")
        (self.package / "loop").symlink_to("loop")
        errors = self.errors()
        self.assertIn("lost.csv: invalid package symlink", errors)
        self.assertIn("loop: invalid package symlink", errors)

    def test_relative_internal_symlinks_remain_portable(self):
        (self.package / "linked.md").symlink_to("SKILL.md")
        (self.package / "linked_agents").symlink_to("agents", target_is_directory=True)
        self.assertEqual([], VALIDATOR.validate(self.root))

    def test_absolute_internal_symlink_is_not_portable(self):
        (self.package / "linked.md").symlink_to(self.core)
        self.assertIn("nonportable absolute symlink", self.errors())

    def test_package_root_cannot_escape_through_a_symlink(self):
        alternate = self.root / "alternate"
        (alternate / "skills").mkdir(parents=True)
        (alternate / "skills/protogen").symlink_to(self.package, target_is_directory=True)
        self.assertIn("package directory escapes", "\n".join(VALIDATOR.validate(alternate)))

    def test_parent_directory_cannot_escape_through_a_symlink(self):
        alternate = self.root / "alternate"
        alternate.mkdir()
        (alternate / "skills").symlink_to(self.package.parent, target_is_directory=True)
        self.assertIn("package directory escapes", "\n".join(VALIDATOR.validate(alternate)))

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
