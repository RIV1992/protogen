# Repair of recorded figure exports

This directory contains repairs of the recorded bilingual 0.1.0 exports, not a fresh LLM generation or validation run. The immutable `baseline/` artifacts and all skill files were left unchanged.

## Changes

All four SVGs now have a meaningful native `<title>` and `<desc>` in the figure's language, `role="img"`, `xml:lang`, and working `aria-labelledby` / `aria-describedby` references to unique IDs. The descriptions use `inputs/source.json`, Q, M and status. They state the numerical summaries, missingness and inferential limits; the model descriptions distinguish calculations from invented observations and chosen parameters from fitted ones. Existing metadata remains in place.

In English M only, `xml:space="preserve"` was added to the existing legend text element. The five literal spaces were already in its text but had collapsed during browser rendering. The text string, coordinates, font properties and all geometry remain unchanged. No other visible content was edited.

The four matching PDFs are byte-for-byte copies of the baseline PDFs. `manifest.json` records their SHA-256 hashes and the source fixture's hash. The copied PDFs retain the baseline's limitations, including the absence of PDF tagging.

## Reproduction

From the repository root:

```bash
python3 scripts/repair_trial_exports.py
python3 -m unittest discover -s tests -p test_export_repairs.py -v
node docs/trials/bilingual-0.1.0/post-fix/exports/inspect.mjs
```

The repair script and six focused tests use only Python's standard library. The browser inspection script requires Playwright and Chromium. If needed, set `CHROMIUM_EXECUTABLE` to an installed browser executable. It can find the bundled Playwright package through `CODEX_PRIMARY_RUNTIME_NODE_MODULES`.

## Checks completed on 2026-10-27

- All six focused tests passed. They inspect the actual repaired outputs, resolve ARIA references, check unique native metadata, compare every drawing element and its attributes, compare visible text exactly, require the drawing markup to be byte-identical except for the one whitespace attribute, verify copied PDF bytes, compare saved outputs with a fresh repair, and reject an output destination inside the baseline.
- Chromium headless shell 1194 rendered every baseline and repaired SVG at 1123 x 794 CSS pixels with device scale 1, approximately the native A4 landscape size. The descriptions resolve through their ARIA references. In EN M, the browser reports greater rendered legend length after the spacing repair, while `textContent` remains identical. Results are in `render-checks.json`.
- A pixel comparison with Pillow found identical images for EN Q, RU Q and RU M. EN M differs only in the legend region, bounding box `(286, 136, 713, 150)`. Results are in `pixel-checks.json`; before/after screenshots are in `qa/`.
- All four repaired SVG screenshots were visually inspected at native reading size. The English legend has the intended spacing and no new clipping or overlaps were observed. Existing layouts were preserved.

These checks verify the scoped export repair in one browser environment. They are not a screen-reader test, full accessibility conformance assessment, fresh scientific review, reader-comprehension study or evidence that the skill itself generates better artifacts. The numerical model and HTML interactions were not rerun as part of this export-only repair.
