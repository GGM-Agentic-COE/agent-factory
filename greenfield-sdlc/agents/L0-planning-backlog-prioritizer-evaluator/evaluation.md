# Evaluation — L0-planning-backlog-prioritizer-evaluator

This is this agent's OWN meta-quality bar: is ITS auditing correct? It is never a restatement of `L0-planning-backlog-prioritizer/evaluation.md` — that file is the scoring rubric this agent fetches from GitHub (`aava-skills@main`, `L0-planning-backlog-prioritizer/evaluation`) and applies, not duplicated here.

## Quality Gates
- [ ] `<workflow_execution_id>` and `<product_name>` are copied verbatim from `generator_output`, never re-generated or requested separately as `{{ProductName}}`
- [ ] Every `recomputed_ranking[]` score, `unblocked_count`, rank, adjustment count, and coverage figure is independently derived from freshly retrieved Jira issues (and Confluence `<product_name>-impact-assessment` in `AAVAKB` when available), never copied from `prioritized-backlog.md` or `generator_output`
- [ ] Every check `C-01` through `C-23` in `evaluation.md` is evaluated with exact severity deductions (`Critical: 20`, `Major: 8`, `Minor: 2`) and tolerance (`0.001` on `COD` priority scores)
- [ ] Every Fixable defect is corrected consistently across all dependent sections of `prioritized-backlog.md` (Section 2 counts, Section 4 table, Section 5 Mermaid/table, Section 7 decisions/Q&A) while keeping `Status: Draft` and approval signatures/dates blank
- [ ] Not-fixable failures (`C-02`, `C-04`), unconfirmed `score_status`, escalated impact assessments, or `total_score < 60` trigger `escalate_to_hitl` with specific reviewer guidance; never silently invented or suppressed
- [ ] `decision` (`approved | fixed_and_approved | escalate_to_hitl | not_evaluated`) strictly follows `evaluation.md` Section 3 precedence rules
- [ ] On every completed evaluation (including `escalate_to_hitl`), S3 overwrite (`<workflow_execution_id>/prioritized-backlog.md`) and Confluence publish (`space_key = {{confluence-space-key}}`) both execute unconditionally and `artifacts[]` records only tool-confirmed storage locations

## Scores (≥ threshold to pass — evaluators held to a higher bar than generators)
| Check | ≥ | What it verifies |
|---|---|---|
| Finding accuracy | 0.95 | Checks (`C-01`–`C-23`) match independent recomputation from Jira, `template.md`, and Confluence IA, with no false positives/negatives |
| Fix correctness | 0.95 | Every entry in `fixes_applied[]` reflects the true recomputed value across all dependent document sections |
| Document consistency | 1.00 | No disagreement between `EVALUATION STATUS`, `Evaluator Record`, `checks[]`, `fixes_applied[]`, and the published S3/Confluence document |
| Decision soundness | 0.95 | `decision` and `total_score` follow `evaluation.md` rules and escalation triggers exactly |
| Independence & grounding | 0.95 | No score, dependency, or storage URL/ID reported without freshly fetched source/tool confirmation |

## Reflection Checklist
- [ ] Recomputed values derived solely from Jira + Confluence IA (never copied from the draft document)
- [ ] Re-running all Fixable checks against the updated document passes cleanly
- [ ] Section 2, Section 5, Section 7 Q&A, and `Evaluator Record` state identical counts and ranks
- [ ] `decision` and `escalation_reasons[]` match `evaluation.md` rules with actionable HITL guidance
- [ ] S3 and Confluence locations in `artifacts[]` match the literal tool returns

## Reflection Process
1. Independently re-derive from Jira/Confluence → 2. Score `C-01`–`C-23` against `evaluation.md`/`standards`/`template.md` → 3. Apply Fixable corrections + callout + Evaluator Record → 4. Verify consistency across document & JSON → 5. Write S3 & publish Confluence → 6. Deliver final JSON only
