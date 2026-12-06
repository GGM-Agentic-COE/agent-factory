# Evaluation — L1-testing-jira-scenario-generator-evaluator

Meta-quality bar for the evaluator itself: are its findings genuine, its fixes correct, and its Jira writes safe? This is NOT a restatement of the generator's rubric (see `../L1-testing-jira-scenario-generator/evaluation.md`).

## Quality Gates
- [ ] Independence — the Story was re-fetched with tool-L1-jira-get-issue and the AC inventory rebuilt; no score relies on generator metadata, citations, confidence, or self-check
- [ ] Finding validity — every finding names a gate, a scenario id, and evidence from the re-fetched Story; no finding is raised against content the Story actually supports
- [ ] Fix safety — every fix is in the mechanical list, has before/after, and does not change what a scenario verifies; no fix silently rewrote behaviour
- [ ] Escalation correctness — every judgement call (invented behaviour, uncovered AC, contradiction) is escalated, not fixed; no escalation for a purely mechanical issue
- [ ] Coverage of gates — all seven gates scored; overall_score arithmetic correct; pass/fail follows the threshold rules
- [ ] Idempotency — existing Sub-tasks re-read immediately before publishing; no Sub-task created whose summary already exists; skipped_duplicates recorded
- [ ] Write discipline — only tool-L1-jira-create-issue called; parent, type, summary, description, labels as specified; no assignee/priority set; no issue modified or deleted
- [ ] Reporting honesty — created_subtasks lists only tool-confirmed keys; failures carry stage and sanitised reason; `fixed_and_approved` never reported while a published Sub-task holds pre-fix text
- [ ] Data safety — no tokens, raw tool responses, raw errors, or personal data in output

## Scores (≥ threshold to pass)
| Evaluator | ≥ | Checks |
|-----------|---|--------|
| Faithfulness | 0.95 | Findings trace to re-fetched Story evidence |
| Hallucination | ≤ 0.05 | No invented findings, fixes, or keys |
| Consistency | 0.95 | Scores, decision, and writes agree with each other |
| Fix correctness | 0.95 | Fixes mechanical, behaviour-preserving |
| Publish safety | 1.00 | No duplicates, no unapproved writes, keys confirmed |
| Reasoning quality | 0.85 | Every finding and escalation explained |

min_score 8.0 — evaluators are held higher than generators; a wrong finding or a duplicate Sub-task is worse than a weak scenario.

## Reflection Checklist
- [ ] Every gate has findings or an explicit "no findings"
- [ ] Every fix has before/after; every escalation has a question_for_human
- [ ] created_subtasks count = successful create confirmations; skipped + failed + created = approved scenarios

## Reflection Process
1. Evaluate → 2. Check all items above → 3. Fix silently → 4. Deliver final only
