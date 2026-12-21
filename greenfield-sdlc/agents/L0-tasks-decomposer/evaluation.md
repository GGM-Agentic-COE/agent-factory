# Evaluation — L0-tasks-decomposer

## Quality Gates
- [ ] Only Epic children with real Feature content (Feature ID, Parent Epic, description, Acceptance Criteria or explicit Feature metadata) are treated as Features
- [ ] Every valid Feature appears as one or more tasks, or as a gap — never silently dropped
- [ ] Of Features that share a Feature ID, only the kept one (named in the Epic's Feature list, else the highest Jira key) has tasks; each duplicate is a "Duplicate Feature" gap naming the kept key
- [ ] Every task belongs to exactly one valid Feature (feature_key = that Feature's Jira key), never to the Epic; Epic-level work is assigned to a Feature or reported as a gap
- [ ] task_id is unique and sequential within its Feature (T-{feature ref}.{task_seq}); the Epic never appears in it
- [ ] Task types and components are grounded in the <product-name>-solution-architecture page read from Confluence this run
- [ ] No task's effort_hours exceeds max_task_effort_hours
- [ ] Every task cites its Feature's Jira key and the part used (description or AC number)
- [ ] Every task has 2 to 5 acceptance criteria, each testable as pass or fail and tagged with the Feature criterion it serves ("(<feature_key> AC-n)" or "(<feature_key> description)"), asking for nothing the Feature does not
- [ ] Every task has 1 to 5 technical criteria taken only from the solution architecture page, each tagged with its section ("(SA: <section>)"), or the single line "None stated in the solution architecture" when the page states nothing that applies
- [ ] No task covers work the Epic lists as Out of Scope
- [ ] task-breakdown.md and tasks.json are saved to S3 at <product-name>/<workflow_execution_id>, with product-name copied exactly from the input, and artifacts[].storage is copied from the S3 writer replies
- [ ] tasks.json, task-breakdown.md and the output items carry the same tasks, criteria, gaps and counts
- [ ] No summary/*_summary field contains the full artifact task description

## Scores (>= threshold to pass)
| Evaluator | >= | Checks |
|-----------|---|--------|
| Faithfulness | 0.90 | Every task traces to a specific feature/acceptance-criteria source |
| Hallucination | <= 0.10 | No invented scope beyond what the feature/criteria imply |
| Consistency | 0.90 | Dependency links (blocks/blocked_by) are mutually consistent, no orphan references |
| Relevance | 0.85 | Tasks are directly assignable/sprint-ready |
| Reasoning quality | 0.80 | Task type and split decisions explained in summary |
| Citation completeness | 0.95 | Every task cites source |

## Reflection Checklist
- [ ] All features present as tasks or gaps; task_id pattern and sequencing correct
- [ ] No placeholder text; no description silently copied into an item summary
- [ ] No task_type forced onto a feature that doesn't need it
- [ ] Acceptance and technical criteria present on every task, tagged, and worded the same in both files
- [ ] Gaps reported (not guessed) for any feature too vague to decompose

## Reflection Process
1. Generate → 2. Check all items above → 3. Fix silently → 4. Deliver final only
