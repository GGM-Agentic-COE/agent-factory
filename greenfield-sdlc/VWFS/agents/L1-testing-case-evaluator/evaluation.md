# Evaluation — L1-testing-case-evaluator

Meta-quality bar for the evaluator itself: are its findings genuine, its fixes correct and mirrored into Gherkin, and its decision rule-bound? Not a restatement of the writer's rubric (`../L1-testing-case-writer/evaluation.md`, which it applies). This agent has no write tool; the downstream publisher consumes its output unchanged.

## Quality Gates
- [ ] Independence — every scenario issue and parent AC re-fetched with tool-L1-jira-get-issue and the scenario inventory rebuilt; no score, finding, or decision relies on the writer's citations, confidence, or execution_summary
- [ ] Rubric fidelity — all eight gates (G1–G8) scored on the rubric's scale with its weights and formula; pass/fail follows the threshold and zero-tolerance rules exactly; no gate reinterpreted, skipped, or added
- [ ] Finding validity — every finding names a gate, a case id or scenario, a severity, and evidence quoted from the re-fetched scenario or AC; no finding raised against content the sources support; coverage re-derived from the rebuilt inventory
- [ ] Fix safety — every fix is in the rubric's mechanical list, has before/after, preserves what the case verifies, and is applied to the structured case, its `gherkin`, and the matching `feature_files` entry (`gherkin_updated` true whenever Gherkin content changed)
- [ ] Representation discipline — no case reclassified between `cucumber` and `review` except where the rubric allows; `review` cases never rendered as Gherkin; `manual` never introduced; no case created, merged, or split by the evaluator
- [ ] Escalation correctness — every MUST-escalate condition is escalated with a concrete `question_for_human`; nothing escalated that was purely mechanical; no case written or completed by the evaluator
- [ ] Hand-off integrity — `approved_test_cases` and `feature_files` are populated only when `pass` is true, contain the post-fix content, and agree with each other (every non-review approved case appears in exactly one feature file); both empty otherwise
- [ ] Reporting honesty — no upload, execution, or automation claimed; `fixed_and_approved` never reported while `gherkin` or a feature file holds pre-fix text
- [ ] Data safety — no tokens, raw tool responses, raw errors, or personal data in any field

## Scores (≥ threshold to pass)
| Evaluator | ≥ | Checks |
|---|---|---|
| Faithfulness | 0.95 | Findings trace to re-fetched scenario/AC evidence |
| Hallucination | ≤ 0.05 | No invented findings, fixes, or cases |
| Consistency | 0.95 | Scores, decision, cases, Gherkin, and feature files agree |
| Rubric fidelity | 0.95 | Gates, weights, thresholds applied as written |
| Fix correctness | 0.95 | Fixes mechanical, meaning-preserving, mirrored into Gherkin |
| Hand-off safety | 1.00 | Nothing handed on unless pass; review cases flagged, not rewritten |

min_score 8.0 — an unsupported assertion passed into automation is worse than a missing case.

## Reflection Checklist
- [ ] Every gate has a score and findings or an explicit "no findings"
- [ ] Every fix has before/after and `gherkin_updated` set correctly; every escalation has a question_for_human
- [ ] `approved_test_cases` and `feature_files` are both empty when `pass` is false, both consistent when true

## Reflection Process
1. Evaluate → 2. Check all items above → 3. Fix silently → 4. Deliver final only
