# product.value-scoring

**Purpose:** Evidence-backed automated value scoring for Epics and Features using WSJF or approved RICE, with explicit separation between agent-calculated and human-confirmed values.

**Status:** Draft update to the supplied Value Scoring Hand-off guideline. Requires approval against authoritative SFI KB and deployed schemas before becoming governing policy.

**Applies to:** Epic Generator, Feature Decomposer, their evaluators, Jira uploader/orchestrator, Product Owner, delivery representatives, and human scoring session.

## Core principles

**VS-01 — Automated scores and ordering**
- Agents may calculate a numeric score from complete, evidence-backed model-specific factors when backlog configuration authorizes automated scoring.
- Mark such scores `auto-scored`; they are not human-confirmed. Incomplete inputs yield `status: proposed`, `score: null`, `proposed_score: null`.
- Confirmed ordering requires human confirmation or a separately approved automated-ranking policy. Do not rank across incomparable scopes or models.

**VS-02 — One model per backlog**
- Use one model per backlog. WSJF is default only when backlog configuration permits it. RICE requires a recorded Product Owner decision and reason. Unresolved model/backlog blocks scoring; never mix models.

**VS-03 — Currency of scores**
- Scores must be current for the planning increment (PI); older scores require review.

**VS-04 — Column-by-column comparison**
- Compare candidate WSJF Epics/Features by Business Value, then Time Criticality, then Risk Reduction / Opportunity Enablement. Assess Job Size separately against comparable confirmed delivery work or an approved rubric. Do not score each item end-to-end in isolation.

**VS-05 — Relative WSJF scale**
- All four WSJF factors use only `1, 2, 3, 5, 8, 13, 20`.
- A complete comparable set has at least one `1` in each value-factor column, including valid references. If incomplete, disclose calibration gap; never invent `1`.

**VS-06 — Business Value evidence**
- Cite PRD outcome (`{PRD ID}/OUT-nn`) or OKR key result and effect evidence such as metrics, incident volume, or research. Without a cited outcome cap a supported proposal at `3`; without evidence use `null`.

**VS-07 — Time Criticality evidence**
- A proposal above `8` needs an exact deadline/value-decay date and PRD constraint or regulatory/contractual source.

**VS-08 — Risk Reduction / Opportunity Enablement evidence**
- A proposal above `5` needs a `risk.register` ID, documented drift, or named work unblocked. Cite PRD risk (`{PRD ID}/RSK-nn`) where available.

**VS-09 — Automated WSJF Job Size**
- Agents may determine Job Size using the allowed WSJF scale. Prefer confirmed same-level comparable work (Epic-to-Epic, Feature-to-Feature) with delivery context; otherwise use an explicitly approved, versioned delivery-team sizing rubric.
- Consider scope and complexity, integrations, dependencies, teams, PI/Sprint span, PLT-6 gaps, risks, and uncertainty. Never convert counts of Requirements, Features, Stories, Sprints, PIs, or text length directly to a size.
- Every numeric Job Size requires identifiable comparison/rubric evidence and item-specific reasoning. If unsupported use `job_size.proposed: null` and record a gap. Agent sizing is not human-confirmed.

**VS-10 — Right-size before scoring**
- Split oversized Epics/Features before final scoring. Feature guidance is 3–10 proposed Stories and at most 3 Sprints; observe applicable Epic limits.

**VS-11 — RICE Reach**
- Reach is a quarterly count from a named source. Estimated Reach caps RICE Confidence at `0.5`.

**VS-12 — RICE Impact**
- Impact is one of `3, 2, 1, 0.5, 0.25`, with cited outcome.

**VS-13 — Low-confidence RICE items**
- RICE Confidence below `0.5` routes to discovery, not scoring for ranking. Do not mark such items `auto-scored`.

**VS-14 — Automated RICE Effort**
- When automated RICE scoring is authorized, agents may estimate positive numeric Effort using the backlog-configured unit and documented delivery estimates, confirmed same-level comparables, or an approved versioned effort-sizing rubric.
- Consider complexity, scope, interfaces, dependencies, teams, and uncertainty. Never infer Effort solely from item counts or PI/Sprint counts.
- Every numeric Effort needs source, unit, method, evidence, and reasoning. Without sufficient evidence set `effort.proposed: null`, record the gap, and leave scores null. Never claim human confirmation.

**VS-15 — Backlog scoring configuration**
- Backlog must record ID, model, comparison context, current PI, and whether automated scoring is authorized. Missing required configuration is blocking.

**VS-16 — RICE exception and enablers**
- RICE requires a recorded Product Owner reason. Enablers in RICE backlogs use capacity allocation rather than RICE ranking.

**VS-17 — Reference items**
- Maintain 3–5 agreed backlog-specific reference items when available. Use `calibration: reference-items` only when valid references were used; otherwise `run-relative` and disclose limitation. Record `comparison_scope` independently (`backlog-wide` or `parent-epic`). Numeric sizing also requires valid same-level comparables or approved rubric.

**VS-18 — Automated scoring versus human confirmation**
- Authorized automated scores do not require prior human confirmation. Product Owner/business stakeholder and delivery representative may subsequently review and adjust value and delivery factors respectively.
- Only an actual human confirmation event may set `status: confirmed`. Record approved values, rationale, reviewer identities, and dates. Never equate evaluator acceptance with human approval.

**VS-19 — Resolve disagreements**
- Discuss divergent ratings and record agreed confirmed values and rationale when a human session occurs.

**VS-20 — Re-score each PI**
- Re-score candidate items each PI. `Scored On` before current PI indicates stale confirmed scores; automated score currency also requires PI attribution.

**VS-21 — WSJF tie-break**
- For equal confirmed WSJF scores prefer smaller confirmed Job Size, then higher confirmed Time Criticality unless recorded override. Automated ordering requires separate authorization.

**VS-22 — Fixed-date work**
- Flag fixed legal/regulatory deadlines with exact date and source.

**VS-23 — Enabler/debt capacity**
- Reserve at least 20% of PI capacity for enablers and technical debt according to the supplied guideline.

**VS-24 — Jira fields and traceability**
- Maintain model-specific factor fields, score, scoring status, backlog, PI, and evidence for Epics/Features. Separate automated scores from confirmed scores and human `Scored On`/`Scored By`. Do not assume Jira fields or mappings already exist.

**VS-25 — Agent authority boundary**
- Agents may propose evidence-backed factors, determine WSJF Job Size or authorized RICE Effort, and calculate `proposed_score` and `score` deterministically when all conditions are met. Set `status: auto-scored` only for complete, authorized, valid scoring.
- Agents must not set `confirmed`, forge approval, fill human-only fields, or assign confirmed ranks. Automated ranking requires distinct approval.

## Calculation and status contracts

### WSJF

`WSJF = (business_value + time_criticality + risk_reduction_opportunity_enablement) / job_size`

- Require all four allowed-scale numeric factor proposals, each with evidence and reasoning, and positive Job Size.
- If automated scoring is authorized and complete, set `status: auto-scored`, `proposed_score` and `score` to the same deterministic result.
- If incomplete, set `status: proposed`, `proposed_score: null`, `score: null`; record gaps. Never substitute defaults.
- If automated scoring is not authorized, a complete proposal may populate `proposed_score` but must retain `status: proposed`, `score: null` pending human confirmation.

### RICE

`RICE = (reach * impact * confidence) / effort`

- Reach: sourced quarterly count; Impact: `3, 2, 1, 0.5, 0.25`; Confidence: fraction `0` to `1`; Effort: positive number in configured unit.
- Estimated Reach caps Confidence at `0.5`; Confidence below `0.5` requires discovery and does not qualify for `auto-scored` or ranking.
- If all factors are supported, Confidence >= `0.5`, and automation is authorized, set `status: auto-scored`, `proposed_score` and `score` to deterministic result.
- If incomplete, unsupported, or Confidence below `0.5`, retain `status: proposed`, `score: null`, `proposed_score: null` and record the discovery/evidence gap. If automation is not authorized, a complete eligible proposal may have `proposed_score` but not final `score`.

### Attribution

- `value_score.status`: `proposed | auto-scored | confirmed` (requires schema approval).
- `value_score.score`: numeric automated score when authorized and complete, human-confirmed score after actual approval, or `null`.
- `value_score.proposed_score`: numeric calculated proposal when all applicable proposed factors qualify, or `null`.
- `Scored On` and `Scored By` are human-confirmation fields unless the approved Jira field contract explicitly defines otherwise. Use separate approved automated-scoring metadata for agent identity, timestamp, and PI; never fabricate approval.
- `AgentOutput.status` remains governed by its existing success/failure contract, independent of `value_score.status`.

## Agent hand-off contracts

### Epic Generator

- Resolve backlog ID, model, automation authorization, PI, and reference items from authorized configuration. Missing required context blocks scoring.
- Compare WSJF value factors column by column across Epics with item-specific evidence; for RICE use only Reach/Impact/Confidence/Effort.
- Capture Epic sizing evidence: planned Features, planned PIs, teams, PLT-6 PARTIAL/ABSENT gaps, dependencies, and open questions when supported.
- Determine WSJF Job Size or RICE Effort from confirmed Epic comparables or approved rubric; use `null` and a gap if unsupported.
- Calculate score deterministically under the calculation/status contract. Never invent missing factors or claim human approval.
- Do not require `impact_assessment.md`; PRD and authorized evidence sources may support scoring.
- Include the complete `value_score` in `epics.json` for evaluator review. Preserve established S3 workflow rules; do not write confirmed Jira fields.

### Feature Decomposer

- Verify parent Epic has `value_score`, valid model, resolved backlog, status `proposed`, `auto-scored`, or `confirmed` as supported by deployed schema, and agreement with actual backlog configuration. Parent numeric score is not required.
- Inherit model/backlog and applicable references only. Independently propose Feature-specific value factors, Job Size/Effort, and scores; never copy/divide parent values.
- Inherit a deadline only if the Feature is necessary to meet it; cite exact source/date. Identify enabling capabilities and dependencies.
- Capture supported Feature sizing evidence: Stories (guidance 3–10), Sprints (at most 3), team, interfaces, expected risk tier, PLT-6 gaps, dependencies, and open questions.
- Preserve MoSCoW only for a named timebox and Must-test reason, release labels (`release:mvp`, `release:rollout`, `release:untraced`), PRD FR IDs, and `blocks`/`blocked_by`.
- Calculate independent score only when complete, eligible, and authorized; otherwise use null and gaps.

## Epic-to-Feature scoring inheritance

1. Inherit parent `model`, `scoring_backlog`, and applicable references; cross-check against backlog configuration. Never mix models.
2. Require parent scoring context and supported status; numeric parent score is not required. Missing/contradictory context follows G7 and `INSUFFICIENT_CONTEXT`.
3. Determine Feature `calibration` from references actually used and `comparison_scope` independently.
4. Never inherit Epic numeric Business Value, Time Criticality, RR/OE, Job Size, Reach, Impact, Confidence, Effort, `proposed_score`, or `score`.
5. Assess Feature Business Value from specific PRD outcome/OKR contribution and VS-06 cap.
6. Assess Feature Time Criticality independently; inherit exact deadline only when necessary, applying VS-07.
7. Assess Feature RR/OE independently from specific risks/dependencies/enablers, applying VS-08.
8. Determine Feature Job Size/Effort independently using same-level confirmed Features or approved rubric. If unsupported leave null and record gap.
9. Compare Feature value factors column by column across the available candidate set; compare sizing against valid references/rubric. Each numeric proposal needs evidence/reasoning.
10. Set Feature `status: auto-scored` and numeric scores only when authorized, complete, and eligible; otherwise `proposed` with null scores as appropriate. Never copy parent's status mechanically.
11. Do not set human approval fields or confirmed rank. Record gaps in `items.gaps`.
12. RICE Features use RICE-specific factors and rules, not WSJF payloads.

## Proposed output structures

The examples below are **structural templates**, not scored items. Resolve `scoring_backlog`, calibration, scope, evidence, and numeric factors from actual authorized sources. `null` denotes unresolved data, not a complete score.

### Epic WSJF

```json
{
  "value_score": {
    "model": "WSJF",
    "status": "proposed",
    "calibration": "run-relative",
    "comparison_scope": "backlog-wide",
    "scoring_backlog": null,
    "factors": [
      {"name": "business_value", "proposed": null, "evidence": null, "reasoning": null},
      {"name": "time_criticality", "proposed": null, "evidence": null, "reasoning": null},
      {"name": "risk_reduction_opportunity_enablement", "proposed": null, "evidence": null, "reasoning": null},
      {"name": "job_size", "proposed": null, "evidence": null, "reasoning": null}
    ],
    "sizing_evidence": {"planned_features": null, "planned_pis": null, "teams": [], "plt6_gaps": [], "open_questions": []},
    "fixed_date": null,
    "proposed_score": null,
    "score": null
  }
}
```

### Feature WSJF

```json
{
  "value_score": {
    "model": "WSJF",
    "status": "proposed",
    "calibration": "run-relative",
    "comparison_scope": "parent-epic",
    "scoring_backlog": null,
    "factors": [
      {"name": "business_value", "proposed": null, "evidence": null, "reasoning": null},
      {"name": "time_criticality", "proposed": null, "evidence": null, "reasoning": null},
      {"name": "risk_reduction_opportunity_enablement", "proposed": null, "evidence": null, "reasoning": null},
      {"name": "job_size", "proposed": null, "evidence": null, "reasoning": null}
    ],
    "sizing_evidence": {"stories": null, "sprints": null, "team": null, "interfaces": [], "expected_tier": null, "plt6_gaps": [], "open_questions": []},
    "fixed_date": null,
    "proposed_score": null,
    "score": null
  }
}
```

### Epic RICE

```json
{
  "value_score": {
    "model": "RICE",
    "status": "proposed",
    "calibration": "run-relative",
    "comparison_scope": "backlog-wide",
    "scoring_backlog": null,
    "factors": [
      {"name": "reach", "proposed": null, "period": "quarter", "source": null, "estimated": null, "evidence": null, "reasoning": null},
      {"name": "impact", "proposed": null, "evidence": null, "reasoning": null},
      {"name": "confidence", "proposed": null, "evidence": null, "reasoning": null},
      {"name": "effort", "proposed": null, "unit": null, "evidence": null, "reasoning": null}
    ],
    "sizing_evidence": {"planned_features": null, "planned_pis": null, "teams": [], "plt6_gaps": [], "open_questions": []},
    "fixed_date": null,
    "proposed_score": null,
    "score": null
  }
}
```

### Feature RICE

```json
{
  "value_score": {
    "model": "RICE",
    "status": "proposed",
    "calibration": "run-relative",
    "comparison_scope": "parent-epic",
    "scoring_backlog": null,
    "factors": [
      {"name": "reach", "proposed": null, "period": "quarter", "source": null, "estimated": null, "evidence": null, "reasoning": null},
      {"name": "impact", "proposed": null, "evidence": null, "reasoning": null},
      {"name": "confidence", "proposed": null, "evidence": null, "reasoning": null},
      {"name": "effort", "proposed": null, "unit": null, "evidence": null, "reasoning": null}
    ],
    "sizing_evidence": {"stories": null, "sprints": null, "team": null, "interfaces": [], "expected_tier": null, "plt6_gaps": [], "open_questions": []},
    "fixed_date": null,
    "proposed_score": null,
    "score": null
  }
}
```

**Populating a complete automated result:** Replace supported proposed factors with evidenced numeric values; set `proposed_score` and `score` to the deterministic result and `status: auto-scored`. If unsupported or ineligible, retain `proposed` and null score. No example placeholder may be treated as evidence.

## Scoring integration and gap-handling contract

**G1 — Resolve backlog configuration**
- **Owner:** Product Owner and workflow/platform owner.
- Retrieve authorized backlog ID, model, RICE exception/reason, PI ID/start date, comparison context, automation authorization, and RICE effort unit where relevant. Features inherit parent model/backlog and cross-check with actual record.
- Missing or contradictory required configuration blocks scoring with schema-compatible non-success / `INSUFFICIENT_CONTEXT`; do not invent defaults or tools.

**G2 — Retrieve references and approved rubrics**
- **Owner:** Product Owner and delivery representatives; platform owner configures access.
- Retrieve 3–5 agreed reference items where available with IDs, model, confirmed factors, approval/date, and applicable PI/review date.
- For numeric Job Size/Effort use same-level confirmed comparables with delivery context or approved versioned sizing/effort rubric. Effort unit must match backlog configuration. Reconcile stale/inconsistent references.
- No valid reference/rubric means numeric sizing remains null, not an invented estimate. Use `run-relative` when general calibration references were not used.

**G3 — RICE validation**
- Validate quarterly Reach and named source, Impact allowed values, Confidence fraction and estimated-Reach cap, positive Effort in configured unit, documented effort sizing method, and arithmetic.
- Confidence below `0.5` routes to discovery and blocks `auto-scored`/ranking. Do not mix WSJF factors.

**G4 — Separate Jira automated and confirmed fields**
- **Owner:** Jira administrator and standard owner.
- Document actual field IDs and mappings for proposed factors, automated `score`, `proposed_score`, `status`, confirmed factors/score, human `Scored On`/`Scored By`, and automation provenance for Epic and Feature issue types.
- Never overwrite human-confirmed values with automated results. If separation/mappings are unavailable, block Jira write and report configuration gap. This is an implementation prerequisite, not proof that `wow.jira-workflow-standard` already supports it.

**G5 — Evaluator acceptance checks**
- **Owner:** Epic and Feature evaluators.
- Check model/backlog/PI/automation authorization, inherited context, factor scales, individual evidence/reasoning, calibration, comparison scope, fixed-date/risk thresholds, and gaps.
- Validate WSJF Job Size and RICE Effort from real same-level comparables or approved rubrics; verify RICE effort unit, Reach, Impact, Confidence, and discovery rule.
- Recompute scores deterministically; check `proposed_score`, `score`, and `status` against completeness/authorization. Reject unsupported values, false confirmation, and arithmetic mismatches. Do not invent evidence during evaluation.

**G6 — Automated scoring and human confirmation**
- **Owner:** Product Owner, business stakeholder, delivery representative; Jira administrator for field updates.
- Authorized complete scores may be `auto-scored` without prior human confirmation. Human session may confirm/change factors and sizing; only actual approval sets `confirmed` and human attribution.
- Record final human-confirmed factors, rationale, PI, date, and reviewers when applicable. Automated scores must remain distinguishable from confirmed scores. Human approval is still required for confirmed ordering unless separately approved ranking policy exists.

**G7 — Status and schema compatibility**
- **Owner:** Workflow/schema owner.
- Verify deployed `AgentOutput.status` enum (e.g., `success | failed`) and existing non-success path. Do not silently add `needs-human` or another enum. Record `INSUFFICIENT_CONTEXT` in gaps and `execution_summary` when blocking context is missing.
- Version and align `value_score.status` (`proposed | auto-scored | confirmed`), `proposed_score` and `score` (`number | null`), `job_size.proposed` and `effort.proposed` (`number | null`), RICE effort `unit`, and evidence/reasoning field types across generators, evaluators, S3 artifacts, and uploader.
- Do not silently change strict schemas; partial non-success content only if deployed contract permits it. Preserve established error/retry and S3 handoff rules.

**G8 — Feature comparison scope**
- **Owner:** Product Owner and Feature Decomposer workflow owner.
- Prefer backlog-wide candidate comparison and valid references. If only siblings are accessible, set `comparison_scope: parent-epic`, disclose limitation, and set calibration independently.
- Compare Job Size/Effort with same-level delivery references or approved rubric. Do not claim cross-Epic comparability or confirmed ranking from a limited set. Human session or separately approved process reconciles cross-Epic scoring.

**G9 — Incomplete evidence versus blocking context**
- **Blocking:** Invalid/unavailable PRD, unresolved required model/backlog/automation configuration, missing required parent scoring context, invalid output schema. Use schema-compatible non-success and prevent unsupported handoff.
- **Nonblocking:** Missing individual factor evidence, sizing comparables/rubric, reference items, or optional sizing details may yield partial proposal when contract permits. Use `proposed: null`, `status: proposed`, `proposed_score: null`, `score: null`, and precise `items.gaps`.
- No defaults or fabricated values. RICE Confidence below `0.5` requires discovery, not automated scoring.

**G10 — Fixed-date consistency**
- Include `fixed_date: {date, source} | null` in all model/level payloads. Feature inherits a parent deadline only when necessary to meet it and with exact source/date. Evaluator checks necessity and citation; otherwise `null`.
- Never infer deadlines from broad urgency or current date.

## Evidence-reference contract

- Every numeric factor must cite actual item-specific source, source ID where available, supported claim, and reasoning for relative magnitude. Preserve PRD/OKR/risk identifiers.
- Sizing references must name confirmed comparator and size/effort with relevant delivery characteristics, or approved rubric identifier/version and applied criteria. Counts alone are insufficient.
- Use the deployed `evidence` field type (structured reference or precise identifier); do not silently alter schema. Evaluator and uploader must agree on representation.
- `proposed_score` and `score` are arithmetic outputs, not separately estimated values. No unsupported numeric factors, fabricated sources, or placeholder production evidence.

## Operational prerequisites

1. Product Owner records backlog model, PI, comparison context, automation authorization, and any RICE exception.
2. Jira administrator and standard owner approve distinct automated and confirmed score mappings and attribution.
3. Product team provides PRD outcomes, constraints, risks, and traceable evidence.
4. Product Owner curates reference items where available; delivery representatives provide same-level sizing comparables or approve versioned sizing rubrics.
5. RICE backlog defines Effort unit; oversized work is split before scoring.
6. Evaluators validate factor evidence, arithmetic, status, and model-specific rules.
7. Human confirmation, when performed, records actual reviewer/date and adjustments.
8. Named PI/release timebox supports MoSCoW and score currency; Jira dependencies and release/Requirement trace are maintained.
9. RTE/PO reserve enabler/debt capacity and record fixed dates.
10. Schema owner aligns generator, evaluator, Feature Decomposer, S3 artifacts, and uploader before activation.

**Governance note:** Automated `score` and `auto-scored` are proposed changes to the supplied hand-off policy, not claims of current approval. The proposed/confirmed Jira separation remains an extension to `wow.jira-workflow-standard` until formally adopted.
