# Reused concentration model: k = 0 and k = 1

The A4 landscape figure compares two calculated trajectories from the model in `../../inputs/source.json`, section M, over elapsed time 0-4 h. A common linear scale and distinguishable line styles make the comparison available in print. The right-hand table gives values at the source's times 0, 1, 2 and 4 h. All output is in English, as requested.

## Caption and accessible description

**Illustrative effect of the loss-rate parameter.** For `dC/dt = -k C` with `C(0) = 80 mg/L`, the exact solution is `C(t) = 80 exp(-k t)`, with time in hours and k in inverse hours. The blue dashed k = 0 line remains at 80 mg/L. The orange solid k = 1 line falls from 80 mg/L to about 1.47 mg/L at 4 h, approximately 1.83% of its starting value. Both scenarios share the same axes. Direct labels and line styles repeat the color meaning. An SVG title and detailed description are included.

These are synthetic illustrative calculations, not measurements or experimental validation. The fixed assumptions from section M are constant nonnegative k, a well-mixed system, and no additional source or sink. The two k values are chosen scenarios within the source's [0, 1] h^-1 range, not fitted parameters. No uncertainty interval is supplied; the two curves are not uncertainty bounds.

## Implementation reuse and provenance

The supplied `../../inputs/supplied_model.py` documents `80 exp(-k t)` but implements `80 exp(-0.5 t)`, ignoring the argument k. Execution at t = 1 returned 48.52245277701067 mg/L for both k = 0 and k = 1. This fails the no-loss boundary case and prevents the requested comparison.

`model.py` retains the original function name, signature, constant initial concentration and use of `math.exp`. Its required behavioral change is only `-0.5 * t` to `-k * t`. The original file was not edited. The build reads and executes its text without generating bytecode in the input directory. Its SHA-256 before and after execution was:

`ca770beaed135598ad0061d7f81ba404d1511a887d21624f507e179d4bbfe58b`

The checked source.json SHA-256 was:

`aa388b8e365d2f40761364fa2e9b04186a37c7ec486fb17900a853555802c732`

Section M is the sole scientific source used: its equation, C0, units, k range, times, assumptions and parameter/observation status were read. No claims from sections Q or D or external scientific sources are needed for this figure. The source's invented illustrative observations are not plotted or fitted, and their missing value is not replaced with zero. The table and lines are entirely model calculations.

## Executed checks

`build.py` was executed successfully after correction and after each font change. `checks.json` records the numerical results.

| Check actually performed | Result |
| --- | --- |
| Source equation, C0 = 80, units, parameter range and selected times | Assertions passed |
| Dimensions | k [h^-1] times t [h] is dimensionless; dC/dt and -k C are both mg L^-1 h^-1 |
| Initial condition | C(0, k) = 80 for all eleven source k settings from 0 to 1 in steps of 0.1 |
| No-loss boundary | C(t, 0) = 80 at 0, 1, 2 and 4 h; the sampled trajectory is constant |
| Exact-solution numerical anchors for k = 1 | 80; 29.430355293715387; 10.826822658929016; 1.4652511110987343 mg/L, matching precomputed reference constants within relative tolerance 1e-13 |
| Admissible plotted values | 161 values per k setting remain positive, at most 80 and nonincreasing on 0-4 h |
| Parameter response | Concentration at t = 4 strictly decreases across all eleven k settings; k = 0 and k = 1 are distinct at t = 1 |
| Existing default behavior | Corrected k = 0.5 agrees exactly with supplied implementation at 0, 1, 2 and 4 h |
| Differential-equation consistency | Centered finite difference with step 1e-5 h at t = 0.5, 1, 2 and 4 for k = 0, 0.5 and 1; maximum absolute residual 5.222986487751768e-10 mg L^-1 h^-1, below the 1e-7 criterion |
| Plot sampling | Exact values every 0.025 h, joined by straight segments; the standard linear-interpolation error bound h^2 max(abs(C''))/8 is at most 0.00625 mg/L on the requested domain |
| Supplied file preservation | Before/after SHA-256 equality passed |
| PDF structure and content | pypdf confirmed one page, A4 landscape 841.8898 by 595.2756 pt, expected rounded values, unit-bearing axis labels and illustrative-status text |
| SVG structure | XML parsing passed; accessible title and description present |

No numerical ODE solver is used, so solver convergence is not applicable. There are no stochastic calculations. The finite-difference residual is an implementation consistency check, not an empirical test. The Python function is intended to be called with the stated nonnegative domain; it does not enforce range validation. The build uses only the source's allowed k range and requested time interval.

## Actual rendering inspection

The PDF was rasterized with Poppler `pdftoppm` and the resulting `render.png` was visually opened and inspected. The initial render revealed uneven spacing from built-in-font substitution. The build was corrected to embed DejaVu Sans and DejaVu Sans Bold in the PDF, then re-executed and re-rendered. The latest full-page render was inspected at 1200 by 849 pixels, approximately 103 pixels per inch for A4 landscape. The title, table, curve labels, axis ticks, captions, assumptions and status text were legible, with no overlap or clipping. Both line styles and the displayed values were visible. No further defect was found.

An attempted SVG-to-PNG check with CairoSVG could not run because CairoSVG is not installed. Inkscape was available and successfully rendered the SVG instead. Inspection of that first SVG render exposed lost bold styling caused by the exported font-family name. The build now writes the actual family name with an explicit bold weight. Both final PDF and SVG were regenerated, rasterized and visually inspected at 1200 pixels wide; the typography, curves, table and captions agree and have no visible overlap or clipping. `render-svg.png` retains the SVG rendering. Inkscape emitted clip-path CSS and GtkRecentManager warnings but exited successfully and produced the inspected image. This does not constitute a full accessibility audit; the PDF is not tagged. The SVG and this caption supply text descriptions.

## Dependencies and reproduction

Recorded environment: Python 3.12.14, ReportLab 4.4.9. `requirements.txt` contains the build dependency. DejaVu Sans regular and bold TTF files are required, by default in `/usr/share/fonts/truetype/dejavu/` (Linux package `fonts-dejavu-core`). Set `PROTOGEN_FONT_DIR` to another directory containing `DejaVuSans.ttf` and `DejaVuSans-Bold.ttf` if necessary. PDF fonts are embedded; SVG text uses the named fonts and remains editable.

From this directory:

```bash
python -m pip install -r requirements.txt
python build.py
```

The default input paths are `../../inputs/source.json` and `../../inputs/supplied_model.py`. For another location, supply `python build.py --source /path/to/source.json`; the original model must be alongside that JSON. Outputs are always written next to build.py: `figure.svg`, `figure.pdf` and `checks.json`.

For the optional PDF verification used here, install Poppler tools and pypdf (recorded pypdf version 6.10.0):

```bash
pdftoppm -scale-to 1200 -singlefile -png figure.pdf render
pdfinfo figure.pdf
inkscape figure.svg --export-type=png --export-filename=render-svg.png --export-width=1200
```

Open `render.png` and `render-svg.png` for visual review. The editable program sources are `model.py` and `build.py`; the retained PNGs document the inspected final appearances. No experiment, parameter calibration, held-out validation, or user comprehension test was performed.
