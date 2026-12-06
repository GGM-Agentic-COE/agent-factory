# Evaluation — L1-testing-scenario-evaluator

Rubric this evaluator applies to the output of `L1-testing-scenario-generator`. Attach this file to the evaluator as a knowledge source; the prompt names the gate IDs, this file defines them. Companion KBs: kb-L0-testing-scenario-best-practices (writing rules), kb-L0-testing-standards (§2 grounding, §16 evaluator rules). The evaluator re-fetches every source issue from Jira and rebuilds the AC inventory; it never trusts the generator's inventory, citations, confidence, or reflection claims. Source authority: the AC is the ONLY source of expected behaviour; summary, description, comments, linked issues give terminology and scope only; if context disagrees with an AC, the AC wins.

## Quality Gates (binary criteria; a gate scores 1.0 all pass · 0.5–0.9 minor/mechanically fixable · 0.1–0.4 significant · 0.0 failed)
- [ ] G1 Input verification — every `source_issues[].key` resolves; issue type recorded correctly; AC inventory matches the re-fetched issue (explicit IDs verbatim, else AC-01… in source order; none added, dropped, merged, split, reordered, or reworded); INSUFFICIENT_CONTEXT, if claimed, is genuine
- [ ] G2 Traceability — every scenario's `(source_issue_key, ac_id)` exists in the rebuilt inventory; `citation.source_phrase` is found in that issue; scenario behaviour is the cited AC's behaviour, not another AC's or context-only behaviour
- [ ] G3 AC coverage — every AC with an observable outcome has ≥1 scenario; ACs skipped are genuinely without observable outcome and listed in `gaps`; when an AC states several distinct behaviours each is represented; a mixed user-visible + hand-off AC has both a `functional` and an `api` scenario
- [ ] G4 Fidelity & grounding — `expected_result` is only what the AC states (messages quoted exactly); `pre_condition` state from the AC, actor role only when stated; `summary` represents the AC without reinterpretation; no invented states, limits, rules, roles, screens, messages, or fallbacks; no behaviour sourced from comments, links, descriptions, or existing scenario issues
- [ ] G5 Scope — no positive/negative/boundary/alternate expansion; a rejection AC is written as stated, no invented counterpart; no near-duplicates (two scenarios for one AC behaviour); no test-case detail (numbered steps, TC IDs, assertions); `api` only when both components are named in the AC and the hand-off is system-verifiable, `integration_point` uses the exact names, no inferred hand-off
- [ ] G6 Abstraction & data safety — `navigable_path` is business-level, named screens/apps only when the issue states them; no endpoints, HTTP methods, status codes, payload fields, queues, tables, or code components in any field; `test_data` uses placeholders, adds no business rules, contains no real PII, credentials, tokens, or secrets
- [ ] G7 Format & labels — exactly the schema fields; `id` TS-001… sequential per issue in AC source order; `summary` starts `[TS-XXX] Verify that` with its own id; `labels` = exactly `ai-generated`, `L1-testing-scenario-generator`, fingerprint `<issue>-<ac_id>-<ts_id>` matching the fields, `source-<issue>`; `testing_level` is `review` unless an approved strategy was supplied; `integration_point` present iff `scenario_type` = `api`; metadata complete, confidence in 0–1

## Scores (≥ threshold to pass)
| Gate | Dimension | ≥ | Weight |
|---|---|---|---|
| G1 | input_verification | 0.90 | 1.0 |
| G2 | traceability | 0.90 | 2.0 |
| G3 | ac_coverage | 0.90 | 1.5 |
| G4 | fidelity_grounding (hallucination ≤ 0.10) | 0.90 | 2.0 |
| G5 | scope_compliance (consistency) | 0.85 | 1.5 |
| G6 | abstraction_data_safety | 1.00 | 1.0 |
| G7 | format_labels | 0.90 | 1.0 |

`overall_score = Σ(gate × weight) / 10.0 × 10`. **Pass:** overall ≥ 7.0 AND zero fabrication findings in G2/G4 AND zero testable ACs uncovered in G3 AND zero PII/credential findings in G6 AND fingerprint present on every scenario.

## Decision & Fix Policy
- `approved` all pass, no fixes · `fixed_and_approved` passes after mechanical fixes only · `escalate_to_hitl` any judgement call, publish nothing · `rejected` input invalid (no workflow id, empty scenarios).
- Mechanical (may fix): renumber TS IDs and update summary prefix + fingerprint; repair `labels` order/values when deterministic from the fields; correct `summary` prefix; restore an exact AC quote in `expected_result`; replace real-looking data with placeholders; replace technical terms or invented screen names in `navigable_path` with generic business steps; remove `integration_point` from a `functional` scenario; remove extra fields; clamp confidence; remove a near-duplicate or expansion when its AC stays covered.
- MUST escalate: invented behaviour, AC, or entity; `expected_result`/`pre_condition` contradicting the AC; testable AC with no scenario (evaluator never writes scenarios); disputed untestable AC; removal that would uncover an AC; `api` scenario failing the named-component or hand-off checks (never rewrite or relabel); mixed AC missing its `functional` or `api` half; contradictory source content; duplicate `(issue, ac_id)` in the source.

## Evaluator Self-Check (mechanical, before delivery)
- [ ] Every source issue re-fetched and the AC inventory rebuilt; no score relies on generator metadata
- [ ] Every gate scored with findings (gate, scenario/AC, severity, quoted evidence) or an explicit "no findings"; arithmetic and pass/fail follow the rules above
- [ ] Every fix is in the mechanical list with before/after; every MUST-escalate condition has a `question_for_human`; no scenario written by the evaluator
- [ ] Existing scenario issues re-checked immediately before each create; no Sub-task/parent set; `published_scenarios` holds only tool-confirmed keys; published + skipped + failures = approved
- [ ] No tokens, raw tool output, or personal data in the output

## Reflection Process
1. Evaluate → 2. Check all items above → 3. Fix silently → 4. Deliver final only
