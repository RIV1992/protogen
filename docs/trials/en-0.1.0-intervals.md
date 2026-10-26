# Figure specification: reported means and their uncertainty

The fragment supports a comparison of **two estimated means**, not two observation distributions or sampling distributions. B’s reported mean is **1 scale unit higher** than A’s (13 − 12). Whether this is better, practically important, or statistically distinguishable from zero cannot be established. A range for the next observation cannot be obtained from these confidence intervals.

Use a point-and-interval figure with explicit statements of the unavailable quantities. Do not draw bell curves, violins, histograms, individual observations, or prediction bands.

## Source and displayed quantities

Source: the supplied fragment; no experimental source or underlying data were provided.

| Condition | Reported mean | Reported frequentist 95% confidence interval of the mean |
| --- | ---: | --- |
| A | 12 | [10, 14] |
| B | 13 | [11, 15] |

The only derived value is the difference of the reported means: B − A = +1. Sample sizes, unit of observation, measurement units, interval construction method, and dependence between estimates are unknown. No distributional model or independence assumption is introduced.

## Precise figure specification

- **Format:** one static, vector-ready figure, 180 mm wide × 105 mm high, white background. Use a sans-serif typeface, 11 pt title, 9 pt labels and annotations; black text. Reserve the lower 30 mm for explanatory text.
- **Title:** “Reported means and 95% confidence intervals”.
- **Plot:** horizontal point-and-interval chart, with Condition A above Condition B. Use the same linear horizontal scale for both rows, spanning 9 to 16 with integer ticks. The axis label is “Reported outcome value (units not provided)”. Display both scale limits; use no axis break. A zero baseline is unnecessary for this point-and-interval encoding.
- **Positions:** place the plotting rectangle from 32 to 158 mm horizontally and 20 to 58 mm vertically, measured from the top-left corner of the figure. Put A at vertical position 30 mm and B at 47 mm. Map a value \(v\) to horizontal position \(32 + 18(v-9)\) mm. Put condition labels to the left of the plotting rectangle and the horizontal axis at 58 mm.
- **Marks:** for A, place a filled circle at 12 and a horizontal capped interval from 10 to 14; for B, place a filled diamond at 13 and a horizontal capped interval from 11 to 15. Use black marks, marker width 2.2 mm, interval stroke 0.35 mm, and vertical end caps 2.5 mm high. Shape and direct labels distinguish the conditions without relying on color.
- **Direct labels:** above the A interval, write “12 [10, 14]”; above the B interval, write “13 [11, 15]”. Label the encoding beneath the axis: “Markers: means; lines: reported 95% confidence intervals of means.”
- **Text beneath the plot:** use three left-aligned lines, wrapping within the figure width as needed: “Reported mean difference, B − A: +1; uncertainty unavailable.” / “Observation distributions: unavailable from the supplied summaries.” / “Next-observation prediction intervals: unavailable from the supplied summaries.” Do not attach a whisker to the difference or draw an empty prediction axis that could be mistaken for a zero range.

The point-and-interval marks describe uncertainty in estimated means. Their horizontal extent must not be described as within-condition variability. The overlap of the two intervals does not establish the result of a test of B − A. Do not construct a confidence interval for the difference by subtracting endpoints, or infer standard deviations or standard errors by assuming a normal-theory interval.

To extend the figure, obtain observations or justified distribution summaries for each condition; obtain the sampling design, dependence information, and a suitable estimation method for uncertainty in B − A; and obtain an appropriate predictive model and information about observation variability for next-observation prediction intervals. Define the outcome, units, and direction of desirable performance before calling a higher value “better”.

## Ready-to-use caption

**Figure 1. Reported means and uncertainty for Conditions A and B.** Markers show reported means (A: 12; B: 13); horizontal lines show the supplied frequentist 95% confidence intervals of the respective means (A: 10–14; B: 11–15). The difference of the reported means is B − A = +1 on the reported outcome scale; units and the direction of desirable performance were not supplied. Uncertainty for this difference cannot be determined from the available information, and overlap between the separate intervals is not a test of the difference. These intervals describe uncertainty in means, not the distributions of individual observations or prediction intervals for a future observation. The frequentist 95% level refers to the long-run coverage of the interval procedure under its assumptions, not a 95% probability assigned to the fixed mean after observing this interval. Sample sizes, interval construction method, raw observations, and dependence between estimates are unknown. Source: supplied fragment.

## Accessible description and verification

Condition A has a reported mean of 12 and a confidence interval from 10 to 14. Condition B has a reported mean of 13 and a confidence interval from 11 to 15. B’s reported mean is one scale unit higher. The figure provides no observation distributions, uncertainty interval for the difference, or next-observation prediction intervals because these cannot be determined from the fragment.

The specification was checked against the supplied values and the distinctions between estimation uncertainty, observation variability, and prediction. No figure was rendered or visually inspected; no experimental data were sought.
