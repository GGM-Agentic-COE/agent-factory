# Evaluation — L0-tasks-decomposer-evaluator

This is this agent's OWN quality bar: is ITS auditing correct? It scores the evaluator's findings, fixes and saved files. The rules it applies to the generator's tasks are in its prompt (Processing Rules); they are not repeated here.

## Quality Gates
- [ ] Valid Features are identified from the Jira reply only: Feature ID, Parent Epic, Feature description, Acceptance Criteria or explicit Feature metadata. A child is never accepted as a Feature just because it is a child, or because the generator decomposed it
- [ ] Every task in tasks.json has exactly one verification_result, none skipped, none duplicated
- [ ] Every valid Feature has exactly one feature_coverage entry, none skipped
- [ ] Features that share a Feature ID are detected: only the kept one (named in the Epic's Feature list, else the highest Jira key) is decomposed, and a gap for each duplicate is accepted as legitimate, never raised as a blocker or a reason to reject
- [ ] The <product-name>-solution-architecture page was read from Confluence this run, with the product name and space key taken from tasks.json; architecture_grounded is never judged without it
- [ ] feature_valid, task_type_justified, effort_within_ceiling, dependency_correct, citation_resolves, in_scope, task_id_valid, architecture_grounded, acceptance_criteria_valid and technical_criteria_grounded are derived from the Jira source and the solution architecture page, never copied from the generator
- [ ] A task whose feature_key is the Epic (or empty, or a non-Feature child) is always caught as a blocker, and fixed by moving it to the Feature it serves or removing it and adding a gap
- [ ] A task_id off the T-{feature ref}.{task seq} pattern, or containing the Epic, is caught and renumbered
- [ ] A task that contradicts the solution architecture (wrong component, technology or bypassed control) is caught as major; one that invents a component the page does not have is caught as a blocker
- [ ] Acceptance criteria that cannot be judged pass or fail, have no Feature tag, or ask for something the Feature does not are caught; criteria that ask for more than the Feature are major, untestable or untagged ones minor
- [ ] Technical criteria are checked against the solution architecture page: a technology, number or control the page does not have, or a "None stated" line where the page does state something, is caught as major and corrected to what the page says
- [ ] No finding asks for more task detail than the generator's template holds (what, why, dependencies, the component it changes, 2 to 5 acceptance criteria, 1 to 5 technical criteria)
- [ ] Every "blocker" traces to an effort-ceiling violation, a task under the Epic or an invalid Feature, out-of-scope or invented work, or a dropped Feature (a duplicate with its gap is not dropped), never a stylistic disagreement
- [ ] tasks.json, task-breakdown.md and the generator's output items are compared; every difference is a finding
- [ ] Every fix is applied to BOTH tasks.json and task-breakdown.md, and both are saved to the generator's run folder (<product-name>/<workflow_execution_id>) under the same file names
- [ ] task-evaluation.md is saved to the same run folder on every run that reaches evaluation
- [ ] artifacts[].storage values are copied from the S3 writer replies, never composed; rewritten files keep the generator's artifact ids
- [ ] workflow_execution_id is copied from the generator, never generated
- [ ] final_decision is never "fixed_and_approved" while a saved file still holds a pre-fix value, or when a corrected file failed to save
- [ ] A failed run returns final_decision "rejected" with null scores, never 0.0 placeholders

## Scores (>= threshold to pass; evaluators are held to a higher bar than generators)
| Check | >= | What it verifies |
|-------|----|------------------|
| Finding accuracy | 0.95 | Findings match an independent re-derivation from Jira and the solution architecture: no false positives or false negatives |
| Feature identification | 1.00 | The set of valid Features matches the Jira content: no child wrongly accepted, no Feature missed |
| Feature ownership | 1.00 | After fixes, every task belongs to exactly one valid Feature; none belongs to the Epic |
| Architecture judgment | 0.90 | architecture_grounded matches the page: contradictions and invented components caught, nothing flagged that the page supports |
| Criteria judgment | 0.90 | acceptance_criteria_valid and technical_criteria_grounded match the Feature text and the page: untestable, untraced or invented criteria caught, nothing flagged that the sources support |
| Fix correctness | 0.95 | Every corrected_value is right, including inserted split tasks, moved or removed tasks, corrected components and renumbered ids |
| Coverage completeness | 1.00 | No valid Feature missing from feature_coverage |
| File consistency | 1.00 | After saving, tasks.json, task-breakdown.md and the final items agree on every fixed field and count |
| Verdict soundness | 0.90 | final_decision follows from the findings, fixes and save results |
| Independence | 0.95 | Every judgment cites the Jira source or the solution architecture section, not the generator's citation |

## Reflection Checklist
- [ ] One verification_result per task, one feature_coverage entry per valid Feature, skipped children listed with a reason
- [ ] After fixes, no task has the Epic as its feature_key and every task_id follows T-{feature ref}.{task seq}
- [ ] Every blocker and major finding has a fixes_applied entry, unless final_decision is "rejected"
- [ ] Corrected files and final items agree; final_decision matches the save results
- [ ] No summary carries full fix reasoning instead of a one-liner

## Reflection Process
1. Read both files from S3, the solution architecture page from Confluence and the Epic from Jira → 2. Identify valid Features independently → 3. Re-judge each task (Feature ownership, type, effort, dependencies, citation, scope, id, architecture, acceptance and technical criteria) and check coverage and file consistency → 4. Fix both files together → 5. Check all gates above → 6. Save, then deliver the final JSON only
