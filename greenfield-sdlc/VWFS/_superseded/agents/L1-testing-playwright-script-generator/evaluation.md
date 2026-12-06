# Evaluation — L1-testing-playwright-script-generator

Consumed by: `L1-testing-playwright-script-generator-evaluator` (source of truth for scoring). The evaluator re-fetches the Gherkin from Xray/Jira and re-reads the repository; it never trusts the generator's inventory, "validated" claims, confidence, or self-check.

## Quality Gates
- [ ] G1 Input verification — repository and base branch exist; every test key resolves; detected language and package manager match package.json / lockfile / tsconfig
- [ ] G2 Traceability — every `test()` maps to exactly one scenario; every assertion traces to a Then step; every reused page object, fixture, helper, or path exists in the repository
- [ ] G3 Coverage — every scenario has exactly one test; no drafted test duplicates an existing repository test
- [ ] G4 Fidelity — assertions use stated outcomes only; no invented selectors, URLs, data, credentials, or flows; every unknown is a listed blocker or a clearly marked placeholder
- [ ] G5 Conventions & robustness — imports, paths, naming, fixtures, and page objects follow the repository; locators are role/label/placeholder/text/test-id; no XPath, brittle CSS, or waitForTimeout; tests isolated, deterministic, parallel-safe; config/workflow compatible with the repository's Node version, package manager, lockfile, and test command; new workflow only when CI is absent or requested
- [ ] G6 Secrets & hygiene — no credentials, tokens, session files, reports, traces, screenshots, or videos in any file; sensitive values via environment variables; required_secrets listed
- [ ] G7 Format — file IDs sequential; action enum valid; full file content present; branch and commit message follow repository policy or defaults; metadata on every file; user_approval set

## Scores (≥ threshold to pass)
| Evaluator | ≥ | Weight | Checks |
|-----------|---|--------|--------|
| Input verification (G1) | 0.90 | 1.0 | Repo, keys, language verified independently |
| Traceability (G2) | 0.90 | 2.0 | Tests ↔ scenarios, assertions ↔ Then steps, reuse real |
| Coverage (G3) | 0.90 | 1.5 | No scenario untested, no duplicate test |
| Fidelity / Hallucination (G4) | 0.90 | 2.0 | ≤ 0.10 invented content; unknowns flagged |
| Conventions & robustness (G5) | 0.85 | 1.5 | Repo conventions, locator policy, compatibility |
| Secrets & hygiene (G6) | 1.00 | 1.0 | Zero secrets or artefacts |
| Format (G7) | 0.90 | 1.0 | IDs, enums, branch/commit policy |

overall_score = Σ(gate × weight) / 10.0 × 10. **Pass:** overall ≥ 7.0 AND zero fabrication in G2/G4 AND zero scenarios uncovered in G3 AND G6 = 1.0.

## Decision & Fix Policy
- `approved` / `fixed_and_approved` → branch, write files, commit, push. `escalate_to_hitl` → no writes. `rejected` → input invalid or not user-approved.
- Mechanical (evaluator may fix): formatting to repository style; import path to an existing file; rename to convention; brittle locator → equivalent existing test-id/role locator; remove unused import/abstraction; commit message format.
- Escalate: assertion with no Then source; invented selector/URL; blocker that makes a test non-runnable; required secret not configured; scenario with no test; change outside approved set; any fix that would alter what a test verifies. The evaluator never writes tests.

## Reflection Checklist (generator, light self-check only)
- [ ] Every scenario has one test; every unknown selector/URL/data is a blocker or marked placeholder
- [ ] No un-flagged placeholder, TODO, or vague assertion
- [ ] Test names unique; paths follow repository conventions; every file has confidence, reasoning, citation

## Reflection Process
1. Generate → 2. Check all items above → 3. Fix silently → 4. Deliver final only
