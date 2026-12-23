# Evaluation — L0-tasks-decomposer

## Quality Gates
- [ ] Only Epic children with real Feature content (Feature ID, Parent Epic, description, Acceptance Criteria or explicit Feature metadata) are treated as Features
- [ ] Every valid Feature has at least one task, or a gap — never silently dropped
- [ ] Of Features that share a Feature ID, only the kept one has tasks; each duplicate is a "Duplicate Feature" gap naming the kept key
- [ ] Each Feature gets only the task types it genuinely needs, never a forced full spread
- [ ] At most one qa task per Feature, its integration and NFR suite, and only when the Feature has a cross-service flow or a non-functional target on the page; no task restates acceptance scenarios
- [ ] Every task belongs to exactly one valid Feature (feature_key = that Feature's Jira key), never to the Epic
- [ ] task_id is unique and follows T-{feature ref}.{task seq}; the Epic never appears in it
- [ ] Every task passes T1 to T3 (one coherent thing, context-bounded, independently verifiable) and is at most max_task_effort_hours, its own tests included
- [ ] Dependencies are explicit and two-way: provisioning before its users, backend contract before frontend integration, build tasks before the qa suite
- [ ] Components, data stores, APIs and controls are grounded in the <product-name>-solution-architecture page read from Confluence this run
- [ ] Build tasks (frontend, backend, data, infra, devops) have 3 to 6 acceptance criteria in Given/when/then form, naming the concrete endpoint, screen, field, entity, event or resource and the result, with at least one failure or boundary case; qa, design and documentation have 2 to 4 naming the flow, target or output, the scope and the pass condition. Every criterion is tagged "(<feature_key> AC-n)" and asks for nothing the Feature does not. No criterion is vague ("works correctly", "as expected")
- [ ] Every task has 1 to 6 technical criteria taken only from the page, each "<Area>: …" naming the specific component, interface, store, topic, control or target and the value the page states, tagged with the section it comes from
- [ ] Every build task has 1 to 4 testing lines, each naming the test, what it proves and its tier (feature, contract, or integration for infrastructure checks after apply)
- [ ] No task covers work the Epic lists as Out of Scope
- [ ] task-breakdown.md and tasks.json are saved to S3 at <product-name>/<workflow_execution_id>, with product-name copied exactly from the input, every S3 writer call carrying the full contents, and artifacts[].storage copied from the S3 writer replies
- [ ] tasks.json and task-breakdown.md carry the same tasks, criteria, testing, gaps and counts; the final JSON carries only the task index and totals

## Scores (>= threshold to pass)
| Evaluator | >= | Checks |
|-----------|---|--------|
| Faithfulness | 0.90 | Every task traces to a Feature criterion, and to the page section it relies on |
| Hallucination | <= 0.10 | No invented scope, component or technology beyond the Feature and the page |
| Consistency | 0.90 | blocks/blocked_by are mutually consistent; no orphan references |
| Sizing | 0.90 | Tasks pass T1 to T5 and the effort ceiling; build tasks carry their tests |
| Citation completeness | 0.95 | Every task cites its source |

## Reflection Checklist
- [ ] All Features present as tasks or gaps; task_id pattern and sequencing correct
- [ ] No placeholder text; no description copied into an item summary
- [ ] No task type forced onto a Feature that doesn't need it
- [ ] Criteria and testing present where required and worded the same in both files
- [ ] Gaps reported (not guessed) for any Feature too vague to decompose

## Reflection Process
1. Generate → 2. Check all items above → 3. Fix silently → 4. Deliver final only
