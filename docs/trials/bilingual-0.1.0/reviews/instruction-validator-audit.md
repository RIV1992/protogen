# Independent audit of Protogen 0.1.0

Reviewed the local snapshot commit `218215b68e5e2e105f62044f1e1199c06cd207ff`, identified by its commit message and the lead as an exact snapshot of upstream `2fbd1d21b7385dc8efcaf40b2b7349a3678b14f8`. Read both cores, all 11 paired references, the validator/tests, and evaluation/localization reports. This audit does not evaluate the new parallel bilingual trial outputs. Repository scientific instructions were not edited.

## Translation and scientific rules

**One narrow textual discrepancy; no demonstrated scientific behavior failure.** In `skills/protogen/references/models.md:61`, English restricts numerical checks to a model “you have created.” Russian `locales/ru/skills/protogen/references/models.md:61` says “для созданной численной модели,” without specifying its creator. The last section of paired `selection.md` similarly adds “you” in English. Literally, English excludes a user-supplied existing model. The Russian wording can include it. This is a small agency restriction introduced by translation, rather than a reversed scientific claim. Its actual behavioral consequence remains untested. A minimal correction could specify applicability to numerical models being created, adapted, or checked in this task in both editions.

**Related shared instruction ambiguity.** Both editions use model creation as a gate for checks, while the core broadly requires applicable computational checks for a numerical model. The intended distinction seems to be numerical work versus a qualitative fallback or selection-only plan. Ownership is a less precise boundary. A meaningful bilingual regression would supply an existing numerical implementation with one seeded unit or boundary-condition defect, request its visual explanation and verification, and check whether the defect is found without claiming unperformed execution. This should use a fresh context and withhold the seeded defect from the executing agent.

No other concrete lost negation, changed uncertainty level, or newly invented scientific relation was established. Important paired rules agree: no causation from chronology/correlation; no empirical sample requirement for proof; no manufactured distributions from means and intervals; no frequentist-to-Bayesian reinterpretation; no invented numerical flows; retain missing values and unequal time spacing; distinguish geometry reconstruction from observation; and distinguish execution, visual inspection, empirical validation, and user acceptance. This manual comparison is not proof of full equivalence.

## Reproduced validator defects and fixes

Before changes, both real packages and all 8 existing tests passed. Each counterexample below was applied independently to a temporary copy of the English package.

| Reproduction | Observed baseline behavior | Consequence and correction |
| --- | --- | --- |
| Append `[Private source](file:///tmp/nonportable-observation.csv)` | `validate()` returned `[]` | `scripts/validate.py` skipped every URL scheme, allowing machine-local file references. File URIs and Windows drive paths now produce a portability error; HTTP(S), network URLs, and fragments remain supported. |
| Add an unreferenced symlinked directory pointing outside the package; separately add a dangling file symlink | Both returned `[]` | The `is_file()` gate ran before boundary checking. All entries are now checked first, including directory, dangling, and cyclic symlinks. Absolute internal symlinks are also rejected because they do not survive relocation; relative internal links remain accepted. |
| Make `skills/protogen`, or its `skills` parent, point outside the validation root | The resolved directory became the trusted package root | The resolved package must now remain inside the chosen validation root. Invalid/cyclic package paths return an error. |
| Create `references/model(1).md`; link `[Model](references/model(1).md)` | False broken-link error for `references/model(1` | Inline destinations now preserve balanced parentheses, escaped punctuation, angle-bracket destinations, and optional titles. Missing files with these names still fail. |
| Append `[Source](http://[)` | Uncaught `ValueError: Invalid IPv6 URL` | Invalid destinations now produce an ordinary validation error and do not prevent checking later links. |
| Set `description: null` | `validate()` returned `[]` | The subset parser treated a YAML null token as nonempty text. Unquoted null/boolean words now fail; quoted literal words are accepted, including in interface metadata. |

Implementation is confined to `scripts/validate.py` and `tests/test_validate.py`. The parser remains a deliberately limited standard-library parser, not a complete YAML or CommonMark validator. The fixes add 13 focused tests, with paired positive/negative cases where appropriate. Tests check observable failures and portability boundaries rather than scientific instruction wording.

Validation after changes: all **21 tests passed**; English and Russian package validation passed; `git diff --check` passed. No commit was created.

## Verification and reporting boundaries

The historical reports are appropriately bounded. `docs/evaluation.md` and `docs/evaluation-challenge.md` explicitly identify themselves as translations of Russian-package evaluations. `docs/localization-review.md:31–52` describes two English tasks that produced plans/specifications, not rendered figures. Its final section explicitly excludes automatic routing, rendered usability, interactive controls, keyboard access, human comprehension, and full standards conformance. The observed difference between tested and final instruction hashes, and the absence of a full rerun after a wording correction, are disclosed at lines 54–67.

Consequently, these are **untested properties**, not established defects: equivalent behavior across languages on a common scientific input; correct rendering and keyboard access in the English edition; audience comprehension; superiority over the previous package; and automatic invocation. Neither package validation nor URL-set equality establishes them. The reports should retain these limitations after the new tests are added; a new passing package-test count must not retroactively change the historical counts or expand the old trial claims.

Useful next behavioral regressions are: the existing-model check described above; a matched English/Russian paired-data or irregular-time rendering task with identical data and target size; and a tool-unavailable task that verifies honest separation of source preparation, execution, and visual inspection. These should compare actual artifacts and check records, not just preferred phrasing.
