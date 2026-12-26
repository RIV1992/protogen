# Critique and revision

## Select the review depth

For a simple diagram, check meaning and the finished image.
For a document with multiple parts, use the six review areas below.
If the user requests six cycles, complete six sequential cycles.
Do not replace sequential cycles with independent reviews of one version.

In each cycle, check the current version.
Identify a specific defect and its consequence.
Correct the defect in the next version.
Before editing, name the required function. Check whether an existing element already performs it.
Check that essential conditions remain intact.
If no defect is found, record the result without making an artificial change.

| Pass | Question | Example correction |
| --- | --- | --- |
| 1. Task | Does the image answer the question? | Remove relationships outside the question |
| 2. Science | Are relationships, conditions, and statuses correct? | Separate a hypothesis from an observation |
| 3. Language | Are commands and terms unambiguous? | Split commands; clarify a label |
| 4. Execution | What can the reader do after each decision? | Show when to return or stop |
| 5. Composition | Which object does each label appear to describe? | Move a value from a neighboring column to its own object |
| 6. Scenarios | Are difficult cases handled correctly? | Distinguish a proof from an experiment |

Use the table to direct attention, not to score scientific quality.
Do not assign arbitrary credibility scores.

## Check difficult cases

- If data are absent, check that measurements were not invented.
- If calculation rules are absent, check the transition to a justified qualitative diagram.
- If only a plan is requested, check that unnecessary images were not created.
- For a mathematical theory, check that proof steps are preserved.
- For PDF, check that content is available without interaction.
- For long labels, check readability at the target size.
- If execution is unavailable, check that the code's status is stated honestly.
- For data, check the unit of observation, pairing, denominator, and interval meaning.
- For series, check missing values, the time scale, and features lost through aggregation.
- For spatial figures, check scale, hidden parts, and reconstruction status.
- For interaction, check the distinction between changing the model, filters, and views.
- For accessibility, check descriptions, keyboard access, and essential states in the selected medium.

Select cases that could change the result of this task.
Do not require every case for each small image.

## Compare standalone versions

When a result spans pages, files, or states, list essential conclusions and conditions from the brief before layout. Include negative outcomes.
Identify what a reader of each medium must find without the original.

For each standalone PDF, prepare `expected.json` from the source before layout. Never derive it from the export.
List every page in order. Give it a unique `id`, a visible phrase (`anchor`) that occurs exactly once in the document and one or more exact `claims`. Include the object, conditions, sign and unit where relevant.

```json
{"pages":[
  {"id":"base","anchor":"Base case","claims":["Net result +5 000 €"]},
  {"id":"loss","anchor":"Loss scenario","claims":["Net result −15 000 €","No payout"]}
]}
```

From the skill folder run [the PDF check](../scripts/check_exports.py) with `python3 -I -B scripts/check_exports.py expected.json file.pdf` on each final copy. It compares the text layer page by page, preserving case and signs while treating line breaks and nonbreaking spaces as spaces.
Read the JSON status. `pass` (0) confirms only the listed text checks. For `fail` (1), compare the first reported page and ID with the source, correct the export and repeat. `unverified` (2) means the checklist, optional PyMuPDF reader or readable text was unavailable or unusable. Keep that check open.

Always inspect the rendered pages. Extracted text can be invisible, clipped or next to the wrong object.
Open each final file separately. Locate each item and read it together with its labels and qualification. A page count alone misses a duplicate that replaces another page.
For raster output inspect the image itself. Identify any unavailable part and leave its check open.
After revision trace the change through to the conclusion in each affected output. Check a related example that should stay unchanged.
When an item changes, mark old quotations or snapshots as initial. Distinguish the prior state, the new state, and what the observer could see at each point. Tie each value to its object and event. Check grouping with explanatory prose hidden. Regroup if proximity suggests another reading.

## Distinguish checks

Distinguish instruction review from model execution.
Distinguish syntax checking from execution.
Distinguish execution from visual inspection.
Distinguish model verification from empirical validation.
Do not call your own assessment user acceptance.
Check the question, selected data, visual encoding, and execution separately.
Working code does not establish that data selection is correct or that the result is understandable.
A reader's preference does not establish answer accuracy.
For a comprehension test, show the reader only the finished diagram. Ask them to reconstruct a key relation and predict what changes when one condition varies. Set acceptable answers beforehand, including “insufficient information” where appropriate. Record errors, time, and visual preference separately. Model responses cannot establish human comprehension.

Record the first answer before giving hints or showing automated findings. If the diagram permits two readings, identify the location, action and both outcomes. After correction, test a new example and keep an adjacent case unchanged.

For an independent check, provide the task and source materials.
Do not reveal the expected answer.
Preserve important test limitations.
Do not infer universal improvement from a few examples.

## Finish the work

Correct meaning before making cosmetic changes.
Repeat affected checks after corrections.
After an adequate result, stop edits that have no identified purpose.
In the response, show the result and relevant limitations.
Provide the cycle log when requested or when it explains important changes.
