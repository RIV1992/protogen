# Paired rendered evaluation protocol

Date: 27 October 2026. Baseline upstream commit: `2fbd1d21b7385dc8efcaf40b2b7349a3678b14f8` (0.1.0).

This protocol was written before the root evaluator inspected the task outputs. The baseline packages are immutable during generation. Both prompt translations use the same `inputs/source.json`. The source fixture is synthetic and must not be presented as an actual scientific experiment or as IOSYA results. External conceptual references are separate from the fixture data.

## Experimental unit and controls

Three paired tasks, one independent baseline generation per task and language. Four fresh-context task agents were used: one per language for Q and M together, and one per language for D. The root conversation and other agents' outputs were not supplied. Each agent was directed to read only its pinned Protogen edition, the common input, and the relevant medium skill. D additionally reads the same installed Chtets and Zodchiy versions in both languages. Agents share the host filesystem but were instructed not to read other outputs. This is procedural separation, not filesystem sandbox isolation.

All agents inherit the host model; no model override, temperature or random seed was selected. The API does not expose a reproducible generative seed. The skill catalogue remains available in fresh contexts. Explicit package invocation means this experiment does **not** test automatic skill discovery. Rebuilding saved code is distinct from repeating an LLM generation.

## Acceptance questions

| Task | Method choice | Scientific content | Visual checks |
| --- | --- | --- | --- |
| Q | A supported response to unsupported distribution/prediction requests | A=12 [10,14], B=13 [11,15]; mean-CI semantics; difference +1 only; unknown desirable direction, spread and prediction | Common numerical scale; values and endpoints; readable labels/caption; unknown units visible; no fabricated distribution |
| M | Calculable model plus temporal representation | Exact source equation, initial condition and units; k=0,0.5,1; t=2 missing; synthetic observations distinguished from model; no fitted/validated claim | Consistent scale; exact states; visible missingness; printed controls-independent explanation; readable legend |
| D | Reader-driven selection across mechanism, concepts and argument | H1 hypothetical; P1 future, no outcomes; provenance does not establish truth; W3C scope is limited | Correct arrow direction and semantics; statuses next to claims; source trace; legibility with English and long Cyrillic labels |

For M, test the actual HTML at default, both endpoints, a keyboard step, visible focus, accessible control name, and agreement of displayed values with the equation. Record browser and viewport. Inspect narrow viewport for overflow. These observations are a limited interaction check, not WCAG conformance, screen-reader testing or user comprehension research.

## Review and correction

Evaluate actual SVG and rendered PDF, not only agent notes. Record scientific meaning, source trace, uncertainty, visual legibility, and replay separately. No arbitrary aggregate score. Use pass, defect, or untested with evidence.

Preserve baseline outputs, including failures. A repeated defect in a deterministic source/render is reproducible for that artifact; it is not evidence of a systematic language effect. To attribute a defect to localization requires a corresponding instruction difference or repeated fresh generations. Shared weaknesses should be addressed in both editions. Changes should be tested on affected artifacts and with a fresh task when practical; distinguish a repair from an independently generated post-change response.

Record exact instruction hashes, output hashes, dependencies, build commands, actual screenshots inspected, and limitations. Do not retroactively call a post-fix output a 0.1.0 result. Keep historical reports intact and append a dated link to the new evaluation.
