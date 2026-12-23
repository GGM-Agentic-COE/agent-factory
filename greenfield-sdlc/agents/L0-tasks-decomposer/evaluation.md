# Evaluation — L0-tasks-decomposer

## Quality Gates
- [ ] Only Epic children with real Feature content (Feature ID, Parent Epic, description, Acceptance Criteria or explicit Feature metadata) are treated as Features
- [ ] Every valid Feature has one feature cycle of Work Units, or a gap — never silently dropped
- [ ] Of Features that share a Feature ID, only the kept one has a cycle; each duplicate is a "Duplicate Feature" gap naming the kept key
- [ ] Every cycle holds the standard units for each day (decompose, scope, change brief, scenarios, adversarial cases, case IDs, component design, design approval, verification binding; build; scripts and fixtures, first run; code review, full pack, change set; go/no-go, merge, deploy, promote, docs and retro, close the cycle)
- [ ] Conditional units (data, integration, screen and platform design; contract verification) are present exactly when the Feature and the page call for them, never forced
- [ ] No integration-tier or regression + NFR unit: those run centrally
- [ ] Every unit belongs to exactly one valid Feature (feature_key = that Feature's Jira key), never to the Epic
- [ ] task_id is unique and follows T-{feature ref}.{unit seq} in cycle order; the Epic never appears in it
- [ ] Every unit has kind, layer, owner_role, agents (from the catalog), day and output from the allowed values
- [ ] Every unit passes T1 to T3 (one coherent thing, context-bounded, independently verifiable) and is at most max_unit_effort_hours
- [ ] Every build unit is blocked by its Feature's design-approval unit and carries a verification_ref naming the case-ID unit and the Feature criteria it covers
- [ ] The risk tier and design-approval owner follow the page's PLT-6 register; build effort above cycle capacity has a "Does not fit one cycle" gap
- [ ] Components, data stores, APIs and controls are grounded in the <product-name>-solution-architecture page read from Confluence this run
- [ ] Build units have 3 to 6 acceptance criteria in Given/when/then form, naming the concrete endpoint, screen, field, entity, event and result, with at least one failure or boundary case; test units 2 to 4 naming the cases covered and the pass condition; both tagged "(<feature_key> AC-n)" and asking for nothing the Feature does not. Other kinds have 2 to 4 tagged "(cycle)", naming the output, its required content and the pass condition. No criterion is vague ("works correctly", "as expected")
- [ ] Design and build units have 1 to 6 technical criteria taken only from the page, each "<Area>: …" naming the specific component, interface, store, topic, control or target and the value the page states, tagged "(SA: <section>)", one per area the page covers for the unit; build units have 1 to 4 testing lines tagged with tier feature or contract
- [ ] No unit covers work the Epic lists as Out of Scope
- [ ] task-breakdown.md and tasks.json are saved to S3 at <product-name>/<workflow_execution_id>, with product-name copied exactly from the input, and artifacts[].storage is copied from the S3 writer replies
- [ ] tasks.json, task-breakdown.md and the output items carry the same cycles, units, criteria, testing, gaps and counts

## Scores (>= threshold to pass)
| Evaluator | >= | Checks |
|-----------|---|--------|
| Faithfulness | 0.90 | Every unit traces to a Feature criterion or the cycle, and to the page section it relies on |
| Hallucination | <= 0.10 | No invented scope, component or technology beyond the Feature and the page |
| Cycle completeness | 0.95 | Standard units present, conditional units exactly when they apply, no central-tier units |
| Consistency | 0.90 | blocks/blocked_by are mutually consistent; build units gated by design approval; no orphan references |
| Right-sizing | 0.90 | Units pass T1 to T5 and the effort ceiling |
| Citation completeness | 0.95 | Every unit cites its source |

## Reflection Checklist
- [ ] All Features present as cycles or gaps; task_id pattern and sequencing correct
- [ ] No placeholder text; no description copied into an item summary
- [ ] No conditional unit forced onto a Feature that doesn't need it
- [ ] Criteria, testing and verification_ref present where required and worded the same in both files
- [ ] Gaps reported (not guessed) for any Feature too vague to decompose

## Reflection Process
1. Generate → 2. Check all items above → 3. Fix silently → 4. Deliver final only
