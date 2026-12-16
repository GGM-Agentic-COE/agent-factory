# Evaluation — L0-regulatory-feasibility-checker

## Checks
- [ ] All required fields present: constraints (≥1), overall_status, categories_not_applicable, viability, open_items
- [ ] Every constraint has a citation naming a specific regulation/section — no generic citations
- [ ] **BLOCKER — Jurisdiction:** the brief's `target_geography` and the jurisdiction each KB declares in its `#jurisdiction` section were compared before any assessment began, and every citation belongs to the resolved jurisdiction. An out-of-jurisdiction instrument is a fabricated citation in effect, not a near-miss — it reads as complete and well-sourced while binding nothing, and it passes both an existence check and a plausibility check. A geography the KBs do not cover is a `JURISDICTION_MISMATCH` failure, never a translated assessment
- [ ] No false equivalence: a local regime named correctly but reasoned through the mechanics of the better-known foreign regime it resembles is the same defect as a wrong citation
- [ ] Where a regime binds at sub-national as well as national level (licensing, labour, workplace safety, weights and measures, local trading permissions), that layer is a constraint or an open_item — not silently folded into the national answer
- [ ] Every Amber/Red constraint has a non-null mitigation OR requires_legal_review: true — schema-enforced, must not be bypassed
- [ ] overall_status.rationale references the specific constraint(s) driving the verdict, not a vague summary
- [ ] Every applicable category in the index KB page's `#coverage-categories` (read from Confluence) is either a constraint or a categories_not_applicable entry — a silently absent category is a coverage failure, not a shorter output. That KB section is the single source for both the sweep and its audit; neither agent keeps its own copy
- [ ] IDs sequential (CON-01...; OI-01...; VC-01, VC-02), no gaps or duplicates
- [ ] **BLOCKER:** no Red constraint present in reasoning/analysis is missing from the final constraints list — cross-check against KB coverage
- [ ] **BLOCKER — Viability derivation:** weighted_score equals (regulatory_posture × 0.60) + (idea_clarity × 0.40) to one decimal; every qualifying cap appears in caps_applied; final_score is the LOWEST of weighted_score and every cap; recommendation agrees with final_score against the threshold of 7
- [ ] **BLOCKER — Fixed component values:** regulatory_posture is exactly the fixed value of the lowest band any constraint qualifies for (Band A = 9, B = 8, C = 5, D = 2), never a number inside a range; idea_clarity is exactly the sum of its four answers (Q1-Q4, each Yes = 2.5, Partly = 1.25, No = 0), and the reasoning lists the four answers
- [ ] Every constraint's Obligated party line quotes the brief sentence that decides who performs the activity, or says "brief does not say". A party resolved from the product type alone ("it is software") is a fail. With no deciding sentence the constraint is unresolved Amber, never Red and never not-applicable
- [ ] The score in the Document Control table's Viability score row, Section 2's Feasibility Summary table, Section 6 (Viability Score) and items.viability.viability_score is the same number
- [ ] Document Control table: Source 1 (`L0-idea-intake` with the brief's own date, or this run's Generated date when the brief has none), Status "Draft", a Generated date, the Target geography and Jurisdiction assessed rows filled. Approvals table: the Signature and Date cells left empty
- [ ] Every constraint appears both as a row in Section 4's Obligation register and as its own "CON-NN · name — status" block, with the same key, status and order in both
- [ ] The document follows the regulatory-feasibility-template.md read from GitHub — its headings, callouts, tables and order — with no {…} fill rule or template HTML comment left in it. It was saved to S3 as regulatory-feasibility.md in the run folder <product segment>/<this run's workflow_execution_id>, with the artifact's bucket and key copied from the S3 writer's reply and storage.source_folder set to the normalized folder input. The product segment is the folder input's first segment, or the brief's product name when that segment is a workflow id ("wf-…"). idea-brief.json is never copied, and anything written to the source folder is a fail

## Scores (minimum per dimension)
| Evaluator | ≥ | Checks |
|-----------|---|--------|
| Faithfulness | 0.95 | Every constraint traces to a real KB/lookup citation (higher bar than other agents — compliance risk) |
| Hallucination | ≤ 0.05 | No invented regulations (tighter than the 0.10 default — a fabricated citation here is worse than most other agents' hallucinations) |
| Consistency | 0.90 | overall_status is justified by, not contradicted by, the individual constraints; viability_score is justified by, not contradicted by, overall_status and the caps |
| Relevance | 0.85 | Constraints assessed are the ones actually applicable to the stated activity/geography |
| Reasoning quality | 0.85 | Every mitigation is concrete and actionable, not generic ("comply with regulations"); every viability component names what it was traced to |
| Citation completeness | 1.00 | 100% required — this is the one agent where citation completeness is a hard requirement, not a soft score |

## Reflection Checklist
- [ ] No Red constraint downgraded to Amber to avoid writing a mitigation, or to avoid firing the red_constraint cap
- [ ] requires_legal_review used only where no precedented mitigation exists — check it isn't a default escape hatch, and note it caps the score at 6.5 when used
- [ ] overall_status logic (worst-item vs. one-level-better-if-all-mitigated) is explicitly justified, not asserted  
- [ ] The regulatory scenario patterns that applied (not-yet-in-force rules, transition relief, thresholds, extraterritorial reach, third-party permissions, pre-approval regimes, ongoing duties, overlapping regulators) are handled per the prompt's Edge Cases Section D, not flattened into a single generic constraint. These stay in the prompt, not the KB — they are behaviours, not facts
- [ ] idea_clarity is scored from idea-brief.json's own content, never from how well this assessment was written
- [ ] A below-threshold score is reported exactly as derived — not rounded up, not softened, no cap dropped to lift it above 7

## Reflection Process
1. Generate → 2. Check all items above → 3. Fix silently → 4. Deliver final only
