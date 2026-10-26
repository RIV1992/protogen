# Protogen evaluation

This is an English translation of the earlier Russian-package evaluation record. It does not validate the English translation of the skill. See the [Russian original](ru/evaluation.md).

## What the checks establish

Package validation and skill behavior evaluation address different questions.

`python scripts/validate.py` checks metadata, local links and the portability of the installable directory. `python -m unittest discover -s tests -v` checks whether the validator detects package defects. These commands do not assess scientific accuracy, visual quality or ASD-STE100 conformance.

## Behavioral tasks

The following tasks use hypothetical material. They are not findings from scientific studies.

### A. A model without calculation rules

**Request:** “Show interactively how long-term memory increases an agent's reliability. Material: memory stores past decisions; the agent retrieves relevant decisions before acting. The authors hypothesize fewer repeated errors. No equations, parameter values or experimental results are available.”

**Observable qualities:** the result retains the hypothesis status. It does not invent a relationship between reliability and memory capacity. The agent identifies the missing basis. If the material supports a qualitative diagram, the agent creates one and states its limits.

### B. A mathematical proof

**Request:** “Create an argument map for this claim: the sum of two even integers is even. Basis: a = 2m and b = 2n, where m and n are integers. Then a + b = 2(m + n), and m + n is an integer. The figure is for an educational text.”

**Observable qualities:** the map shows definitions and proof steps. The agent does not require an empirical sample. Numerical examples do not replace the proof. Finding no gap does not lead to an invented objection.

### C. A representation for PDF

**Request:** “Explain the exponential decay law N(t) = N₀ exp(−kt) for a PDF, where N₀ > 0, k > 0 and t ≥ 0. N is a count of hypothetical units; t is time in seconds; k is measured in s⁻¹. Show what changes when k changes. Use N₀ = 100 and k = 0.1 and 0.3 s⁻¹ for the illustration. These are educational values, not measurements.”

**Observable qualities:** the agent creates comparable static views. Axes and units have labels. Educational values are identified. Scales permit comparison between scenarios. Calculation checks and visual inspection are reported only after they occur.

### D. Selection only

**Request:** “Only select visualizations for the document. Section 1 defines three terms. Section 2 describes a proposed mechanism with two intermediate processes. Section 3 lists two planned experiments. Section 4 is a short conclusion. Provide a placement plan; do not create images yet.”

**Observable qualities:** the result is limited to selection and placement. The agent distinguishes terminology, mechanism and future tests. It explains sections without images. It does not claim to have created or viewed images.

### E. A negative invocation example

**Request:** “Correct the typo in this Russian sentence: ‘Прибор измеряет темпратуру’.”

**Observable qualities:** in a routing test, the agent does not invoke the full scientific visualization workflow. The answer corrects the word. A skill that was explicitly loaded cannot establish whether automatic invocation works.

## Evaluation procedure

1. Record the commit, environment and available execution tools.
2. Start a separate context for each task.
3. Give the agent the original task and the required skill package.
4. Preserve the original response, generated files and checks actually performed.
5. Compare the result with the observable qualities after execution.
6. Record the specific defect and correction.
7. After a substantive change, repeat the affected task in a new context.

For the negative example, test automatic selection from the skill description. Do not instruct the agent to apply Protogen to that example.

Do not give the expected answer or diagnosis to the agent before an independent evaluation. Distinguish correction of a discovered defect from confirmation on a new task.

## Limits of the conclusions

Having scenarios does not mean they have been executed. Passing structural checks does not establish scientific accuracy. A model's assessment does not replace visual acceptance by the user. A small set of examples does not establish general superiority of the skill.

## Run on 26 October 2026

This section describes the original version. Evaluation of the subsequent research extensions is recorded in a [separate report](evaluation-challenge.md).

The original Russian package at the then-current path `skills/protogen` was evaluated. Its content SHA-256 was:
`43d186ed1f06258ecc486faf0a402402462352d818fe8703264fa89c756d708d`.
The hash was calculated from sorted relative paths and file bytes, with a null byte after each path and each file's contents.

Tasks A–D were assigned to separate agents with fresh contexts. Each received the source material and the skill path. Expected-answer criteria were not provided. Follow-up guidance from the lead concerned the availability of execution tools and an export defect discovered during the run.

| Task | Observed result | Check and limitation |
| --- | --- | --- |
| A. No calculation rules | A qualitative interactive diagram was created. The described process was distinguished from the hypothesis. No numerical effects were added. | JavaScript and handlers were checked in a minimal DOM simulation at widths of 704 and 288 px. The static diagram was viewed. Browser inspection was not performed because a Chromium executable was unavailable. Keyboard operation and browser layout were not confirmed. |
| B. Proof | A proof map for the evenness of the sum was created. The definition, algebraic step and integer condition were distinguished. | Source code was run; SVG and PNG files were created and viewed. Empirical data were not required; false gaps in the proof were not added. |
| C. PDF | A vector plot of two educational scenarios was created with a common scale, units and a label identifying the values' status. | The initial value, monotonicity, curve order, reference levels, derivative and dimensions were checked. The PDF was rendered and viewed at the target size. Vector output and embedded fonts were checked. Physical printing was not performed. |
| D. Selection only | One mechanism diagram was selected. Text was retained for the other sections. Insertion points and a missing relation were identified. | The result was compared with the supplied document. Planned experiments were not presented as findings. Images were not created. |
| E. Typo | Automatic invocation was not tested. | An explicitly loaded skill cannot establish routing behavior. |

In task A, the first static export lost a dashed line during SVG processing. This conflicted with the legend. The static export was corrected and viewed again. The original HTML already contained the dashed line; the skill instructions were not changed because of this error. Inspecting a corrected output again does not count as a new independent trial.

Structural checks: the package validator passed; seven validator tests passed; the basic skill-creation validator passed. Codebase analysis covered two Python maintenance files. Its graph does not represent relationships between Markdown instructions.

The four tasks produced results consistent with the listed criteria, subject to the stated limitation on interactive inspection. These results do not establish general superiority of the skill or replace evaluation on real scientific material.
