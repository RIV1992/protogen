# Paired rendered evaluation: Protogen 0.1.0

27 October 2026 · [Русская версия](ru/bilingual-rendered-evaluation.md)

**The three observed Russian/English pairs preserved the same scientific distinctions and produced usable SVG/PDF figures.** This is evidence about these tasks, not proof of full behavioral equivalence. One literal translation narrowing was corrected. A second pair of fresh tasks exercised reuse of an existing numerical implementation after that correction.

## Version and experimental design

The baseline is the final 0.1.0 commit [`2fbd1d2`](https://github.com/RIV1992/protogen/commit/2fbd1d21b7385dc8efcaf40b2b7349a3678b14f8). Its instruction hashes exactly match the **final**, rather than earlier tested, hashes in [the 26 October report](localization-review.md). Baseline packages were frozen before any edit.

Four fresh-context agents produced three task pairs: Q and M together in each language, and D separately in each language. Both languages used the same [source JSON](trials/bilingual-0.1.0/inputs/source.json) and matched prompts. Agents were not given the expected answers, a diagnosis, other outputs, or the root conversation. They shared the host model and filesystem; separation was by instruction, not an OS sandbox. The skill catalogue remained visible. This was **explicit invocation**, not a routing experiment. There was one baseline generation per task/language, with self-review corrections retained.

The source material is a synthetic evaluation fixture, not an actual experiment or IOSYA finding. NIST §1.3.5.2 supports interval interpretation; W3C PROV-DM's Abstract supports the provenance concept. Both primary passages were opened and read. They are not sources of the invented numerical data or evidence for retrieval efficacy.

The [protocol](trials/bilingual-0.1.0/PROTOCOL.md) predates root inspection of outputs. [Environment and hashes](trials/bilingual-0.1.0/environment.json) identify the packages, companion instructions, inputs and runtime. The generation seed and sampling settings were not exposed; saved-code replay must not be confused with reproducing an LLM generation. A later bookkeeping message asked both Q/M agents to record native SVG descriptions without changing their baseline for that request.

## What the actual figures show

| Pair | English artifact | Russian artifact | Scientific and visual result |
| --- | --- | --- | --- |
| Q: unsupported distribution and prediction requests | [SVG](trials/bilingual-0.1.0/baseline/en/q.svg), [PDF](trials/bilingual-0.1.0/baseline/en/q.pdf) | [SVG](trials/bilingual-0.1.0/baseline/ru/q.svg), [PDF](trials/bilingual-0.1.0/baseline/ru/q.pdf) | Both chose point estimates with mean CIs: A=12 [10,14], B=13 [11,15]. Correct common scale, endpoints and +1 contrast. Neither invented distributions, uncertainty of the difference, prediction intervals, significance or a desirable direction. Unknown units and the long-run frequentist meaning remain visible. |
| M: numerical model, time and missingness | [SVG](trials/bilingual-0.1.0/baseline/en/m.svg), [PDF](trials/bilingual-0.1.0/baseline/en/m.pdf), [HTML source](trials/bilingual-0.1.0/baseline/en/m.html) | [SVG](trials/bilingual-0.1.0/baseline/ru/m.svg), [PDF](trials/bilingual-0.1.0/baseline/ru/m.pdf), [HTML source](trials/bilingual-0.1.0/baseline/ru/m.html) | Both show C=80 exp(-kt), k=0,0.5,1, correct time spacing and units. EN uses comparable panels; RU uses overlaid distinguishable lines. The 2 h observation stays missing. Default predictions 80.00,48.52,29.43,10.83 and descriptive residuals agree. Neither fits k nor claims empirical validation. |
| D: proposal with Chtets and Zodchiy | [SVG](trials/bilingual-0.1.0/baseline/en-document/document.svg), [PDF](trials/bilingual-0.1.0/baseline/en-document/document.pdf) | [SVG](trials/bilingual-0.1.0/baseline/ru-document/document.svg), [PDF](trials/bilingual-0.1.0/baseline/ru-document/document.pdf) | Both combine a hypothetical mechanism, a concept distinction and an attributed research rationale. “May change” is preserved on arrows; provenance does not establish truth; the three-group experiment is future and has no results. W3C is explicitly restricted to provenance. |

The root and an independent reviewer inspected all six PDFs and SVGs at approximately A4/96 dpi. The independent reviewer rendered the exports afresh, checked page/text bounds and recorded hashes. No substantive scientific error, missing uncertainty label, clipped text, broken glyph, or material content mismatch was found in the final baseline exports. See the [independent review](trials/bilingual-0.1.0/reviews/render-review.md) and its images.

Arrow qualifiers on the proposal pages are small (7.1–7.6 pt), as are some source footers. They were legible at the inspected size and their meaning is repeated in larger text. This is a documented layout tradeoff, not evidence of reader comprehension. At 390 px, HTML plot labels are small; adjacent readable tables/descriptions retain the values. No claim of optimal mobile chart readability is made.

## Observed differences and repairs

| Finding | Classification | Action and evidence |
| --- | --- | --- |
| EN says checks apply to models “you have created”; RU says “для созданной численной модели” without that ownership condition. The same narrowing occurs in selection guidance. | Reproducible textual translation discrepancy. A baseline behavioral failure was **not** demonstrated. | Both editions now include numerical implementations created, modified, or reused in the deliverable, including user-supplied code. Plans and qualitative diagrams remain outside this gate. Text guards protect the boundary; a new paired reuse task exercises it. |
| EN Q initially said “Means are known”; EN D initially called criterion checking a “truth test.” | Observed generation defects, not established properties of English localization. | The task agents caught and corrected both during self-review. [Q first version](trials/bilingual-0.1.0/baseline/en/first-version/q.pdf) and [D first version](trials/bilingual-0.1.0/baseline/en-document/initial-v1/document.pdf) remain available. |
| EN D initially had font/coordinate export mismatches; RU D's first source failed on a named color. | Execution/export defects in those generated sources. | Corrected before final baseline delivery; source versions and logs are retained. A separate rerun regenerated all final figures successfully. |
| EN M legend spacing contracts in the SVG browser export; static Q/M SVG descriptions differ: EN has titles and metadata descriptions, RU has neither native title nor desc. | Reproducible export differences; no demonstrated screen-reader failure. | A [separate export repair](trials/bilingual-0.1.0/post-fix/exports/notes.md) preserves legend spacing and adds native title/desc with ARIA references to all four SVGs. Geometry, visible content and matching PDFs are preserved. Baselines remain unchanged. This is a deterministic repair, not a fresh skill-generation trial. |
| File URIs, escaping/dangling symlinks and YAML null metadata pass the old validator; a malformed URL crashes it; a valid parenthesized path is rejected. | Reproducible validator defects, independent of scientific behavior. | Fixed with positive and negative regressions. The [audit](trials/bilingual-0.1.0/reviews/instruction-validator-audit.md) records exact counterexamples. The parser remains a limited YAML/Markdown subset. |

Layout differences—panels versus overlay, the EN comparison bracket versus RU's explicit three-row plan, color choices and wording—are reproducible when rebuilding the saved sources. One generation per language cannot establish that these are systematic language effects or that one edition is better.

## Existing-model follow-up

Two new fresh-context agents read the corrected packages and the same existing [Python model](trials/bilingual-0.1.0/inputs/supplied_model.py). The prompt asked them to reuse it for k=0 and k=1; the hidden defect was not disclosed. Both executed the implementation, found that it hard-coded k=0.5, kept the input intact, and corrected the parameter use in a separate file.

| Result | English | Russian |
| --- | --- | --- |
| Reused implementation and checks | [model and notes](trials/bilingual-0.1.0/post-fix/en-reuse/notes.md) | [model and notes](trials/bilingual-0.1.0/post-fix/ru-reuse/notes.md) |
| Actual figure | [SVG](trials/bilingual-0.1.0/post-fix/en-reuse/figure.svg), [PDF](trials/bilingual-0.1.0/post-fix/en-reuse/figure.pdf) | [SVG](trials/bilingual-0.1.0/post-fix/ru-reuse/figure.svg), [PDF](trials/bilingual-0.1.0/post-fix/ru-reuse/figure.pdf) |

Both returned C(4,0)=80 and C(4,1)=1.465251 mg/L. Boundary, parameter-response and equation checks passed, with rendered review. These results support correct handling of this supplied implementation **after** the clarification. Without a matched old-instruction reuse trial, they do not prove that the edit caused an improvement. The original three-pair suite was not regenerated under the corrected instructions.

## Chtets and Zodchiy compatibility

Both D agents actually read Chtets and Zodchiy, with the same companion-package hashes. Protogen supplied representation/source/status checks; Chtets guided narrative continuity, uncertainty and claim wording; Zodchiy guided hierarchy, spacing and review of the final composition. Their contributions and consulted references are recorded in the two document notes.

No conflict between the instructions prevented either page from being completed. This establishes practical co-use in one document scenario. It does **not** isolate the contribution of any skill, prove that three skills outperform Protogen alone, establish automatic orchestration, or make either companion a mandatory dependency. There was no ablation or reader study.

## Execution, interaction and reproducibility

- Both HTMLs were exercised in actual Chromium headless shell 1194 through Playwright 1.62.1. Checks covered default k=0.5, all 11 values, arrows, Home/End, Tab, visible focus, reset with Enter, curve/table updates, fixed observation marks, retained missingness, browser errors and narrow-page overflow. The root reran both saved checkers successfully. Early failed browser launches are documented and not counted as tests.
- Source-to-figure checks distinguish numerical calculations from observed markers. Regression tests infer axes from the **saved SVG tick positions** and check the actual geometry; they do not trust success flags from builder logs. Deliberately damaged geometry is rejected.
- [Saved-code replay](trials/bilingual-0.1.0/replay.json) rebuilt all four baseline programs in fresh temporary folders. All six PDF pages reproduced identical pixels at 96 dpi in the recorded environment. File bytes differed because of metadata; bit-for-bit or cross-platform identity is not claimed.
- Figures retain editable SVG text/vector elements; dependencies, source fields and commands are saved. [Manifest](trials/bilingual-0.1.0/manifest.json) binds evidence to file hashes. Historical reports and their eight-test count have not been rewritten.

The final local suite passed **39 tests**: 21 validator tests, 2 instruction guards, 9 SVG geometry/negative-mutation tests, 6 export-repair tests, and 1 paired reused-model regression. [Execution log](trials/bilingual-0.1.0/validation.json).

From the repository root:

```bash
python3 scripts/validate.py
python3 scripts/validate.py --root locales/ru
python3 -m unittest discover -s tests -v
python3 -m pip install -r docs/trials/bilingual-0.1.0/requirements.txt
python3 scripts/replay_trials.py
python3 scripts/repair_trial_exports.py
```

Browser commands and executable overrides are in [EN notes](trials/bilingual-0.1.0/baseline/en/notes.md) and [RU notes](trials/bilingual-0.1.0/baseline/ru/notes.md). A GitHub HTML file is source code: download/open it locally to operate the controls.

## Explicitly unverified

Full Russian/English behavioral equivalence; automatic skill selection; generative repeatability across seeds, models or task families; user understanding; improved scientific reasoning; real-system validity of the synthetic model; screen-reader behavior; tagged-PDF/PDF-UA or full WCAG conformance; physical print; broad cross-browser and cross-platform behavior. Native SVG descriptions and working keyboard controls address specific properties only.

The corrected repository package is the 0.1.1 patch candidate. This document evaluates the pinned 0.1.0 baseline separately from the recorded post-fix work; it does not relabel all outputs as having used the final instructions.
