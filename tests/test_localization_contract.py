"""Textual regression guards, not proof of translation or behavioral equivalence.

These deliberately pin the repaired applicability clauses. A substantive rewrite
requires human review and a corresponding update to these guards.
"""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class LocalizationContractTests(unittest.TestCase):
    def test_english_checks_include_reused_and_user_supplied_models(self):
        for name in ("models.md", "selection.md"):
            with self.subTest(reference=name):
                text = (ROOT / "skills/protogen/references" / name).read_text(encoding="utf-8")
                self.assertIn("you create, modify, or reuse in the deliverable", text)
                self.assertRegex(text, r"including (?:one|those) supplied by the user\.")
                self.assertNotIn("only for a numerical model you have created", text)
                self.assertNotIn("only for models you have created", text)
                self.assertIn(
                    "These checks do not apply to a plan or a qualitative diagram "
                    "without a numerical implementation.", text,
                )

    def test_russian_checks_include_reused_and_user_supplied_models(self):
        for name in ("models.md", "selection.md"):
            with self.subTest(reference=name):
                text = (ROOT / "locales/ru/skills/protogen/references" / name).read_text(encoding="utf-8")
                self.assertIn("создаёшь, изменяешь или используешь в результате", text)
                self.assertRegex(text, r"включая предоставленн(?:ую|ые) пользователем\.")
                self.assertNotIn("только для созданной численной модели", text)
                self.assertNotIn("только для созданных моделей", text)
                self.assertIn(
                    "Для плана или качественной схемы без численной реализации "
                    "эти проверки не требуются.", text,
                )


if __name__ == "__main__":
    unittest.main()
