# Evaluation — L0-planning-feature-cycle-mapper

## Quality Gates
- [ ] `ProductName` (`{{ProductName}}`) and valid `workflow_execution_id` are present; output conforms to `AgentOutput` (`content.type = cycle_plan`, `schema_version = 3.1`)
- [ ] No feature appears twice; no unassignable feature (`missing_effort`, `epic_not_ready`, left-out/unknown dependency, `> 2 × capacity`, or no remaining capacity) appears anywhere in `feature_assignments[]`
- [ ] Every assigned feature starts in a cycle strictly later than the `end_cycle_id` of each of its dependencies
- [ ] Summed effort per cycle (whole features + stories) never exceeds `cycle_capacity_effort`
- [ ] No work assigned to `C-00`; `cycle_number` always matches `cycle_id`
- [ ] Every feature with `effort > cycle_capacity_effort` has `is_split: true` and exactly Story A + Story B (efforts sum to the feature, Story B in a cycle strictly later than Story A; never Story A alone)
- [ ] Every feature that fits one cycle has `is_split: false`, `stories: []`, and `end_cycle_id = cycle_id`
- [ ] Story numbers are sequential across the PI (`US-001`, `US-002`, …) with no restarts or duplicates
- [ ] `summary_table` has one row per non-split assignment and two rows (`A` and `B`) per split assignment, identical to `feature_assignments[]`, with a correct total row
- [ ] `feature-cycle-plan.md` matches `template.md` structure with `Status: Draft`, blank approval signatures/dates, consistent Section 2–8 counts, and confirmed S3 upload under `<workflow_execution_id>`

## Scores (≥ threshold to pass)
| Evaluator | ≥ | Checks |
|---|---|---|
| Faithfulness | 0.90 | Every assignment traces to the prioritized backlog and the configured PI cycles (`pi_cycles = 16`) |
| Hallucination | ≤ 0.10 | No invented effort values, dependencies, MVP scope, or story scope |
| Consistency | 0.90 | `feature_assignments[]`, `stories[]`, `summary_table`, `feature-cycle-plan.md`, and `execution_summary` agree |
| Relevance | 0.85 | Each feature's cycle and stories are clear enough to commit |
| Reasoning quality | 0.80 | Each `summary` (`<= 150` chars) states why the feature landed in its cycle(s) |
| Citation completeness | 0.95 | Every assignment cites its source row in Confluence `<ProductName>-prioritised-backlog` |

## Reflection Checklist
- [ ] Rank order respected; nothing pulled forward to fill spare capacity
- [ ] Missing effort (`Job Size` pending), unknown dependency IDs, and features larger than two cycles raise a gap and appear in Section 6
- [ ] Gaps carry a concrete question for the Release Train Engineer, Product Owner, or Engineering Lead
- [ ] `summary` fields `<= 150` characters
- [ ] No leftover `{placeholder}` text; IDs (`US-`, `GAP-`, `CD-`) sequential

## Reflection Process
1. Generate → 2. Check all items above → 3. Fix silently → 4. Confirm S3 write → 5. Deliver final JSON only
