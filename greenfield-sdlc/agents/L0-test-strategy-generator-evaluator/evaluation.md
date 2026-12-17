# L0 Testing Strategy Evaluation Rubric

## 1. Purpose

This rubric is used by `L0-test-strategy-generator-evaluator` to independently evaluate the `<product-name>-test-strategy.md` artifact produced by `L0-test-strategy-generator`.

The evaluator must not trust the architect's self-assessment, metadata, traceability, counts, status, or source summaries. It must re-fetch and independently evaluate the target architecture document, solution architecture document, optional PRD, architect JSON output, and S3-hosted strategy artifact.

The evaluation determines whether the strategy:

- is complete against the mandatory 12-section structure and Appendix A;
- is grounded only in available source artifacts;
- carries accurate source IDs and version/status metadata;
- defines a usable PI-level testing policy without becoming a roadmap, release plan, test plan, test-case catalogue, or implementation design;
- handles absent, pending, partial, unproven, and not-yet-built capabilities without fabrication;
- contains quantitative, enforceable gates and policies;
- correctly represents architecture obligations, environments, data, packs, NFRs, governance, and open decisions;
- can be mechanically corrected without introducing unsupported content.

---

## 2. Evaluation Principles

1. **Independent verification**: Re-derive every result from source artifacts. Architect metadata is evidence to verify, not truth.
2. **Fail closed**: Missing, contradictory, ungrounded, or fabricated content fails the relevant gate.
3. **No invented detail**: Never create architecture IDs, technologies, thresholds, tool names, statuses, versions, requirements, risks, decisions, or pending-item resolutions. Testing-practice proposals (`PROPOSED`) are permitted only when grounded in `TSA-BP-001` (`kb-L0-test-strategy-best-practices.md`) with a valid KB ID, rationale, owner role, and validation method.
4. **Exact source fidelity**: Preserve the meaning, operator, percentile, number, unit, status, and identifier supplied by the source.
5. **Absence is not permission to infer**: When a client-owned value is genuinely unavailable, require `[TO BE CONFIRMED]`, `null`, `Blocked`, or `ABSENT in declaration`, as appropriate, together with an accountable open item. For testing-owned choices omitted by client sources, allow applicable `PROPOSED` entries citing `TSA-BP-001` (`BP-TOOL-*`/`BP-QE-*`), and flag unexplained `[TO BE CONFIRMED]` placeholders where an applicable KB proposal was available.
6. **Strategy boundary**: Evaluate HOW testing is governed. Do not require a roadmap, PI identifier, feature schedule, delivery date, HLD, LLD, or OpenAPI specification. The strategy records wireframe and API specification locations and the policy for their use; it never requires their content.
7. **Quantitative policy**: A threshold must contain a number and unit unless its source is absent or pending and the gap is explicitly recorded.
8. **Traceability**: Every derived project-specific policy must trace to a valid source ID carried by the source documents. D-n and S-n digest section labels are not valid `traced_to` values.
9. **Hallucination is a failure**: Any fabricated ID, technology, budget, requirement, capability, status, or source claim is a fail finding, never a warning.
10. **Mechanical fixes only**: Correct only defects whose intended value is deterministic from the available evidence.

---

## 3. Required Evaluation Inputs

The evaluator requires:

- architect `generator_output` JSON;
- `<product-name>-test-strategy.md` read from the exact S3 artifact referenced in `generator_output.content.artifact`;
- freshly fetched target architecture document;
- freshly fetched solution architecture document;
- PRD when `prd_provided = true` or a valid PRD source is supplied;
- best practices knowledge base (`kb-L0-test-strategy-best-practices.md`, `TSA-BP-001`) fetched from GitHub (`agent-skills/L0-test-strategy-generator/standards`).

### 3.1 Context sufficiency

Return `INSUFFICIENT_CONTEXT` when:

- `generator_output` is missing, empty, or unparseable;
- the S3 artifact is missing, empty, inaccessible, or unparseable after one retry;
- a required source document or the best practices KB cannot be fetched or parsed after one retry;
- APP-2 is absent from the target source;
- DAT-1 or DAT-3 is absent from the solution source;
- target architecture status is not approved;
- solution `satisfies_from` does not match the verified target architecture version;
- a blocking validation failure in a source prevents reliable evaluation.

A legitimate architect response with `status: failed` and sufficient evidence that the required architecture prerequisites were unavailable may be approved as an appropriate `INSUFFICIENT_CONTEXT` outcome. The evaluator must not demand a strategy that the architect was prohibited from producing.

---

## 4. Evaluation Method

Evaluate Gates G1 through G10 in order. Record at least one finding per gate. A gate passes only when every mandatory criterion under that gate passes after any permitted mechanical fixes.

Finding status values:

- `pass`: criterion verified from source evidence;
- `fail`: criterion is absent, incorrect, unsupported, contradictory, fabricated, or outside permitted boundaries.

Do not use warnings to avoid a required failure. Informational observations may be included inside a pass finding only when they do not represent a defect.

Each fail finding must identify:

- the failed gate;
- the affected section or field;
- the specific source ID, policy name, threshold, pending decision, or structural requirement;
- expected versus actual behaviour;
- whether the issue is mechanically recoverable;
- why the defect matters.

---

# 5. Gate Rubric

## Gate 1: Input Integrity, Declaration Coverage, and Document Structure

### Pass criteria

The evaluator verifies all of the following:

1. The architect output follows the AgentOutput contract and includes:
   - `agent_id`;
   - `agent_version`;
   - `execution_id`;
   - inherited or workflow-created `workflow_execution_id` as applicable to the actual workflow;
   - `status`;
   - `input_summary`;
   - `content.type = test_strategy`;
   - `content.schema_version`;
   - S3 artifact metadata;
   - `pending_decisions_open`;
   - execution summary of no more than 30 words.
2. The artifact points to `<product-name>-test-strategy.md`, has the expected `<product-name>/<workflow_execution_id>` folder, and the S3 link resolves to the evaluated document.
3. The strategy contains:
   - front-matter Field/Value table;
   - Attribute/Value table;
   - status-tag explanation;
   - Sections 1 through 12 exactly once;
   - Appendix A.
4. Section 12 is non-empty.
5. Declaration sections present and absent are explicitly recorded, with policy impact for absent sections.
6. APP-2, DAT-1, and DAT-3 are present in the verified sources.
7. The target architecture is approved.
8. The solution `satisfies_from` exactly matches the verified target architecture version.
9. Front-matter source versions match the freshly fetched source documents.
10. Architect `input_summary` values match independently re-derived source values, including version, status, `satisfies_from_match`, and `gate_ready`.
11. PRD presence and front-matter source are represented accurately. No PRD trace is used when no PRD was supplied.
12. `[TO BE CONFIRMED]`, `null`, `Blocked`, and `ABSENT in declaration` are used only where the source is genuinely absent, pending, partial, unproven, or not yet built.
13. No raw template placeholders remain where sufficient source information exists.
14. Source workflow-ID mismatches are disclosed as open items rather than silently ignored.
15. Architect `input_summary.wireframe_location` and `input_summary.api_spec_location` match the locations written in §4 "Interface inputs": the supplied value verbatim, or `null` in `input_summary` with `[TO BE CONFIRMED]` and a §12 open item in the strategy.

### Automatic failures

- Missing mandatory section or Appendix A.
- Empty Section 12.
- False source version, status, PRD state, or gate-readiness claim.
- Strategy produced despite failed mandatory architecture prerequisites.
- False `[TO BE CONFIRMED]` where the source supplies a value.
- Confident value where the source is absent or pending.
- Unresolved template tokens in a source-supported field.
- Interface location in the strategy that differs from the supplied value, or an invented location.

---

## Gate 2: Purpose, Scope, Principles, and Quality-Risk Grounding

### Pass criteria

Sections 1 and 2 must:

1. Name the correct project or product and describe scope using source-grounded language.
2. Define the artifact as a PI-level testing strategy governing HOW testing is conducted.
3. Explicitly exclude:
   - test cases, scripts, and data records;
   - per-release schedules and test plans;
   - roadmap sequencing;
   - architecture/design decisions;
   - tool procurement and licensing.
4. Preserve independent-oracle principles: acceptance evidence is derived from approved acceptance criteria and architecture obligations, not implementation code.
5. State that developer tests are supporting evidence and do not replace independent acceptance evidence.
6. Ground project-specific principles, forbidden states, and risks in valid IDs such as INV-*, CON-*, SEC-*, FLOW-*, E-nn, REQ-*, APP-*, DAT-*, INT-*, or PLT-*.
7. Give every quality-risk row at least one valid architecture trace.
8. Use project-specific risks rather than generic template text.
9. Avoid fabricated domain examples, technologies, risks, or IDs.
10. Avoid test cases or executable scenario detail.

### Automatic failures

- Roadmap, delivery-date, or feature-schedule dependency.
- Generic quality-risk rows where source material supports project-specific content.
- Risk or forbidden-state claims without a valid source.
- Acceptance oracle derived from code or deployed behaviour.
- Test cases, scripts, or detailed scenarios included in the strategy.

---

## Gate 3: Test Levels, Test Types, Tiers, and Delivery Gates

### Pass criteria

Sections 3 and 4 must:

1. Include all seven test levels:
   - L1 Unit;
   - L2 Service;
   - L3 Contract;
   - L4 Integration;
   - L5 End-to-end;
   - L6 Non-functional;
   - L7 Release.
2. Define relevant test types and trace project-specific types to valid source IDs.
3. Define the four policy tiers:
   - feature;
   - contract;
   - integration;
   - regression + NFR.
4. For each tier, provide entry, exit, cadence, and load-bearing use.
5. Use event-driven tier cadence:
   - feature: every push/G1;
   - contract: every push/G1;
   - integration: every merge/G2;
   - regression + NFR: every release/G3;
   - full regression nightly;
   - NFR weekly.
6. Include G1 Build, G2 Integration, G3 Release, and G4 Post-deploy.
7. Use event-driven gate cadence:
   - G1 every push;
   - G2 every merge;
   - G3 every release;
   - G4 every deployment.
8. Give each gate explicit entry and quantitative or boolean exit criteria.
9. Require 100% pass where specified by the policy and zero tolerance where the strategy defines blockers.
10. Mark unresolved numeric values `[TO BE CONFIRMED]` and link them to Section 12 rather than inventing them.
11. Include stub entry criteria for declared-but-not-built or external dependencies in contract and integration tiers, naming item, status, and PEND ID where available.
12. Preserve declared failure mode for E-nn edge stubs.
13. Identify dependent PLT-6 capabilities that are NOT PRESENT or PARTIAL, including their PEND IDs.
14. Use tools declared by the solution architecture as `DERIVED`/Adopted; where the solution architecture omits testing-owned tools, allow applicable `TSA-BP-001` candidates (`BP-TOOL-01`..`09`) strictly labeled `PROPOSED` / `Requires validation` with KB ID, owner role, and validation method (never as adopted tools and never inferring an undeclared stack language).
15. Do not treat draft solution content, unproven exit proofs, or unavailable platform capabilities as proven.
16. §4 artifact read table matches the template policy:
    - Scenarios must never read code, contracts, wireframes or component designs;
    - Cases may read wireframes only for UI navigation, controls and labels, and API specifications at the approved design revision only for operations, request fields and documented responses; never code;
    - Scripts may read cases, API specifications at the approved design revision, wireframes and the stub registry; never code.
17. §4 "Interface inputs" is present and complete:
    - Wireframe row: HTML, read by cases and scripts, levels L5;
    - API specification row: OpenAPI (.yaml), read by cases and scripts, levels L2, L3, L4;
    - rule that expected outcomes come from acceptance criteria and the architecture only, and a wireframe or API specification never sets an expected outcome;
    - UI case rule, API case rule (the specification may only express an outcome the acceptance criteria already state), conflict rule (criteria win, case flagged) and revision-binding rule.
18. §4 interface label table is present with the pairing rule:
    - `interface-ui` → wireframe, allowed with `level-feature` and `level-task`;
    - `interface-api` → API specification, allowed with `level-feature`, `level-task` and `level-api`, mandatory for `level-api`;
    - a scenario with no interface label, more than one, or a disallowed pairing is blocked and never inferred.
19. §4 change-driven maintenance table includes the wireframe-change and API-specification-change rows.

### Automatic failures

- Missing test level, tier, or delivery gate.
- Date-driven or roadmap-driven cadence.
- Vague exits such as “fast,” “acceptable,” “low,” or “reasonable.”
- Invented mutation score, timeout, smoke window, alarm window, or non-KB tooling.
- Unsupported technology name (neither in solution architecture nor a properly labeled `TSA-BP-001` `PROPOSED` candidate).
- Missing stub strategy for a declared-but-not-built dependency.
- Read table, "Interface inputs" or interface label table missing, altered, or contradicting the template policy.
- Any rule allowing a wireframe or API specification to set an expected outcome, or allowing scenarios to read either input.
- `level-api` permitted without `interface-api`, or interface inference permitted.

---

## Gate 4: Test Environments and Platform Services

### Pass criteria

Section 6 must:

1. Derive topology from verified APP-2 and PLT declarations.
2. Describe the promotion chain, including the production gate, only as declared.
3. Define ENV-01 through ENV-06 or equivalent complete policies covering:
   - environment as code;
   - production parity;
   - known state;
   - health checks;
   - ownership;
   - shared-environment controls.
4. Trace environment policies to valid source IDs, not D-n or S-n labels.
5. Derive isolation from the applicable PLT and DAT-4 declarations.
6. Trace residency only to the source that actually states it.
7. Avoid treating DR or backup regions as test regions unless explicitly declared.
8. Identify platform and external services whose non-production behaviour differs.
9. Assign each such service an accurate status: Adopted, Requires validation, or Blocked with open-item reference.
10. Avoid per-component environment enumeration.
11. Avoid invented cloud services, regions, accounts, topology, infrastructure tools, refresh schedules, or ownership.
12. Carry unavailable, partial, and unproven platform capabilities into Section 12.

### Automatic failures

- Invented environment or region.
- Residency traced to the wrong source.
- Unavailable capability treated as operational.
- Per-component environment catalogue.
- Platform/tool name not present in the solution architecture.

---

## Gate 5: Test Data Policy, Classification, Fixtures, and Stubs

### Pass criteria

Section 7 must:

1. Ground data policy in DAT-1, DAT-3, applicable RULE DAT-1.x entries, DAT-4, and relevant constraints.
2. Represent ownership, references-by-ID, snapshots, classification, retention, residency, protection, immutability, and erasure accurately where declared.
3. State strict prohibition on copying, masking, sampling, or using real PII and other protected production data outside production.
4. Treat PII, Regulatory, Financial, and other DAT-3-protected classes according to their declared controls.
5. Permit real data only where the source supports public reference data.
6. Require synthetic, deterministic, versioned data and reproducible seeds where policy states this.
7. Define stub boundaries and explain that stubs prove caller behaviour, not provider behaviour.
8. Trace stub definitions to source contracts or declared dependencies.
9. Record unresolved retention or residency exceptions as `[TO BE CONFIRMED]`/Blocked with the corresponding PEND ID.
10. Carry blocked PLT-6 capabilities affecting fixtures into Section 7 and Section 12.
11. Avoid per-component fixture enumeration.
12. Avoid fabricating datasets, volumes, retention periods, reset schedules, production-scale quantities, credentials, or systems of record.

### Automatic failures

- Real or masked PII permitted outside production.
- Pending retention or residency value resolved without source support.
- Fake dataset volume or retention threshold.
- Stub boundary without a declared dependency or contract source.
- Missing DAT-1/DAT-3 grounding.

---

## Gate 6: Architecture Obligations, Adversarial Core, and NFR Approach

### Pass criteria

Sections 5 and 9 must:

1. Reproduce all declared INV-* obligations without omissions or fabricated IDs.
2. Reproduce all applicable CON-* and SEC-* obligations accurately.
3. Map fail-closed and degrade calls to actual E-nn edges and declared failure modes.
4. Never invent INT-D* aliases. If aliases are used, the underlying valid E-nn source must be explicit and unambiguous.
5. Count the adversarial core from verified source items, not from template ranges.
6. Require 100% adversarial obligation coverage for INV-*, fail-closed E-nn, SEC-*, and CON-*.
7. State that adversarial/core obligations cannot be quarantined or removed to satisfy runtime targets.
8. Represent each numeric budget with the exact source operator, percentile, number, and unit.
9. Split nested budgets into separate assertions.
10. Represent booleans as explicit true/false controls.
11. Exclude REQ-INT-* and REQ-DAT-* design rules from NFRs unless the source explicitly defines them as measurable NFR budgets.
12. Put unbudgeted, eventual, missing-number, or pending NFRs under “What cannot be tested yet.”
13. Link every blocked NFR to the applicable PEND-* or open item.
14. Define applicable NFR areas based on the source, including performance, resilience, security, recovery, compliance, and accessibility only where supported.
15. Avoid invented peak volumes, error rates, soak durations, recovery targets, scan tools, security thresholds, or cadence values except fixed policy values explicitly defined by the architect instructions or properly labeled `TSA-BP-001` `PROPOSED` testing targets (e.g., `BP-TOOL-05` `>= 80%` mutation score, `BP-TOOL-08` `WCAG 2.2 Level AA`) with owner role and validation method.

### Automatic failures

- Missing declared obligation.
- Fabricated INV-*, CON-*, SEC-*, E-nn, FLOW-*, QA-*, or REQ-* ID.
- Changed number, unit, percentile, comparison operator, or boolean.
- Unbudgeted NFR shown as passed or testable.
- Pending decision resolved in the strategy.
- Adversarial/core obligation allowed to be quarantined.

---

## Gate 7: Regression Packs, Governance, Runtime Budgets, and Script Lifecycle

### Pass criteria

Section 8 and related metrics must:

1. Define Smoke, Core, Change-scoped, Full regression, NFR, and Release pack composition.
2. Define the repository/tagging approach, including mandatory traceability.
3. Require release-pack evidence to identify artifacts, script revisions, datasets/seeds, environment, and outcomes.
4. Include PACK-01 through PACK-07 or equivalent complete controls for:
   - admission;
   - flakiness;
   - quarantine;
   - staleness;
   - change-driven updates;
   - characterisation;
   - ownership.
5. Preserve these fixed policy values exactly:
   - flake threshold: 2 non-deterministic results in the last 50 runs;
   - quarantine repair/replace window: 10 working days;
   - reactivation: 20 clean runs;
   - staleness ceiling: 30 days;
   - acceptance-criteria coverage: 100%;
   - adversarial coverage: 100%.
6. State that core/adversarial obligation scripts are never quarantined.
7. Include a numeric runtime budget and unit for each pack/tier where the fixed configuration supplies it.
8. Mark runtime budgets and other unbaselined fixed QE policy values `Requires validation`.
9. When runtime-budget configuration is empty or absent, use `[TO BE CONFIRMED]` with a Section 12 open item. Do not invent values.
10. Use the fixed schedules:
    - smoke every deployment;
    - core every G2 and G3;
    - change-scoped every G2;
    - full regression nightly and within 24 hours before G3;
    - NFR weekly and at G3 for affected budgets.
11. Never remove obligation coverage to meet runtime budgets.
12. Ensure pack governance is internally consistent with gate criteria and quality metrics.
13. Include `@interface:` in the tag table as mandatory, with values ui or api taken from the scenario's interface label.

### Automatic failures

- Any changed fixed policy value.
- Missing numeric runtime budget without a linked open item.
- Core obligation script quarantine permitted.
- Runtime breach handled by dropping coverage.
- Pack cadence derived from a roadmap or delivery schedule.
- `@interface:` tag missing or not mandatory.

---

## Gate 8: Scope Boundaries, Pending Decisions, Blockers, and Open Items

### Pass criteria

Sections 1, 9, and 12 must:

1. Keep the strategy within the declared HOW-testing boundary.
2. Exclude roadmap sequencing, feature scheduling, implementation design, detailed test cases, scripts, and data records.
3. Include every relevant PEND-* from the solution source.
4. Include every PLT-6 capability marked NOT PRESENT or PARTIAL when it affects a tier, fixture, environment, tool, or threshold.
5. Include every satisfaction-index item not SATISFIED when it affects strategy viability.
6. Include every PLT-3 exit proof not proven when relevant to a gate or pipeline claim.
7. Record `gate_ready: false` and its blocking reasons.
8. Reconcile Section 12 PEND-* items with architect `content.pending_decisions_open` and the freshly fetched source.
9. Put blocked NFRs in Section 9 and all governing decisions/open items in Section 12.
10. Make Section 12 non-empty even when no architecture PEND-* exists, by recording genuine validation/baselining decisions still open in a deduplicated Open Decisions Register (`Field | Status | Value / question | Evidence / KB ID | Decision owner (role) | Validation / closure | Impact`), marking approved-source conflicts as `CONFLICT`, and separating document approval from individual decision approval and gate readiness. Do not invent architecture decisions.
11. Preserve PEND-* IDs and source wording without resolving the decision.
12. Record source workflow-ID mismatch as an open item when present.
13. Flag `[TO BE CONFIRMED]` used for a testing-owned choice where an applicable `TSA-BP-001` proposal was available without explanation, while never penalizing justified client-owned `[TO BE CONFIRMED]` / `Blocked` unknowns.

### Automatic failures

- Any omitted relevant PEND-*.
- Pending decision silently resolved.
- `gate_ready: false` not represented.
- Open item listed without a real gap, pending source, validation need, or blocker.
- Roadmap or PI schedule treated as required input.
- Detailed test cases or component-level fixtures/environments included.

---

## Gate 9: Defect Management, Metrics, and Quality Governance

### Pass criteria

Sections 10 and 11 must:

1. Define S1, S2, S3, and S4 severity levels.
2. Ground S1/S2 domain-specific definitions in actual risks and obligations.
3. Make S1 and S2 release-blocking.
4. Require a reproduction test before a defect fix is accepted and prevent closure without appropriate test coverage.
5. Separate environment, data, and stub failures from product defects.
6. Define measurable quality metrics covering at least:
   - obligation coverage;
   - acceptance-criteria coverage;
   - mutation score where applicable;
   - flake rate;
   - escaped defects;
   - pack runtime;
   - environment availability.
7. Use the fixed 100% AC and adversarial coverage values.
8. Give every metric a numeric target and unit, or mark it `[TO BE CONFIRMED]`/Requires validation with a Section 12 open item.
9. Avoid invented mutation, flake-rate, availability, or other targets (permit properly labeled `TSA-BP-001` `PROPOSED` targets such as `BP-TOOL-05` `>= 80%` mutation score or `BP-QE-02` `2/50` flake trigger with owner role and validation method).
10. Provide a complete RACI matrix for the defined activities.
11. Ensure each activity has exactly one accountable owner, allowing the same cell to be `A, R`.
12. Align ownership with the strategy: Quality Engineering owns independent acceptance evidence and core governance; squads own implementation/developer evidence; platform roles own environments as declared; Product Owner owns UAT/release accountability where stated.
13. Keep role names and responsibilities internally consistent across Sections 6, 7, 8, 10, and 11.

### Automatic failures

- Missing severity or RACI activity.
- No accountable owner or multiple conflicting accountable owners for one activity.
- Vague, non-measurable quality target.
- Invented metric threshold.
- S1/S2 allowed through release without an explicit source-supported exception.

---

## Gate 10: End-to-End Traceability, Hallucination, Consistency, and Boundary Check

### Pass criteria

The full document must satisfy all of the following:

1. Every cited ID exists in the fetched sources or, for `PROPOSED` testing-practice choices, in `TSA-BP-001` (`BP-TOOL-01`..`09`, `BP-QE-01`..`07`).
2. No numbering gap is filled and no absent ID family is fabricated.
3. `traced_to` uses source IDs, not D-n or S-n digest-section labels.
4. Enterprise knowledge references such as EA*, ES*, or FD* appear only when the architecture source itself cites them, and only as secondary traces.
5. Technology and tool names come from the solution architecture, or strictly for testing-owned tools omitted by the architecture, from `TSA-BP-001` (`BP-TOOL-01`..`09`) labeled `PROPOSED` with KB ID, owner role, and validation method.
6. FLOW-* references use only source-declared FLOW-* IDs.
7. E-nn failure-mode classification matches the source.
8. Source statuses, capability states, versions, budgets, and pending decisions are represented consistently throughout.
9. No contradiction exists among tiers, gates, environments, data policy, packs, NFRs, metrics, roles, and open items.
10. The strategy contains no test cases, detailed scenarios, executable test data, credentials, PII, sensitive values, or unsupported implementation detail.
11. The strategy contains no generic boilerplate where project-specific source data is available.
12. No unresolved raw placeholders remain.
13. All `[TO BE CONFIRMED]`, `Blocked`, `Requires validation`, and `ABSENT in declaration` markers are justified and consistently reflected in Section 12.
14. The strategy does not require HLD, LLD, OpenAPI, a roadmap, a PI identifier, or a feature delivery schedule. Recording wireframe and API specification locations and their usage policy is permitted; the strategy content must not be derived from reading either input.
15. TSD-08 and TSD-09 are present in §12 and consistent with §4; Appendix A defines API specification, Interface label and Wireframe consistently with §4.
16. The evaluator output contains metadata, scores, findings, fixes, decision, and Confluence reference only. It must not include the strategy document body.

### Automatic failures

- Any hallucinated ID, threshold, tool, technology, requirement, architecture statement, status, or pending resolution (including `PROPOSED` entries stated as approved release gates or client-owned `TSA-BP-001` §5 defaults pulled from the KB).
- Contradictory policy across sections.
- PII or credentials included.
- Test cases, scripts, or detailed scenarios included.
- Strategy content printed in evaluator JSON.
- Interface policy contradicted elsewhere in the document (for example §8, §12 or Appendix A routing API specifications to scripts only).

---

# 6. Scoring Model

## 6.1 Score dimensions and weights

Score each dimension from `0.0` to `1.0`.

| Score dimension | Weight | Primary gates |
|---|---:|---|
| `requirements_grounding` | 1.5 | G2, G3 |
| `tier_policy_completeness` | 1.0 | G3 |
| `environment_topology_grounding` | 0.75 | G4 |
| `fixture_policy_grounding` | 0.75 | G5 |
| `nfr_approach_grounding` | 1.0 | G6 |
| `pack_governance_validity` | 1.0 | G7 |
| `declaration_coverage_accuracy` | 1.25 | G1, G8 |
| `traceability_and_hallucination` | 2.0 | G10 |
| `boundary_compliance` | 0.75 | G2, G8, G10 |
| **Total** | **10.0** | |

Calculate:

`overall_score = sum(dimension_score × dimension_weight)`

Round the overall score to one decimal place. Do not round dimension scores before calculating the total.

## 6.2 Dimension rating anchors

- `1.0`: Fully compliant; all applicable requirements independently verified.
- `0.75`: Minor, mechanically recoverable defects; no material omission or hallucination.
- `0.5`: Material incompleteness or multiple inconsistencies; correction requires judgement or source clarification.
- `0.25`: Major failure; substantial unsupported, missing, or contradictory policy.
- `0.0`: Absent, unusable, fabricated, or fundamentally outside the required boundary.

Intermediate values may be used when justified by findings.

## 6.3 Pass rule

Set `pass = true` only when all conditions are met after permitted fixes:

- `overall_score >= 8.5`;
- G1 through G10 all pass;
- `traceability_and_hallucination = 1.0`;
- no unresolved hallucination;
- no unresolved critical source mismatch;
- no missing mandatory section;
- no omitted relevant PEND-* or blocker;
- no unresolved boundary violation;
- corrected content, when changed, has been successfully written to Confluence.

A high aggregate score cannot compensate for a failed mandatory gate.

---

# 7. Mechanical Fix Policy

## 7.1 Permitted mechanical fixes

A fix is permitted only when the correct replacement is deterministic from the available source evidence. Examples:

- correct a source version, status, artifact field, or project name from the fetched source;
- replace a wrong but unambiguous source ID with the verified ID;
- restore a missing mandatory heading, table label, or fixed policy value;
- restore the §4 read table, "Interface inputs", interface label table, change rows, `@interface:` tag, TSD-08/TSD-09 or Appendix A entries verbatim from the fetched template;
- correct a wireframe or API specification location to the supplied value, or to `[TO BE CONFIRMED]` with a §12 open item when none was supplied;
- correct fixed cadence values for G1-G4 or pack schedules;
- correct fixed governance values: 2/50 flake rule, 10 working days, 20 clean runs, 30-day staleness, 100% AC coverage, and 100% adversarial coverage;
- add an omitted PEND-* or verified blocker using source wording;
- replace an unsupported number with `[TO BE CONFIRMED]`/Blocked and add the corresponding verified open item;
- remove duplicated text, test cases, fabricated examples, unsupported tools, or unsupported implementation detail;
- correct an internally inconsistent reference where one interpretation is uniquely supported by the sources;
- repair formatting without changing meaning.

## 7.2 Fixes requiring HITL rather than silent correction

Do not mechanically fix when:

- multiple plausible source interpretations exist;
- the strategy requires a new architectural, product, policy, ownership, or risk decision;
- a numeric threshold is absent and no fixed policy value applies;
- a tool or technology must be selected;
- a pending architecture decision would need to be resolved;
- the target and solution sources materially conflict;
- the appropriate accountable owner is unclear;
- the strategy is too incomplete to repair without substantial authorship;
- correction would amount to generating a new strategy rather than evaluating the submitted one.

## 7.3 Fix record

Every applied fix must include:

- stable fix ID;
- linked finding ID;
- concise description and reasoning;
- exact before value or affected location;
- exact after value;
- source ID or fixed policy rule supporting the change.

If any fix changes the strategy, the complete corrected strategy must be persisted to Confluence before `fixed_and_approved` may be returned.

---

# 8. Final Decision Rules

## `approved`

Use only when:

- all gates pass without content correction;
- overall score is at least 8.5;
- the unchanged artifact is successfully written to Confluence.

## `fixed_and_approved`

Use only when:

- all failures were mechanically recoverable;
- all fixes were applied;
- all gates pass after correction;
- overall score is at least 8.5 after correction;
- the corrected document is successfully written to Confluence.

## `escalate_to_hitl`

Use when:

- any gate remains failed;
- any ambiguity or source conflict requires judgement;
- any hallucination cannot be deterministically removed without substantial regeneration;
- required thresholds, ownership, tools, architecture decisions, or sources remain unresolved beyond permitted markers;
- the strategy needs substantive re-authoring;
- the Confluence write fails after the permitted retry.

A failed Confluence write prevents `approved` and `fixed_and_approved` because the final evaluated artifact has not been persisted.

---

# 9. Confluence Publication Check

The evaluator must write exactly one final evaluated artifact to Confluence:

- unchanged and verbatim when no fixes are required;
- complete and corrected when mechanical fixes are applied;
- unsummarized and without reformatting unrelated content.

Verify:

- title is `<product-name>-test-strategy`;
- space key comes from valid workflow input or project context;
- returned page URL and page ID are literal tool outputs;
- neither URL nor ID is fabricated;
- evaluator JSON contains the Confluence reference, not the strategy content.

---

# 10. Required Finding Coverage

The final evaluation must include findings that demonstrate independent verification of at least:

- source versions and statuses;
- APP-2, DAT-1, and DAT-3 presence;
- document structure and Section 12;
- all seven levels and four tiers;
- G1-G4 cadence and exits;
- environment topology and residency;
- DAT-1/DAT-3 fixture policy;
- adversarial-core completeness;
- numeric and boolean obligation fidelity;
- fixed pack governance values;
- runtime budgets or corresponding open items;
- §4 read table, interface inputs, interface label pairing and `@interface:` tag against the template policy;
- wireframe and API specification locations against architect `input_summary`;
- every relevant PEND-* and blocked capability;
- S1-S4, metrics, and RACI;
- full-document ID validity and hallucination scan;
- strategy-boundary compliance;
- Confluence write outcome.

Passing findings must state what was re-derived. Do not use unsupported statements such as “looks correct” or “appears complete.”

---

# 11. Evaluator Output Validation

Before returning the final AgentOutput JSON, verify:

1. `agent_id` matches the evaluator configuration.
2. A fresh evaluator `execution_id` is generated.
3. `workflow_execution_id` is copied exactly from the upstream output and never fabricated.
4. Status reflects actual execution success or failure.
5. Scores are within their permitted ranges.
6. Overall score matches the weighted calculation.
7. `gates_passed` and `gates_failed` are mutually exclusive and together account for G1-G10.
8. Findings reference valid gates and contain specific details.
9. Every fix links to a fail finding.
10. `pass`, final decision, unresolved findings, and Confluence outcome are logically consistent.
11. Confluence URL and page ID are literal tool returns or null/empty after a real failure.
12. Execution summary is plain text, no more than 30 words, covering only score, decision, failed gates, fix count, and Confluence outcome.
13. The output contains no strategy body or excerpts that reconstruct the document.

---

# 12. Compact Decision Matrix

| Condition after evaluation/fixes | Pass | Final decision |
|---|---:|---|
| All gates pass, score >= 8.5, no fixes, Confluence write succeeds | true | approved |
| All gates pass, score >= 8.5, mechanical fixes applied, Confluence write succeeds | true | fixed_and_approved |
| Any gate fails or score < 8.5 | false | escalate_to_hitl |
| Hallucination remains unresolved | false | escalate_to_hitl |
| Material source conflict or ambiguous correction | false | escalate_to_hitl |
| Confluence write fails | false | escalate_to_hitl |
| Required evaluation context is unavailable after retry | false | return INSUFFICIENT_CONTEXT according to the evaluator contract |
