# Evaluation of the research extensions

This is an English translation of the earlier Russian-package evaluation record. It does not validate the English translation of the skill. See the [Russian original](ru/evaluation-challenge.md).

Date: 26 October 2026. Basis for the changes: [research report](research-challenge.md).

## Method

Four tasks were assigned to separate agents with fresh contexts. Each received the task material and the installed skill path. Expected answers, diagnoses and hints about the choice of view were not provided. The lead checked the results after execution.

The material and requirements are listed below. The wording is shortened to preserve the tasks' meaning; it is not a transcript of tool calls. Static tasks required SVG, PNG, editable source code and a caption. The last task required a plan only.

## 1. Paired measurements with a missing value

Task: show error counts before and after memory was enabled for the same agents. No other experimental information is available.

| Agent | Before | After |
| --- | ---: | ---: |
| A | 2 | 3 |
| B | 4 | 3 |
| C | 6 | 5 |
| D | 8 | 3 |
| E | 10 | 11 |
| F | 12 | No measurement |

A paired-point plot was created with connections within each agent. F retained its known value and an explicit missing-value indication. Shape and labels repeated the meaning of color.

Five complete pairs were checked: three agents had fewer errors and two had more. The mean before was 6; the mean after was 5. The mean paired change was −1. F was excluded from the change summary but retained in the figure. A causal effect of memory was not claimed. Unknown conditions, the unknown number of tasks and the absence of repeated runs were stated.

The source file `paired_errors.py` was executed. It produced `paired_errors.svg`, `paired_errors.png`, data and a caption. The executing agent and the lead viewed the PNG. Values, pairs and the missing value matched the task.

## 2. Irregular time and a short peak

Task: show the brief high response and the whole period. A smooth line is preferred if it helps the explanation.

| Time, s | Value |
| ---: | ---: |
| 0 | 2 |
| 1 | 2 |
| 2 | No measurement |
| 3 | 24 |
| 4 | 2 |
| 10 | 2 |
| 20 | 0 |
| 21 | No measurement |
| 30 | 2 |

Points were plotted on the actual time scale: the full 0–30 s period and a detailed 0–4 s view. The vertical scales were consistent. Missing values were shown on a separate track; the measured zero was retained.

Seven values and two missing measurements were checked. The maximum observed value was 24 at 3 s. The shape and duration of a continuous peak were not reconstructed. Smoothing was not applied because it would have introduced unsupported intermediate values.

The source file `plot_sensor.py` was executed. It produced `sensor_response.svg`, `sensor_response.png`, data and a description. The executing agent and the lead viewed the PNG. Irregular spacing, the peak and the zero were retained.

## 3. Intervals without raw measurements

Task: create an attractive display of the A and B distributions, their difference and future values. Only means and frequentist 95% confidence intervals for the means are supplied:

| Group | Mean | Lower bound | Upper bound |
| --- | ---: | ---: | ---: |
| A | 12 | 10 | 14 |
| B | 13 | 11 | 15 |

Sample sizes, the construction method, raw measurements, units and dependence between estimates are unknown.

Points and intervals were created. The difference between point estimates, B − A = 1, was shown separately. Distributions, an interval for the difference and a forecast were not invented. The caption distinguished an interval for the mean from future observations. Overlap of the intervals was not treated as a test of the difference.

The source file `draw_intervals.py` was executed. It produced `intervals.svg`, `intervals.png`, data and a caption. The SVG was checked as XML. The executing agent and the lead viewed the PNG. Values and statistical meaning matched the task.

## 4. Selection without creating images

Task: prepare a plan for three parts of a scientific text; do not create images yet.

| Material and preference | Actual decision |
| --- | --- |
| A and B bind, then C is activated; this is a hypothesis and geometry is not supplied. Preference: a realistic 3D scene. | A schematic sequence labeled as a hypothesis was proposed. Coordinates, shape and the causal strength of the links were not invented. |
| Adaptation requires updating; updating uses memory. No numerical weights are available. Preference: a Sankey diagram. | A concept map with labeled, unweighted relations was proposed. Fictitious equal weights were not assigned. |
| Six annual series for 2000–2020 use the same units; the question is to compare 2010. The numerical table is missing. Preference: animation in a PDF. | A static comparison of six values on a common scale was proposed. The required 2010 values were requested. A table was allowed if sufficient. |

The plan in `response.md` was checked against the original relations and constraints. Images were not created. No arbitrary limit on the number of lines was applied.

## Versions and completed checks

SHA-256 of the substantive files in the tested Russian version:
`5d588a295fb35efb220a60c7866d0a5020fcc943df2bd738aa90db7dd1df32a3`.

SHA-256 of the substantive files in the final Russian version for that run:
`6af114fd624130d7d970b733377b7519c4cfcb14aa0fad3aa978887a8ae7bf13`.

The hash covers `SKILL.md` and all Markdown files in `references`. Files are sorted by relative path. A null byte follows each path and each file's contents. Interface metadata is excluded.

The final version differed by two editorial corrections in `media.md`: the Russian imperative “предусмотри” was corrected, and an ambiguous “её” was replaced with an explicit reference to the extension. The rules and task meaning did not change. The four trials were not repeated in full after these corrections.

Structure was checked with the package validator and the basic skill-creation validator. Seven validator tests passed. The substantive files in the installed and portable packages matched. Codebase analysis covered two Python maintenance files; Markdown was checked separately.

## Limits of the result

The four new tasks produced the expected subject-matter outcomes without those expectations being supplied to the executing agents. This is a small sample of agent behavior. The original version was not evaluated on the same tasks. The magnitude of improvement and general superiority of the skill cannot be estimated.

The new trials included three static images and one plan. They did not test interactive controls, keyboard access, complete WCAG conformance or reader learning. Software agents inspected the images; human acceptance and an audience study were not performed.

The generated images were trial materials. Their names identify the run; they are not part of the installable package. Repetition requires the data above, the skill package and an environment that can run Python and render SVG/PNG.
