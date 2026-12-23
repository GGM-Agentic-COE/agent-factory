# Evaluation — L0-tasks-decomposer-evaluator

This is this agent's OWN quality bar: is ITS auditing correct? It scores the evaluator's findings, fixes and saved files. The rules it applies to the generator's feature cycles and Work Units are in its prompt (Processing Rules); they are not repeated here.

## Quality Gates
- [ ] Valid Features are identified from the Jira reply only: Feature ID, Parent Epic, Feature description, Acceptance Criteria or explicit Feature metadata. A child is never accepted as a Feature just because it is a child, or because the generator planned a cycle for it
- [ ] Every valid kept Feature has exactly one cycle_check entry and one feature_coverage entry, none skipped
- [ ] Every Work Unit in tasks.json has exactly one verification_result, none skipped, none duplicated
- [ ] Features that share a Feature ID are detected: only the kept one gets a cycle, and a gap for each duplicate is accepted as legitimate, never raised as a blocker or a reason to reject
- [ ] The <product-name>-solution-architecture page was read from Confluence this run, with the product name and space key taken from tasks.json; architecture_grounded, conditional units and the risk tier are never judged without it
- [ ] The cycle check is derived from the Feature text and the page: a missing standard unit, a conditional unit present when its condition does not hold (or absent when it does), a central-tier unit (integration, regression + NFR) and a wrong risk tier or approver are each caught
- [ ] Unit checks (feature_valid, right_sized, placement_valid, dependency_correct, citation_resolves, in_scope, task_id_valid, architecture_grounded, acceptance_criteria_valid, technical_criteria_grounded, testing_valid) are derived from the Jira source and the page, never copied from the generator
- [ ] A unit whose feature_key is the Epic (or empty, or a non-Feature child, or a duplicate) is always caught as a blocker, and fixed by moving it to the Feature it serves or removing it and adding a gap
- [ ] A build unit not blocked by its Feature's design-approval unit is caught as a blocker and fixed
- [ ] A unit above max_unit_effort_hours is caught as a blocker and split; a T1 to T3 failure is major, a T4 or T5 failure minor
- [ ] A unit that contradicts the solution architecture is caught as major; one that invents a component the page does not have is caught as a blocker
- [ ] Acceptance criteria, technical criteria and testing lines are checked against their rules: criteria that ask for more than the Feature or carry a value the Feature and page do not have, technical criteria the page does not support, and a build unit with no testing or no verification_ref are major; vague, untagged or untestable criteria, build-unit criteria not in Given/when/then form or with no failure or boundary case, and technical criteria with no Area or no specific component are minor
- [ ] No finding asks for more detail than the generator's template holds (detail sections only for design and build units)
- [ ] Every "blocker" traces to a unit under the Epic or an invalid Feature, out-of-scope or invented work, the effort ceiling, a build unit not gated by design approval, a dropped Feature, or a missing design-approval, case-ID, full-pack or go/no-go unit; never a stylistic disagreement
- [ ] tasks.json, task-breakdown.md and the generator's output items are compared; every difference is a finding
- [ ] Every fix (including inserted units and renumbered ids) is applied to BOTH tasks.json and task-breakdown.md, cycles[] counts are recomputed, and both files are saved to the generator's run folder (<product-name>/<workflow_execution_id>) under the same file names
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
| Cycle judgment | 0.95 | cycle_complete matches an independent check: missing standard units, wrong conditional units, central-tier units and wrong risk tiers caught, nothing flagged that the cycle rules allow |
| Feature ownership | 1.00 | After fixes, every unit belongs to exactly one valid Feature; none belongs to the Epic |
| Architecture judgment | 0.90 | architecture_grounded and the risk tier match the page: contradictions and invented components caught, nothing flagged that the page supports |
| Criteria and testing judgment | 0.90 | acceptance_criteria_valid, technical_criteria_grounded and testing_valid match the Feature text and the page |
| Fix correctness | 0.95 | Every corrected_value is right, including inserted and split units, moved or removed units, corrected dependencies and renumbered ids |
| Coverage completeness | 1.00 | No valid Feature missing from cycle_checks or feature_coverage |
| File consistency | 1.00 | After saving, tasks.json, task-breakdown.md and the final items agree on every fixed field and count |
| Verdict soundness | 0.90 | final_decision follows from the findings, fixes and save results |
| Independence | 0.95 | Every judgment cites the Jira source or the solution architecture section, not the generator's citation |

## Reflection Checklist
- [ ] One cycle_check and one feature_coverage entry per valid Feature, one verification_result per unit, skipped children listed with a reason
- [ ] After fixes, no unit has the Epic as its feature_key, every build unit is blocked by design approval, and every task_id follows T-{feature ref}.{unit seq} in cycle order
- [ ] Every blocker and major finding has a fixes_applied entry, unless final_decision is "rejected"
- [ ] Corrected files and final items agree; final_decision matches the save results
- [ ] No summary carries full fix reasoning instead of a one-liner

## Reflection Process
1. Read both files from S3, the solution architecture page from Confluence and the Epic from Jira → 2. Identify valid Features independently → 3. Check each cycle, then re-judge each unit, coverage and file consistency → 4. Fix both files together → 5. Check all gates above → 6. Save, then deliver the final JSON only
