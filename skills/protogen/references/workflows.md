# Workflow diagrams

Use this method when readers need to trace work from a triggering event to an outcome or compare two ways of completing a task.

## Trace the handoff

- Identify the trigger and the item that changes. When the version matters, show its initial and revised states.
- When several items are in progress, show the last confirmed event and the next allowed step for each. Identify which item is waiting. Extend the hold to other items only when the source supports it.
- Name the actor for each known action. Label each documented branch with its condition. Follow it to the next action, a return to a specific step, or a stop.
- If the decision needs more evidence, show what is allowed now and what would allow work to resume. Mark any gap in the procedure. Label your own recommendation as a proposal.
- If acknowledgement is lost, show a check against the authoritative record between the attempt and any further action. Distinguish a match, a mismatch, and an unresolved outcome. Identify the fields that tie the record to this operation. An empty local list alone does not establish failure.
- For a return, show which item needs revision. Draw the loop to a step or actor only when the source identifies the destination. If the source says only “return for revision,” end the branch there and mark the recipient as unspecified. Authorship of a draft alone does not establish who revises it.
- Follow the work to the outcome that matters to the recipient. Distinguish sending, delivery, and use. If the record ends at dispatch, mark it as the last evidenced event. Label any later steps that the procedure describes.
- When comparing workflows, use the same starting task and outcome question. Preserve differences in actors, paths, and evidence. Omit an approval step where the material provides no basis for one.

## Share common steps

Show a shared step once before a fork if it happens before the choice. Keep a shared restriction in view of both branches only if its scope is identical.
Trace each branch separately. For an exception, place the condition and permitted action on that branch. Keep a prohibition that applies to only some outcomes out of the common heading.

## Check reachability

If a conclusion depends on branches or loops, derive allowed outcomes and prohibitions from the source before reading the diagram.
Compare them with transitions in the finished diagram. Follow arrows to their tips after scaling, especially near unrelated blocks. Split states when conditions, permissions, or versions affect the available steps.
Keep mutually exclusive scenarios separate. Leave unknown branches unresolved.

Trace a short path by hand. For an explicit finite graph, optionally run the [path checker](../scripts/check_paths.py) from the skill folder with `python3 -I scripts/check_paths.py graph.json` (Python 3.11+, standard library).
Example for the rule “before approval, analysis is possible and reporting is prohibited.”

```json
{"states":["sample","analysis","report"],"start":"sample",
 "edges":[["sample","measure","analysis"]],
 "require":["analysis"],"forbid":["report"]}
```

Record each edge as a source, event, and destination. Supply all five fields. List targets that each need at least one path in `require` and prohibited states in `forbid`.
When several paths reach a goal, check a critical transition separately. Derive it from the source and append `--expect sample measure analysis` to the command. Repeat for other transitions. The source state must be reachable and the exact edge must carry the specified event. Other outcomes may still exist.
Use a known reachable outcome as a control if one is given. Break the claim in a copy, for example by adding a transition to a forbidden state. Check that the violation is detected. Exclude the control edit from the deliverable.
Exit 0 means the supplied graph meets the specified conditions. Exit 1 reports unreachable targets, failed `--expect` checks, or a forbidden outcome with a shortest path by edge count. Exit 2 means invalid input.
Show material counterexamples. An empty witness path points to the initial state.
Existence of a path does not guarantee completion on every run. For an incomplete graph, report known paths. A missing path does not prove impossibility. Claims about the actual system require separate evidence.

## Compare the diagram with a run

For a claim about a run, use an independent record from the same revision. After each event read the actual state and object ID. Preserve order and separate runs. Never fill gaps from the diagram. Check permission before running supplied code to collect observations.

For the example above, put `[{"id":"R1","start":"sample","steps":[["measure","analysis"]]}]` in `runs.json`. Run `python3 -I scripts/check_paths.py graph.json --runs runs.json --cover sample measure analysis`. Use nonpersonal identifiers.

The check reconstructs transitions from pairs of event and resulting state. Report the run, step, observed result and allowed outcomes. Step 0 refers to the initial state. Use `--cover` to require a specific observation. Other unseen branches are informational. A partial record cannot establish completion or explain a mismatch. Stop at the first gap in the sequence.

## Show what was checked

Distinguish a documented procedure, a proposed configuration, and a particular run. When a description is the only source, say that no record of a run is available. State what the available record or observation establishes. Evidence for one step applies to that step. A completed run supports the path taken in that case.

On each diagram intended to travel on its own, add a short, visible caption giving the basis and the extent of verification. For example, “Based on procedure §3. The trial reached the draft” or “Log 8 and the recipient's acknowledgment confirm delivery of this version.” If the evidence differs by branch, label it there. Keep the caption in the exported image.

Open the finished image on its own. Trace what triggered the work, who made any required decision, what the recipient should receive, and how far the evidence reaches.
