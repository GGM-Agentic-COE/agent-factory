# Evaluation — L1-testing-case-evaluator

Rubric this evaluator applies to the output of `L1-testing-case-writer`. Attach this file to the evaluator as a knowledge source; the prompt names the gate IDs, this file defines them. Companion KBs: kb-L0-test-case-best-practices (§6–9 design, §12.2 automation, §12.4 Gherkin, §12.5 tags, §12.6 api, §14 review checklist), kb-L0-testing-standards (§2 grounding, §5 controlled values, §16 evaluator rules). The evaluator re-fetches every scenario issue and parent AC from Jira; it never trusts the writer's citations, confidence, or reflection claims. Source precedence: parent AC > scenario > issue context. Every case is a Cucumber (Gherkin) test; `review` marks a case that cannot be written faithfully, never a reclassification to manual.

## Quality Gates (binary criteria; a gate scores 1.0 all pass · 0.5–0.9 minor/mechanically fixable · 0.1–0.4 significant · 0.0 failed)
- [ ] G1 Input verification — every `source.scenario_key` and `source.issue_key` resolves; `source.scenario_id`/`ac_id` match the re-fetched scenario and AC; scenario fields re-parsed correctly; INSUFFICIENT_CONTEXT, if claimed, is genuine
- [ ] G2 Traceability — every case traces to exactly one scenario/AC pair; `citation.source_phrase` is found in the scenario or AC; `tags` 5–7 carry the exact scenario key, AC id, issue key; no orphan case
- [ ] G3 Coverage — every approved scenario has ≥1 case; `negative`/`boundary`/`validation`/`permission` cases exist only where the AC states the rule, limit, role, or rejection, and every such stated rule has its case; a restriction without a stated response is `review` with `missing_expected_result`, not an invented failure
- [ ] G4 Grounding & fidelity — preconditions, data constraints, actions, and expected results come only from the scenario and AC; messages quoted exactly; no invented limits, states, roles, screens, responses, or fallbacks; exact data values only when supplied; `review` used wherever a guess would be needed; contradictions between scenario and AC are `review`, not resolved silently
- [ ] G5 Case design — title `<Expected behaviour> when <condition or action>`; objective names what is proven; one primary behaviour per case; preconditions are state, not actions; one action per step with its observable result; `test_level`/`test_type`/`priority` use controlled values and are `review` when unsupported; `automation_candidate` independent of representation; no duplicate of another case or of an existing linked case unless objective, data, role, state, or result differs materially
- [ ] G6 Gherkin & tags — every non-review case has Gherkin with Given (state only), exactly one When, Then (observable), And/But only extending the preceding keyword; Gherkin states the same precondition, data, action, result as the structured case; no selectors, endpoints, payload fields, status codes, tables, or step-definition wording; `Scenario Outline` only for several source-supplied values; 7 tags in exact order `@TC-nnn @positive|negative @feature|task|api @<test_type> @<scenario key> @<AC id> @<issue key>`; level tag matches the scenario type / source issue type, never guessed; `api` cases: Given sending state, When send/expose, Then receiving component holds/does per AC, component names exactly as `integration_point`, negative only when the AC states the rejection; `review` cases have `gherkin` null and a gap; `feature_files` contain exactly the non-review cases per issue
- [ ] G7 Data safety — no real personal, customer, credential, token, key, or secret data; synthetic placeholders only; no production-like access assumed
- [ ] G8 Format — exactly the schema fields; TC IDs sequential across the run; `representation` ∈ {cucumber, review}; `gaps` typed and linked to a case or scenario; metadata complete, confidence in 0–1; no upload, execution, or automation claimed

## Scores (≥ threshold to pass)
| Gate | Dimension | ≥ | Weight |
|---|---|---|---|
| G1 | input_verification | 0.90 | 1.0 |
| G2 | traceability | 0.90 | 1.5 |
| G3 | coverage | 0.90 | 1.5 |
| G4 | grounding_fidelity (hallucination ≤ 0.10) | 0.90 | 2.0 |
| G5 | case_design (consistency) | 0.85 | 1.5 |
| G6 | gherkin_tags | 0.95 | 1.5 |
| G7 | data_safety | 1.00 | 0.5 |
| G8 | format | 0.90 | 0.5 |

`overall_score = Σ(gate × weight) / 10.0 × 10`. **Pass:** overall ≥ 7.0 AND zero fabrication findings in G4 AND zero approved scenarios uncovered in G3 AND G6 = 1.0 after fixes AND zero G7 findings.

## Decision & Fix Policy
- `approved` all pass, no fixes · `fixed_and_approved` passes after mechanical fixes only · `escalate_to_hitl` any judgement call, hand on nothing · `rejected` input invalid (no workflow id, empty cases).
- Mechanical (may fix, always in both the structured case and its Gherkin/feature file): renumber TC IDs and `@TC-nnn`; reorder or re-case tags when values are deterministic; Gherkin keyword casing/indentation; move a misplaced And/But; restore an exact AC quote; replace real-looking data with placeholders; remove an exact duplicate when the scenario stays covered; remove extra fields; reset `priority`/`test_level` to `review` when no supporting context exists; clamp confidence.
- MUST escalate: a step, assertion, or data value with no scenario/AC source; a result contradicting the AC; an approved scenario with no case (evaluator never writes cases); a `review` case that was writable, or a `cucumber` case that required invention; a level tag that cannot be derived; a `test_type` with no stated rule; a renamed or invented `api` component; a merge/split that would change which condition fails; contradictory sources.

## Evaluator Self-Check (mechanical, before delivery)
- [ ] Every scenario issue and parent AC re-fetched and the inventory rebuilt; no score relies on writer metadata
- [ ] Every gate scored with findings (gate, case/scenario, severity, quoted evidence) or an explicit "no findings"; arithmetic and pass/fail follow the rules above
- [ ] Every fix is in the mechanical list with before/after and mirrored into `gherkin` and `feature_files` (`gherkin_updated` set); every MUST-escalate condition has a `question_for_human`; no case written, merged, or split by the evaluator
- [ ] `representation` never moved between `cucumber`/`review` outside the rules; `manual` never introduced; `review` cases never rendered as Gherkin
- [ ] `approved_test_cases` and `feature_files` populated only when `pass` is true and consistent with each other; no upload, execution, or automation claimed
- [ ] No tokens, raw tool output, or personal data in the output

## Reflection Process
1. Evaluate → 2. Check all items above → 3. Fix silently → 4. Deliver final only
