# L0 Test Scenario — Evaluation Criteria

**Knowledge Base:** kb-L0-test-scenario-eval (retrieved from GitHub)

**Consumed by:** L0-test-scenario-writer-evaluator

**Companion KB:** Test Scenario Writer Best Practices KB (retrieved from GitHub; shared with L0-test-scenario-writer; detailed writing rules and examples, including Section 9 for level-api)

**Purpose:** Rubric for independently evaluating Test Scenarios produced by L0-test-scenario-writer and L0-e2e-scenario-writer. Every criterion is binary pass/fail. The evaluator must re-derive results from freshly fetched Jira and Confluence data. Never trust the writer's Story inventory, AC inventory, scenario content, or self-assessment.

**Source artifacts:** Scenario file from S3 (<product-name>/<workflow_execution_id>/test_scenarios.json), source Epic and its valid child Stories + Story ACs (Jira Reader), the Test Strategy (Confluence Reader: Test Levels table, Test Types Functional acceptance row, TP-04, and the §4 interface label table only), and the Test Scenario Writer Best Practices KB (GitHub Reader).

HLD, LLD, API contracts, API specifications, wireframes, and code are out of bounds.

**Source authority:**

Epic
 -> evaluation scope and business context only

Story
 -> Story-specific context and explicit relationships only

Story Acceptance Criteria
 -> sole authority for expected test behaviour

Test Strategy
 -> testing-level authority and interface-label rules (allowed labels and pairings)

Best Practices KB
 -> AC wording cues for interface and level-api selection

Epic Acceptance Criteria, Story descriptions, Constraints, Dependencies, Risks, and MVP information must not independently create expected test behaviour.

**Scenario definition:** A Test Scenario states WHAT business behaviour a Story AC requires to be tested. Positive/negative path expansion belongs to the downstream Test Case Generator and is out of scope for the writer and evaluator.

**Scenario template (exactly these fields):**

- test_scenario_id
- SourceIssueId
- acceptance_criteria_id
- testing_level
- issueType
- summary
- description
  - Pre-condition
  - Test Data
  - Navigable Path
  - Expected Result
  - Integration Point — required for level-api scenarios only; must not appear on any other level
- label

SourceIssueId must be the real Jira key of the source **Story**, not the Epic. Exception: for level-e2e scenarios, SourceIssueId is the source **Epic**.

issueType must always be exactly Task.

**Level labels:**

| Level label | Source issue type | Produced by |
|---|---|---|
| level-feature | Story | L0-test-scenario-writer |
| level-task | Task | L0-test-scenario-writer |
| level-api | Story or Task | L0-test-scenario-writer |
| level-e2e | Epic | L0-e2e-scenario-writer |
| level-nfr | — | Reserved; always fails |

The level label is independent of testing_level. Neither is derived from the other.

**Interface labels:**

| Interface label | Meaning | Allowed with |
|---|---|---|
| interface-ui | The cited AC states an actor acting on, entering, viewing or being shown something | level-feature, level-task |
| interface-api | The cited AC states a system or component sending, verifying, creating, updating, exposing or receiving data or an event | level-feature, level-task, level-api (mandatory for level-api) |
| interface-unresolved | The cited AC states no actor, screen or component, or supports both equally | level-feature, level-task |

Every scenario carries exactly one interface label, chosen from the Story AC wording using Best Practices KB Section 10. The interface label is independent of testing_level and is never derived from it. Pairings follow the Test Strategy §4 interface label table.

---

### Evaluation Gates

#### Gate 1 — Input Verification

| Criterion | Pass | Fail |
|---|---|---|
| Source Epic authentic | The writer's epic_read identifies the Epic returned by the re-fetched Jira data | Epic missing, fabricated, mistyped, or resolves to a non-Epic work item |
| Story inventory rebuilt | Evaluator independently identifies all valid Stories under the re-fetched Epic | Writer's Story list is trusted without independent reconstruction, or a valid Story is missed |
| Non-Story children excluded | Tasks, existing Test Scenarios, unrelated items, malformed children, and downstream artifacts are excluded | Any non-Story child is treated as a source Story |
| AC inventory matches Jira | Every (SourceIssueId, AC ID) used by the writer exists within a valid re-fetched Story, and every re-fetched Story AC is accounted for | Writer adds, drops, alters, or attributes ACs incorrectly |
| AC IDs assigned correctly | IDs are assigned only to ACs without Jira IDs as AC-01, AC-02... in source order | IDs assigned to ACs that already have IDs, or assigned in the wrong order |
| AC-less Stories handled correctly | Valid Stories with genuinely zero ACs have no generated scenarios | Story with ACs skipped, or AC-less Story treated as containing requirements |
| Duplicate AC keys identified | Every duplicate (SourceIssueId, AC ID) in source is identified | Duplicate missed |
| INSUFFICIENT_CONTEXT genuine | If writer halted, the stated reason holds against re-fetched sources | Writer halted although sources were sufficient |

**Evaluation method:** Re-fetch the source Epic from Jira. Independently discover valid Stories beneath it. Exclude non-Story children and existing generated Test Scenario Tasks. Rebuild the AC inventory keyed on (SourceIssueId, AC ID). Diff the rebuilt inventory against scenarios in the S3 file.

The writer's stories_read output is informational only and is never authoritative.

---

#### Gate 2 — Traceability

| Criterion | Pass | Fail |
|---|---|---|
| SourceIssueId authentic | Every SourceIssueId identifies a valid Story belonging to the re-fetched source Epic (or the source Epic itself for level-e2e) | SourceIssueId identifies the Epic on a non-level-e2e scenario, a non-Story child, unrelated Jira issue, generated Task, or fabricated/mistyped issue |
| AC ID authentic | Every (SourceIssueId, AC ID) pair exists within the identified Story, or follows the source-order AC ID assignment rule | Fabricated pair or AC attached to the wrong Story |
| Story relationship valid | Scenario's SourceIssueId belongs to the source Epic | Scenario points to a Story outside the Epic |
| Behaviour traceable | Scenario behaviour is found in its referenced Story AC | Scenario cites one AC but tests another AC's behaviour or behaviour sourced only from contextual information |

**Evaluation method:** Look up each scenario's (SourceIssueId, acceptance_criteria_id) in the independently rebuilt Story AC inventory. Verify the Story belongs to the source Epic. Compare scenario behaviour against the cited Story AC.

---

#### Gate 3 — AC Coverage

| Criterion | Pass | Fail |
|---|---|---|
| Every Story AC covered | Every AC belonging to every valid Story under the Epic has ≥1 scenario, or genuinely has no observable outcome | Any testable Story AC skipped |
| Skipped ACs genuine | AC skipped only when it contains no observable outcome or cannot be tested as written | Testable AC skipped, or untestable AC given a scenario |
| Distinct behaviours covered | When a Story AC explicitly states multiple distinct behaviours, each is represented | Explicitly stated behaviour has no scenario |
| Rejection-type ACs represented | If the Story AC states rejection/error/prohibition behaviour, that behaviour is represented | Rejection AC converted into an invented success scenario |
| Epic ACs not independently expanded | Epic AC is treated as context and parent intent only | Additional scenario created solely because behaviour appears at Epic level |
| Split ACs fully covered | When a Story AC describes both a user-visible outcome and a hand-off between two named components, both a level-feature (or level-task) scenario labelled interface-ui and a level-api scenario labelled interface-api exist | One of the two scenarios is missing (coverage gap) |

**Evaluation method:** For every AC in the independently rebuilt Story AC inventory, count linked scenarios. Split Story AC text into explicitly stated behaviours and verify each is represented. For ACs that describe both a user-visible outcome and a hand-off, confirm both scenario levels exist.

Do not calculate coverage from the writer's stories_read list.

Do not require independent coverage for Epic ACs.

---

#### Gate 4 — AC Fidelity & Grounding

| Criterion | Pass | Fail |
|---|---|---|
| Expected Result traceable | Observable outcome stated in the Story AC; nothing added | Outcome invented, extended, weakened, or contradicts the Story AC |
| Messages verbatim | Error/confirmation messages are quoted exactly when explicitly stated in the Story AC | Message paraphrased or invented |
| Pre-condition grounded | State comes from the Story AC; actor role may come from Story or Epic context only when explicitly stated | Invented states, roles, permissions, or behavioural conditions |
| Summary faithful | Summary represents Story AC behaviour without reinterpretation | Meaning changed or behaviour introduced |
| Context used safely | Epic and Story context enrich terminology or wording only | Context defines, extends, or overrides expected behaviour |
| No invented behavioural entities | No invented states, limits, rules, errors, messages, or required outcomes | Behavioural entity absent from the Story AC is introduced |
| Story AC wins | Story AC overrides conflicting Story or Epic context | Epic/Story context used to change AC behaviour |
| Context-only fields remain contextual | Epic ACs, Constraints, Dependencies, Risks, MVP Classification/Rationale do not independently define Expected Result | Expected behaviour derived from a contextual field instead of Story AC |

**Evaluation method:** Compare each behavioural field against the cited Story AC.

Story and Epic context may support wording, actor identification, business terminology, and Navigable Path context where explicitly stated.

Any expected behaviour not traceable to the Story AC is a fail.

---

#### Gate 5 — Scenario Scope

| Criterion | Pass | Fail |
|---|---|---|
| No path expansion | No positive/negative, alternate, boundary, or variant scenarios beyond Story AC-stated behaviours | AC expanded into invented success/failure variants |
| No near-duplicates | No two scenarios represent materially the same AC behaviour | Near-duplicate scenarios present |
| No test-case detail | Zero numbered execution steps, TC IDs, implementation assertions, or per-field validation lists | Test-case-level content present |
| No Epic-derived scenarios | Every scenario originates from a Story AC | Scenario generated solely from Epic summary, Epic AC, pillar, constraint, risk, or other Epic content |
| No implementation-derived behaviour | Nothing sourced from HLD, LLD, API contracts, API specifications, wireframes, or code | Implementation-derived scenario |

**Evaluation method:** For each Story AC with >1 scenario, confirm every additional scenario maps to a separate behaviour explicitly present in the Story AC. A level-feature (or level-task) + level-api pair for a split AC (G3) is not a near-duplicate. Scan for test-case patterns such as TC-, Step 1, or implementation assertions.

---

#### Gate 6 — Testing Level

| Criterion | Pass | Fail |
|---|---|---|
| Exactly one level | Each scenario has one testing_level | Missing or multiple levels; same scenario duplicated at several levels |
| Level verbatim & allowed | Level matches the Test Levels table exactly and appears in the Functional acceptance row | Invented/altered level or level not allowed for functional acceptance |
| TP-04 applied | Lowest allowed level capable of proving the required behaviour is selected | Level higher or lower than the source evidence justifies |
| Explicit dependencies used correctly | An explicitly stated Story dependency may support Integration where the behaviour genuinely spans the dependency | Integration inferred merely because Stories coexist under the Epic |
| Epic membership not used as integration evidence | Epic context helps understand scope but Story co-membership alone does not trigger a higher level | Integration/End-to-end selected solely because Stories share an Epic or pillar |
| UI journey handled correctly | Explicit user journey through UI uses the appropriate End-to-end level where allowed | End-to-end selected without sufficient source evidence |
| Undetermined level handled | Where source material gives insufficient level signal, lowest allowed functional level is used | Higher level used without source evidence |
| Level label matches | label[2] equals testing_level with spaces replaced by hyphens | Mismatch |

**Evaluation method:** Re-extract allowed levels and their proves definitions from the freshly fetched Test Strategy. Re-derive level using TP-04 from the Story AC plus explicitly stated Story/Epic scope and dependencies.

Never infer Integration solely from Epic membership, shared pillar, conceptual similarity, or adjacency.

testing_level is evaluated independently of the level label (G9). A level-api label does not by itself justify an Integration testing_level.

---

#### Gate 7 — Abstraction & Data Safety

| Criterion | Pass | Fail |
|---|---|---|
| Navigable Path business-level | Business journey; app, workflow, actor, or screen names used only when explicitly present in Story AC, Story, or Epic context | Endpoints, HTTP methods, DB tables, implementation components, or invented screens |
| Context does not add behaviour | Epic/Story context only contextualizes the journey | Navigable Path introduces new required system behaviour |
| Test Data mock only | Realistic mock business values and safe placeholders | Real PII, live credentials, secrets, or tokens |
| Test Data adds no rules | Data does not introduce limits, formats, mappings, or rules absent from source behaviour | Data implies unstated business rules |
| No technical API detail in any field | No endpoints, URLs, HTTP methods, status codes, JSON field names, payloads, queues, or tables in any scenario field, including Integration Point | Technical API detail present |

**Evaluation method:** Scan every scenario field for technical patterns such as /api, http, GET, POST, status codes, JSON keys, queue or table terminology, or implementation components. Scan Test Data for PII and credential patterns. Cross-check named business/UI elements against Story AC, Story description, and Epic context.

---

#### Gate 8 — Format & Determinism

| Criterion | Pass | Fail |
|---|---|---|
| Template exact | Exactly the scenario template fields; description has exactly the four defined keys, plus Integration Point only on level-api scenarios; required values non-empty; no scenario_type, jira_key, publish_action, parentKey, or duplicate SourceIssueId | Missing, extra, duplicate, or empty required fields; Integration Point missing on level-api or present on any other level |
| Issue type exact | issueType is exactly Task | Missing issueType or any other value |
| SourceIssueId exact | SourceIssueId is the real Jira key of the source Story (source Epic for level-e2e) | Epic key on a non-level-e2e scenario, logical Story ID, parentKey, or unrelated key used |
| Summary format | Summary starts with [TS-XXX] Verify that using its own test_scenario_id | Missing or mismatched prefix |
| Label exact | label contains exactly ai-generated, the agent label (L0-test-scenario-writer or L0-e2e-scenario-writer), the hyphenated layer label (e.g. L2-Service), and the trace-ID fingerprint [SourceIssueId]-[acceptance_criteria_id]-[test_scenario_id] | Missing, reordered, or mismatched label; source-* or level labels evaluated in G9 |
| TS-ID ordering | TS-001... sequential per Story; Stories ascending by Jira key; ACs source order; behaviours AC order | Gaps, duplicates, cross-Story numbering, or nondeterministic ordering |
| S3 file valid | test_scenarios.json parses as JSON and contains only scenario objects | Malformed/unparseable file or unrelated content |

**Evaluation method:** Schema-check every scenario. Verify issueType = Task, SourceIssueId, absence of parentKey, Integration Point presence only on level-api, deterministic ordering, labels, and fingerprints.

---

#### Gate 9 — Scenario Labels

| Criterion | Pass | Fail |
|---|---|---|
| Trace-ID fingerprint present | label contains exactly one entry matching [SourceIssueId]-[acceptance_criteria_id]-[test_scenario_id] | Fingerprint absent, malformed, or duplicated |
| Source label present | label contains exactly one source-<KEY> entry | source-* label absent or more than one present |
| Source key consistent | The <KEY> in the source-* label is identical to the Jira key at the start of the trace-ID fingerprint | Key in source-* differs from the leading key in the fingerprint |
| Source issue exists | The key in source-* resolves to a real Jira issue when re-fetched | Key does not resolve or Jira returns no issue |
| Level label present | label contains exactly one level label | No level label present, or more than one level label present |
| Level label allowed | The level label is one of level-feature, level-task, level-api, level-e2e | level-story, level-nfr or any other value used as a level label |
| Level matches source issue type | level-feature ↔ Story; level-task ↔ Task; level-api ↔ Story or Task; level-e2e ↔ Epic | Level label does not match the re-fetched source issue type |
| Interface label present | label contains exactly one interface label | No interface label, or more than one |
| Interface label allowed | The interface label is one of interface-ui, interface-api, interface-unresolved | Any other value |
| Interface pairing valid | level-api ↔ interface-api only; level-feature and level-task ↔ interface-ui, interface-api or interface-unresolved; pairings match the Test Strategy interface label table | level-api with any label other than interface-api, or a pairing not allowed by the Test Strategy |
| Interface matches AC wording | The label follows the Best Practices KB Section 10 wording cues for the cited Story AC: actor acts, enters, views or is shown → interface-ui; system or component sends, verifies, creates, updates, exposes, receives, triggers, records, delivers or retains → interface-api | Label contradicts the AC wording, or is justified only by a wireframe, API specification or product type |
| Unresolved used genuinely | interface-unresolved only when the AC states no actor, screen or component, or supports both interfaces equally | interface-unresolved used where the AC wording clearly supports one interface, or a clear label used where the AC is genuinely ambiguous |
| API hand-off described | level-api scenarios only: the cited Story AC describes one component sending, creating, updating, or exposing data or an event, and another component receiving or using it | AC describes no hand-off |
| API components named in sources | level-api scenarios only: both components appear exactly as written in the Story AC or the Story description | A component is invented, renamed, taken from the Test Strategy, an API specification or a wireframe, or unnamed in the Story |
| API Integration Point valid | level-api scenarios only: Integration Point follows [provider] -> [consumer]: [business data or event passed] | Missing, malformed, or inconsistent with the AC |
| API Expected Result | level-api scenarios only: Expected Result states what the receiving component holds or does after the hand-off, as stated in the AC | Expected Result describes only a screen outcome, or adds behaviour not in the AC |
| E2E multi-Story coverage | level-e2e scenarios only: the scenario demonstrably covers at least two distinct valid Stories of the Epic | Fewer than two Stories covered |
| E2E business-result end | level-e2e scenarios only: the Expected Result is a complete business outcome, not an intermediate system state | Expected Result is a partial or technical state |
| E2E no step duplication | level-e2e scenarios only: the Navigable Path and Expected Result are not copied or trivially paraphrased from an existing Story-level scenario | Steps or result duplicated from a Story scenario |
| E2E per-Epic cap | level-e2e scenarios only: no Epic has more than five level-e2e scenarios in the evaluated set | More than five level-e2e scenarios present for a single Epic |

**Evaluation method:** For every scenario, extract the label array from the S3 file. Locate the trace-ID fingerprint, the source-* entry, the level label, and the interface label. Re-fetch the source issue from Jira using the key from the source-* label and record its issue type. Compare the level label against the issue type mapping. Check the interface label against the pairing table and the cited Story AC wording using Best Practices KB Section 10; never open a wireframe or API specification to decide it. For level-api scenarios, compare the AC text, the named components, the Integration Point, and the Expected Result against the re-fetched Story and its ACs, following Section 9 of the Test Scenario Writer Best Practices KB. For level-e2e scenarios, additionally cross-check the scenario's Navigable Path and SourceIssueId against the valid Story inventory and existing Story-level scenarios.

The trace-ID fingerprint must already be present before any source or level label check is performed. Checks for source key consistency, source existence, and level-type match are always derived from freshly fetched Jira data, never from the writer's metadata.

---

### Scoring Model

#### Per-Gate Scoring

**1.0** — All criteria pass

**0.5–0.9** — Minor issues, mechanically fixable

**0.1–0.4** — Significant failures; multiple criteria fail

**0.0** — Complete gate failure

#### Score Dimensions

| Dimension | Gate | Weight |
|---|---|---:|
| input_verification | G1 | 1.0 |
| traceability | G2 | 2.0 |
| ac_coverage | G3 | 1.5 |
| ac_fidelity_grounding | G4 | 2.0 |
| scope_compliance | G5 | 1.5 |
| testing_level_accuracy | G6 | 1.0 |
| abstraction_and_data_safety | G7 | 1.0 |
| format_and_determinism | G8 | 1.0 |
| scenario_labels | G9 | 1.0 |

#### Overall Score Computation

overall_score = (
 input_verification × 1.0 +
 traceability × 2.0 +
 ac_coverage × 1.5 +
 ac_fidelity_grounding × 2.0 +
 scope_compliance × 1.5 +
 testing_level_accuracy × 1.0 +
 abstraction_and_data_safety × 1.0 +
 format_and_determinism × 1.0 +
 scenario_labels × 1.0
) / 12.0 × 10.0

Weights reflect downstream impact:

**2.0x** — Traceability and AC fidelity. Fabricated or distorted behaviour becomes false truth for downstream Test Cases.

**1.5x** — Coverage and scope. Missing AC behaviour or scenario expansion corrupts Test Case Generator input.

**1.0x** — Input verification, testing level, abstraction/data safety, format, and scenario labels.

#### Pass/Fail Threshold

**Pass:** overall_score >= 7.0 AND zero fabrication findings in G2/G4 AND zero testable Story ACs left uncovered in G3 AND zero PII/credentials in G7 AND zero blocking label failures in G9.

**Fail:** Any of the above conditions is not met.

---

#### Final Decision Rules

| Condition | Decision | Publish to Jira |
|---|---|---|
| All gates pass, no fixes needed | approved | Yes |
| All gates pass after mechanical fixes | fixed_and_approved | Yes, fixed version |
| Any failure needing human judgment | escalate_to_hitl | No |
| Fabricated Story/SourceIssueId/AC or invented behaviour that cannot be mechanically removed | escalate_to_hitl | No |
| Valid Story under Epic omitted and one or more testable ACs left uncovered | escalate_to_hitl | No |
| Testable Story AC left uncovered, including a missing half of a split AC (G3) | escalate_to_hitl | No |
| Any level-api check failure (G9) | escalate_to_hitl | No |
| Writer INSUFFICIENT_CONTEXT confirmed genuine | approved | No, nothing to publish |

---

### Mechanical Fix Policy

The evaluator MAY fix the following WITHOUT escalation:

Renumber TS-IDs into deterministic per-Story order and update the summary prefix and label[3] fingerprint accordingly.

Correct testing_level casing/spelling to the verbatim Test Levels name and update label[2].

Re-level a scenario when TP-04 gives one unambiguous answer from the re-fetched Story AC, explicit Story relationships/dependencies, and Test Strategy.

Correct issueType to Task.

Correct label[0] or label[1] when the required value is deterministic.

Correct SourceIssueId only when the correct Story Jira key is unambiguous from the scenario's valid (Story, AC) relationship.

Remove parentKey or other prohibited extra fields.

Remove scenarios that are out of scope, including path expansions or variants, when their Story AC remains covered by another valid scenario.

Merge exact or near-duplicate scenarios for the same Story AC when the AC remains fully covered.

Remove extra fields such as scenario_type, jira_key, or publish_action.

Replace a paraphrased explicitly stated message in Expected Result with the exact Story AC quote.

Replace technical terms or invented screen names in Navigable Path with generic business steps.

Replace real-looking PII, credentials, or secrets in Test Data with safe placeholders.

The evaluator MAY fix the following label issues WITHOUT escalation (G9):

**Missing source-<KEY> label:** Add it only when the correct key can be taken directly and unambiguously from the trace-ID fingerprint already present in the scenario's label. The added entry is source-<KEY> where <KEY> is the leading Jira key in the fingerprint.

**level-story label:** Replace it with level-feature when the re-fetched source issue type is Story and the scenario has no Integration Point key.

**Missing level label:** Add it only when the correct value can be taken directly and unambiguously from the Jira issue type of the re-fetched source issue: level-task for Task, level-e2e for Epic. When the scenario has an Integration Point key and the source is a Story or Task, add level-api. Otherwise add level-feature for a Story source. If the source issue type is ambiguous or unavailable, escalate.

**Missing or wrong interface label on a level-api scenario:** Set it to interface-api (deterministic from the pairing rule).

The evaluator MUST escalate the following:

Any testable Story AC with no scenario. The evaluator never generates scenarios.

A valid Story under the Epic omitted by the writer when that omission leaves testable Story ACs uncovered.

Fabricated Story, SourceIssueId, or AC ID where the correct source cannot be mechanically and unambiguously established.

Scenario behaviour with no Story AC source.

Expected Result or Pre-condition that contradicts the Story AC.

Behaviour derived only from an Epic AC, Epic summary, Constraint, Dependency, Critical Risk, MVP Rationale, or other contextual field.

Disputed skipped AC where the AC may or may not be testable as written.

Testing level where TP-04 permits more than one reasonable answer.

Conflict between Epic context, Story description, and Story AC that affects required behaviour.

Duplicate (SourceIssueId, AC ID) in the source Jira Story inventory.

Removing an out-of-scope or duplicate scenario would leave its Story AC uncovered.

A split AC (G3) where the level-feature/level-task or level-api scenario is missing. The evaluator never creates the missing scenario.

Missing trace-ID fingerprint in label (G9). The fingerprint is a prerequisite; without it, source and level checks cannot proceed.

Level label that conflicts with the re-fetched source issue type (G9).

Missing interface label on a non-level-api scenario, more than one interface label, or a disallowed interface value (G9). The evaluator never chooses the interface from AC wording on its own.

Interface label that contradicts the cited Story AC wording, or interface-unresolved used where the wording clearly supports one interface (G9).

level-nfr present in label (G9).

Multiple level labels present in label (G9).

level-api scenario that fails any of the hand-off, named-component, Integration Point, or Expected Result checks (G9). These are never rewritten or relabelled.

Integration Point key on a non-level-api scenario, or missing on a level-api scenario (G8).

level-e2e scenario that fails any of the multi-Story, business-result, step-duplication, or per-Epic-cap checks (G9).
