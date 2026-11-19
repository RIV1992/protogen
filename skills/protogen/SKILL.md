---
name: protogen
description: "Explain scientific theories, models, arguments, and operational workflows visually. Use for mechanism diagrams, concept and argument maps, figure selection for scientific documents, and workflow diagrams showing decisions and handoffs. Apply quantitative, temporal, spatial, and accessibility guidance where relevant. Preserve traceable sources and limits. Exclude routine copyediting, decorative illustration, general UI design, and simple charts without an explanatory task."
---

# Protogen

Choose a representation that answers the reader's question from the source material.
Keep claims, models, observations, and checks distinct.

## Define the task

1. Read the material and relevant constraints.
2. Identify the reader's question, audience, and output medium.
3. Preserve the requested language and the author's position.
4. If the context is sufficient, select reasonable defaults without another questionnaire.
5. If essential material is unavailable, request the specific missing passage.
6. Stop only the actions that depend on the missing material.

Work with the available passage if it supports part of the task.
State the limits of that result.
Do not reconstruct an author's position from a title alone.

When working jointly, use Chtets for meaning and Zodchiy for composition.
For substantial changes to project code, use an available codebase analysis skill.
Do not make these skills mandatory dependencies of Protogen.
Do not claim to have used an unavailable skill.

## Select the representation

Read the reference for the selected method.

| Task | Reference |
| --- | --- |
| Select figures and insertion points | [Selection](references/selection.md) |
| Explain how an effect occurs | [Mechanisms](references/mechanisms.md) |
| Trace or compare workflows, decisions, and handoffs | [Workflows](references/workflows.md) |
| Explore predictions under changed conditions | [Models](references/models.md) |
| Show relationships between concepts | [Concepts](references/concepts.md) |
| Connect claims to their grounds | [Arguments](references/arguments.md) |
| Show observations, estimates, or uncertainty | [Quantitative data](references/quantitative.md) |
| Show time series or event sequences | [Temporal data](references/time-series.md) |
| Select a spatial, dynamic, or accessible representation | [Media and accessibility](references/media.md) |
| Organize critique and revision | [Quality review](references/quality.md) |
| Clarify instructions and terms | [Technical writing](references/writing.md) |
| Check the origins of methods and the name | [Sources](references/sources.md) |

Select the method from the reader's question.
Do not assign a method from a section heading alone.
Use text, a formula, or a table when it is sufficient.
Select only the methods the question requires.
Allow geometric representations for mathematical structures.
Allow timelines for temporal order.

For a compound task, connect the question, source material, transformation, visual encoding, and check.
Keep the choice of scientific content distinct from the choice of chart type.
Read additional references only for data and media present in the task.

## Preserve the grounds

- For a material claim, identify its source and the passage checked.
- For a file, use its name and an available section, page, or passage.
- For an external scientific claim, check the primary source with available tools.
- If verification is unavailable, mark the claim as unverified.
- Distinguish the author's statement from independent confirmation.
- Label your own reconstruction as an interpretation.
- Distinguish calculated results from observations.
- Label future experiments as planned.
- Do not attribute absent relationships, values, or results to a source.

Check the source content, not only whether its link works.
Preserve conditions, negations, units, and the degree of certainty.
Do not call an illustration a proof or an empirical test.

## Create the result

1. Identify the objects, relationships, and statuses in the selected representation.
2. Preserve necessary intermediate steps.
3. Place details separately if they obstruct the main reading.
4. Use consistent terms and visual encodings across figures.
5. Label relationships, axes, and measurement units.
6. Repeat the meaning of color through text, shape, or line type.
7. Create the representation in a format suited to the output medium.

Preserve the connection between source data, transformations, and displayed values.
Identify transformations that can change the reader's conclusion.
Add a text description of the figure's material relationships and limits.

For precise diagrams, use vector graphics or programmatic drawing.
For numerical charts, use plotting tools.
Do not delegate exact labels, values, and relationships to raster image generation.
For an interactive explanation, show an understandable initial state.
For print, provide static representations of the material states.
When creating a PDF, document, or website, use the relevant medium-specific skill.

## Check and deliver

First, check the meaning of the figure against the source material.
Then inspect the rendered figure at its target size.
For a numerical model, check the applicable computational properties.
For an interactive model, check that the controls work.
Check whether the result lets the reader answer the original question.
Correct material errors before delivery.

For compound work, use the [review procedure](references/quality.md).
If the user specifies a number of review cycles, complete that number.
Do not describe a checklist as completed cycles.
After sufficient verification, stop if another edit solves no established problem.

Deliver the representation, caption, material limits, and sources.
Provide an editable source file when the format permits it.
Place a detailed evidence table separately if it overloads the figure.

If creation is unavailable, provide a prepared source file or a precise specification.
If execution is unavailable, label the code as untested.
If visual inspection is unavailable, state that it was not performed.
For program source files, list the dependencies and run command.
List missing parts of an incomplete result.
Do not present preparation for execution as a working model.
