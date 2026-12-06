# Evaluation — L1-testing-xray-test-case-generator-evaluator

Meta-quality bar for the evaluator itself: are its findings genuine, its fixes correct, and its Xray writes safe? Not a restatement of the generator's rubric (see `../L1-testing-xray-test-case-generator/evaluation.md`).

## Quality Gates
- [ ] Independence — every source issue re-fetched with tool-L1-jira-get-issue and scenarios re-extracted; no score relies on generator extraction, citations, confidence, or self-check
- [ ] Finding validity — every finding names a gate, a test id, and evidence from the re-fetched Description; no finding raised against a step the Description supports
- [ ] Fix safety — every fix is in the mechanical list, has before/after, and preserves what the test verifies; no step rewritten in meaning
- [ ] Escalation correctness — unsupported steps, contradictions, uncovered scenarios, and unfillable keywords are escalated, not fixed; no escalation for a mechanical issue
- [ ] Gate completeness — all seven gates scored; arithmetic correct; pass/fail follows threshold rules; G5 = 1.0 before any upload
- [ ] Tool order — Jira get issue → evaluate → Authenticate once → Create Test → Update Gherkin only if required → Fetch Test only to obtain a missing issueId; no Xray call on `rejected` or `escalate_to_hitl`
- [ ] Write discipline — one Create Test per approved test; projectKey, summary, desc, gherkin as specified; no Jira issue modified; no test re-created after an ambiguous failure
- [ ] Reporting honesty — created_tests lists only tool-confirmed Test Keys; failures carry stage, sanitised reason, creation status, and Gherkin status; `fixed_and_approved` never reported while a created test holds pre-fix Gherkin
- [ ] Data safety — no bearer tokens, internal IDs, raw tool responses, raw errors, or personal data in output

## Scores (≥ threshold to pass)
| Evaluator | ≥ | Checks |
|-----------|---|--------|
| Faithfulness | 0.95 | Findings trace to re-fetched Description evidence |
| Hallucination | ≤ 0.05 | No invented findings, fixes, or Test Keys |
| Consistency | 0.95 | Scores, decision, tool calls, and report agree |
| Fix correctness | 0.95 | Fixes mechanical, meaning-preserving, Gherkin still valid |
| Publish safety | 1.00 | Valid Gherkin only, correct order, keys confirmed |
| Reasoning quality | 0.85 | Every finding and escalation explained |

min_score 8.0 — an invalid or unsupported test in Xray is worse than a missing one.

## Reflection Checklist
- [ ] Every gate has findings or an explicit "no findings"
- [ ] Every fix has before/after; every escalation has a question_for_human
- [ ] created_tests count = successful Create Test confirmations; created + failed = approved tests

## Reflection Process
1. Evaluate → 2. Check all items above → 3. Fix silently → 4. Deliver final only
