# Protogen

**Visual explanations of science and workflows**

[Русский](README.ru.md) · Version [0.5.0](VERSION) · [Changelog](CHANGELOG.md)

Protogen is an AI assistant skill for explaining scientific theories, models, arguments, and operational workflows visually. It identifies the reader's question, selects a representation, and creates the result with a caption, sources, and material limits.

Use it for a paper, review, thesis, research proposal, or teaching explanation. It can also produce a figure plan: what to show, where to place it, and which inputs are missing. If text, a formula, or a table is sufficient, it retains that format.

The name honors the painter Protogenes. The skill combines attention to detail with a stopping rule: each further revision must solve an established problem.

## Four core approaches

| Reader's question | Approach | What the representation should expose |
| --- | --- | --- |
| How does the effect occur? | **Mechanism diagram** | Objects, processes, intermediate steps, and grounds for connections |
| What changes under different conditions? | **Model** | Rules, parameters, scenarios, predictions, and limits of application |
| How are the concepts related? | **Concept map** | Definitions and precise relationships |
| Why should the claim be accepted? | **Argument map** | Premises, conclusions, evidence, objections, and gaps |

These are four starting approaches to explanation, not an exhaustive visualization catalog. A mathematical structure may need geometry; event order may need a timeline.

## Operational workflows

Use the [workflow guide](skills/protogen/references/workflows.md) to trace a handoff or compare processes on the same task. Follow a trigger through any decisions to the recipient. Each diagram that will circulate on its own carries its source and the point reached in any recorded run.

## Three task-specific extensions

| Extension | What it adds |
| --- | --- |
| **Quantitative data** | Observation units, pairing, distributions, denominators, scales, color, transformations, and the meaning of uncertainty |
| **Temporal data** | Actual time intervals, missing values versus zeros, peak preservation, smoothing, and aggregation rules |
| **Media and accessibility** | Grounds for spatial reconstruction, motion versus static states, text descriptions, and access to controls |

Apply an extension after defining the scientific task. It does not require extra figures, animation, or 3D without a specific need.

## How it works

1. **Define the question.** Establish the audience, medium, and required result.
2. **Check the grounds.** Distinguish the author's claim, observation, model, hypothesis, and planned test.
3. **Select a representation.** Identify its function and check whether the inputs support it.
4. **Create the result.** Preserve conditions, units, statuses, and the connection to the data.
5. **Check and revise.** Check meaning, computation, the rendered figure, and controls separately when each is present.

For each material conclusion, the skill asks for a source and the passage checked. It does not invent missing measurements, geometry, or model rules. If an input is missing, it identifies the gap and continues work that does not depend on it.

## What you receive

In **selection-only mode**, you receive a placement plan in the requested format. By default a table lists insertion points, reader questions, approaches, content, reasons, and missing inputs.

In **creation mode**, you receive a representation, caption, limits, and sources. An editable source file is included when the format permits it. Program source includes dependencies and a run command. Print output includes the material static states.

Available formats depend on the host environment. Earlier tasks produced SVG, PNG, a vector PDF, and an HTML prototype. The HTML check used a minimal DOM simulation; a full browser check was not performed in that run.

The [27 October paired evaluation](docs/bilingual-rendered-evaluation.md) created six SVG/PDF figures from the final 0.1.0 packages and tested both HTML controls in Chromium. It also records export limitations, repairs, and a post-fix existing-model task; it does not establish full language equivalence or complete accessibility conformance.

If creation is unavailable, the skill provides a prepared source file or a precise specification. It explicitly identifies execution or visual checks that were not performed.

## Example requests

```text
Use $protogen. Read this research proposal.
Select figures and insertion points for a PDF. Explain each figure's
function. Identify sections where text is sufficient. Do not create figures yet.
```

```text
Use $protogen. Create a visual explanation of this mechanism.
Distinguish observations from hypotheses. Preserve conditions and intermediate steps.
Provide the figure, editable source, caption, limits, and sources.
```

For a detailed iteration, add: "Complete six successive critique cycles. Before each edit, explain which problem it solves." If no defect is found, the skill must record the check without an artificial rewrite.

## Installation and languages

| Instruction language | Package |
| --- | --- |
| English | [`skills/protogen`](skills/protogen) |
| Russian | [`locales/ru/skills/protogen`](locales/ru/skills/protogen) |

Choose one package and copy its `protogen` folder into your environment's skill directory. Both versions use the technical name `protogen` and the invocation `$protogen`; install one language version per skill directory. The user's request sets the output language.

Each edition works on its own. A renderer or runtime is needed to inspect exports or execute models. Keep the requested output and its source material together when checking revisions.

## Checking the result

Choose only the checks needed for the task. Trace simple diagrams by hand. Both editions contain the same tools.

- [Workflows](skills/protogen/references/workflows.md) — check reachability and prohibited outcomes. Compare the diagram with independent observations using `--runs`. Require evidence for a specific transition with `--cover`. Check the opened object's ID even when its label looks correct.
- [Readings](skills/protogen/references/quantitative.md) — compare the reference value, a mark on a known linear scale and its captions. Check rounding and units separately. These first two checks need only Python 3.11+.
- [SVG](skills/protogen/references/mechanisms.md) — in the browser, compare line and polyline endpoints with the intended boxes and detect intersections with unrelated boxes. Inspect arrowheads, visibility and meaning by eye.
- [PDF and comprehension](skills/protogen/references/quality.md) — specify phrases and conditions for each page before layout. Check the text layer with PyMuPDF. Inspect rendered pages and record the reader's first answer before revealing hints.

## Shortening explanations

Within one visible block, use the label for the condition and the text for its consequence. Move a shared step before a fork only if it precedes both outcomes. Keep conditions, units and exceptions with each part that can travel alone. Test it without a neighboring heading. There is no fixed length target.

[Comparison and data format](docs/reading-comparison.md) · [Writing](skills/protogen/references/writing.md) · [Branches](skills/protogen/references/workflows.md)

## Structure and validation status

Each package contains `SKILL.md`, interface metadata, and **12 references** covering selection, the four scientific approaches, workflows, the three extensions, review, writing, and sources. Research history and evaluation reports remain outside the installable package.

**0.5.0.** The portable checks enforce an 18-file inventory in each language. For a platform copy with the retained icon and invocation policy, run `python3 scripts/validate.py --platform "$SKILL_DIR"` on the directory that contains `SKILL.md`. This checks a 19-file inventory and the supported subset of YAML. Keep analysis caches outside the distribution. A passing result says nothing about reader comprehension or platform routing.

Preserve the previous package and its platform card. To roll back, restore that complete copy, verify its file digests and repeat one known example. Test implicit selection, cost and human comprehension separately when comparing versions.

- [0.2.1 candidate checks, evidence and release decision](docs/candidate-checks.md).
- [Research and extension rationale](docs/research-challenge.md).
- [Initial tasks and verification limits](docs/evaluation.md).
- [Four extension tasks](docs/evaluation-challenge.md).
- [Language and description review](docs/localization-review.md).
- [Paired SVG/PDF and browser evaluation](docs/bilingual-rendered-evaluation.md).
- [Standalone workflow examples and paired trial](docs/trials/workflows-0.2.0/README.md).

Earlier trials apply to the Russian versions identified in their reports. They do not establish improved human understanding, complete accessibility conformance, or equivalent behavior across translations.

The instructions apply selected ASD-STE100 principles: short commands, consistent terms, and explicit conditions. Full conformance with the standard is not claimed.

## Validation and maintenance

Package checks require Python 3.11 or newer. These commands need no additional packages.

```bash
python3 scripts/validate.py
python3 scripts/validate.py --root locales/ru
python3 -m unittest discover -s tests -v
```

Some tests skip when optional dependencies are missing. For full coverage install PyMuPDF, Playwright for Python and Chromium, then repeat the suite. Set `PROTOGEN_CHROMIUM` to an existing browser executable if needed. Inspect the skip count. An `unverified` result leaves the check open.

When a rule changes, update both language versions. Check conditions, negations, limits, and links. Update the version and changelog, then repeat checks affected by the change.
