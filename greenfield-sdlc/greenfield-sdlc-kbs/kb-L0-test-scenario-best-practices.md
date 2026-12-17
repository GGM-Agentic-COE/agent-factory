# Test Scenario Writer – Best Practices KB

Used by: L0-test-scenario-writer (to write) and L0-testing-scenario-evaluator (to check).

This KB explains HOW to write good scenarios. The agent's instructions.md defines the inputs, steps, template and output.

---

## 1. What a Test Scenario Is

A scenario says WHAT business behaviour must be tested. It does not say how.

One scenario = one distinct behaviour stated in one Story AC.

Positive, negative, boundary and alternate paths belong to the Test Case Writer, not here.

---

## 2. Source Authority

| Source | May be used for | Must never be used for |
|---|---|---|
| Epic | Scope, business terms, actors, Story grouping | Creating scenarios, expected results, filling AC gaps, SourceIssueId |
| Story (description, dependencies, constraints, out of scope, risks, MVP fields) | Story context, explicit relationships, wording boundaries | Creating scenarios or expected results |
| Story AC | The ONLY source of expected behaviour | — |
| Test Strategy | Test Levels table, Functional acceptance levels, TP-04, interface label table (allowed labels and pairings) | Behaviour, component names |
| Wireframes, API specifications | — (never read by this agent) | Anything |

**Conflict rule:** if any context disagrees with a Story AC, the Story AC wins.

---

## 3. Finding Valid Stories

A child of the Epic is a Story only if the returned Jira data clearly shows Story identity, such as a Story ID, Parent Epic, Story description, ACs or equivalent metadata.

Ignore these:

Items that only appear in child_work_item_ids or children with no Story identity

Existing Test Scenario Tasks and other generated artifacts

Arbitrary, malformed or unrelated Tasks

---

## 4. Reading ACs

Take ACs from the AC field, or from the description's ACCEPTANCE CRITERIA section if there's no AC field.

Keep explicit AC IDs exactly as written (e.g. AC-F-01.7-01). If an AC has no ID, assign AC-01, AC-02… in source order.

Never reorder, merge, split or reword an AC.

(SourceIssueId, acceptance_criteria_id) is the unique AC reference, because AC IDs can repeat across Stories.

---

## 5. How Many Scenarios

Every AC with an observable outcome gets at least one scenario.

Add another scenario for the same AC only when the AC states two or more distinct behaviours that one scenario can't describe accurately.

If the AC states a rejection, error or prohibited action, write that as the scenario. Don't add a positive or negative counterpart unless the AC states it.

An AC with no observable outcome gets no scenario.

MVP class (Foundational or Incremental) does not change coverage.

No near-duplicates: two scenarios must not test the same AC behaviour.

---

## 6. Choosing testing_level (TP-04)

Pick exactly one level, written exactly as in the Test Strategy's allowed Functional acceptance levels: the lowest level that can prove the behaviour.

| What the AC describes | Level |
|---|---|
| One business rule or one service behaviour | Lowest allowed level |
| An explicit hand-off across services, events, Stories or systems | Integration level, if allowed |
| A user journey through a UI | End-to-end level, if allowed |
| Not enough information | Lowest allowed level |

Explicit Story dependencies can support the choice.

Never choose Integration or End-to-end just because Stories share an Epic, share a pillar, sit next to each other or sound related.

---

## 7. Choosing the Level Label

The level label is separate from testing_level. Never derive one from the other.

| Label | When |
|---|---|
| level-feature | The source issue type is Story and the AC tests that Story's own behaviour |
| level-task | The source issue type is Task and the AC tests that Task's own behaviour |
| level-api | The AC describes a hand-off between two named components (see Section 9); the source may be a Story or a Task |

Never produced: level-e2e, level-nfr.

The level label is always paired with one interface label (see Section 10).

---

## 8. Writing Each Field

### Summary

Pattern: [TS-XXX] Verify that [actor] can [action] to achieve [result]

Describe the AC's behaviour, nothing more.

### Pre-condition

Only the system state stated in the AC.

Add an actor role only if the AC, Story or Epic states it.

Never invent a precondition.

### Test Data

Realistic mock values, enough to show the business case.

Use placeholders: [TRACE_RECORD_ID_003], [REDACTED_EMAIL_ADDRESS_1], {VALID_PASSWORD}.

No real PII, credentials or secrets. No new business rules hidden in the data.

### Navigable Path

A business-level journey only.

Use screen, app, workflow or actor names only if a source states them. Otherwise use generic business steps.

No endpoints, HTTP methods, database tables or code components.

### Expected Result

Only observable outcomes stated in the AC.

Quote stated messages exactly.

Never take expected results from Epic ACs, descriptions, dependencies, constraints, risks or MVP fields.

### Good vs Bad

| | Example |
|---|---|
| ✅ Good | Expected Result: "The record shows the supplier (one step back) and the buyer (one step forward)." — stated in the AC |
| ❌ Bad | Expected Result: "The record is returned within 2 seconds and is audit-logged." — not in the AC |
| ❌ Bad | Navigable Path: "Call GET /traceability/{id}" — technical detail |

---

## 9. API-Level Scenarios (level-api)

### When to use

Use level-api only when ALL of these are true:

The AC says one component sends, creates, updates or exposes data or an event.

Another component or external system receives or uses it.

Both components are named in the Story AC or the Story description.

A system can check the result, not only a person looking at a screen.

### When NOT to use

The AC only describes what a user sees → level-feature (level-task if the source is a Task)

The hand-off is hinted at but a component isn't named → level-feature (level-task if the source is a Task)

The Stories share an Epic or sound related → not evidence

### Splitting one AC

If an AC describes both something a user sees and a hand-off, write two scenarios:

one level-feature (or level-task) scenario for what the user sees, labelled interface-ui

one level-api scenario for the hand-off, labelled interface-api

### How to write it

Keep it at business level, like every other scenario.

Summary: [TS-XXX] Verify that [provider component] [action] so that [consumer component] [result]

Add one extra description key, used for level-api only:

"Integration Point": "[provider] -> [consumer]: [business data or event passed]"

Component names are copied exactly as written in the Story AC or Story description; never renamed, shortened or taken from another source.

Expected Result: what the receiving component holds or does after the hand-off, as stated in the AC.

SourceIssueId stays the source Story or Task key. The interface label is always interface-api.

### Keep out (the Test Case Writer and Script Generator add these later from the API spec)

Endpoints, URLs, HTTP methods, status codes, JSON field names, payloads, queues, tables, code names.

### Example (illustrative)

| | Integration Point |
|---|---|
| ✅ Good | "Trade Service -> Traceability Service: finalised trade with supplier and buyer IDs" (both named in the AC) |
| ❌ Bad | "POST /trades -> traceability_db.records" (technical) |
| ❌ Bad | "Trade Service -> Reporting Service" (Reporting Service isn't named in the Story or its ACs) |

---

## 10. Choosing the Interface Label

Every scenario carries exactly one interface label. It says which way in the behaviour is tested, not how. Decide it from the Story AC wording only; never open a wireframe or API specification.

### Wording cues

| The AC says... | Example AC wording | Interface label |
|---|---|---|
| An actor submits, enters, selects, uploads, views, searches or is shown something | "Producer submits FSSAI licence or registration number during onboarding" | interface-ui |
| A message, status, badge or result is displayed to an actor | "Search results display verified-label status" | interface-ui |
| A system or component sends, verifies, creates, updates, exposes or receives data or an event | "Platform verifies licence status against FSSAI registry" | interface-api |
| Something is triggered, recorded, delivered or retained by the system with no actor action or screen stated | "Alerts are triggered when temperature exceeds configured thresholds" | interface-api |
| Both an actor action and a system hand-off, as distinct behaviours | "Buyer places an order and the platform sends confirmation to the producer" | Split per Section 9: one interface-ui, one interface-api |
| No actor, screen or component stated, or the wording supports both equally | "Payment records are retained" | interface-unresolved |

### Pairing

| Level label | Allowed interface label |
|---|---|
| level-feature | interface-ui, interface-api or interface-unresolved |
| level-task | interface-ui, interface-api or interface-unresolved |
| level-api | interface-api only |

### Rules

- The actor or component must be stated in the AC or Story wording. Don't assume a UI just because the product has screens, or an API just because it has services.
- interface-unresolved is not a failure: the scenario is still written so coverage stays visible, and the Test Case Writer blocks it until the interface is clarified.
- The interface label never changes testing_level or the level label, and is never derived from them (except that level-api always takes interface-api).

### Good vs Bad

| | Example |
|---|---|
| ✅ Good | "Buyers view producer compliance profiles" → interface-ui (an actor views) |
| ✅ Good | "Platform verifies licence status against FSSAI registry" → interface-api (system verifies with a named external system) |
| ❌ Bad | "Payment records are retained" → interface-ui (no actor or screen is stated; should be interface-unresolved) |
| ❌ Bad | Choosing interface-api because the wireframe has no screen for it (wireframes are never read) |

---

## 11. Common Mistakes

Creating a scenario from the Epic, a description, a dependency or a risk

Expanding one AC into positive and negative variants

Treating every child item as a Story

Using the Epic key as SourceIssueId

Choosing Integration or E2E because of Epic membership

Putting technical API detail in any field

Rewording an AC or making up messages, limits, roles or screens

Guessing the interface label, or deciding it from a wireframe, API specification or the product type

Pairing level-api with anything other than interface-api

Using level-story instead of level-feature

---

## 12. Self-Check Before Writing to Blob Storage

[ ] Every scenario traces to one (SourceIssueId, acceptance_criteria_id) pair

[ ] Every observable AC has at least one scenario, with no near-duplicates

[ ] Exactly one testing_level, chosen by TP-04

[ ] All seven labels are present, and source- matches the trace ID

[ ] The level label follows Section 7, and every level-api scenario passes Section 9

[ ] Every scenario has exactly one interface label chosen by Section 10, paired as allowed; every level-api scenario has interface-api and an Integration Point

[ ] There's no invented or technical content in any field
