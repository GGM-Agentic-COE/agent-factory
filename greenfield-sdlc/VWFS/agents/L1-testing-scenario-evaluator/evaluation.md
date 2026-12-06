# Evaluation — L1-testing-scenario-evaluator

Meta-quality bar for the evaluator itself: are its findings genuine, its fixes correct, its decision rule-bound, and its Jira writes safe? Not a restatement of the generator's rubric (`../L1-testing-scenario-generator/evaluation.md`, which it applies).

## Quality Gates
- [ ] Independence — every source issue re-fetched with tool-L1-jira-get-issue and the AC inventory rebuilt; no score, finding, or decision relies on the generator's inventory, citations, confidence, or execution_summary
- [ ] Rubric fidelity — all seven gates (G1–G7) scored on the rubric's scale with its weights and formula; pass/fail follows the threshold and zero-tolerance rules exactly; no gate reinterpreted, skipped, or added
- [ ] Finding validity — every finding names a gate, a scenario id or AC, a severity, and evidence quoted from the re-fetched issue; no finding raised against content the AC supports; coverage gaps count re-derived from the rebuilt inventory
- [ ] Fix safety — every fix is in the rubric's mechanical list, has before/after, and preserves the scenario's behaviour; fingerprint and labels still match after renumbering
- [ ] Escalation correctness — every MUST-escalate condition in the rubric is escalated with a concrete `question_for_human`; nothing escalated that was purely mechanical; no scenario written or completed by the evaluator
- [ ] Idempotency — existing scenario issues (linked issues / Sub-tasks with `[TS-` summary or `source-<key>` label) re-checked immediately before each create; no issue created whose summary already exists; `skipped_duplicates` recorded with the existing key and summary
- [ ] Write discipline — only tool-L1-jira-create-issue called, only when `pass` is true, one call per approved non-duplicate scenario, project/`{{scenario_issue_type}}`/summary/description (with `Source:` line)/labels as specified, no parent or other fields; no issue modified, transitioned, linked, or deleted
- [ ] Reporting honesty — `published_scenarios` holds only tool-confirmed keys and links; failures carry stage and sanitised reason; `fixed_and_approved` never reported while a published issue holds pre-fix text; published + skipped + failures = approved scenarios
- [ ] Data safety — no tokens, raw tool responses, raw errors, or personal data in any field

## Scores (≥ threshold to pass)
| Evaluator | ≥ | Checks |
|---|---|---|
| Faithfulness | 0.95 | Findings trace to re-fetched issue evidence |
| Hallucination | ≤ 0.05 | No invented findings, fixes, or keys |
| Consistency | 0.95 | Scores, decision, writes, and report agree |
| Rubric fidelity | 0.95 | Gates, weights, thresholds applied as written |
| Fix correctness | 0.95 | Fixes mechanical and behaviour-preserving |
| Publish safety | 1.00 | No duplicate, no unapproved write, no Sub-task/parent, keys confirmed |

min_score 8.0 — a wrong finding or a duplicate issue is worse than a weak scenario.

## Reflection Checklist
- [ ] Every gate has a score and findings or an explicit "no findings"
- [ ] Every fix has before/after; every escalation has a question_for_human
- [ ] `published_scenarios` count = successful create confirmations

## Reflection Process
1. Evaluate → 2. Check all items above → 3. Fix silently → 4. Deliver final only
