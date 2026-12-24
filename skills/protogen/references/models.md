# Interactive model

Show how the predictions of a specific model change when its conditions change.

## Establish the computational basis

1. Identify the behavior to study: dynamics, sensitivity, stability, a threshold, or a comparison of regimes.
2. Record the equations or calculation rules.
3. Define variables and units.
4. State initial and boundary conditions.
5. Give the source and a justified range for each parameter.
6. Distinguish specified, estimated, adjustable, and fixed parameters.
7. State the model's domain of applicability.

If values are absent, check whether a symbolic or dimensionless representation is possible.
Do not replace unknown calibration with arbitrary numbers.
If the computational basis is still insufficient, list what is missing.
In that case, create a qualitative diagram if the material supports one.
Then skip numerical construction and numerical checks.
Proceed to deliver the qualitative diagram with its limitations.

If the user requests a teaching example, clearly mark illustrative values.
Do not present a teaching example as the author's model or result.

## Check a claim about the full range

If the question asks whether a condition always holds, identify all admissible combinations of parameters.
A bound can settle a threshold question even when the exact value is unknown.
Check whether equality counts.
If the answer depends on a missing input, show the alternatives or ask for that input.
Justify the claim over the full range, for example by proving a bound or checking every case in a finite set.
If one admissible case refutes the claim, show that case in the figure or caption.
If the evidence covers only selected scenarios, limit the conclusion to them. Agreement at the endpoints alone does not establish what happens in between.

## Build the representation

1. Select parameters that help investigate the research question.
2. Link model controls to a parameter or an explicitly described assumption.
3. Choose the main view: a plot, distribution, state space, or process representation.
4. Show the initial scenario.
5. Show a substantively different scenario.
6. If the applicability boundary is known, show it.
7. Add an accessible description of the rules and assumptions.
8. Explain what changes when a parameter is adjusted.
9. State which conditions remain fixed.

Make the initial state understandable without requiring interaction.
Add a second view only for relations that the main view does not reveal.
Distinguish model controls, data selection, and changes in how data are displayed.
Do not present filtering or a view change as a change in the modeled process.
For animation and control accessibility, use the media reference listed in SKILL.md.
For print, create comparable static states.
Keep scales consistent when comparing scenarios.

## Show the status of results

1. Separate observations from calculated results.
2. Separate an illustration from a prediction by a specific model.
3. For numerical uncertainty, state the calculation method.
4. Show known qualitative limitations separately.
5. For parameter estimation, state the data and procedure used.

Do not present a simulation as independent empirical confirmation.
Do not hide structural uncertainty because no numerical interval is available.
Do not replace validation on new data with agreement on calibration data.
For observations, distributions, and intervals, use the quantitative data reference listed in SKILL.md.
For time series, also apply the temporal data checks.

## Check the numerical implementation

Perform these checks for a numerical implementation you create, modify, or reuse in the deliverable, including one supplied by the user.
These checks do not apply to a plan or a qualitative diagram without a numerical implementation.

- Check dimensions and admissible values.
- Check meaningful boundary cases.
- For a numerical method, check applicable convergence criteria.
- If an exact solution exists, compare the result with it.
- If conserved quantities exist, check their conservation.
- For a stochastic model, fix the random generator's initial state.
- Check how sensitive the stochastic result is to a change in that state.
- Check how the result changes when each control is used.
- Check axis labels, units, and scale consistency.

Separate the reproducibility of one run from the robustness of the result.
Do not claim execution based on reading the code.

## Deliver

- The model or static plots suitable for the output medium.
- The source file with dependencies and a run command.
- A description of variables, parameters, and fixed conditions.
- Sources for equations and values.
- Results of completed checks and the limitations.

For the qualitative branch, deliver the diagram and a list of missing computational grounds.
