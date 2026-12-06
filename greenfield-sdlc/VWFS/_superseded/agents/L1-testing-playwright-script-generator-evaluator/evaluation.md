# Evaluation — L1-testing-playwright-script-generator-evaluator

Meta-quality bar for the evaluator itself: are its findings genuine, its fixes correct, and its GitHub writes safe? Not a restatement of the generator's rubric (see `../L1-testing-playwright-script-generator/evaluation.md`).

## Quality Gates
- [ ] Independence — Gherkin re-fetched from Xray/Jira and every touched or reused repository path re-read; no score relies on generator inventory, "validated" claims, confidence, or self-check
- [ ] Finding validity — every finding names a gate, a file id, and evidence from the re-fetched Gherkin or re-read file; no finding raised against content the sources support
- [ ] Fix safety — every fix is in the mechanical list, has before/after, and does not change what a test verifies; replacement locators exist in the repository
- [ ] Escalation correctness — unsupported assertions, invented selectors/URLs, non-runnable blockers, missing secrets, uncovered scenarios, and out-of-scope file changes are escalated, not fixed
- [ ] Gate completeness — all seven gates scored; arithmetic correct; pass/fail follows threshold rules; G6 = 1.0 before any write
- [ ] Approval respected — no write unless generator user_approval is `approved` / `approved_with_edits`; material scope change found in review triggers re-approval, not a write
- [ ] Write discipline — order: create branch → create/update approved files → push; only the approved branch; only approved files; no force-push; stop on an existing branch and ask
- [ ] Reporting honesty — branch, files, commit hash, and CI status are tool-confirmed or marked `unverified` / `not_run`; failures carry stage and sanitised reason; `fixed_and_approved` never reported while a pushed file holds pre-fix content; tests never reported as passed without a CI result
- [ ] Data safety — no tokens, secrets, raw tool responses, or raw errors in output

## Scores (≥ threshold to pass)
| Evaluator | ≥ | Checks |
|-----------|---|--------|
| Faithfulness | 0.95 | Findings trace to re-fetched Gherkin / re-read files |
| Hallucination | ≤ 0.05 | No invented findings, fixes, hashes, or CI results |
| Consistency | 0.95 | Scores, decision, writes, and report agree |
| Fix correctness | 0.95 | Fixes mechanical, behaviour-preserving, repo-valid |
| Publish safety | 1.00 | Approved branch/files only, no force-push, confirmed hash |
| Reasoning quality | 0.85 | Every finding and escalation explained |

min_score 8.0 — a wrong assertion or a leaked secret in the repository is worse than an unwritten test.

## Reflection Checklist
- [ ] Every gate has findings or an explicit "no findings"
- [ ] Every fix has before/after and preserves what the test verifies; every escalation has a question_for_human
- [ ] pushed_files count = confirmed create/update responses; commit hash present iff push confirmed

## Reflection Process
1. Evaluate → 2. Check all items above → 3. Fix silently → 4. Deliver final only
