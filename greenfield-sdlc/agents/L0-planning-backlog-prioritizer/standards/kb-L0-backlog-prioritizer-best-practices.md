# L0-planning-backlog-prioritizer — Best Practices

Shared reference for the prioritizer, the evaluator, and the people who supply scores.

## 1. Where every input comes from

| Input | Source | Owner | Notes |
|---|---|---|---|
| Feature list | Jira Epic `children[]` (or feature keys) | Feature decomposition agent | Epic is never ranked |
| Business Value, Time Criticality, Risk Reduction | Value-scoring block in each feature's Jira description | Product Owner (agent may propose) | `Status: proposed` until the PO confirms |
| Job Size | Same block | Engineering Lead / delivery scorer | Non-numeric (`pending-delivery-scorer`) = missing |
| Dependencies | `Dependencies` section in each feature's Jira description (Jira keys) | Feature decomposition agent / Engineering Lead | **Only** source of ranking edges |
| Requirement IDs | `Requirements implemented` section | Feature decomposition agent | Must match `FR-\d{3}` |
| Requirement reference list (for coverage) | Confluence `<ProductName>-impact-assessment` (`space_key: AAVAKB`) → Section 4 "Per-FR mapping" table | Impact assessor | Optional; without it, coverage is `[TO BE CONFIRMED]` |
| Advisory dependency cross-check | Confluence `<ProductName>-impact-assessment` (`space_key: AAVAKB`) → Dependency Graph (Mermaid) | Impact assessor | Component-level; never a ranking edge |

There is **no `dependency-graph.json`**. Do not reference one.

## 2. Jira description format (what the parser expects)

```
Requirements implemented
- FR-001
- FR-002
Dependencies
- AS-2058
Classification
Foundational
Mvp rationale
<text>
Value scoring
- Model: WSJF
- Status: proposed
- Business Value: 8
- Time Criticality: 5
- Risk Reduction / Opportunity Enablement: 5
- Job Size: 5
- Final Score: Not calculated
```

- Heading must contain the word `scoring`. Prefer exactly `Value scoring` (a truncated `Va… scoring` still parses, but fix the generator template).
- One value per line, `Label: value`. Numbers only; anything else is missing.
- `Final Score` is ignored; the agent always computes it.
- Change `Status: proposed` → `Status: confirmed` only after the Product Owner agrees.

## 3. Scoring methods

| Method | Formula | When to use | Needs Job Size? |
|---|---|---|---|
| **WSJF** (default) | (BV + TC + RR) ÷ Job Size | Job sizes confirmed | Yes |
| **COD** | BV + TC + RR | Job sizes not yet available | No |
| **RICE** | (Reach × Impact × Confidence%) ÷ Effort | Product-growth features with reach data | Yes (Effort) |

Currently hardcoded to `COD` until job sizes exist in Jira, then switch to `"WSJF"`.

### Scales

| Field | Scale | Guidance |
|---|---|---|
| Business Value | 1, 2, 3, 5, 8, 13, 20 | Relative user/business gain |
| Time Criticality | 1, 2, 3, 5, 8, 13, 20 | How much worse it gets if delayed (legal dates, pilot start) |
| Risk Reduction / Opportunity Enablement | 1, 2, 3, 5, 8, 13, 20 | Risk removed or work enabled; may be *informed* by impact-assessment blast radius and CON-xx obligations |
| Job Size | 1, 2, 3, 5, 8, 13, 20 | Relative effort; smallest feature = 1 |
| RICE Reach | count per period | e.g. users/quarter |
| RICE Impact | 0.25, 0.5, 1, 2, 3 | |
| RICE Confidence | 50, 80, 100 (%) | |

**Score relatively.** If every feature has the same value for a component (e.g. all Time Criticality = 5), that component adds nothing; flag it for the Product Owner.

### What is never a substitute

- Blast radius is **not** Job Size (it measures failure damage, not effort; using it as a divisor pushes risky features down).
- Jira `Rank` (`0|i0pcj4:`) is board ordering, not a score.
- Story counts, acceptance-criteria counts or description length are not sizes.

## 4. Ranking algorithm (deterministic)

1. Score every eligible feature.
2. `unblocked_count` = distinct features reachable through Jira dependency edges (direct + transitive).
3. Order key: higher score → higher `unblocked_count` → lower `feature_id` numerically (`F-01.2` before `F-01.10`).
4. Repeat until all ranked:
   - Available = unranked features whose blockers are all ranked.
   - PR-01: if any Available is MVP, keep only MVP.
   - PR-03: if any Available unblocks ≥ 3, keep only those.
   - PR-04: take the first by the order key.
5. Raw score rank = order key ignoring dependencies. Final < raw → Raised; final > raw → Held. `n_adjusted = n_raised + n_held`.

### Worked example (AS-2057, COD, proposed scores)

Chain: 2058 → 2059 → 2060 → 2061 → {2062 → 2063, 2064 → 2065}. Independent: 2066–2069.

| Rank | Feature | COD | Unblocks | Selected because |
|---|---|---|---|---|
| 1 | F-01.1 AS-2058 | 18 | 7 | Only Available with ≥ 3 |
| 2 | F-01.2 AS-2059 | 18 | 6 | PR-03 |
| 3 | F-01.3 AS-2060 | 16 | 5 | PR-03 |
| 4 | F-01.4 AS-2061 | 16 | 4 | PR-03 |
| 5 | F-01.5 AS-2062 | 18 | 1 | Highest score |
| 6 | F-01.6 AS-2063 | 18 | 0 | Highest score |
| 7 | F-01.7 AS-2064 | 13 | 1 | Tie at 13, more unblocks |
| 8 | F-01.8 AS-2065 | 21 | 0 | Highest once unblocked (Held by PR-02) |
| 9 | F-01.9 AS-2066 | 13 | 0 | Tie, lower feature_id |
| 10 | F-01.10 AS-2067 | 13 | 0 | Tie, lower feature_id |
| 11 | F-01.11 AS-2068 | 13 | 0 | Tie |
| 12 | F-01.12 AS-2069 | 11 | 0 | Lowest |

(Only valid if FR IDs and scores are as shown in Jira; scores are `proposed`, so the run escalates to HITL.)

## 5. Using the impact assessment correctly

- **Coverage:** FR list from the "Per-FR mapping" table = denominator for Section 6.
- **Mermaid edges:** `A -->|blocks| B` and `A -->|depends on| B` both mean **B needs A** (prerequisite → dependent). `-.->|integrates with|` is not a dependency.
- **Cross-check only:** if a component path suggests a feature dependency that Jira lacks, write a Section 5 note and a Section 7 decision. Never add it to the ranking.
- If the impact assessment is itself `escalate_to_hitl`, say coverage is provisional.

## 6. Data-quality traps seen in practice

| Trap | Handling |
|---|---|
| `FR-[REDACTED_...]` / `customfield_1[REDACTED]6` | Masking in the copy/tool path. Report as malformed; never repair. Fix the source path. |
| Features sourced from an `OLD` PRD | Out of scope for the agent; the Source reference link shows it. Raise it in Section 7. |
| Backlog doc pasted into a Jira description | Old output recycled as input. Only the value-scoring block counts. |
| Same Time Criticality everywhere | Flag as non-differentiating. |
| Status `APPROVED` written by an agent | Never. Status is `Draft`; humans approve. |

## 7. Document hygiene

- Status always `Draft`; signature, date and approval comments blank.
- Source Agent `L0-planning-backlog-prioritizer`; Workflow ID is a valid `wf-<uuid>`.
- Section 2 counts, Section 5 table and Q&A must state the same numbers.
- Mermaid: one node per ranked feature, labels in double quotes, Jira edges only.
- Confidence column = `N/A` for WSJF and COD.
