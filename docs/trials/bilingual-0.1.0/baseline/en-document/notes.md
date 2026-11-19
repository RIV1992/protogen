# English research-proposal page

One portrait A4 page for a reader new to agent memory. The editable SVG and PDF share one drawing. This is synthetic evaluation material, not a report of a real experiment.

## Reproduce

```bash
python3 -m pip install -r requirements.txt
python3 build.py
```

Build dependencies: ReportLab 4.4.9, DejaVu Sans regular/bold, fontconfig (`fc-match`). The PDF embeds fonts; the SVG requires DejaVu Sans. Default input: `../../inputs/source.json`; `--source` and `--output-dir` override paths. This script composes a specific passage, so changed source text requires editorial review. QA additionally used Poppler, Inkscape, pypdf 6.10.0 and Pillow.

## Sources and meaning

Brief: `../../inputs/document.en.md`. Evidence: `../../inputs/source.json`, fixture version 1, D.H1/P1/C1/A1/external_scope. Q and M were not used.

[W3C PROV-DM, Recommendation 30 April 2013](https://www.w3.org/TR/2013/REC-prov-dm-20130430/), Abstract, first paragraph, was opened and read on 2026-10-27. It describes provenance through entities, activities and people involved in production, and its use in assessing quality, reliability or trustworthiness. The page paraphrases that description. W3C does not establish the candidate mechanism, planned outcome or retrieval efficacy.

| Displayed relation | Grounds / status | Preserved boundary |
| --- | --- | --- |
| Retrieval may change evidence; evidence may change the next decision | D.H1, supplied hypothesis | No established causal effect; evidence mediator retained |
| Provenance is traceable source history | D.C1; W3C Abstract checked | History is not proof of truth |
| Provenance may inform verification | D.C1, conceptual relation | Verification checks an explicit criterion |
| Mechanism warrants a future test | D.A1, attributed rationale | Not evidence of improved completion |
| With/without retrieval, task completion, three task groups | D.P1, future comparison | Not run; no counts, measurements or success rates |

The planner gloss is an editorial reading aid for H1, not an added architecture claim. No storage architecture, task-group definitions, sample sizes, assignment procedure or completion criterion were invented.

## Representation choices

| Location / brief anchor | Reader question | Representation and reason |
| --- | --- | --- |
| Top / “reader new to agent memory” | What is proposed? | Question title, orientation and visible synthetic/no-results status; prose suffices |
| 01 / “candidate mechanism” | How could a decision change? | Three-node mechanism; labeled dashed arrows preserve “may” and the intermediate evidence |
| 02 / “provenance and verification” | Does traceability establish truth? | Two definitions and a labeled concept relation, with the limiting statement adjacent |
| 03 / “rationale for the future experiment” | Why test, and compare what? | Attributed rationale in prose plus two conditions joined to the planned outcome; no fictitious chart |

Dashed arrows mean possible influence; the solid arrow means a conceptual relation; the bracket means comparison. Words repeat these distinctions. Sizes and connector widths encode no quantities. A numerical model or formal causal graph was unwarranted.

## Three skill contributions

- **Protogen, frozen English edition:** representation selection, source mapping, hypothesis/planned statuses, accessible description, scientific and visual checks. Read selection, mechanisms, concepts, arguments, media and quality references.
- **Chtets, installed:** question-to-mechanism-to-checking-to-test progression; retained uncertainty, attribution and future tense; meaning-map and evidence references guided dependent wording. Its meaning check caught the “truth test” overstatement.
- **Zodchiy, installed:** visual-direction and explanation references guided the print grid, hierarchy, rhythm and adjacent limitations; inspected the actual composition at page scale. No external visual reference was claimed.

## Actual review and corrections

Initial v1 source, SVG, PDF and PDF render are preserved in `initial-v1/`. One revision corrected three observed defects:

1. Replaced “Source history and a truth test” with “Source history and claim checking”: checking a criterion does not warrant the broader heading.
2. Replaced SVG font aliases that could cause fallback, removed placeholder accessibility metadata and corrected rounded SVG coordinate flips to match PDF geometry.
3. Set PDF metadata explicitly after the initial export helper ignored it.

After correction, executed the build; reopened the PDF; parsed SVG; confirmed one A4 portrait page (595.2756 × 841.8898 pt); matched all 45 SVG labels to extracted PDF text; checked essential uncertainty, three-group and no-results wording.

Rendered PDF with Poppler and SVG with Inkscape to 794 × 1123 pixels, approximately A4 at 96 dpi. Opened and visually inspected both final renders: no clipping, overlap or broken connectors observed. The raster comparison differed slightly through renderer antialiasing/color serialization; pixel equality is not claimed. Text/background contrast was at least 6.65:1. Task, science, language, execution, composition and absent-data checks were review areas, not six sequential cycles.

## Limits

This is self-review, not novice-reader testing, user acceptance or a physical print proof. No experiment, efficacy claim, numerical model or causal effect was validated. The planned outcome comparison does not itself establish the intermediate mechanism. SVG includes title and detailed description; PDF is untagged, so PDF/UA and complete screen-reader conformance are not claimed. Other fonts, viewers and printers were not tested. No other task output, other Protogen edition or repository report was read.
