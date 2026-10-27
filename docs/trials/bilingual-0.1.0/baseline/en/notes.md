# English baseline: Q and M

Created on 2026-10-27 using only the supplied English Protogen edition at `frozen/en/SKILL.md`, its quantitative, models, time-series, media and quality references, the common task input, and the PDF skill. No other edition, task outputs or repository reports were read. This is synthetic evaluation material, not a real experiment.

## Deliverables and reproduction

- `q.svg`, `q.pdf`: one A4 landscape page, mean estimates with frequentist 95% confidence intervals, calculated contrast, caption, sources and explicit limits.
- `m.svg`, `m.pdf`: one A4 landscape page, aligned states k = 0, 0.5 and 1 h^-1, fixed invented observations, missingness and a default-state comparison table.
- `m.html`: self-contained interactive model; native range slider, visible focus, keyboard control, reset, dynamic numerical table and chart description. No remote assets or runtime dependencies.
- `build.py`: runnable source for all five artifacts. SVG keeps editable text and vector paths; PDF and SVG are exported from identical figure artists.
- `check.mjs`: reproducible browser interaction checks and screenshot generation. `numerical-checks.txt` and `interaction-checks.txt` contain completed-check summaries. `qa/` contains inspected renderings.
- `first-version/`: unchanged first artifact and source versions saved before the self-review correction.

Run from this directory:

```bash
python3 build.py
node check.mjs
```

Build dependencies: Python 3.10+, NumPy and Matplotlib. Tested here with NumPy 2.3.5 and Matplotlib 3.10.8. Browser checks need Node.js, Playwright and Chromium. `check.mjs` accepts `CHROMIUM_EXECUTABLE` for a locally installed browser; it also supports the runtime's `CODEX_PRIMARY_RUNTIME_NODE_MODULES` as a dependency-location fallback. The actual passing run used the cached Chromium headless shell version 1194. PDF QA used Poppler (`pdfinfo`, `pdftoppm`) and pypdf 6.10.0. These are verification dependencies, not requirements to view the outputs.

The build defaults to `../../inputs/source.json`; override with `--source PATH`. It evaluates the exact exponential expression, using 241 plotting points between 0 and 4 h for a smooth vector line. The displayed model values are rounded to two decimal places; calculations retain floating-point precision. This sampling is a drawing approximation, not an ODE solver or an interpolation of observations.

## Representation and source locations

| Figure element | Source location | Transformation and limits |
| --- | --- | --- |
| Q mean points and intervals | `source.json`, Q.A, Q.B, Q.interval_kind | Direct plotting of A = 12 [10,14] and B = 13 [11,15]. Both positions share the same 9-16 scale; these are mean intervals, not observation ranges. |
| Q contrast | Q.A.mean and Q.B.mean | Arithmetic 13 - 12 = +1. No uncertainty for the contrast is invented and no significance conclusion is drawn from overlap. |
| Q unavailable answers | Q.unknown | Distribution shape/spread and a next-observation prediction interval cannot be reconstructed. Desirable direction is unspecified, so a larger estimate is not labelled better. |
| CI interpretation | `source.json`, sources.NIST, independently opened NIST section 1.3.5.2, Purpose: Interval Estimate for Mean, paragraphs about confidence coefficient | Checked the page content on 2026-10-27. 95% is long-run procedure coverage, not a probability assigned to the fixed mean after this interval is computed. |
| M curves | M.equation, C0, concentration_unit, time_unit, k_unit, default_k, k_range and k_step | Exact solution 80 exp(-kt), k chosen illustratively. Static states 0, 0.5 and 1; interactive range 0-1 by 0.1, default 0.5. |
| M observation marks | M.times, illustrative_observations, observation_status | Only supplied non-null observations plotted: (0,80), (1,52), (4,12). Markers are not connected. The absent observation at 2 h remains missing, with explicit text/table treatment. |
| M comparison table | Same observations and equation | Signed descriptive differences, observation minus model. At default k, model values are 80.00, 48.52, 29.43, 10.83 mg/L; residuals are +0.00, +3.48, missing, +1.17 mg/L. |
| M applicability and fit language | M.assumptions, parameter_status, uncertainty and source status | Nonnegative constant k, well-mixed system, no additional source/sink. The model was not fitted. No observation uncertainty or real-system empirical evidence is present. |

Checked external source: https://www.itl.nist.gov/div898/handbook/eda/section3/eda352.htm . The external source is used only for confidence-interval interpretation. The source's illustrative t-interval formula is not assumed to be Q's unknown construction method.

## Checks actually performed

One self-review round used the six quality areas as review prompts; these are not claimed to be six sequential review cycles.

- **Task and science:** all supplied quantitative values and units were checked against `source.json`; Q avoids reconstructed distributions, false benefit claims and unsupported prediction bounds. M keeps calculated curves, invented observations and missingness distinct. Common panel scales preserve exact time spacing.
- **Numerical execution:** ran `build.py` successfully twice. Assertions checked initial condition, 0 <= C <= 80, monotonic decline, k = 0 boundary, ordering of k states, all eleven allowed rate settings, exact values at all supplied times, and a finite-difference derivative against -kC. A separate reference expression uses Python `math.exp`. No numerical integrator or stochastic sampling is present, so convergence and random-seed checks are inapplicable.
- **Interaction execution:** `check.mjs` passed in Chromium headless shell. Tested initial k=0.5, Tab focus, visible focus outline, arrow increments/decrements, Home/End, clamping at both bounds, reset via Tab and Enter, every allowed k value, changing path and table values, stable observation count of three, preservation of both missing table cells, no browser page errors and no horizontal page overflow at 390px width. No screen-reader interaction was tested.
- **PDF execution:** `pdfinfo` and pypdf confirmed one page each, 841.89 x 595.276 pt (A4 landscape). Extracted text checks confirmed captions/source identifiers and representative numerical values. Both final PDFs were rendered with Poppler at 1123px width (approximately 96 pixels/inch A4 reading size) and visually inspected.
- **SVG and HTML visual review:** browser screenshots of both SVGs at 1123 x 794 were inspected and compared with the PDF renderings. Desktop HTML at 1100px and mobile HTML at 390px were also inspected. No clipped or overlapping content was seen. At mobile width the chart labels are small; the adjacent textual summary and value table remain readable and preserve the essential numerical information.
- **Editability/accessibility review:** both SVGs contain editable text and no embedded raster image. Both have meaningful native SVG `<title>` elements and detailed `dc:description` metadata, but no native `<desc>` element or ARIA linkage; this is a baseline export limitation. Visible captions and descriptions carry the material relations and limits. The HTML chart has a native title and dynamically updated description linked by `aria-labelledby`; its native slider has a visible label, keyboard instructions and `aria-valuetext`. PDFs are not tagged. No complete accessibility conformance claim is made.
- **Contrast spot check:** computed text/mark contrast on the actual background for the dark ink, muted ink and the three model/estimate colors; all exceed 5:1. Redundant marker shapes, line styles, labels and text preserve meaning without color discrimination. This is a limited check, not a full accessibility audit.

## Corrections and unsuccessful attempts

The first Q title, “Means are known; distributions are not,” could be read as claiming knowledge of true population means. The required function is to name the available summaries without overstating certainty. The final title is “Mean estimates do not reveal distributions.” No numerical values or interpretation were changed. First-version PDF/SVG and source files were preserved before this correction; the corrected build and Q PDF/SVG rendering were checked again.

The first browser-check launch could not find Playwright's expected headless-shell version 1234. The next launch using full Chromium 1194 failed because a process-singleton socket operation was not permitted. Neither attempt reached the interaction checks. A safer cached Chromium headless-shell 1194 launch succeeded and all checks above then ran. The checker gained an optional executable-path environment variable so no machine-specific path is committed into executable source.

## Missing inputs and remaining limits

Q lacks units, sample sizes, raw observations, the CI construction method, dependence between groups and the desirable direction. Consequently no distribution, confidence interval for the difference, prediction interval or benefit judgment is supplied. M lacks observation uncertainty and a real empirical data source; the observations are explicitly invented, and k is not fitted. No goodness-of-fit hypothesis test, parameter estimation, real-system validation, reader comprehension study, screen-reader test, cross-browser test or physical print test was performed.
