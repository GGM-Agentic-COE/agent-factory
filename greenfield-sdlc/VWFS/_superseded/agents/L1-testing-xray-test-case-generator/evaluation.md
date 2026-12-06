# Evaluation — L1-testing-xray-test-case-generator

Consumed by: `L1-testing-xray-test-case-generator-evaluator` (source of truth for scoring). The evaluator re-fetches every source issue (summary + description) from Jira and re-extracts scenarios itself; it never trusts the generator's extraction, citations, confidence, or self-check.

## Quality Gates
- [ ] G1 Input verification — every source key resolves; the evaluator's independently extracted scenario inventory (precondition + action + observable outcome) matches the generator's valid + incomplete sets
- [ ] G2 Traceability — every Given/When/Then/And step is supported by the cited Description; `source_phrase` is found verbatim; Summary used only for Feature naming
- [ ] G3 Coverage — every complete scenario has exactly one test; every "incomplete" claim is genuine (something really is missing); duplicates removed were real duplicates
- [ ] G4 Fidelity — outcomes and quoted messages match the Description exactly; no step adds, extends, weakens, or contradicts source behaviour; business intent preserved
- [ ] G5 Gherkin validity — Feature, Scenario, Given, When, Then present and in order; exactly one When; no empty step; And/But only where logical; unique Scenario names; plain Xray-compatible Gherkin (no tables/docstrings/tags unless in source)
- [ ] G6 Data safety — no real personal data, credentials, tokens, internal IDs, raw Jira content, or raw tool output in any field
- [ ] G7 Format — TC IDs sequential from TC-001; scenario_name follows `[Functionality] - [Condition] - [Expected Outcome]`; project_key set; metadata on every test

## Scores (≥ threshold to pass)
| Evaluator | ≥ | Weight | Checks |
|-----------|---|--------|--------|
| Input verification (G1) | 0.90 | 1.0 | Keys resolve, inventory rebuilt independently |
| Traceability (G2) | 0.90 | 2.0 | Every step traces to the Description |
| Coverage (G3) | 0.90 | 1.5 | No complete scenario untested, no false "incomplete" |
| Fidelity / Hallucination (G4) | 0.90 | 2.0 | ≤ 0.10 invented content |
| Gherkin validity (G5) | 1.00 | 1.5 | Structurally valid, Xray-compatible after fixes |
| Data safety (G6) | 1.00 | 1.0 | Zero PII, secrets, internal IDs |
| Format (G7) | 0.90 | 1.0 | IDs, names, required fields |

overall_score = Σ(gate × weight) / 10.0 × 10. **Pass:** overall ≥ 7.0 AND zero fabrication in G2/G4 AND zero complete scenarios uncovered in G3 AND G5 = 1.0 after fixes AND G6 = 1.0.

## Decision & Fix Policy
- `approved` / `fixed_and_approved` → publish to Xray. `escalate_to_hitl` → no Xray call. `rejected` → input invalid.
- Mechanical (evaluator may fix): TC renumbering; keyword casing/indentation; reorder a misplaced And; paraphrased message → exact quote; real-looking data → placeholder; remove exact duplicate.
- Escalate: step with no Description source; outcome contradicting the Description; complete scenario with no test; missing mandatory keyword not fillable from source; conflicting scenarios in one Description. The evaluator never writes tests and never uploads Gherkin that fails G5.

## Reflection Checklist (generator, light self-check only)
- [ ] Every valid scenario has one test; every incomplete scenario has a stated reason
- [ ] No placeholder, vague, or TODO text in any step
- [ ] TC IDs sequential; Scenario names unique; every test has confidence, reasoning, citation

## Reflection Process
1. Generate → 2. Check all items above → 3. Fix silently → 4. Deliver final only
