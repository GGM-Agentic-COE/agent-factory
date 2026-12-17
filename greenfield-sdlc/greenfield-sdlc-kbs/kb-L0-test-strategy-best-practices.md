# Test Strategy Architect: Best Practices Knowledge Base

**KB ID:** TSA-BP-001  
**Version:** 1.0  
**Scope:** Reusable, client-agnostic guidance for test strategy generation and evaluation  
**Status:** Guidance, not client approval  
**Applies to:** Test Strategy Architect and Test Strategy Evaluator

## 1. Purpose

Reduce avoidable `TO_BE_CONFIRMED` placeholders without inventing client requirements. This KB supplies recommended testing methods, candidate tools, initial quality thresholds, decision rules and evidence expectations. It does **not** override approved PRDs, architecture, contracts, security policies, regulatory obligations or explicit client choices.

## 2. Source precedence and resolution algorithm

Use this order for every strategy field:

1. **APPROVED / DERIVED:** Read the client's approved requirement, architecture, contract, policy or decision record. Copy the exact applicable value with document ID, version and section. If approved sources conflict, do not choose silently: mark `CONFLICT`, name both sources and escalate.
2. **PROPOSED:** If no authoritative client value exists and the field is within testing practice (tool selection, QE process, preliminary quality target), use a KB recommendation **only if its applicability conditions hold**. Label it `PROPOSED`, include rationale, KB entry ID, owner and validation method. Do not present a proposal as a release gate until approved.
3. **TO_BE_CONFIRMED:** If the field requires a product, business, architecture, security, legal, compliance, operational SLO or commercial decision, preserve the gap. State exact question, accountable decision role, source dependency/open-item ID, impact and required evidence.
4. **BLOCKED:** If the missing input or capability prevents a meaningful test or gate, mark that specific test/gate `BLOCKED`; never imply that stub verification proves the real provider or deployed control.
5. **NOT_APPLICABLE:** Use only when the system scope establishes that the practice is irrelevant. Give the reason.

**Never:** fabricate acceptance criteria, response-time SLOs, regulatory retention, data residency, contractual security controls, system ownership, service availability, RTO/RPO, actual production volumes, approval dates, environment readiness or named approvals.

**Output format for every unresolved/proposed field:**

| Field | Status | Value / question | Evidence / KB ID | Decision owner (role) | Validation / closure | Impact |
|---|---|---|---|---|---|---|
| API automation | PROPOSED | Playwright APIRequestContext if the project already uses TypeScript/Playwright | BP-TOOL-01 | QE Lead | Proof of concept in CI, approve toolchain | Scripts not yet standardized |
| Synchronous API timeout | TO_BE_CONFIRMED | What is the per-edge timeout and latency budget? | Architecture open item, e.g. PEND-07 | Solution Architect / SRE | Approved interface contract and measured budget | Timeout assertion BLOCKED |

## 3. Recommended tools (selection, not mandates)

### BP-TOOL-01 API functional automation
- **Candidates:** Playwright APIRequestContext for TypeScript/JavaScript stacks and shared UI/API workflows; REST Assured for Java; pytest + httpx for Python; Postman/Newman where collections already exist.
- **Choose based on:** service language, CI support, auth needs, maintainability, reporting and client licensing/security rules.
- **Evidence:** sample positive, negative, authorization and idempotency tests executed in CI; secrets externalized.
- **Status:** PROPOSED unless client tooling is approved. Do not infer the language from the architecture alone.

### BP-TOOL-02 UI automation
- **Candidates:** Playwright for modern browser journeys; Cypress where already standardized; Selenium where browser/grid constraints require it.
- **Practice:** stable role/label/test-id locators; isolated accounts; avoid arbitrary sleeps; accessibility checks alongside journeys.
- **Evidence:** representative login, happy path, denial and recovery flows on supported browsers.

### BP-TOOL-03 Contract and event schema testing
- **Candidates:** Pact for consumer-driven HTTP contracts; OpenAPI schema validation; AsyncAPI and JSON Schema / Avro schema compatibility checks for events.
- **Practice:** verify provider against every supported consumer; test backwards-compatible evolution and authentication declarations; version all event schemas.
- **Caution:** Pact alone does not prove end-to-end delivery, ordering or data semantics. If an event envelope field list is missing, escalate it rather than inventing one.

### BP-TOOL-04 Test dependencies and stubs
- **Candidates:** Testcontainers for PostgreSQL and compatible brokers; WireMock for HTTP stubs; Pact-generated stubs when contract fidelity is required.
- **Practice:** record stub contract revision, failure behavior and limitations; use real providers in integration tests when available.
- **Caution:** a stub validates the caller, not the provider.

### BP-TOOL-05 Mutation and property-based tests
- **Candidates:** Stryker (JavaScript/TypeScript), PIT (Java), mutmut (Python); Hypothesis (Python), jqwik (Java), fast-check (JavaScript/TypeScript).
- **Practice:** prioritize critical domain rules, monetary boundaries, dates, retries and invariants.
- **Provisional threshold:** `>= 80%` mutation score on changed critical domain modules, **PROPOSED**, after tool calibration and baseline; exclude generated code with documented rationale. This is a suggested starting policy, not a universal standard.

### BP-TOOL-06 Performance and resilience
- **Candidates:** k6 or JMeter for load; Locust for Python-heavy teams; Azure Chaos Studio or controlled fault injection for Azure-hosted systems.
- **Practice:** load at agreed peak, stress above peak, soak for a measured duration; capture p50/p95/p99, throughput, errors and dependency latency.
- **Do not invent:** peak users, transaction rate, latency SLO, error budget, soak duration, failure thresholds or RTO/RPO. Propose a measurement plan until these are approved.

### BP-TOOL-07 Security testing
- **Candidates:** OWASP ZAP for DAST, Trivy for image/dependency scanning, Gitleaks for secrets, Semgrep or CodeQL for SAST where approved.
- **Practice:** authorization/IDOR probes, authentication failures, secrets checks, dependency checks and a scoped penetration test for high-risk workflows.
- **Reference:** OWASP ASVS and OWASP API Security Top 10 as test-design checklists, not automatic proof of compliance.

### BP-TOOL-08 Accessibility
- **Candidate baseline:** WCAG 2.2 Level AA, **PROPOSED** unless the client specifies another standard; use axe-core automation plus manual keyboard and screen-reader review.
- **Caution:** automated scans cannot certify WCAG conformance; confirm jurisdiction, contractual level and exceptions.

### BP-TOOL-09 Results and evidence
- **Candidates:** Allure, JUnit XML in CI, Xray/Jira where adopted; object storage for immutable or controlled release evidence.
- **Record:** requirement/architecture trace, case and script revision, artifact digest, environment, synthetic-data seed, execution timestamp, outcome, defect and approver.
- **Caution:** evidence retention is a client governance decision, not a KB default.

## 4. Quality and governance practices

### BP-QE-01 Coverage
- Trace **100% of committed approved acceptance criteria** to tests, and **100% of applicable critical architecture obligations** to evidence. These are **PROPOSED QE policy targets**, not a claim that the requirements already exist or are testable.
- Cover success, rejection, authorization, boundaries, failure recovery, concurrency and replay where relevant.
- Do not turn architecture invariants into invented story acceptance criteria.

### BP-QE-02 Flaky tests
- Suggested trigger: **2 inconsistent outcomes in the last 50 identical-context executions**, PROPOSED.
- Quarantine only noncritical tests, assign an owner, keep failures visible, and require a clean-run reentry policy approved by QE.
- Critical security/compliance/invariant tests must not be silently excluded from release decisions.

### BP-QE-03 Runtime and suite composition
- Split into smoke, critical/core, change-scoped, full regression and NFR packs.
- Propose runtime budgets only **after** collecting CI timings over representative runs; report p50/p95 duration, variance and parallelism.
- A slow pack is parallelized or rescheduled, not reduced by dropping mandatory obligations.

### BP-QE-04 Release gates
- **Build:** unit/service/contract tests, static scans and secrets checks.
- **Integration:** deployed flows, consumer verification, failure modes and critical regression.
- **Release:** full regression, NFR evidence, open-defect review and required approvals.
- **Post-deploy:** safe smoke and monitoring with rollback criteria.
- Exact time windows, numerical thresholds and approval authority remain client decisions unless approved.

### BP-QE-05 Test data and environments
- Prefer deterministic synthetic identities, financial transactions and compliance records. Use public reference data where lawful and suitable.
- Isolate per-run datasets; record seeds and dataset versions; reset environments without violating immutability rules.
- Do not copy production personal data to lower environments unless a separately approved policy expressly permits it; client restrictions prevail.
- Test environment topology should be production-representative for relevant risks, but capacity and region are architecture decisions.

### BP-QE-06 Independent test oracle
- Scenarios derive expected behavior from approved acceptance criteria and architecture invariants, not implementation code.
- Cases may use approved flows, failure policy and data rules; executable scripts may additionally use API specs and wireframes to identify endpoints, locators and payloads.
- Keep the expected outcome independent of observed deployed behavior.

### BP-QE-07 API versus UI test-case detail
- **API cases:** approved behavior plus OpenAPI/AsyncAPI contract for request, response, status, headers, auth and error variants. Missing contract details are gaps, not guessed payloads.
- **UI cases:** approved behavior plus wireframe/design specification for controls, navigation, validation and visible states. Missing wireframe detail is flagged; do not fabricate selectors or text.
- **BDD/Xray:** express observable Given/When/Then behavior and keep execution-specific locators/HTTP wiring in automation steps.

## 5. Non-negotiable escalation categories

| Category | Do not default | Typical decision role | Closure evidence |
|---|---|---|---|
| Acceptance criteria and product rules | Business behavior, cohort rules, limits | Product Owner | Approved story/PRD and ACs |
| Architecture | Service boundaries, owners, sync edges, timeouts, event envelope | Solution Architect | Approved ADR, contract or architecture revision |
| Reliability | SLO, availability, RTO/RPO, capacity, load profile | Platform Lead / SRE | Approved SLO and capacity plan |
| Security | Identity provider, security exception, incident owner | Security Lead | Approved control design and review |
| Privacy/compliance | Residency, retention, classification, erasure, regulatory duties | DPO / Legal / Compliance | Approved policy/legal determination |
| Release authority | Approval, gate waiver, go-live authorization | Designated release authority | Recorded approval and date |

A missing **decision** is not fixed by selecting a popular industry tool. A missing **capability** is not fixed by writing a policy statement.

## 6. HarvestLink worked examples (illustrative application)

These examples demonstrate the rules; they do not approve or change HarvestLink decisions.

| Existing gap | KB action | Result |
|---|---|---|
| API/UI tools not named (TS-OI-14) | BP-TOOL-01/02 | Recommend stack-appropriate candidates as PROPOSED; require pilot and QE approval |
| Mutation score and flake target (TS-OI-13) | BP-TOOL-05, BP-QE-02 | Propose >=80% mutation score and 2/50 flaky trigger, pending baseline/approval |
| Runtime budgets, smoke window, soak duration (TS-OI-13) | BP-QE-03/04, BP-TOOL-06 | Define measurement and approval method; do not assert unsupported minutes/hours |
| PRD and architecture acceptance-criteria mismatch (TS-OI-06) | Section 2 escalation | CONFLICT / TO_BE_CONFIRMED; obtain approved requirement source |
| Synchronous timeouts and p95 budgets (PEND-07) | Section 5 escalation | TO_BE_CONFIRMED; affected performance/failure assertions BLOCKED |
| Accessibility standard absent (TS-OI-13) | BP-TOOL-08 | WCAG 2.2 AA PROPOSED; confirm client obligation |
| Retention/residency (PEND-08/PEND-03) | Section 5 escalation | TO_BE_CONFIRMED; never substitute generic durations or regions |
| Event envelope fields absent (TS-OI-15) | BP-TOOL-03 | Request approved schema; no fabricated field-level assertions |
| Evidence archive not present (TS-OI-17) | Section 2 blocked rule | Stub tests may run, deployed archive proof remains BLOCKED |

## 7. Instructions for the Test Strategy Architect

For each required field:
1. Search all supplied approved sources, resolving version and key namespace; capture exact citations.
2. Detect source conflicts and missing approval evidence.
3. Classify the field as `DERIVED`, `PROPOSED`, `TO_BE_CONFIRMED`, `CONFLICT`, `BLOCKED` or `NOT_APPLICABLE`.
4. If testing-owned and unspecified, consult this KB by entry ID, check applicability, and produce a concrete **proposal** with rationale, owner and validation plan.
5. If business/architecture/security/compliance-owned, retain the unresolved question and link its open-item ID.
6. Separate document approval from individual decision approval and execution readiness.
7. Produce an **Open Decisions Register** with one row per unique unresolved decision, referenced from every affected section; avoid duplicating verbose placeholders.
8. Never silently convert a PROPOSED value into an adopted release gate.

## 8. Instructions for the Test Strategy Evaluator

Evaluate each field against the same precedence and KB rules:
- **Pass:** exact client-derived value with valid citation; or correctly labeled, applicable KB proposal with owner and validation; or justified unresolved/blocked state.
- **Flag:** `TO_BE_CONFIRMED` used for a testing-owned choice where a suitable KB proposal was available, without explanation.
- **Fail:** invented client facts; proposed values stated as approved; missing source conflict; missing blocking dependency; stubs counted as deployed-provider evidence; regulatory/business defaults from the KB.
- **Check:** every PROPOSED entry cites a KB ID, every conflict cites both sources, every unresolved decision has an owner role and closure action, and document approval does not imply gate readiness.
- **Do not penalize** justified unknowns that only the client can decide.

## 9. KB maintenance

- Version this KB in GitHub and record change rationale, reviewer and effective date.
- QE owns testing recommendations; architecture, security and compliance owners review entries touching their domains.
- Revalidate tool candidates and external standards before each client adoption and periodically thereafter.
- Client-specific overrides belong in client decision records, **not** in this reusable KB.
- Treat all example numeric thresholds as candidate policies requiring empirical baseline and approval.

## 10. Reference starting points

- ISTQB Foundation Level syllabus: testing principles, levels and techniques.
- ISO/IEC/IEEE 29119 series: software testing processes and documentation.
- OWASP ASVS and OWASP API Security Top 10: security test design.
- W3C WCAG 2.2: accessibility success criteria.
- Pact documentation: consumer-driven contract verification.
- Playwright, k6, Testcontainers, axe-core and OWASP ZAP official documentation: tool-specific implementation guidance.

**Reference note:** These are recommended sources for human verification, not a claim that every listed tool or threshold is mandated by those standards. Tool suitability, current versions and license terms must be checked before adoption.
