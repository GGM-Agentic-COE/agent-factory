# {product_name}-prioritised-backlog

**{product_name} · Product Management** · Status: **{status_label}**
*The ranked feature backlog for {product_name}, scored by {scoring_method_full} and ordered to respect release and dependency*

## 1. Purpose and Scope

> **PURPOSE**
>
> This document sets out the ranked feature backlog for {product_name}. It explains how each feature was scored, why it sits where it does, which product requirements each feature delivers, and which MVP requirements the backlog does not yet cover. The Product Owner and the Release Train Engineer confirm the ranking before cycle planning begins.

> **KEY PRIORITISATION ASSUMPTION**
>
> Features are ranked by {scoring_method_full} ({scoring_method}), but three rules come before the score: MVP features rank ahead of rollout features, a feature never ranks above a feature that blocks it, and a feature that unblocks three or more others is raised. The value and size inputs are planning estimates that the Product Owner must confirm. {coverage_disclaimer_sentence}

### What this document covers

**In scope**
- Prioritisation method and rules.
- Prioritised roadmap of {n_ranked} features, with dependencies.
- Dependencies and rank adjustments.
- Coverage against the product requirements.
- Decisions needed before cycle planning.

**Not attempted here**
- Cycle assignment, held in the feature cycle plan.
- Story decomposition and acceptance criteria.
- Sizing of features not yet in the backlog.
- Duplicate checks against adjacent backlogs.

> **READING THIS DOCUMENT**
>
> Section 2 summarises the backlog · Section 3 sets out the prioritisation method · Section 4 gives the prioritised roadmap · Section 5 the dependencies and rank adjustments · Section 6 the coverage against the product requirements · Section 7 the decisions required. Features are keyed {feature_prefix}-; product requirements FR-.

## Document Control and Contents
*Identity, ownership and approval of this document, and how it is organised*

| Attribute | Value |
|---|---|
| **Document ID** | {doc_id} · version 1.0 |
| **Document type** | Prioritised backlog |
| **Product** | {product_name} |
| **Source Agent** | L0-planning-backlog-prioritizer |
| **Workflow Execution ID** | {workflow_execution_id} |
| **Owner** | Product Owner, {product_name} |
| **Approver** | {approver} |
| **Status** | {status_label} |
| **Human Approval Comments** | {approval_comments} |
| **Change control** | Re-ranked whenever a feature is added, re-scored or re-sized, or a dependency changes |
| **Classification** | Internal |

### Approvals

| Role | Responsibility | Signature | Date |
|---|---|---|---|
| {approver} | Approver | {approval_signature} | {date} |
| Product Owner | Owner; confirms value inputs | | |
| Release Train Engineer | Reviewer; confirms sequencing | | |
| Engineering Lead | Reviewer; confirms job sizes and dependencies | | |

### How to read the tags
> **MVP** delivers a minimum viable product requirement. **Rollout** delivers a rollout release requirement. **Untraced** not traced to any product requirement. **Gap** an MVP requirement with no feature.

### Contents
1. Purpose and Scope
Document Control and Contents
2. Backlog Summary
3. Prioritisation Method
4. Prioritised Roadmap
5. Dependencies and Rank Adjustments
6. Coverage Against the Product Requirements
7. Decisions Required

---

## 2. Backlog Summary
*The shape of the backlog, and what stands out*

#### {n_ranked}
*Features ranked — {n_mvp} MVP, {n_rollout} rollout*

#### {n_adjusted}
*Rank adjustments — {n_raised} raised for unblocking, {n_held} held behind their blockers*

#### {n_uncovered_mvp}
*MVP requirements uncovered — Plus {n_partial_mvp} only partly covered*

#### {n_untraced}
*Feature(s) untraced — {untraced_summary_line}*

### Key points
[3–5 bold-lead bullets highlighting top-ranked features raised by unblocking, highest standalone score feature, notable low-ranking features needing confirmation, and overall MVP coverage status. Every number stated must equal the Section 4/5/6 values.]

> **BOTTOM LINE**
>
> {executive_bottom_line_statement}

---

## 3. Prioritisation Method
*How features are scored and ordered*

> **SCORE**
>
> {scoring_formula_definition} [WSJF: "WSJF = (Business Value + Time Criticality + Risk Reduction or Opportunity Enablement) ÷ Job Size. The three value components together are the cost of delay, each estimated on a relative scale up to 20. Job size is in story points on a modified Fibonacci scale." COD: "COD = Business Value + Time Criticality + Risk Reduction or Opportunity Enablement, each estimated on a relative modified Fibonacci scale up to 20. Job size is not used because it is pending." RICE: "RICE = (Reach × Impact × Confidence%) ÷ Effort."]

| Rule | Rule | How it is applied |
|---|---|---|
| **PR-01** | Release first | Every MVP feature ranks ahead of every rollout feature, as set out in the product requirements. |
| **PR-02** | Blockers first | A feature is ranked only after every feature that blocks it. No exception is made without a recorded trade-off. |
| **PR-03** | Raise unblockers | Among features whose blockers are ranked, any that unblocks three or more features (directly or through others) is ranked first. |
| **PR-04** | Then by score | Otherwise the highest {scoring_method} ranks next. Ties go to the feature that unblocks more, then to the lower key. |
| **PR-05** | No guessed inputs | A feature without value or size inputs is reported as a gap and not ranked. |

### Scoring Parameters

| Parameter | Value |
|---|---|
| **Scoring Method** | {scoring_method} |
| **Score Status** | {score_status_summary} [e.g. "proposed (12 of 12 features)"] |
| **Dependency Source** | {dependency_source} [e.g. "Jira Dependencies sections (AS-2057 children); {product_name}-impact-assessment (Confluence) used as advisory cross-check only"] |

---

## 4. Prioritised Roadmap
*The {n_ranked} features in priority order*

| Rank | Feature | Epic | Name | Release | Is_MVP | Score | Value | Effort | Unblocks | Confidence | Requirements | Dependencies | Rationale |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| {rank} | {feature_id} ({issue_id}) | {epic_issue_id} — {epic_title} | {feature_name} | {MVP/Rollout/Untraced} | {Yes/No} | {priority_score} | {value_score} | {effort_estimate or N/A} | {unblocked_count} | {confidence or N/A} | {requirement_ids} | {blocked_by_ids_or_None} | {full_rationale_with_rule_and_score_citations} |

Dependencies lists the features that must be complete before this one can start. {roadmap_footnote}

---

## 5. Dependencies and Rank Adjustments
*How dependencies move features away from their raw score order*

```mermaid
flowchart LR
[Generate node lines per ranked feature: f{num}["<b>#{rank} · {feature_id}</b><br/>{short_name}<br/><span style='font-size:11px'>{scoring_method} {priority_score}</span>"]]
[Generate directed edges from blocker to dependent: f{blocker_num} --> f{dependent_num}]
[Apply classDef styling: mvp (blue #1f6fb2), mvpq (dashed #1f6fb2), roll (green #2f7d5b)]
```

FIGURE 1 · Feature dependencies, labelled with final rank. Blue: MVP. Green: rollout. Dashed: untraced. Arrows run from blocker to dependent.

| Feature | By score alone | Final rank | Why |
|---|---|---|---|
| {feature_id} | {raw_score_rank} | {final_rank} | {Raised/Held/No adjustment}: {reason_and_rule_code} |

{cascading_shift_summary_paragraph} [Also list here: out-of-scope blockers, features blocked by unranked gaps, and each "IA-suggested dependency not in Jira" note.]

---

## 6. Coverage Against the Product Requirements
*Which MVP requirements the backlog delivers, and which it does not yet*

> **COVERAGE POSITION**
>
> The {n_ranked} features deliver {n_covered_full} of the {n_total_mvp} MVP requirements in full and {n_partial_mvp} in part. {n_uncovered_mvp} MVP requirements have no feature. {coverage_action_note} [State the reference list source, e.g. "Reference list: {product_name}-impact-assessment (Confluence AAVAKB) per-FR mapping (28 FRs)".]

### MVP requirements with no feature (Gaps & Unscored Inputs)

| Area / Feature | Requirements / Issue | Consequence / Open Question | Owner |
|---|---|---|---|
| {area_or_feature_id} | {missing_FR_ids_or_gap_issue} | {consequence_or_open_question} | {Product Lead / Product Owner / Engineering Lead / None} |

### Partial coverage and traceability issues

| Item | Status | Note |
|---|---|---|
| {FR_or_feature_id} | {Partly covered / Untraced / Rollout / Malformed ID / Not in reference list} | {coverage_or_traceability_note} |

---

## 7. Decisions Required
*What must be settled before cycle planning is committed*

| Key | Decision | Owner | Needed by |
|---|---|---|---|
| BD-01 | {decision_description} | {owner_role} | {milestone} |

> **BOTTOM-LINE POSITION**
>
> {final_actionable_recommendation}

| Question | Answer |
|---|---|
| What is built first? | {answer_first_built} |
| Why is the highest-scoring feature ranked lower? | {answer_score_vs_unblockers} |
| Is anything in the backlog not needed? | {answer_untraced_features} |
| Is the MVP fully in the backlog? | {answer_mvp_completeness} |
