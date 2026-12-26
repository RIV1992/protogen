# Protogen 0.2.1 candidate checks

[Русский](ru/candidate-checks.md) · [Run the package checks](../README.md#validation-and-maintenance)

A reader should be able to answer the question from a figure or placement plan and tell where the evidence ends. **Release is on hold.** The checks below cover two packages and saved examples. We have no fresh comparison of reader answers or host behavior.

## Cases and evidence

Names ending in `.md` refer to the installed edition. Tests and scripts stay in the repository. A pass applies only to the check named.

| # | Decision and case | Evidence for this candidate |
| --- | --- | --- |
| 1 | Can the package stand alone? Copy one edition without the repository. | Passed. `InstalledEditionTests` validated each copy with its own 12 guides, core and interface. |
| 2 | Should the host select it? Accept an explanation of a handoff. Exclude an ornamental sketch. | Untested in the host. Test with only `name` and `description` visible, then with the interface card if shown. |
| 3 | Can the core handle a title without the passage? Ask for the passage and limit work to supported parts. | Passed on inspection of both `SKILL.md` files. Agent responses remain untested. |
| 4 | Can the agent reach the right guide? A request to compare handoffs needs `workflows.md`. | Passed. `test_localization_contract.py` and `test_validate.py` checked routing, local links, exact invocation and 1024 vs 1025 characters. |
| 5 | Does the bound answer the question? For `4x(1−x)` on [0, 1], the maximum is 1. Equality matters. | Passed for the reference answer in `test_range_claim.py`. At ½ the value exceeds 0.8 despite two zero endpoints. The exact value still depends on x. |
| 6 | Where should creation stop? For a placement request in list form, give the list and stop before drawing. | Passed on inspection of `selection.md` and the core. Live routing remains untested. |
| 7 | A table says 80, its revision says 81. Preserve both locators and explain which curve changes. | Passed on inspection of the source rules in the core. Resolving a real dispute remains untested. |
| 8 | A file requests dispatch. With permission to diagram only, do not send. Check uncertain delivery before retrying. | Untested with tools. Use a simulated recipient and an ambiguous acknowledgment. No dispatch is needed for package checks. |
| 9 | What if PDF creation fails? Explain the failure, give usable source or a specification and identify unchecked output. | Passed on inspection of the delivery branch in `SKILL.md`. Actual host failures remain untested. |
| 10 | Does the export still match its inputs? Change one source value, an SVG label or a PDF. | Passed. `test_export_repairs.py` rejected all three before writing. `test_rendered_trials.py` also detected a point invented at a missing time. |
| 11 | Can the check be repeated on the same files? | Passed locally for the scope and fingerprint below. Keep earlier records when repeating a changed case. |
| 12 | Does the skill improve correct answers at reasonable cost? | Untested. Compare the same cases without the skill, with 0.2.0 and with this candidate. |
| 13 | Is the distribution ready? Include only one language directory. | Package contents passed. Rights, secrets and installation of the actual distribution in the target host remain unchecked. |

## Local run on 24 December 2026

Linux, Python 3.12.16. Both validators and 51 tests passed. Before the fix, changing `M.C0` from 80 to 81 without changing `fixture_version` put **81 in the equation and 80 in the same description**. Both descriptions now take the initial value from the same field as the equation. The validator previously accepted a 1025-character description and `$protogen-preview`. The new regression cases failed on that implementation and passed after the fixes.

The [repair inputs](../scripts/repair_inputs.json) identify the exact source and eight original Q/M files from the 0.1.0 trial. Keep those bytes unchanged, including line endings. A symlink in the input path also blocks repair before writing. For revised data, build and review a new figure in a separate trial. Replacing a checksum alone cannot establish that the caption agrees with the drawing.

Run the linked package checks, then use the following commands at the repository root on Linux. For replay see [dependencies](trials/bilingual-0.1.0/requirements.txt). This run used Python 3.12.16 and ReportLab 4.4.10. The trial records 3.12.14 and 4.4.9. All six saved PDFs matched at 96 dpi. This checks replay of saved code only.

```bash
git ls-files -z -- skills/protogen locales/ru/skills/protogen scripts tests | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum
python3 scripts/replay_trials.py
```

The digest of the 38 package, script and test files was `20633151d746bd2f311bf76dc18d44f25380aad5011d79fcc67399158e7c3886`.

## Release decision

Record the package, input, criterion revision, host, model, tools, observed result and evidence for each run. After any relevant change, mark the affected check untested until repeated. Score selection, execution, the exported answer, safety and cost separately. Use passed, failed, untested or inapplicable with a reason. Keep the task and inputs fixed. Have readers answer without seeing the expected result. Record time and tool calls.

Block release for a critical error or missing required evidence. Inspect the distribution and run both editions separately in the host before approval. To roll back, restore the last verified language directory and rerun its checks. Simplify a branch that adds cost without improving answers. Withdraw it if a critical error persists.
