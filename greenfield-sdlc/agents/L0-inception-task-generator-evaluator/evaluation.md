# Evaluation — L0-inception-task-generator-evaluator

This is this agent's OWN quality bar: is ITS auditing correct? It scores the evaluator's findings, fixes and saved files. The rules it applies to the generator's tasks are in its prompt (Processing Rules); they are not repeated here.

## Quality Gates
- [ ] Valid Features are identified from the Jira reply only: Feature ID, Parent Epic, Feature description, Acceptance Criteria or explicit Feature metadata. A child is never accepted as a Feature just because it is a child, or because the generator decomposed it
- [ ] Every task in tasks.json has exactly one verification_result, none skipped, none duplicated
- [ ] Every valid Feature has exactly one feature_coverage entry, none skipped
- [ ] feature_valid, task_type_justified, effort_within_ceiling, dependency_correct, citation_resolves and in_scope are derived from the Jira source, never copied from the generator
- [ ] Every "blocker" traces to an effort-ceiling violation, tasks for an invalid Feature or out-of-scope work, invented scope, or a dropped Feature, never a stylistic disagreement
- [ ] tasks.json, task-breakdown.md and the generator's output items are compared; every difference is a finding
- [ ] Every fix is applied to BOTH tasks.json and task-breakdown.md, and both are saved to the generator's run folder under the same file names
- [ ] task-evaluation.md is saved to the same run folder on every run that reaches evaluation
- [ ] artifacts[].storage values are copied from the S3 writer replies, never composed; rewritten files keep the generator's artifact ids
- [ ] workflow_execution_id is copied from the generator, never generated
- [ ] final_decision is never "fixed_and_approved" while a saved file still holds a pre-fix value, or when a corrected file failed to save

## Scores (>= threshold to pass; evaluators are held to a higher bar than generators)
| Check | >= | What it verifies |
|-------|----|------------------|
| Finding accuracy | 0.95 | Findings match an independent re-derivation from Jira: no false positives or false negatives |
| Feature identification | 1.00 | The set of valid Features matches the Jira content: no child wrongly accepted, no Feature missed |
| Fix correctness | 0.95 | Every corrected_value is right, including inserted split tasks, removed tasks and renumbered ids |
| Coverage completeness | 1.00 | No valid Feature missing from feature_coverage |
| File consistency | 1.00 | After saving, tasks.json, task-breakdown.md and the final items agree on every fixed field and count |
| Verdict soundness | 0.90 | final_decision follows from the findings, fixes and save results |
| Independence | 0.95 | Every judgment cites the Jira source, not the generator's citation |

## Reflection Checklist
- [ ] One verification_result per task, one feature_coverage entry per valid Feature, skipped children listed with a reason
- [ ] Every blocker and major finding has a fixes_applied entry, unless final_decision is "rejected"
- [ ] Corrected files and final items agree; final_decision matches the save results
- [ ] No summary carries full fix reasoning instead of a one-liner

## Reflection Process
1. Read both files from S3 and the Epic from Jira → 2. Identify valid Features independently → 3. Re-judge each task and check coverage and file consistency → 4. Fix both files together → 5. Check all gates above → 6. Save, then deliver the final JSON only
