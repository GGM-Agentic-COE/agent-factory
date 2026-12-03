# DairyShield Prioritised Backlog

**DairyShield · Product Management** · Status: **For review**

*The ranked feature backlog for DairyShield, scored by weighted shortest job first and ordered to respect release and dependency*

## 1. Purpose and Scope

> **PURPOSE**
>
> This document sets out the ranked feature backlog for DairyShield. It explains **how each feature was scored**, **why it sits where it does**, **which product requirements each feature delivers**, and **which MVP requirements the backlog does not yet cover**. The Product Owner and the Release Train Engineer confirm the ranking before cycle planning begins.

> **KEY PRIORITISATION ASSUMPTION**
>
> Features are ranked by **weighted shortest job first (WSJF)**, but three rules come before the score: **MVP features rank ahead of rollout features**, **a feature never ranks above a feature that blocks it**, and **a feature that unblocks three or more others is raised**. The value and size inputs are planning estimates that the Product Owner must confirm. This backlog does not yet cover every MVP requirement (Section 6).

### What this document covers

#### In scope

- **Prioritisation method** and rules.
- **Prioritised roadmap** of 14 features, with dependencies.
- **Dependencies** and rank adjustments.
- **Coverage** against the product requirements.
- **Decisions** needed before cycle planning.

#### Not attempted here

- **Cycle assignment**, held in the feature cycle plan.
- **Story decomposition** and acceptance criteria.
- **Sizing of features not yet in the backlog.**
- **Duplicate checks** against adjacent backlogs.

> **READING THIS DOCUMENT**
>
> **Section 2** summarises the backlog · **Section 3** sets out the prioritisation method · **Section 4** gives the prioritised roadmap · **Section 5** the dependencies and rank adjustments · **Section 6** the coverage against the product requirements · **Section 7** the decisions required. Features are keyed `AS-`; product requirements `FR-`.

---

## Document Control and Contents

*Identity, ownership and approval of this document, and how it is organised*

| Attribute | Value |
|---|---|
| **Document ID** | DS-BKL-001 · version 1.0 |
| **Document type** | Prioritised backlog |
| **Product** | DairyShield |
| **Owner** | Product Owner, DairyShield |
| **Approver** | Vaibhaw Khemka |
| **Change control** | Re-ranked whenever a feature is added, re-scored or re-sized, or a dependency changes |
| **Classification** | Internal |

### Approvals

| Role | Responsibility | Signature | Date |
|---|---|---|---|
| **Vaibhaw Khemka** | Approver |   |   |
| **Product Owner** | Owner; confirms value inputs |   |   |
| **Release Train Engineer** | Reviewer; confirms sequencing |   |   |
| **Engineering Lead** | Reviewer; confirms job sizes and dependencies |   |   |

### How to read the tags

> **MVP** delivers a minimum viable product requirement. **Rollout** delivers a rollout release requirement. **Untraced** not traced to any product requirement. **Gap** an MVP requirement with no feature.

### Contents

- [1. Purpose and Scope](#1-purpose-and-scope)
- [Document Control and Contents](#document-control-and-contents)
- [2. Backlog Summary](#2-backlog-summary)
- [3. Prioritisation Method](#3-prioritisation-method)
- [4. Prioritised Roadmap](#4-prioritised-roadmap)
- [5. Dependencies and Rank Adjustments](#5-dependencies-and-rank-adjustments)
- [6. Coverage Against the Product Requirements](#6-coverage-against-the-product-requirements)
- [7. Decisions Required](#7-decisions-required)

---

## 2. Backlog Summary

*The shape of the backlog, and what stands out*

#### 14

*Features ranked*

11 MVP, 3 rollout

#### 6

*Rank adjustments*

3 raised for unblocking, 3 held behind their blockers

#### 15

*MVP requirements uncovered*

Plus 2 only partly covered

#### 1

*Feature untraced*

`AS-59` maps to no requirement

### Key points

- **Telemetry and GPS (`AS-54`, `AS-55`) rank first and second.** Each unblocks nine features, so they are raised despite a mid-range WSJF of 7.50.
- **The prediction chain follows immediately.** Arrival temperature projection (`AS-56`) and threshold breach detection (`AS-57`) unblock five and four features; they rank third and fourth.
- **Baseline measurement (`AS-64`) has the highest standalone score (15.00)** and ranks fifth, the first feature not held by the prediction chain.
- **Truck supervisor alerts (`AS-58`) rank tenth.** Their WSJF (6.25) is low for the product's core alert; the Product Owner should confirm the value inputs (`BD-02`).
- **The backlog does not yet cover the whole MVP.** Cooler health, model validation, data protection, cybersecurity and traceability have no features (Section 6).

> **BOTTOM LINE**
>
> The ranking is sound for the features it holds, but the backlog is **a partial view of the MVP**. Cycle planning against it will understate the work, so the missing features should be added and sized before the programme increment is committed.

---

## 3. Prioritisation Method

*How features are scored and ordered*

> **SCORE**
>
> **WSJF = (Business Value + Time Criticality + Risk Reduction or Opportunity Enablement) ÷ Job Size.** The three value components together are the cost of delay, each estimated on a relative scale up to 20. Job size is in story points on a modified Fibonacci scale.

| Rule | Rule | How it is applied |
|---|---|---|
| **PR-01** | Release first | Every MVP feature ranks ahead of every rollout feature, as set out in the product requirements. |
| **PR-02** | Blockers first | A feature is ranked only after every feature that blocks it. No exception is made without a recorded trade-off. |
| **PR-03** | Raise unblockers | Among features whose blockers are ranked, any that unblocks three or more features (directly or through others) is ranked first. |
| **PR-04** | Then by score | Otherwise the highest WSJF ranks next. Ties go to the feature that unblocks more, then to the lower key. |
| **PR-05** | No guessed inputs | A feature without value or size inputs is reported as a gap and not ranked. |

---

## 4. Prioritised Roadmap

*The 14 features in priority order*

| Rank | Feature | Name | Release | Requirements | Dependencies | Rationale |
|---|---|---|---|---|---|---|
| **1** | AS-54 | Cooler and tanker temperature telemetry ingestion | **MVP** | `FR-001` | None | Raised under `PR-03`: without telemetry, nothing can be projected, alerted or attributed. |
| **2** | AS-55 | GPS location tracking for tankers in transit | **MVP** | `FR-001` | None | Raised under `PR-03`: without position, nothing can be projected, alerted or attributed. |
| **3** | AS-56 | Projected arrival temperature calculation | **MVP** | `FR-002` | `AS-54`, `AS-55` | Lowest standalone WSJF because of its size (13), but raised under `PR-03`: it gates the entire alert chain. |
| **4** | AS-57 | FSSAI temperature threshold breach detection | **MVP** | `FR-003`, `FR-016` | `AS-56` | High WSJF and raised under `PR-03`; ranked immediately after its blocker `AS-56`. |
| **5** | AS-64 | Baseline rejection and downgrade rate measurement | **MVP** | `FR-024` | None | Highest WSJF (15.00): small, unblocked and time-critical, since the baseline must exist before the pilot. |
| **6** | AS-67 | Pilot cohort configuration and deployment restriction | **MVP** | `FR-031` (part) | None | High WSJF (11.00) and unblocked; can be built in parallel with the prediction chain. |
| **7** | AS-59 | Plant operator real-time alert delivery | **Untraced** | — | `AS-57` | WSJF 10.00 once `AS-57` is ranked; untraced to any requirement. |
| **8** | AS-60 | Quality event root-cause attribution | **MVP** | `FR-005` | `AS-54`, `AS-55` | Tied with `AS-65` at 8.00; ranked first because it unblocks two features. |
| **9** | AS-65 | Post-deployment rejection and downgrade rate tracking | **MVP** | `FR-024` | `AS-64` | Tied with `AS-60` at 8.00; ranked second because it unblocks none. |
| **10** | AS-58 | Truck supervisor real-time alert delivery | **MVP** | `FR-006` | `AS-57` | WSJF 6.25, below the remaining MVP features that are unblocked. |
| **11** | AS-66 | Intervention success rate tracking | **MVP** | `FR-025`, `FR-029` (part) | `AS-58`, `AS-59` | WSJF 8.00, but held under `PR-02` until both its blockers are ranked. |
| **12** | AS-61 | Farmer App passbook quality event integration | **Rollout** | `FR-007`, `FR-018` | `AS-60` | Rollout feature, ranked after every MVP feature under `PR-01`. |
| **13** | AS-62 | Farmer App accessibility compliance | **Rollout** | `FR-019` | `AS-61` | Rollout feature, ranked after every MVP feature under `PR-01`; follows its blocker `AS-61`. |
| **14** | AS-63 | Truck Supervisor App accessibility compliance | **Rollout** | `FR-019` | `AS-58` | Rollout feature, ranked after every MVP feature under `PR-01`; ties with `AS-62` and follows it on the lower key (`PR-04`). |

**Dependencies** lists the features that must be complete before this one can start. `AS-59` is ranked as an MVP feature pending `BD-01`.

---

## 5. Dependencies and Rank Adjustments

*How dependencies move features away from their raw score order*

```mermaid
flowchart LR
  f54["<b>#1 · AS-54</b><br/>Temperature telemetry<br/><span style='font-size:11px'>WSJF 7.50</span>"]
  f55["<b>#2 · AS-55</b><br/>GPS tracking<br/><span style='font-size:11px'>WSJF 7.50</span>"]
  f56["<b>#3 · AS-56</b><br/>Arrival temperature projection<br/><span style='font-size:11px'>WSJF 4.23</span>"]
  f57["<b>#4 · AS-57</b><br/>Threshold breach detection<br/><span style='font-size:11px'>WSJF 11.00</span>"]
  f64["<b>#5 · AS-64</b><br/>Baseline measurement<br/><span style='font-size:11px'>WSJF 15.00</span>"]
  f67["<b>#6 · AS-67</b><br/>Pilot cohort configuration<br/><span style='font-size:11px'>WSJF 11.00</span>"]
  f59["<b>#7 · AS-59</b><br/>Plant operator alerts<br/><span style='font-size:11px'>WSJF 10.00</span>"]
  f60["<b>#8 · AS-60</b><br/>Root-cause attribution<br/><span style='font-size:11px'>WSJF 8.00</span>"]
  f65["<b>#9 · AS-65</b><br/>Post-deployment tracking<br/><span style='font-size:11px'>WSJF 8.00</span>"]
  f58["<b>#10 · AS-58</b><br/>Truck supervisor alerts<br/><span style='font-size:11px'>WSJF 6.25</span>"]
  f66["<b>#11 · AS-66</b><br/>Intervention success rate<br/><span style='font-size:11px'>WSJF 8.00</span>"]
  f61["<b>#12 · AS-61</b><br/>Farmer passbook integration<br/><span style='font-size:11px'>WSJF 5.00</span>"]
  f62["<b>#13 · AS-62</b><br/>Farmer App accessibility<br/><span style='font-size:11px'>WSJF 5.00</span>"]
  f63["<b>#14 · AS-63</b><br/>Supervisor App accessibility<br/><span style='font-size:11px'>WSJF 5.00</span>"]

  f54 --> f56
  f55 --> f56
  f54 --> f60
  f55 --> f60
  f56 --> f57
  f57 --> f59
  f57 --> f58
  f58 --> f66
  f59 --> f66
  f64 --> f65
  f60 --> f61 --> f62
  f58 --> f63

  classDef mvp fill:#1f6fb2,stroke:#134b74,color:#ffffff
  classDef mvpq fill:#ffffff,stroke:#1f6fb2,color:#1d2733,stroke-dasharray:5 3
  classDef roll fill:#2f7d5b,stroke:#1f5a41,color:#ffffff
  class f54,f55,f56,f57,f64,f67,f60,f65,f58,f66 mvp
  class f59 mvpq
  class f61,f62,f63 roll
```

***FIGURE 1** · Feature dependencies, labelled with final rank. Blue: MVP. Green: rollout. Dashed: untraced. Arrows run from blocker to dependent.*

| Feature | By score alone | Final rank | Why |
|---|---|---|---|
| **AS-54** | 8 | 1 | Raised: unblocks nine features (`PR-03`) |
| **AS-55** | 9 | 2 | Raised: unblocks nine features (`PR-03`) |
| **AS-56** | 14 | 3 | Raised: unblocks five features, including the whole alert chain (`PR-03`) |
| **AS-57** | 2 | 4 | Held: cannot rank above its blocker `AS-56` (`PR-02`) |
| **AS-59** | 4 | 7 | Held: cannot rank above its blocker `AS-57` (`PR-02`) |
| **AS-66** | 7 | 11 | Held: cannot rank above its blocker `AS-58` (`PR-02`) |

`AS-64` moves down four places and `AS-67`, `AS-60` and `AS-65` three each, and the three rollout features one each, as a consequence of the features raised above them; no rule acts on them directly.

---

## 6. Coverage Against the Product Requirements

*Which MVP requirements the backlog delivers, and which it does not yet*

> **COVERAGE POSITION**
>
> The 14 features deliver **8 of the 25 MVP requirements in full** and **2 in part**. **15 MVP requirements have no feature.** Until they are added and sized, the backlog, and any plan built on it, understates the MVP.

### MVP requirements with no feature

| Area | Requirements | Consequence if left out |
|---|---|---|
| **Cooler health** | `FR-004`, `FR-008`, `FR-026` | The second core user journey (cooler serviced before failure) cannot run in the pilot |
| **Model validation** | `FR-015`, `FR-030` | No evidence to substantiate predictive claims; the pilot cannot reach its exit criterion |
| **Arrival results** | `FR-028` | Rejection metrics, validation and attribution have no input |
| **Personal data protection** | `FR-009` to `FR-012`, `FR-023` | The pilot cannot lawfully process personal data |
| **Cybersecurity compliance** | `FR-013`, `FR-014` | CERT-In obligations unmet from the first pilot day |
| **Traceability and recall** | `FR-021`, `FR-022` | Operators cannot rely on DairyShield records for recall |

### Partial coverage and traceability issues

| Item | Status | Note |
|---|---|---|
| `FR-029` | **Partly covered** | `AS-66` reports intervention success but does not capture acknowledgement and action per alert |
| `FR-031` | **Partly covered** | `AS-67` configures the pilot cohort; asset, user and role administration is not covered |
| `AS-59` | **Untraced** | Plant operator alerts appear in no product requirement (`BD-01`) |
| **Rollout** | Not covered | `FR-017` (supervisor app at scale), `FR-020` (grievances) and `FR-027` (farmer trust) have no features; not needed until the rollout release |

---

## 7. Decisions Required

*What must be settled before cycle planning is committed*

| Key | Decision | Owner | Needed by |
|---|---|---|---|
| **BD-01** | Does `AS-59` (plant operator alerts) belong in the MVP? If yes, add it to the product requirements; if not, move it to the rollout release | Product Owner | Cycle planning |
| **BD-02** | Confirm the value and size inputs, in particular `AS-58`, whose score places the core supervisor alert tenth | Product Owner, Engineering Lead | Cycle planning |
| **BD-03** | Add, score and size features for the 15 uncovered MVP requirements | Product Owner | Programme increment commitment |
| **BD-04** | Extend `AS-66` and `AS-67`, or add features, to cover `FR-029` and `FR-031` in full | Product Owner | Programme increment commitment |

> **BOTTOM-LINE POSITION**
>
> Build the telemetry and prediction chain first, because everything else waits on it. But **do not commit the programme increment on this backlog alone**: it holds the alerting half of the MVP and almost none of its compliance obligations.

| Question | Answer |
|---|---|
| **What is built first?** | Temperature telemetry and GPS tracking, then projection and breach detection. |
| **Why is the highest-scoring feature fifth?** | Four features that unblock most of the backlog are raised above it. |
| **Is anything in the backlog not needed?** | `AS-59` traces to no requirement; its place in the MVP needs confirming. |
| **Is the MVP fully in the backlog?** | No. Fifteen MVP requirements have no feature yet. |
