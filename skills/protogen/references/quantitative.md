# Quantitative data

[Define the quantity](#define-the-quantity) · [Select a representation](#select-a-representation) · [Preserve scales and transformations](#preserve-scales-and-transformations) · [Show uncertainty](#show-uncertainty) · [Select color](#select-color) · [Check and deliver](#check-and-deliver)

Use this reference for data that explain or test a scientific claim.
Connect the chart to a specific question and scientific claim.
If the task already needs an argument map, identify the corresponding evidence on that map.

## Define the quantity

1. Name the unit of observation: participant, sample, event, or another object.
2. State the quantity, units, groups, and selection conditions.
3. Distinguish individual observations, summary statistics, and model results.
4. Preserve pairing, repeated measurements, and relevant subgroups.
5. State the available sample size and exclusion rules.
6. Define the question: compare values, distributions, relationships, or changes.

Check the data dictionary for zero, blank, unknown, and inapplicable entries.
If a code has no definition, preserve it and ask when its meaning affects the comparison.
Flag a value outside the stated domain. Resolve it before using it in a calculation.
If a correction changes the sample, show which records contribute to the numerator and denominator before and after it. Recompute the conclusion on a comparable basis. State which conclusions hold for every admissible value of a missing observation.
Do not treat repeated measurements of one object as independent objects.
Do not reconstruct individual observations from a mean and an interval.
Do not reconstruct a distribution from two bounds without a justified model.
If generalization is not justified, limit the conclusion to the objects shown.

## Select a representation

| Task | Initial option | Check |
| --- | --- | --- |
| Compare values or estimates precisely | Points on a common scale; intervals when needed | Meaning of the scale and intervals |
| Compare distributions | Points, an empirical cumulative distribution function, a histogram, or a distribution summary | Data volume, outliers, shape, and summary settings |
| Compare changes in the same objects | Paired points or a distribution of individual differences | Preserved pairs and missing values |
| Explore relationships between quantities | A scatterplot; justified aggregation for dense data | Overlap, groups, and limits on causal inference |
| Compare composition | Comparable proportions and explicit denominators | Complete parts, total, and changes in the denominator |

Use the table as a starting point, not a universal ranking of charts.
For precise quantity comparisons, start with position on a common scale.
Evaluate area, volume, or color when another important task needs them.
If the task needs another encoding, test it on the required reading operation.
Do not replace a distribution with one mean when variation matters to the conclusion.
For a box plot, define the quartiles and whisker rule.
For a histogram, state relevant bin boundaries.
For a density estimate, check the effect of smoothing, especially with a small sample.

## Preserve scales and transformations

- For bars that compare quantities relative to zero, use a zero baseline.
- For an interval or floating bar, state the meaning of both bounds.
- For points and lines, select the range for the question. Show scale limits and breaks explicitly.
- For a logarithmic scale, explain quantity ratios and the treatment of zero or negative values.
- Use the same scales for comparable panels.
- If separate scales are needed to compare shapes, identify the difference. State the resulting limits on absolute-value comparisons.
- State normalization, denominator, baseline period, and aggregation method when they affect the conclusion.
- Show missing values separately from zero.
- Explain filtering and exclusions. Do not remove inconvenient values to make the figure cleaner.

Do not present averaging or smoothing as new observations.

## Show uncertainty

1. Name the object of uncertainty: observation, parameter estimate, prediction, or another claim.
2. Name the statistic shown and explain the interval.
3. State the level and construction method when known.
4. Distinguish observation spread, standard error, confidence intervals, and prediction intervals.
5. For a Bayesian interval, preserve its dependence on the model and data.
6. If the interval type is unknown, label it as unknown. Do not infer its meaning from its appearance.

Do not interpret a confidence interval for a mean as a range containing a specified fraction of observations.
Do not give a frequentist interval a Bayesian probability interpretation.

Do not treat overlap between separate intervals as a test of a difference.
If the question concerns a difference, show its estimate and justified uncertainty when available.
Do not calculate that uncertainty without the necessary data, dependence structure, and method.
If uncertainty is qualitative, describe it in words instead of inventing a range.
Keep alternative model scenarios separate when averaging hides an important disagreement.
Do not assign probability coverage to a scenario range without an appropriate model.

## Select color

Use distinguishable colors for categories with no numerical order.
For an ordered quantity, use a sequential scale with a clear change in lightness.
For deviations from a meaningful center, use a diverging scale. Name the center.
For a cyclic quantity, align the start and end of the color scale.
Show the legend, limits, units, and a separate encoding for missing values.
Keep color meanings consistent across compared panels.
Check whether the palette creates false boundaries or hides differences.
Do not treat a palette name as proof of suitability.

## Check and deliver

When a condition changes, show how it changes the calculation and conclusion next to the affected result. For a first threshold crossing, state how equality counts and show the values just before and at the crossing. Check earlier steps if the quantity can rise and fall. If there is no crossing, specify the range checked.
Place each calculation by the relevant row or region. Check whether a small difference remains visible where the figure meets its caption.

Generate the mark, caption, and description from one result. Independently recompute key values at several control points from the source data.
Locate the series and condition in the final figure. Read the point or bar end against the ticks. Compare sign, unit, denominator, and rounding with the caption and description. If the scale hides a difference, supply the exact value alongside.
For a known linear scale, optionally [check measurements](../scripts/check_mark.py) from the skill folder (Python 3.11+, standard library). Example for a mark at 7.

`python3 -I scripts/check_mark.py --tick 0 20 --tick 10 220 --value 7 --at 160 --tolerance 0.5 --read 7`

Use the first two `--tick` pairs for tick values and positions bracketing `--value`. Add a third tick as a control if available. Measure the position (`--at`). Set `--tolerance` before comparison using measurement precision in those coordinates.
Supply only exact numbers in the reference units as `--read`. Repeat for multiple readings. Check rounded labels separately. Exit codes are 0 for agreement, 1 for disagreement, and 2 for invalid inputs.
The script checks only the supplied numbers. Use the actual mapping for a nonlinear or broken axis.

Check denominators, units, scales, order, and agreement with the original values.
If the conclusion can depend on aggregation or scale, test a justified alternative.
If the representation changes the conclusion, show that dependence.
Deliver the figure, caption, data source, and relevant transformations.
Provide the data or a reference to their version and the source code when they can be shared.
