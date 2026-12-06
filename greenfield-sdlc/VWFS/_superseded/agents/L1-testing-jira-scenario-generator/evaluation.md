# Evaluation — L1-testing-jira-scenario-generator

Consumed by: `L1-testing-jira-scenario-generator-evaluator` (source of truth for scoring). The evaluator re-fetches the Story from Jira and re-derives every result; it never trusts the generator's AC inventory, citations, confidence, or self-check.

## Quality Gates
- [ ] G1 Input verification — Story key resolves, issue type is Story (or user explicitly approved another type), AC inventory matches the re-fetched Story (IDs verbatim, else AC-01… in source order; none merged, split, or reworded)
- [ ] G2 Traceability — every scenario's `ac_ids` exist in the inventory and its `source_phrase` is found in the Story
- [ ] G3 AC coverage — every AC with an observable outcome has ≥1 scenario; ACs skipped are genuinely untestable and listed under open_questions
- [ ] G4 Fidelity — expected_result, preconditions, and quoted messages match the Story exactly; nothing invented, extended, weakened, or contradicted; comments/linked issues used for wording only
- [ ] G5 Scope & quality — one behaviour per scenario; no vague wording; no near-duplicates within the set or against existing Sub-tasks; typed scenarios ([Negative], [Boundary], [Security]…) have explicit Story evidence
- [ ] G6 Data safety — no real personal data, credentials, or tokens in any field; placeholders used
- [ ] G7 Format — TS IDs sequential from TS-001; title `[Type] …`; status enum valid; metadata (confidence, reasoning, citation) on every scenario; user_approval set

## Scores (≥ threshold to pass)
| Evaluator | ≥ | Weight | Checks |
|-----------|---|--------|--------|
| Input verification (G1) | 0.90 | 1.0 | Story authentic, AC inventory rebuilt independently |
| Traceability (G2) | 0.90 | 2.0 | Every scenario traces to a real AC and phrase |
| AC coverage (G3) | 0.90 | 1.5 | No testable AC uncovered |
| Fidelity / Hallucination (G4) | 0.90 | 2.0 | ≤ 0.10 invented content |
| Scope & quality / Consistency (G5) | 0.85 | 1.5 | One behaviour, no duplicates, no contradictions |
| Data safety (G6) | 1.00 | 1.0 | Zero PII or secrets |
| Format (G7) | 0.90 | 1.0 | IDs, enums, required fields |

overall_score = Σ(gate × weight) / 10.0 × 10. **Pass:** overall ≥ 7.0 AND zero fabrication in G2/G4 AND zero testable AC uncovered in G3 AND G6 = 1.0.

## Decision & Fix Policy
- `approved` — all gates pass, no fixes. `fixed_and_approved` — passes after mechanical fixes only. `escalate_to_hitl` — any judgement call; publish nothing. `rejected` — input invalid (no workflow id, failed status, no approval).
- Mechanical (evaluator may fix): TS renumbering; title prefix casing; paraphrased message → exact quote; real-looking data → placeholder; remove near-duplicate when AC stays covered; drop extra fields; clamp confidence.
- Escalate: invented behaviour or AC; contradiction with Story; testable AC with no scenario; removal would uncover an AC; Story self-contradictory. The evaluator never writes scenarios.

## Reflection Checklist (generator, light self-check only)
- [ ] Every AC has ≥1 scenario or an open question
- [ ] No placeholder, vague, or TODO text in any scenario
- [ ] TS IDs sequential, no duplicates; every scenario has confidence, reasoning, citation

## Reflection Process
1. Generate → 2. Check all items above → 3. Fix silently → 4. Deliver final only
