# {ProductName}-feature-cycle-plan

**{ProductName} · Delivery Planning** · Status: **{status_label}**
*The assignment of ranked features to the delivery cycles of the programme increment, and the options to complete the MVP*

## 1. Purpose and Scope

> **PURPOSE**
>
> This document sets out the proposed feature-to-cycle plan for the {ProductName} programme increment that builds the MVP. It shows **which feature is built in which cycle**, **how the cycles are loaded**, **which MVP features do not fit and why**, and **what it would take to fit them**.

> **KEY PLANNING ASSUMPTION**
>
> The plan uses configured parameters: {pi_cycles} cycles (`C-00` reserved for environment set-up) and a capacity of **{cycle_capacity_effort} effort points per cycle**.

### What this document covers

**In scope**
- Planning parameters and rules.
- Feature-to-cycle plan and cycle load.
- Split features.
- Features not planned, and why.
- Options to complete the MVP.

**Not attempted here**
- Re-ranking or re-scoring features.
- Story decomposition beyond Story A / Story B effort splits.
- Assigning individual engineers or roles.

> **READING THIS DOCUMENT**
>
> Section 2 summarises the plan · Section 3 sets out the planning parameters and rules · Section 4 gives the feature cycle plan and splits · Section 5 the cycle load · Section 6 the features not planned · Section 7 the options to complete the MVP · Section 8 the decisions required.

## Document Control and Contents
*Identity, ownership and approval of this document, and how it is organised*

| Attribute | Value |
|---|---|
| **Document ID** | {doc_id} · version 1.0 |
| **Document type** | Feature cycle plan |
| **Product** | {ProductName} |
| **Source Agent** | L0-planning-feature-cycle-mapper |
| **Workflow Execution ID** | {workflow_execution_id} |
| **Owner** | Release Train Engineer, {ProductName} |
| **Approver** | {approver} |
| **Status** | {status_label} |
| **Human Approval Comments** | {approval_comments} |
| **Change control** | Re-planned whenever backlog ranks, effort estimates, dependencies, or cycle capacities change |
| **Classification** | Internal |

### Approvals

| Role | Responsibility | Signature | Date |
|---|---|---|---|
| {approver} | Approver | {approval_signature} | {date} |
| Release Train Engineer | Owner; confirms increment and capacity parameters | | |
| Product Owner | Reviewer; confirms MVP scope and deferral options | | |
| Engineering Lead | Reviewer; confirms effort estimates and splits | | |

### Contents
1. Purpose and Scope
Document Control and Contents
2. Plan Summary
3. Planning Parameters and Rules
4. Feature Cycle Plan
5. Cycle Load
6. Features Not Planned
7. Options to Complete the MVP
8. Decisions Required

---

## 2. Plan Summary
*What fits in the increment, and what does not*

#### {n_assigned} of {n_ranked}
*MVP features planned*

#### {sum_effort} / {total_capacity}
*Effort points used ({load}% load)*

#### {n_unassigned}
*MVP features not planned*

### Key points
- **{n_assigned} features assigned** across cycles `C-01` to `C-{last_cycle}`.
- **{n_split} feature(s) split** into individual stories to fit cycle capacities.
[Add 1–3 concise bold-lead bullets covering unplanned features/gaps and overall capacity utilization. Every number stated must equal Sections 4–6.]

> **BOTTOM LINE**
>
> {executive_bottom_line_statement}

---

## 3. Planning Parameters and Rules
*How features are placed into cycles*

| Parameter | Value | Source |
|---|---|---|
| **Increment length** | {pi_cycles} cycles (`C-00` environment set-up, `C-01` to `C-{last_cycle}` delivery) | Input / Default |
| **Cycle length** | 5 working days | Default |
| **Cycle capacity** | {cycle_capacity_effort} effort points | Input / Default |
| **Scope of this increment** | {increment_scope_summary} | Product requirements release plan |

| Rule | Rule | How it is applied |
|---|---|---|
| **CP-01** | Rank order | Features are placed one at a time in backlog rank order. Rank is never changed to fill spare capacity. |
| **CP-02** | Earliest feasible cycle | Each feature goes into the earliest cycle that has room for it, after all its blockers are complete. |
| **CP-03** | Capacity | No cycle is planned above {cycle_capacity_effort} points. |
| **CP-04** | Splits | A feature larger than {cycle_capacity_effort} points (and ≤ 2× capacity) is split into exactly two stories; Story B is placed in the earliest cycle strictly after Story A with room and depends on Story A. |
| **CP-05** | Exclusions | A feature is left out if it is missing effort, is not ready, depends on a left-out/unknown feature, is larger than 2× capacity, or has no room left in the increment. |

---

## 4. Feature Cycle Plan
*Which feature is built in which cycle*

{summary_table}

### Split features

| Feature | Effort | Story A | Story B |
|---|---|---|---|
{split_features_rows}

---

## 5. Cycle Load
*How much of each cycle's capacity the plan uses*

| Cycle | Dates | Work | Effort / capacity | Load |
|---|---|---|---|---|
| **C-00** | To be set | Environment set-up (reserved) | 0 / {cycle_capacity_effort} | — |
{cycle_load_rows}
| **Total** | | | **{sum_effort} / {total_capacity}** | **{load}%** |

---

## 6. Features Not Planned
*Ranked features that are outside this increment, and why*

| Rank | Feature | Name | Effort | Status | Reason |
|---|---|---|---|---|---|
{unplanned_features_rows}

---

## 7. Options to Complete the MVP
*What it would take to fit any unplanned MVP features*

| Option | Change | Result | Trade-off |
|---|---|---|---|
| **A** | Extend increment by required cycles | Completes remaining backlog items | Adds duration to schedule |
| **B** | Defer non-critical features | Fits core MVP within existing bounds | Omits secondary scope from pilot |

---

## 8. Decisions Required
*What must be settled before increment commitment*

| Key | Decision | Owner | Needed by |
|---|---|---|---|
| **CD-01** | Confirm increment length, cycle length, and capacity | Release Train Engineer | Plan approval |
| **CD-02** | Choose an option to complete the MVP if features remain unassigned | Release Train Engineer, Product Owner | Plan approval |
[Add CD-03+ for missing effort estimates (`Job Size` pending), `mvp_scope_unknown`, or `epic_not_ready` exclusions when applicable.]

> **BOTTOM-LINE POSITION**
>
> {final_actionable_recommendation}
