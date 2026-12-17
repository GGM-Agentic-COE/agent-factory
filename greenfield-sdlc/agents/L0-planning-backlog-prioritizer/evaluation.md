# L0-planning-backlog-prioritizer — Evaluation Rubric

Used by `L0-planning-backlog-prioritizer-evaluator` to score `prioritized-backlog.md`.
All checks are run against the evaluator's **independent recomputation** from Jira (and `<ProductName>-impact-assessment` from Confluence space `AAVAKB` when available), never against the generator's own JSON.

## 1. Severity and scoring

| Severity | Points deducted per failed check | Meaning |
|---|---|---|
| **Critical** | 20 | Ranking or inputs cannot be trusted |
| **Major** | 8 | A visible figure or rule is wrong |
| **Minor** | 2 | Presentation or metadata defect |

`total_score = max(0, 100 − sum of deductions)`. A check that was **fixed** by the evaluator still deducts its points (the score reflects the generator's output). A check marked `n/a` deducts nothing.

## 2. Checks

### A. Inputs and grounding

| ID | Check | Severity | Fixable? | Pass condition |
|---|---|---|---|---|
| C-01 | Feature completeness | Critical | Yes | Every in-scope Jira feature appears exactly once: in Section 4 (ranked) or Section 6 gaps (unranked). No feature outside the scope appears. |
| C-02 | No invented scoring inputs (PR-05) | Critical | **No → escalate** | Every BV/TC/RR/Job Size (or RICE input) shown matches a numeric value in the Jira value-scoring block. A value shown where the source has none, or where the source is non-numeric (e.g. `pending-delivery-scorer`), fails. |
| C-03 | Correct gap handling (PR-05) | Critical | Yes | Every feature missing a required input for the declared method is a gap and unranked; no feature with complete inputs is wrongly gapped. |
| C-04 | No invented dependencies | Critical | **No → escalate** | Every edge in Section 4 Dependencies and the Mermaid diagram exists in a Jira `Dependencies` section. Edges inferred from shared Epic/labels/pillar or taken from the impact assessment fail. |
| C-05 | Requirement IDs verbatim | Major | Yes | Requirement IDs per feature equal the valid `FR-\d{3}` bullets in Jira. Malformed IDs (e.g. `FR-[REDACTED...]`) are reported as traceability issues, not repaired. |
| C-06 | Release tag and Is_MVP | Major | Yes | Each feature's Release/Is_MVP follows the precedence rule (explicit MVP → explicit Rollout → non-empty Mvp rationale → Untraced → Rollout + decision). |
| C-07 | Coverage figures | Major | Yes | Section 2 and Section 6 coverage counts match the recomputation against the impact assessment per-FR list; or are `[TO BE CONFIRMED]` with a stated reason when no impact assessment is available. `n/a` only if neither applies. |

### B. Computation and ranking

| ID | Check | Severity | Fixable? | Pass condition |
|---|---|---|---|---|
| C-08 | Score arithmetic | Critical | Yes | Every Score, Value and Effort equals the recomputation for the declared method (tolerance 0.001). Confidence is `N/A` for WSJF/COD. |
| C-09 | Declared method consistent | Major | Yes | Title, Section 1 assumption, Section 3 SCORE callout and Scoring Parameters all name the same method; COD runs include the "job sizes are pending" disclaimer. |
| C-10 | Unblocked counts | Major | Yes | `Unblocks` per feature equals the direct + transitive in-scope reachable count. |
| C-11 | Dependency order (PR-02) | Critical | Yes | No feature ranks above an in-scope eligible blocker, unless a trade-off is recorded in its rationale and Section 5. |
| C-12 | Release order (PR-01) | Critical | Yes | No Rollout/Untraced feature ranks above an MVP feature, except a recorded blocker trade-off. |
| C-13 | Exact final order (PR-03, PR-04) | Critical | Yes | Final ranks equal the deterministic algorithm (Available set → MVP filter → unblocks ≥ 3 filter → score → unblocks → lower feature_id numerically). |
| C-14 | Adjustment accounting | Major | Yes | "By score alone" equals raw score rank; Raised/Held/No adjustment labels match; `n_adjusted = n_raised + n_held` and the same numbers appear in Section 2. |
| C-15 | Rationale rule citations | Minor | Yes | Each Section 4 rationale cites the rule(s) that actually placed the feature and quotes the correct inputs. |

### C. Document consistency

| ID | Check | Severity | Fixable? | Pass condition |
|---|---|---|---|---|
| C-16 | Internal consistency | Major | Yes | Key points, Bottom line and Q&A do not contradict Sections 4–6 (e.g. "despite not having the highest score" when it does; "0 gaps" when gaps exist). |
| C-17 | Mermaid matches tables | Major | Yes | One node per ranked feature with correct rank, id and score; edges equal the Jira edges among ranked features (blocker → dependent); labels in double quotes; classes match Release. |
| C-18 | Required decisions present | Major | Yes | Section 7 contains a decision for each applicable trigger: proposed scores, COD/job sizes pending, non-differentiating component, out-of-scope blockers, IA-suggested dependencies, unconfirmed release tags, malformed IDs. |
| C-19 | IA used only as advisory | Major | Yes | Impact-assessment component edges appear only as notes/decisions; blast radius is not used as a score or job size. `n/a` if no impact assessment. |
| C-20 | Template structure | Minor | Yes | All 7 sections, Document Control, Approvals, tag legend, Contents and Q&A present in `template.md` order with template columns. |
| C-21 | Metadata | Minor | Yes | Source Agent = `L0-planning-backlog-prioritizer`; Workflow Execution ID is the run's valid `wf-<uuid>`; Status = `Draft`; missing optional fields = `[TO BE CONFIRMED]`. |
| C-22 | No fabricated approvals | Critical | Yes | Approval signature, date and human comments are blank. (Fix: blank them; record in the Evaluator Record.) |
| C-23 | No leftover placeholders | Minor | Yes | No `{field}` or `[template instruction]` text remains where inputs were sufficient. |

## 3. Decision rules

Apply in order; the first match wins.

1. **`escalate_to_hitl`** if any of:
   - C-02 or C-04 fails (invented inputs or dependencies).
   - The document must be regenerated (C-01 or C-20 so broken that fixing would rewrite most sections).
   - Any ranked feature has value-scoring `Status` ≠ `confirmed` (proposed scores need Product Owner sign-off).
   - The impact assessment was used for coverage and its own status is `escalate_to_hitl` or not approved.
   - `total_score < 60` after fixes.
2. **`fixed_and_approved`** if at least one check failed, every failure was Fixable and fixed, and none of the triggers above apply.
3. **`approved`** if no check failed and none of the triggers above apply.

Every decision is published to Confluence. `escalate_to_hitl` means a human reviews the published page; it does not block publishing.

## 4. Reviewer guidance for HITL

When escalated, the Evaluator Record must say exactly what the reviewer decides, e.g.:
- "Confirm proposed value scores for AS-2058…AS-2069 and change `Status: proposed` to `confirmed` in Jira; then re-run."
- "Supply job sizes (replace `pending-delivery-scorer`) to re-rank with WSJF."
- "Confirm whether the IA-suggested dependency F-01.x → F-01.y should be added to Jira."
- "Impact assessment is itself escalated (FL-01); coverage figures are provisional."
