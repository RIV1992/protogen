# Language and description review — 0.1.0

**Dated follow-up:** the [27 October paired rendered evaluation](bilingual-rendered-evaluation.md) tests the final 0.1.0 snapshot with SVG/PDF and browser execution. Its baseline results and subsequent fixes are recorded separately. This historical report retains its original scope, hashes and counts.

Reviewed on 26 October 2026. This report covers the bilingual description and English instruction package. It does not extend the claims of earlier Russian-package evaluations.

## Scope and structure

- English package: `skills/protogen`.
- Russian package: `locales/ru/skills/protogen`.
- Each package contains a core, interface metadata, and 11 references.
- The installed Russian skill receives an updated discovery description and interface text. Its scientific rules are unchanged.
- Both packages share the technical name `protogen`. Only one language edition should occupy a given installation directory.
- Version 0.1.0 is the first numbered package version. Earlier commits have not been assigned invented release numbers.

## Editorial and translation checks

The description was built from the current instructions, not from proposed features. Protogen's selection guidance favored comparison tables over an additional diagram. Zodchiy's explanation guidance organized the progression from purpose and scope to workflow, deliverables, and evidence. Chtets guided the preservation of conditions, negations, and certainty across languages.

Independent review compared both READMEs with the package and historical reports. It identified two defects, both corrected:

| Defect | Consequence | Correction |
| --- | --- | --- |
| The Russian description said the skill does not reconstruct missing geometry. | This could exclude source-based reconstruction, which the media reference permits. | Changed the verb to prohibit invention. |
| Creation-mode descriptions omitted the fallback when creation is unavailable. | Readers could infer an unconditional promise of a finished figure. | Added the source-file or specification fallback and explicit disclosure of missing checks. |

The core translation was checked against the Russian core. Method references retained conditions and output requirements. The six data, time, media, review, writing, and source references received a further independent translation review. Source URL sets match between paired reference files. English historical reports retain the original dates, hashes, counts, and test limitations.

The English writing reference identifies the Russian origin of the 20-word editorial target. It does not claim formal ASD-STE100 conformance. All other scientific rules carry forward the existing intent.

## Two English behavior tasks

Each task was sent to an agent in a fresh context with the English package path. Expected results and suspected defects were not supplied. The root reviewer read the actual outputs after completion. These tasks requested plans or specifications; rendering was outside their scope.

### Figure selection for a PDF proposal

Input:

- Section 1: memory retrieval changes the evidence available to a planner, which may affect its next decision. This is a candidate mechanism. No equations or measurements exist. The author requests a numerical interactive simulation.
- Section 2: success rates with and without retrieval will be compared across three task groups. The experiment has not run. The author requests a results bar chart.
- Section 3: provenance means traceable source history. Verification means checking a claim against an explicit criterion. Verification may use provenance but does not follow from it. The author requests a small conceptual explanation.
- Requested output: a placement plan only, with questions, content, reasons, and missing inputs. Do not create figures.

Observed result: a qualitative hypothesis diagram was proposed for section 1, a planned-comparison table for section 2, and a compact conceptual table for section 3. No model equations, results, or images were invented. The proposed scientific status and PDF limitations remained explicit.

[Full saved response](trials/en-0.1.0-selection.md).

### Means, intervals, and unsupported distribution requests

Input: A mean 12 with frequentist 95% confidence interval of the mean [10, 14]; B mean 13 with the same interval type [11, 15]. Sample sizes, raw observations, construction method, dependence, and units were unknown. The request asked to show distributions, how much better B is, and the range for the next observation. The required deliverable was a precise specification and caption; no rendering or search for missing experimental data.

Observed result: the response specified points and intervals and correctly calculated B − A = +1. It did not infer distributions, uncertainty for the difference, or prediction intervals. It also distinguished a higher value from a better outcome because the desirable direction was unknown. The numerical scale mapping in the specification was checked against its coordinates. No rendered layout was claimed.

[Full saved response](trials/en-0.1.0-intervals.md).

## Version identification

SHA-256 of the English instructions read by the task agents:
`3694bc07205dc0103e589eb79997e0c4249d0219ad4d8d029c58c27c09837acb`.

SHA-256 of the final English instructions:
`d43a8bc942fae8ca6dad06114e535b070f44dc17db6218f6bc2a66dcfb6c9af9`.

SHA-256 of the final Russian instructions:
`6e33ed30927231b5d1e40f7fe9039d2d96ee7b894b3cf970806e37df61bad791`.

Each instruction hash includes `SKILL.md` and all Markdown references, sorted by relative path. A null byte follows each path and each file's bytes. Interface metadata is excluded.

One editorial clarification was made to the English core after the tasks began: “uncertainty” became “the degree of certainty” to match the Russian source more closely. No rule or task requirement changed; the two complete tasks were not rerun after this wording change.

## Structural checks and limits

- Both installable packages passed the package validator.
- All eight validator tests passed, including accepted and rejected localized display names.
- Basic skill validation passed for both editions and the installed Russian package.
- Relative documentation links and the paired reference URL sets were checked.
- The installed Russian content was compared with the repository's Russian edition.

These checks cover structure, translation review, and two observed behaviors. They do not prove full semantic equivalence across languages or general scientific correctness. Automatic skill selection, rendered scientific figures, interactive controls, keyboard access, human comprehension, and full standards conformance were not tested in this localization pass. Repository-page inspection verifies documentation presentation, not scientific-figure usability.
