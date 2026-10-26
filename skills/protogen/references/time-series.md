# Temporal data

Use this reference when time determines the scientific question.
For scales, estimates, and intervals, also use the quantitative data reference listed in SKILL.md.

## Define the meaning of time

1. Distinguish event time, duration, measurement interval, and recording time.
2. State time units and the time zone when relevant.
3. Determine measurement regularity and the actual spacing between measurements.
4. Distinguish an instantaneous value, an interval total, a rate, and a cumulative total.
5. For alignment to an event, name the event and the rule for selecting the origin.
6. When comparing series, check their calendars, frequencies, and observation coverage.

For a trend claim, explain the start and end of the displayed period.

Do not space irregular observations equally without explicitly changing the meaning of the axis.
Do not compare totals for unequal durations as equivalent measures of intensity.
Do not turn event order into measured duration.

## Select a view for the question

| Question | Initial option | Limitation |
| --- | --- | --- |
| How does the quantity change? | A line or points on a time axis | Connections between points need an explicit meaning |
| How do trajectories differ? | Distinguishable overlaid series or small multiples | Aligned scales and preserved series identity |
| Does a pattern repeat on the calendar? | A calendar view or heatmap | Known intervals, calendar, and color scale |
| What repeats within a cycle? | A phase or radial view with a justified period | Do not hide differences between cycles |
| When do events occur, and how long do they last? | Event tracks or intervals | Distinguish instants, durations, and uncertain boundaries |
| How do quantities relate over time? | Comparable panels, a scatterplot, or a justified phase plot | State time shifts. Do not infer causality from synchrony |

Check readability with the actual number of series at the target size.
Do not impose a universal limit on the number of lines.
Do not use a calendar or radial view merely because the data contain dates.

## Preserve missing values and transformations

Distinguish zero, no event, no measurement, and a value outside observation coverage.
Do not connect across missing observations as if intermediate values were measured.
If interpolation is needed, identify the reconstructed section and name the method.
If you use a missing-value marker, explain its meaning.
For smoothing, state the window, rule, and relevant boundary treatment.
For aggregation, state the time interval and statistic.
When reducing points, name the method. Check that it preserves features needed for the question.
If the task concerns peaks, check peaks before aggregation.
Do not present interval minima and maxima as a confidence interval.
Preserve access to the original resolution when the summary can change the conclusion.

## Coordinate interaction

Distinguish changing a model parameter, selecting a time window, and filtering objects.
When filtering, show the active selection and the number of remaining objects, if known.
In linked views, preserve shared object identifiers and temporal alignment.
Explain local scales, update delays, and different aggregation rules when present.
Provide a reset to a clear initial state.
Save the window, filters, and transformations needed to reproduce the result.

## Check and deliver

Check chronological order, duplicate times, and relevant calendar transitions.
Compare selected times with the original data.
Check the boundaries of gaps, windows, and the transition from observations to predictions.
If resolution changed, check that the feature supporting the main conclusion remains visible.
For print, show the required comparisons simultaneously.
State the observation period, time unit, missing-value treatment, and relevant transformations.
