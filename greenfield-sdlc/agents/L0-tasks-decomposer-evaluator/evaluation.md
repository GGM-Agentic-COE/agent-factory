# Evaluation — L0-tasks-decomposer-evaluator

This is this agent's OWN quality bar: is ITS auditing correct? It scores the evaluator's findings, fixes and saved files. The rules it applies to the generator's tasks are in its prompt (Processing Rules); they are not repeated here.

## Quality Gates
- [ ] Valid Features are identified from the Jira reply only: Feature ID, Parent Epic, Feature description, Acceptance Criteria or explicit Feature metadata. A child is never accepted as a Feature just because it is a child, or because the generator decomposed it
- [ ] Every valid kept Feature has exactly one feature_coverage entry, none skipped
- [ ] Every task in tasks.json has exactly one verification_result, none skipped, none duplicated
- [ ] Features that share a Feature ID are detected: only the kept one has tasks, and a gap for each duplicate is accepted as legitimate, never raised as a blocker or a reason to reject
- [ ] The <product-name>-solution-architecture page was read from Confluence this run, with the product name and space key taken from tasks.json; architecture_grounded and technical_criteria_grounded are never judged without it
- [ ] Task checks (feature_valid, task_type_justified, right_sized, dependency_correct, citation_resolves, in_scope, task_id_valid, architecture_grounded, acceptance_criteria_valid, technical_criteria_grounded, testing_valid) are derived from the Jira source and the page, never copied from the generator
- [ ] A task whose feature_key is the Epic (or empty, or a non-Feature child, or a duplicate) is always caught as a blocker, and fixed by moving it to the Feature it serves or removing it and adding a gap
- [ ] A task above max_task_effort_hours is caught as a blocker and split; a T1 to T3 failure is major, a T4 or T5 failure minor
- [ ] A second qa task in a Feature, or a qa task that restates acceptance scenarios, is caught as major
- [ ] A task that contradicts the solution architecture is caught as major; one that invents a component the page does not have is caught as a blocker
- [ ] Acceptance criteria, technical criteria and testing lines are checked against their rules: criteria that ask for more than the Feature or carry a value the Feature and page do not have, technical criteria the page does not support, and a build task with no testing are major; vague, untagged or untestable criteria, build-type criteria not in Given/when/then form or with no failure or boundary case, technical criteria with no Area, no specific component or the wrong section, and testing lines with no tier are minor
- [ ] No finding asks for more detail than the generator's template holds, or for acceptance scenarios inside a task
- [ ] Every "blocker" traces to a task under the Epic, an invalid Feature or a duplicate, out-of-scope or invented work, the effort ceiling, or a dropped Feature; never a stylistic disagreement
- [ ] tasks.json and task-breakdown.md are compared with each other and with the generator's task index; every difference is a finding
- [ ] A missing tasks.json is rebuilt from task-breakdown.md (and the reverse); both missing ends the run as SOURCE_UNAVAILABLE, never an evaluation of the index alone
- [ ] Every fix (including inserted tasks and renumbered ids) is applied to BOTH tasks.json and task-breakdown.md, and both files are saved to the generator's run folder (<product-name>/<workflow_execution_id>) under the same file names, every S3 writer call carrying the full contents
- [ ] task-evaluation.md is saved to the same run folder on every run that reaches evaluation
- [ ] artifacts[].storage values are copied from the S3 writer replies, never composed; rewritten files keep the generator's artifact ids
- [ ] workflow_execution_id is copied from the generator, never generated
- [ ] final_decision is never "fixed_and_approved" while a saved file still holds a pre-fix value, or when a corrected file failed to save
- [ ] A failed run returns final_decision "rejected" with null scores, never 0.0 placeholders

## Scores (>= threshold to pass; evaluators are held to a higher bar than generators)
| Check | >= | What it verifies |
|-------|----|------------------|
| Finding accuracy | 0.95 | Findings match an independent re-derivation from Jira and the solution architecture: no false positives or false negatives |
| Feature identification | 1.00 | The set of valid Features matches the Jira content: no child wrongly accepted, no Feature missed, duplicates resolved |
| Feature ownership | 1.00 | After fixes, every task belongs to exactly one valid Feature; none belongs to the Epic |
| Sizing judgment | 0.95 | right_sized matches an independent check of T1 to T5 and the ceiling: oversized and multi-job tasks caught, nothing flagged that the sizing rules allow |
| Architecture judgment | 0.90 | architecture_grounded matches the page: contradictions and invented components caught, nothing flagged that the page supports |
| Criteria and testing judgment | 0.90 | acceptance_criteria_valid, technical_criteria_grounded and testing_valid match the Feature text and the page |
| Fix correctness | 0.95 | Every corrected_value is right, including split, moved or removed tasks, corrected dependencies and renumbered ids |
| Coverage completeness | 1.00 | No valid Feature missing from feature_coverage |
| File consistency | 1.00 | After saving, tasks.json, task-breakdown.md and the final items agree on every fixed field and count |
| Verdict soundness | 0.90 | final_decision follows from the findings, fixes and save results |
| Independence | 0.95 | Every judgment cites the Jira source or the solution architecture section, not the generator's citation |

## Reflection Checklist
- [ ] One feature_coverage entry per valid Feature, one verification_result per task, skipped children listed with a reason
- [ ] After fixes, no task has the Epic as its feature_key and every task_id follows T-{feature ref}.{task seq}
- [ ] Every blocker and major finding has a fixes_applied entry, unless final_decision is "rejected"
- [ ] Corrected files and final items agree; final_decision matches the save results
- [ ] No summary carries full fix reasoning instead of a one-liner

## Reflection Process
1. Read both files from S3, the solution architecture page from Confluence and the Epic from Jira → 2. Identify valid Features independently → 3. Re-judge each task, coverage and file consistency → 4. Fix both files together → 5. Check all gates above → 6. Save, then deliver the final JSON only
