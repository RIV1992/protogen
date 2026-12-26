# Mechanism diagram

Show which interactions produce an effect and under which conditions.

## Define the model

1. State the question about the mechanism.
2. Identify entities, variables, and processes.
3. State the system boundaries and relevant external conditions.
4. Choose an explanatory diagram, information flow, or formal causal diagram.
5. Record the meaning, direction, and basis of each relation.
6. Separate the author's relations from your reconstruction.

Do not infer causation from correlation, chronology, or joint mention.
Do not present data transfer as an established physical or social mechanism.
If causal grounds are absent, show the proposed mechanism as a hypothesis.
When several explanations fit an observation, identify where their predictions differ. Show what to measure under otherwise equal conditions and which outcome would support each explanation. If the check cannot distinguish them, leave the question open.
If the material describes handoffs between people or systems, use a [workflow diagram](workflows.md). For an event sequence alone, show the order.

## Build a formal causal diagram

Apply this section only to a formal causal model.
A DAG is a directed graph with no directed cycles.

1. Define the measured quantity represented by each node.
2. State the temporal order of the variables.
3. Distinguish observed and latent variables.
4. Show the common causes included in the model.
5. Mark causal assumptions that lack confirmation.
6. Check the meaning of missing arrows in the selected model.
7. For feedback, use a time-unrolled model or suitable cyclic notation.
8. If you use a DAG, check that it has no directed cycles.

Do not remove feedback solely to obtain a DAG.
Do not interpret the absence of a direct arrow as the absence of every causal path.
Do not add a latent cause as an established fact without grounds.
Do not claim that a causal effect can be estimated from the graph's appearance alone.
For that estimate, separately check assumptions, available data, and identifiability criteria.

## Organize the diagram

1. Show the main mechanism at the first level.
2. Retain intermediate processes needed to explain the effect.
3. Label links with actions or precise relations.
4. Distinguish causal relations, flows, and sequences in the legend.
5. Mark unknown steps.
6. If details obstruct reading, move them to a linked diagram.

If you use signs for amplification or attenuation, state the conditions under which they apply.
Do not present a proposed effect direction as a measured magnitude.
If edge width encodes a quantity, state its unit, source, and encoding rule.
For a Sankey diagram, require justified numerical flow weights or transition counts.
If weights are absent, use labeled links without widths that imply quantities.
Do not treat the shape of a flow diagram as confirmation of physical balance.
Check balance against the model.
Set the number of nodes from the question and readability, not a fixed template.

## Check the result

- Trace the path from the initial condition to the effect being explained.
- Check the direction of each relation.
- Trace each material arrow to its tip in the final image. Compare both endpoints with the evidence for the relation. If an unrelated block hides the line or appears to participate, reroute it and check again after styling and scaling.
- Check that mediators, common causes, and temporal conditions are retained.
- Check that a hypothesis has not become an established relation.
- For a formal graph, check consistency between notation and assumptions.

### Check an inline SVG after layout

On a trusted page already open in Playwright, wait for fonts and layout to settle at the target size. Do not load supplied code for this check. List every node by its unique ID (group its label with it) and supply the expected endpoints from the source. With Python's synchronous API, read [the checker](../scripts/check_svg.js) from the skill directory.

```python
from pathlib import Path
js = Path("scripts/check_svg.js").read_text(encoding="utf-8")
result = page.evaluate(js, {"svg": "#map", "nodes": ["a", "b", "c"],
                            "edges": [{"id": "ab", "from": "a", "to": "b"}]})
```

For `line` and `polyline` (2–32 points), `pass` covers only the listed routes. Each end must reach its node's screen box within 1 CSS pixel. A segment entering another box expanded by half the computed stroke width gives `fail`. Reproduce the issue at the same size using the edge ID, node and segment number (starting at 1). Reroute and repeat. Missing IDs, unsupported geometry or strokes give `unverified`. Inspect the image in all cases. Boxes can overstate overlap, and the check cannot establish tip placement, visibility or meaning.

## Deliver

- The diagram and its editable source file.
- A caption with the question, conditions, and limitations.
- A legend for relations and statuses.
- A compact table: relation | meaning | basis | source | limitation.
