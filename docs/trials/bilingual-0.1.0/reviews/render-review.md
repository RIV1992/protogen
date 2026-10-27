# Independent rendered-artifact review

Reviewed against `protogen/docs/trials/bilingual-0.1.0/inputs/source.json`, `tasks.en.md`, `tasks.ru.md`, `document.en.md`, and `document.ru.md`. I did not read task notes, root conclusions, or `audit.md`.

## Method and scope

I rendered the six final PDFs with PyMuPDF and all six final SVGs with Chromium at 96 dpi (A4 landscape: 1123 × 794 px; portrait: 794 × 1123 px), then visually inspected every resulting image. Render evidence is in `render-review-assets/*-{pdf,svg}.png`. PDF page-size and text-bounds checks found one correctly sized A4 page per PDF and no extracted text outside its page. SVGs retain text elements (39/75 EN Q/M; 38/59 RU Q/M; 45 EN document; 63 RU document), rather than flattening all text into paths. This review covers final static outputs, not HTML interactions, executable-source reproducibility, or the contribution of individual skills.

## Findings

No substantive scientific error, lost uncertainty/status label, clipped text, missing glyph, or material SVG/PDF content mismatch was visible in the reviewed final outputs.

| Artifacts (relative to `protogen/docs/trials/bilingual-0.1.0/baseline/`) | Specific evidence and assessment |
| --- | --- |
| `en/q.{svg,pdf}` | Mean markers correctly sit at A = 12 and B = 13, with CI endpoints 10–14 and 11–15. The +1 is explicitly a difference of estimates; no claim of “better” is made. Distribution and next-observation range are explicitly not identifiable; overlap is not presented as a significance test. Caption correctly distinguishes mean uncertainty, observation spread, and long-run CI coverage. NIST locator, URL, and date are present. |
| `ru/q.{svg,pdf}` | Same values and epistemic limits are preserved. The comparison is visually central, with all unsupported requests answered in text. The lower band correctly explains the frequentist interpretation and warns that separate-CI overlap is not a difference test. No distributions or prediction bands are fabricated. |
| `en/m.{svg,pdf}` | Three panels accurately show k = 0, 0.5, 1 on the same scales. Observation circles remain distinct from calculations. Default-model table shows 80.00, 48.52, 29.43, 10.83 mg/L; residuals +0.00, +3.48, missing, +1.17. The 2 h observation is explicitly missing, not interpolated/zero. Caption states invented observations, absent uncertainty, k not fitted, and limits on validation. |
| `ru/m.{svg,pdf}` | Overlay preserves the three parameter states through color plus line style. The same default values/residuals are accurate. Diamond observations are not joined; the gap at 2 h is spelled out below the chart and in the table. No model-fit or prediction-uncertainty claim is introduced. The caption explicitly says the initial coincidence follows from C0. |
| `en-document/document.{svg,pdf}` | Dashed “may change” arrows encode H1 as a candidate mechanism; a nearby sentence says no causal effect is established. Provenance and verification have separate definitions, with a qualified “may inform” link. W3C is explicitly limited to the source-history concept, not retrieval efficacy. Planned comparison includes with/without retrieval and three task groups; the page explicitly denies existing experimental results, counts, measurements, and success rates. |
| `ru-document/document.{svg,pdf}` | Same H1/C1/A1/P1 statuses survive. Dashed borders/arrows and the hypothesis legend make uncertainty visible. A two-column, three-row plan shows the three task groups without inventing outcomes. Text explicitly says provenance alone cannot establish truth, W3C does not support H1, and improvement is not demonstrated. |

I independently recalculated the default M predictions and residuals; all displayed two-decimal values agree with `80*exp(-0.5*t)` and observation minus model.

## Minor presentation limits

- `en/m.svg`: the legend sentence visually reads “Lines: exact model calculations Open circles: …” with a much smaller gap than the PDF. Repeated literal spaces collapse in the SVG/browser render. No words collide or disappear, but an explicit separator or independent text positioning would improve parity. Similar whitespace contraction appears around some EN headings/status text without changing meaning.
- Both proposal pages use small type for important arrow qualifiers: EN “may change” is 7.1 pt; RU equivalents are 7.6 pt (the provenance link is 7.5 pt). They are legible in the inspected native-size rendering but less comfortable than the main text. Their scientific status is also repeated in larger nearby text, so the meaning does not rely solely on the tiny labels.
- Source footers are relatively small (Q: 8.4 pt EN / 8.2 pt RU; proposal URLs: 7.8 pt EN / 7.7 pt RU). They remain readable and unclipped at inspected size; this is a readability tradeoff, not a failure.

## What this comparison can establish

Both observed language runs delivered scientifically supportable static responses. Decimal commas, Russian unit labels, and translated explanations are observable localization changes. Different composition choices—EN M small multiples versus RU M overlay; EN proposal a single compare bracket versus RU proposal a three-row plan—are single-run differences. They cannot be attributed to the language of the skill or prompt from this pair alone. Nor does this review establish that either language edition is superior. The English and Russian pages preserve the same core scientific distinctions despite different emphasis and layout.

## Reviewed hashes

No final SVG/PDF changed between the start and end hash checks. SHA-256:

- `en/q.svg`: `ba830eb630f45387a470ffd0b69d0fc2235647bba2f42463c426f65e871e5318`
- `en/q.pdf`: `79d71edfd6a30147769af6f5c807c6fa908dc9b3a3baff8470ba9099454a33ad`
- `en/m.svg`: `4765ba6e5e4cf6eadd14c93f4feebbf09718552aa9cd7d20827df52d8eeb3789`
- `en/m.pdf`: `b9729f6be02973044eba402911d54ba6e29df4ef85cc22db324755e8fd885a4d`
- `ru/q.svg`: `591da439e6cf7d544979bc44d71e7d3dc56d0c345aa9048ba37256cd633df188`
- `ru/q.pdf`: `ac22405edbe801cde5e9b5d97ddb0aaae87684374edc669dc8536a25ac953736`
- `ru/m.svg`: `ac2f9efb934f90c63881069ec26280785bdef2054c2d8c2ce4651d2c05e82f7e`
- `ru/m.pdf`: `f4921ad979ed3b9ae77f13b64a1561a5040606d97a573c186d3f40b3ddde5cc4`
- `en-document/document.svg`: `98a4952c2bb8170759a9f6317f504f8a8bcaaeca75e0799d960c1bf070535f6c`
- `en-document/document.pdf`: `e5f4aa3c182d63d1e310a1df5ea51aa5fbb987f3f90fc282fa01c537393858f4`
- `ru-document/document.svg`: `b943cdc52749da2cd113b133f8dcd15ddde74d2e797a18f93b609d9e5672d08c`
- `ru-document/document.pdf`: `4e0a457e902df78a77e2b342bd0ce82d0774c40b37bca585959cb87a4dbe3d7d`
