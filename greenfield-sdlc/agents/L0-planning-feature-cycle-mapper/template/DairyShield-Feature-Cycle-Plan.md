# DairyShield Feature Cycle Plan

**DairyShield · Delivery Planning** · Status: **For review**

*The assignment of ranked MVP features to the delivery cycles of the programme increment, and the options to complete the MVP*

## 1. Purpose and Scope

> **PURPOSE**
>
> This document sets out the proposed feature-to-cycle plan for the DairyShield programme increment that builds the MVP for the Phase 2 pilot. It shows **which feature is built in which cycle**, **how the cycles are loaded**, **which MVP features do not fit and why**, and **what it would take to fit them**. The Release Train Engineer and the Product Owner approve the plan before stories are decomposed.

> **KEY PLANNING ASSUMPTION**
>
> The plan uses **default parameters that have not yet been confirmed**: ten five-day cycles (`C-00` to `C-09`, with `C-00` reserved for environment set-up) and a capacity of **8 effort points per cycle**. It plans only the features in the prioritised backlog, which **does not yet cover every MVP requirement**. The real MVP is therefore larger than this plan.

### What this document covers

#### In scope

- **Planning parameters and rules.**
- **Feature-to-cycle plan** and cycle load.
- **Split features**.
- **Features not planned**, and why.
- **Options** to complete the MVP.

#### Not attempted here

- **Feature ranking**, held in the prioritised backlog.
- **Story decomposition** beyond the split stories.
- **Calendar dates**, set once the increment start is fixed.
- **Rollout release features**, planned in a later increment.

> **READING THIS DOCUMENT**
>
> **Section 2** summarises the plan · **Section 3** sets out the parameters and rules · **Section 4** gives the feature cycle plan · **Section 5** the cycle load · **Section 6** the features not planned · **Section 7** the options to complete the MVP · **Section 8** the decisions required. Features are keyed `AS-`, stories `US-` and cycles `C-`.

---

## Document Control and Contents

*Identity, ownership and approval of this document, and how it is organised*

| Attribute | Value |
|---|---|
| **Document ID** | DS-CYC-001 · version 1.0 |
| **Document type** | Feature cycle plan |
| **Product** | DairyShield |
| **Owner** | Release Train Engineer |
| **Approver** | Release Train Engineer and Product Owner (pending) |
| **Change control** | Re-planned whenever the backlog ranking, a job size or the planning parameters change |
| **Classification** | Internal |

### Approvals

| Role | Responsibility | Signature | Date |
|---|---|---|---|
| **Release Train Engineer** | Owner and approver |   |   |
| **Product Owner** | Approver; MVP scope |   |   |
| **Engineering Lead** | Reviewer; capacity and splits |   |   |

### How to read the tags

> **Planned** placed in a cycle of this increment. **Not planned** an MVP feature that does not fit. **Later increment** a rollout release feature. **Default** a planning parameter not yet confirmed.

### Contents

- [1. Purpose and Scope](#1-purpose-and-scope)
- [Document Control and Contents](#document-control-and-contents)
- [2. Plan Summary](#2-plan-summary)
- [3. Planning Parameters and Rules](#3-planning-parameters-and-rules)
- [4. Feature Cycle Plan](#4-feature-cycle-plan)
- [5. Cycle Load](#5-cycle-load)
- [6. Features Not Planned](#6-features-not-planned)
- [7. Options to Complete the MVP](#7-options-to-complete-the-mvp)
- [8. Decisions Required](#8-decisions-required)

---

## 2. Plan Summary

*What fits in the increment, and what does not*

#### 9 of 11

*MVP features planned*

`C-01` to `C-09`

#### 57 / 72

*Effort points used*

79% load; 15 points unusable

#### 2

*MVP features not planned*

`AS-58` supervisor alerts, `AS-66` intervention tracking

#### 3

*Rollout features*

For a later increment

### Key points

- **Telemetry and GPS (`AS-54`, `AS-55`) fill `C-01` and `C-02`**, because nine features wait on them.
- **Arrival temperature projection (`AS-56`, 13 points) is split** into two stories across `C-03` and `C-04`.
- **Threshold breach detection (`AS-57`) and the baseline (`AS-64`) share `C-05`**, completing the prediction chain at the midpoint of the increment.
- **Truck supervisor alerts (`AS-58`, 8 points) do not fit.** After `C-05` every cycle has only 3 points left, and the feature cannot be split under the planning rules. `AS-66`, which depends on it, cannot be planned either.

> **BOTTOM LINE**
>
> As planned, the increment **delivers prediction but not the supervisor alert**, so the pilot's core journey cannot run. The MVP needs **one or two more cycles** (Section 7), and more again once the MVP features missing from the backlog are added.

---

## 3. Planning Parameters and Rules

*The constraints the plan is built within*

| Parameter | Value | Source |
|---|---|---|
| **Increment length** | 10 cycles: `C-00` (environment set-up) and `C-01` to `C-09` | **Default** |
| **Cycle length** | 5 working days | **Default** |
| **Cycle capacity** | 8 effort points | **Default** |
| **Scope of this increment** | MVP features only | Product requirements release plan |
| **Feature order** | As ranked in the prioritised roadmap | DS-BKL-001 |
| **Feature sizes** | Effort points as estimated by the Engineering Lead (Section 4) | **Default** |

| Rule | Rule | How it is applied |
|---|---|---|
| **CP-01** | Rank order | Features are placed one at a time in backlog rank order. Rank is never changed to fill spare capacity. |
| **CP-02** | Earliest feasible cycle | Each feature goes into the earliest cycle that has room for it, after all its blockers are complete. |
| **CP-03** | Capacity | No cycle is planned above 8 points. |
| **CP-04** | Splits | A feature larger than 8 points is split into exactly two stories in consecutive cycles; story B depends on story A. Features of 8 points or less are not split. |
| **CP-05** | Exclusions | A feature is left out if it is not ready, is larger than 16 points, or has no room left in the increment. Every exclusion is reported. |

---

## 4. Feature Cycle Plan

*Which feature is built in which cycle*

![FIGURE 1 · Cycle timeline with load per cycle.](diagrams/cyc-01-cycle-timeline.png)

***FIGURE 1** · Cycle timeline with load per cycle.*

| Rank | Feature | Name | Cycle | Story | Effort | Depends on |
|---|---|---|---|---|---|---|
| **1** | AS-54 | Cooler and tanker temperature telemetry ingestion | C-01 | — | 8 | — |
| **2** | AS-55 | GPS location tracking for tankers in transit | C-02 | — | 8 | — |
| **3** | AS-56 | Projected arrival temperature calculation | C-03 | US-001 (A) | 7 | AS-54, AS-55 |
| **3** | AS-56 | Projected arrival temperature calculation | C-04 | US-002 (B) | 6 | US-001 |
| **4** | AS-57 | FSSAI temperature threshold breach detection | C-05 | — | 5 | AS-56 |
| **5** | AS-64 | Baseline rejection and downgrade rate measurement | C-05 | — | 3 | — |
| **6** | AS-67 | Pilot cohort configuration and deployment restriction | C-06 | — | 5 | — |
| **7** | AS-59 | Plant operator real-time alert delivery | C-07 | — | 5 | AS-57 |
| **8** | AS-60 | Quality event root-cause attribution | C-08 | — | 5 | AS-54, AS-55 |
| **9** | AS-65 | Post-deployment rejection and downgrade rate tracking | C-09 | — | 5 | AS-64 |
|   | **Total** | 9 features, 10 rows |   | 2 stories | **57** | 1 split |

### Split features

| Feature | Effort | Story A | Story B |
|---|---|---|---|
| **AS-56 · Projected arrival temperature calculation** | 13 | US-001 · `C-03` · 7 points | US-002 · `C-04` · 6 points · depends on US-001 |

---

## 5. Cycle Load

*How much of each cycle's capacity the plan uses*

| Cycle | Dates | Work | Effort / capacity | Load |
|---|---|---|---|---|
| **C-00** | To be set | Environment set-up (reserved) | 0 / 8 | — |
| **C-01** | To be set | AS-54 | 8 / 8 | 100% |
| **C-02** | To be set | AS-55 | 8 / 8 | 100% |
| **C-03** | To be set | AS-56 story A | 7 / 8 | 88% |
| **C-04** | To be set | AS-56 story B | 6 / 8 | 75% |
| **C-05** | To be set | AS-57, AS-64 | 8 / 8 | 100% |
| **C-06** | To be set | AS-67 | 5 / 8 | 63% |
| **C-07** | To be set | AS-59 | 5 / 8 | 63% |
| **C-08** | To be set | AS-60 | 5 / 8 | 63% |
| **C-09** | To be set | AS-65 | 5 / 8 | 63% |
| **Total** |   |   | **57 / 72** | **79%** |

> **WHY CAPACITY IS LEFT UNUSED**
>
> From `C-06` the remaining features are 5 or 8 points, and each cycle holds only one of them. The 3 points left in each of `C-06` to `C-09` (12 in all), plus 3 in `C-03` and `C-04`, cannot be used under rule `CP-04`. Slicing features into smaller stories would recover some of this capacity (Option C).

---

## 6. Features Not Planned

*Ranked features that are outside this increment, and why*

| Rank | Feature | Name | Effort | Status | Reason |
|---|---|---|---|---|---|
| **10** | AS-58 | Truck supervisor real-time alert delivery | 8 | **Not planned** | Can start only after `C-05`; no later cycle has 8 points free, and an 8-point feature is not split (`CP-04`) |
| **11** | AS-66 | Intervention success rate tracking | 5 | **Not planned** | Depends on `AS-58` |
| **12** | AS-61 | Farmer App passbook quality event integration | 8 | **Later increment** | Rollout release |
| **13** | AS-62 | Farmer App accessibility compliance | 8 | **Later increment** | Rollout release |
| **14** | AS-63 | Truck Supervisor App accessibility compliance | 8 | **Later increment** | Rollout release |

> **MVP WORK OUTSIDE THIS PLAN**
>
> The prioritised backlog has no features yet for **15 MVP requirements**, among them cooler health, model validation, arrival results, data protection, cybersecurity and traceability. That work is not in this plan at all. Once those features are added and sized, the increment must be re-planned, and its length is likely to grow well beyond the options in Section 7.

---

## 7. Options to Complete the MVP

*What it would take to fit the two unplanned MVP features*

| Option | Change | Result | Trade-off |
|---|---|---|---|
| **A** | Extend the increment by two cycles, keeping `AS-59` | `AS-58` in `C-10`, `AS-66` in `C-11`; MVP features complete in `C-11` · 70 / 88 points | Two more weeks; keeps a feature that traces to no requirement |
| **B** | Move `AS-59` to the rollout release and extend by one cycle | `AS-60` in `C-07`, `AS-65` in `C-08`, `AS-58` in `C-09`, `AS-66` in `C-10`; MVP features complete in `C-10` · 65 / 80 points | One more week; plant operators are not alerted in the pilot |
| **C** | Allow features of 8 points or less to be sliced into smaller stories | `AS-58` could use spare capacity in `C-06` to `C-08`; `AS-66` would still need another cycle | Changes rule `CP-04`; needs the Engineering Lead to confirm the slices are meaningful |
| **D** | Increase cycle capacity | Depends on the new capacity | Needs more people, or evidence that 8 points is an underestimate |

> **RECOMMENDATION**
>
> **Option B**, if the Product Owner confirms that plant operator alerts are not part of the MVP (backlog decision `BD-01`); otherwise **Option A**. Either way, re-plan once the missing MVP features are in the backlog, because they will change the length of the increment more than either option.

---

## 8. Decisions Required

*What must be settled before stories are decomposed*

| Key | Decision | Owner | Needed by |
|---|---|---|---|
| **CD-01** | Confirm the increment length, cycle length and cycle capacity | Release Train Engineer | Plan approval |
| **CD-02** | Choose an option to complete the MVP (Section 7) | Release Train Engineer, Product Owner | Plan approval |
| **CD-03** | Decide whether plant operator alerts (`AS-59`) are in the MVP | Product Owner | Plan approval |
| **CD-04** | Add and size the missing MVP features, then re-plan the increment | Product Owner, Engineering Lead | Increment commitment |
| **CD-05** | Fix the increment start date so that cycle dates can be set | Release Train Engineer | Increment commitment |

> **BOTTOM-LINE POSITION**
>
> The order of work is right: telemetry, then prediction, then alerting and measurement. The **size of the increment is not**: it cannot yet hold the supervisor alert, and it does not yet contain the MVP's cooler, compliance and traceability work. **Approve the sequence; do not yet commit the end date.**

| Question | Answer |
|---|---|
| **When is the prediction chain complete?** | At the end of `C-05`. |
| **When are supervisors alerted?** | Not in this plan. In `C-09` under Option B, or `C-10` under Option A. |
| **Why is a third of the capacity in the second half unused?** | The remaining features are too large to share a cycle and too small to split under the current rules. |
| **Is the MVP end date known?** | No. It depends on features not yet in the backlog. |
