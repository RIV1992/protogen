"""Exercise package failures, not the scientific judgments in the skill."""

import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate.py"
SPEC = importlib.util.spec_from_file_location("protogen_validate", SCRIPT)
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)

PLATFORM_CARD = """interface:
  display_name: Протоген
  short_description: Научные модели и рабочие процессы в схемах
  default_prompt: Используй $protogen, чтобы наглядно объяснить модель или рабочий
    процесс и показать, что подтверждают источники.
  icon_small: assets/icon.svg
  icon_large: assets/icon.svg
policy:
  products:
  - chatgpt
  - codex
  - api
  - atlas
  allow_implicit_invocation: true
"""


def cli(*args):
    return subprocess.run([sys.executable, "-I", "-B", "-S", SCRIPT, *args],
                          capture_output=True, text=True, encoding="utf-8", timeout=10)


class InstalledEditionTests(unittest.TestCase):
    def test_isolated_editions_have_the_same_complete_guide_set(self):
        names = {
            "arguments", "concepts", "mechanisms", "media", "models", "quality",
            "quantitative", "selection", "sources", "time-series", "workflows", "writing",
        }
        guides = {f"references/{name}.md" for name in names}
        tools = {"scripts/check_mark.py", "scripts/check_paths.py", "scripts/check_exports.py", "scripts/check_svg.js"}
        expected = guides | tools | {"SKILL.md", "agents/openai.yaml"}
        for locale, display in [(".", "Protogen"), ("locales/ru", "Протоген")]:
            with self.subTest(locale=locale), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                package = shutil.copytree(SCRIPT.parents[1] / locale / VALIDATOR.SKILL,
                                          root / VALIDATOR.SKILL, symlinks=True)
                self.assertEqual([], VALIDATOR.validate(root))
                self.assertEqual(expected, {p.relative_to(package).as_posix()
                                            for p in package.rglob("*") if p.is_file()})
                core = (package / "SKILL.md").read_text(encoding="utf-8")
                self.assertEqual(guides, set(VALIDATOR.link_targets(core)))
                interface = (package / "agents/openai.yaml").read_text(encoding="utf-8")
                self.assertEqual(display, VALIDATOR.interface(interface)["display_name"])


class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.package = shutil.copytree(SCRIPT.parents[1] / "locales/ru/skills/protogen",
                                       self.root / VALIDATOR.SKILL, symlinks=True)
        self.card = self.package / "agents/openai.yaml"
        self.icon = self.package / "assets/icon.svg"

    def install_platform_card(self):
        self.card.write_text(PLATFORM_CARD, encoding="utf-8")
        self.icon.parent.mkdir()
        self.icon.write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")

    def test_platform_wrap_preserves_each_portable_field(self):
        portable = VALIDATOR.interface(self.card.read_text(encoding="utf-8"))
        self.install_platform_card()
        platform = VALIDATOR.interface(PLATFORM_CARD)
        self.assertEqual(portable, {k: platform[k] for k in portable})
        self.assertEqual(platform, VALIDATOR.interface(PLATFORM_CARD.replace("рабочий\n    ", "рабочий ")))
        result = cli("--platform", self.package)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_profiles_cannot_be_substituted(self):
        self.assertEqual(1, cli("--platform", self.package).returncode)
        self.install_platform_card()
        result = cli("--root", self.root)
        self.assertEqual(1, result.returncode)
        self.assertIn("assets/icon.svg: unexpected package file", result.stdout)
        self.assertIn("agents/openai.yaml", result.stdout)

    def test_manifest_detects_hidden_binary_and_missing_unlinked_files(self):
        # Also remove the local links so broken-link checks cannot mask omissions.
        for path, target in [("SKILL.md", "references/models.md"),
                             ("references/workflows.md", "scripts/check_paths.py")]:
            source = self.package / path
            text = source.read_text(encoding="utf-8")
            source.write_text(text.replace(target, "#anchor"), encoding="utf-8")
            (self.package / target).unlink()
        (self.package / "unused.bin").write_bytes(b"\xff")
        (self.package / "scripts/.extra").write_bytes(b"")
        for platform in (False, True):
            with self.subTest(platform=platform):
                if platform:
                    self.install_platform_card()
                result = cli("--platform", self.package) if platform else cli("--root", self.root)
                self.assertEqual(1, result.returncode, result.stderr)
                for name in ("unused.bin", "scripts/.extra"):
                    self.assertIn(f"{name}: unexpected package file", result.stdout)
                for name in ("references/models.md", "scripts/check_paths.py"):
                    self.assertIn(f"{name}: missing package file", result.stdout)

    def test_empty_guide_and_empty_script_fail(self):
        for name in ("references/concepts.md", "scripts/check_mark.py"):
            (self.package / name).write_bytes(b" \n")
            self.assertIn(f"{name}: file is empty", VALIDATOR.validate(self.root))

    def test_platform_icon_must_be_present_and_parse_as_svg(self):
        self.install_platform_card()
        self.icon.unlink()
        for content in (None, "", "<not-svg/>", "<svg>"):
            with self.subTest(content=content):
                if content is not None:
                    self.icon.write_text(content, encoding="utf-8")
                errors = VALIDATOR.validate(self.package, platform=True)
                self.assertTrue(any("assets/icon.svg:" in e for e in errors), errors)

    def test_platform_rejects_malformed_fields_and_wrong_invocation(self):
        self.install_platform_card()
        for old, new in [
            ("$protogen", "$protogen-preview"),
            ("$protogen", "# $protogen"),
            ("$protogen", "$other"),
            ("    процесс", "    nested: процесс"),
            ("    процесс", "    - процесс"),
            ("    процесс", "  default_prompt: процесс"),
            ("  icon_small: assets/icon.svg", "  icon_small: ../icon.svg"),
            ("  icon_large: assets/icon.svg", "  icon_large: https://example.org/icon.svg"),
            ("  icon_large: assets/icon.svg", ""),
            ("  - api", "  - codex"),
            ("  - api", "  default_prompt: $protogen"),
            ("invocation: true", 'invocation: "true"'),
            ("policy:", "interface:\npolicy:"),
        ]:
            with self.subTest(old=old, new=new):
                self.card.write_text(PLATFORM_CARD.replace(old, new), encoding="utf-8")
                errors = VALIDATOR.validate(self.package, platform=True)
                self.assertTrue(any(e.startswith("agents/openai.yaml:") for e in errors), errors)


class PackageValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.package = shutil.copytree(SCRIPT.parents[1] / VALIDATOR.SKILL,
                                       self.root / VALIDATOR.SKILL, symlinks=True)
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
        self.append("[Model](references/models.md)\n")
        self.assertEqual([], VALIDATOR.validate(self.root))

    def test_missing_description(self):
        self.core.write_text("---\nname: protogen\n---\n# Протоген\n", encoding="utf-8")
        self.assertIn("description is required", self.errors())

    def test_description_limit_counts_characters_in_both_languages(self):
        for char in ("A", "Я"):
            for count in (1024, 1025):
                with self.subTest(char=char, count=count):
                    self.core.write_text(
                        f'---\nname: protogen\ndescription: "{char * count}"\n---\n# Protogen\n',
                        encoding="utf-8",
                    )
                    if count == 1024:
                        self.assertEqual("", self.errors())
                    else:
                        self.assertIn("1024 characters", self.errors())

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
        # The three synthetic files are outside the manifest. All links resolve.
        self.assertCountEqual(
            [f"references/{name}.md: unexpected package file"
             for name in ("model(1)", "nested((1))", "with space")],
            VALIDATOR.validate(self.root),
        )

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
        guide = self.package / "references/models.md"
        guide.unlink()
        guide.symlink_to("../SKILL.md")
        self.assertEqual([], VALIDATOR.validate(self.root))
        (self.package / "linked_agents").symlink_to("agents", target_is_directory=True)
        self.assertEqual(["linked_agents: unexpected package entry"], VALIDATOR.validate(self.root))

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
        original = path.read_text(encoding="utf-8")
        for invocation in ("$another", "$protogen-preview", "$protogen2", "my$protogen", "$$protogen"):
            with self.subTest(invocation=invocation):
                path.write_text(original.replace("$protogen", invocation), encoding="utf-8")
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
