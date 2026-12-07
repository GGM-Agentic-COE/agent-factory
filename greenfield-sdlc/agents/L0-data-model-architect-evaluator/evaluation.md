# L0 Data Model — Evaluation Criteria

**Knowledge Base:** kb-L0-data-model-eval (retrieved from GitHub)
**Consumed by:** L0-data-model-architect-evaluator
**Companion KB:** Data Model Best Practices KB (`kb-L0-data-model-best-practices`, retrieved from Confluence; shared with L0-data-model-architect; `DM-01..DM-51` rules and `AP-01..AP-11` anti-patterns)
**Purpose:** Rubric for independently evaluating `data-model.md` produced by L0-data-model-architect in every cycle (`C0` baseline and `C1` onward change runs). Every criterion is binary pass/fail. The evaluator must re-derive results from freshly fetched sources. Never trust the architect's JSON counts, source inventory, gap list, build statuses, or self-check.

**Source artifacts:** `data-model.md` from S3 (`<Product>/<workflow_execution_id>/<cycle>/data-model.md`), the Solution Architecture (Confluence Reader), the PRD when supplied (Confluence Reader), the API spec when supplied (GitHub Reader), the Data Model Best Practices KB (Confluence Reader), the Data Model Document Template (GitHub Reader), and from `C1` onward the previous cycle's published page `<Product-Name>-Data Model - C(n-1)` at its pinned page version (Confluence Reader) and the cycle's change brief (Confluence Reader).

**Artifact flow:** L0-data-model-architect → S3 → L0-data-model-architect-evaluator → Confluence (`<Product-Name>-Data Model - Cn`). The published Confluence page is the model of record and the baseline for the next cycle.

Data HLD, migrations, ORM code, and the reference example are out of bounds.

**Source authority:**

- Solution Architecture → sole authority for entities, owners, tables, classification, retention, residency, snapshots, events, and pending decisions
- Change brief (`C1` onward) → sole authority for the cycle's feature, acceptance criteria, and change flow
- Previous cycle Confluence page (`C1` onward) → authority for what already exists; never overrides the Solution Architecture
- API spec (`MODE_B`) → authority for API field names, types, required flags, and enums
- PRD → business fields, business keys, and enum values only
- Best Practices KB → modelling rules; if it conflicts with a source document, the source wins and the conflict must be a `GAP`
- Template → section structure, headings, and table headers

The PRD, API spec, and change brief must never override architecture ownership, tables, classification, retention, residency, or snapshots.

**Run modes:**

| Cycle | Run mode | Required extra sources | Builds tables |
| --- | --- | --- | --- |
| `C0` | `BASELINE` | — | No. Every entity is **Planned** or **Not yet built** |
| `C1` onward | `CHANGE` | Previous cycle `data-model.md`, change brief | Only tables the feature needs (**Built in Cn**) |

**Allowed source tags:** `[<section id>]`, `[API]`, `[FR-nn]`, `[FEAT-nn AC-n]`, `[DM-nn]`, `ASSUMPTION`, `**GAP G-nn**`.

---

## Evaluation Gates

### Gate 1 — Input Verification

| Criterion | Pass | Fail |
| --- | --- | --- |
| Solution Architecture authentic | §1 source documents identify the re-fetched Solution Architecture page ID and version | Missing, fabricated, or mismatched page ID or version |
| Mode correct | `MODE_B` when an API spec is supplied, otherwise `MODE_A`; §1 states the reason | Mode contradicts the supplied inputs |
| Cycle and run mode correct | `C0` → `BASELINE`; `C1` onward → `CHANGE`; §1 and subtitle agree | Cycle, run mode, or subtitle inconsistent |
| Baseline authentic (`CHANGE`) | §1 baseline names `<Product-Name>-Data Model - C(n-1)` with its real page ID and version | Missing, wrong cycle, or fabricated page ID or version |
| Baseline reviewed (`CHANGE`) | The re-fetched baseline page version reads review status `Approved` or `Fixed and approved` (`DM-51`) | Baseline built on a page pending evaluation or awaiting human review (`AP-11`) |
| Change brief authentic (`CHANGE`) | §1 change and §14.1 cite the re-fetched `FEAT-nn` | Feature missing, fabricated, or mismatched |
| Draft status honoured | Non-`APPROVED` Solution Architecture is carried as a draft line and the JSON reports `DRAFT` | Draft source treated as approved |
| INSUFFICIENT_CONTEXT genuine | If the architect halted, the stated reason holds against re-fetched sources | Architect halted although sources were sufficient |

**Evaluation method:** Re-fetch every source. Re-derive mode, run mode, and cycle from the inputs actually supplied. In `CHANGE`, re-fetch the baseline page at the version cited in §1 and read its review status. Compare against §1, the subtitle, and the JSON `input_summary`. The architect's `source_inventory` is informational only.

### Gate 2 — Entity Completeness & Ownership

| Criterion | Pass | Fail |
| --- | --- | --- |
| Every `DAT-1` entity present | Every re-fetched `DAT-1` entity appears exactly once in §3.1 and once in §4 | Entity missing, duplicated, merged, or renamed (`AP-07`) |
| `DAT-1` order kept | §3.1 and §4 follow exact `DAT-1` order | Order changed |
| Ownership facts match | Owner, table, classification, retention, and residency equal the `DAT-1` / `DAT-3` values | Any value changed, inferred, or re-decided |
| Unregistered entities flagged | Entities used by the source but missing from `DAT-1` are appended after the `DAT-1` rows as `**GAP G-nn**` (`DM-04`) | Unregistered entity placed among `DAT-1` rows, omitted, or not flagged |
| Out of scope justified | Services owning no entities are listed with reason and the controlling source ID | Service silently dropped or reason unsourced |
| Diagram consistent | §3.2 `erDiagram` covers §3.1 entities; solid = same-schema FK, dashed = ID reference or snapshot | Missing entity, cross-schema solid line, or image used |

**Evaluation method:** Rebuild the entity list from the re-fetched `DAT-1` table, then diff against §3.1, §4 headings, and §3.2.

### Gate 3 — Attribute Grounding & Tagging

| Criterion | Pass | Fail |
| --- | --- | --- |
| Every attribute tagged | Every §4 row carries one allowed source tag | Untagged attribute (`AP-05`) |
| Tags authentic | Every `[<section id>]`, `[FR-nn]`, `[FEAT-nn AC-n]`, `[API]` exists in the re-fetched source and supports the attribute | Fabricated or non-supporting tag |
| Global assumption applied | Source-undefined types and PKs trace to `A-01` (`DM-07`) | Undefined type presented as sourced |
| Source names verbatim | Source-named keys and capturing columns keep their exact names (`DM-08`, `DM-09`) | Renamed source column |
| Money modelled safely | Money is `*_minor_units` + `currency`, or a source-named column with its unit stated (`DM-12`) | Floating-point or unitless money (`AP-03`) |
| No foreign facts | Another service's fact appears only as an ID or registered snapshot (`DM-02`, `DM-03`) | Foreign-owned non-snapshot column (`AP-01`) |
| Fieldless entities handled | Entities with no defined fields hold PK plus one `GAP` row | Invented columns, or no `GAP` |
| No API shape copied (`MODE_B`) | Tables are not shaped by API responses (`DM-35`) | Response shape copied into a table (`AP-04`) |

**Evaluation method:** For each §4 row, look up the cited source in the re-fetched documents and confirm it states or requires the attribute. Any attribute with no source and no `ASSUMPTION` or `GAP` tag is a fail.

### Gate 4 — Keys, Relationships, Constraints & Enums

| Criterion | Pass | Fail |
| --- | --- | --- |
| Same-schema FKs only | §5.1 holds FKs within one schema with cardinality | Cross-schema FK or join (`AP-02`) |
| Cross-schema by ID | §5.2 lists every cross-schema link as `Reference` or `Snapshot` | Missing link or wrong kind |
| Natural keys sourced | §5.3 unique keys trace to source rules (idempotency, one-per-owner, effective dating) | Invented unique key presented as sourced |
| Integrity rules complete | Every stated `RULE DAT-1.x` / `DAT-5` integrity rule appears in §6.1 with its ID | Source rule missing |
| Enums sourced | Enum values come from source states, change brief, PRD, or API spec; undefined values are `GAP` | Invented enum value |
| Reference data sourced | §6.3 rows trace to the source | Invented reference data |

**Evaluation method:** Extract every integrity rule, state list, and key rule from the re-fetched sources and confirm each appears once with its source ID.

### Gate 5 — Lifecycle & Governance

| Criterion | Pass | Fail |
| --- | --- | --- |
| One lifecycle row per table | Every §4 table has one §7.1 row (`DM-20`) | Table missing a lifecycle row |
| Lifecycle sourced | Append-only, immutable, and effective-dated rules match source rules | Lifecycle invented or contradicting source |
| Conflicts surfaced | Conflicting source rules appear as a §7 open point and a §13 `GAP` (`DM-18`) | Conflict resolved silently |
| Delete policy sourced | §7.2 follows `DAT-3` erasure rules | Erasure policy invented |
| Governance complete | Every schema or table group has a §8 row; differing-class columns get their own row (`DM-30`) | Missing row or misclassified column |
| Pending values preserved | Every `PENDING (PEND-nn)` / "To be set" reads `**To be set**` citing `PEND-*` with a `GAP` | Pending value filled in or dropped |
| Validation tags preserved | Every `**Requires validation**` tag is carried verbatim | Tag dropped or altered |

**Evaluation method:** Compare §7 and §8 row by row against re-fetched `DAT-1`, `DAT-3`, `PLT-5`, and `PEND-*` items.

### Gate 6 — Snapshots, Projections & Messaging

| Criterion | Pass | Fail |
| --- | --- | --- |
| Snapshot register complete | Every source snapshot row appears in §9.1 with exact capturing column and freezing event | Snapshot missing or altered |
| No minted snapshot keys | `SN-nn` used only where the source defines it; keyless registers cite capturing columns with one `GAP` (`DM-23`) | Invented `SN` key |
| Projections complete | Every projection and `DAT-4` read model appears in §9.2 with sources, owner, and freshness | Missing projection or read model |
| Non-entries kept | §9.3 lists every explicit non-entry, or `None` | Non-entry dropped or registered as snapshot |
| Outbox and inbox placement | Outbox in every producing schema, inbox in every consuming schema (`DM-26`) | Missing or extra messaging table |
| Envelope match | Outbox columns match the `DAT-2` envelope (`DM-27`); inbox PK per `DM-28` | Envelope field missing or invented |
| No-event case handled | With no `DAT-2` / `INT-3`, §10 states "Not applicable" and raises a `GAP` | Messaging tables invented |

**Evaluation method:** Rebuild snapshot, projection, read-model, producer, and consumer lists from the re-fetched source and diff against §9 and §10.

### Gate 7 — Physical Model & API Mapping

| Criterion | Pass | Fail |
| --- | --- | --- |
| Placement sourced | §11.1 values trace to `PLT-1`, `DAT-4`, `PLT-5`, `PLT-6` | Invented placement or access detail |
| Mandatory indexes present | Every source-named index appears with its budget (`DM-33`) | Source index missing |
| Additional indexes justified | Every other index names its query or operation and is `ASSUMPTION` (`DM-32`) | Unjustified or untagged index |
| §11.3 lifecycle SQL only | Only grant revocation, trigger, and column-comment SQL for §7.1 | `CREATE TABLE`, migrations, or ORM code |
| `MODE_A` mapping | §12 states no API spec was supplied and rows are provisional from `INT-2`, `FLOW-nn`, and change brief | Rows presented as final, or unsourced rows |
| `MODE_B` mapping complete | Every API field maps once (`DM-39`); foreign fields as `Call`/`Snapshot`/`Read model` (`DM-36`); storage-only columns listed (`DM-37`) | Field missing, duplicated, or foreign field given a column |
| Unbacked fields flagged | API fields with no storage home and entities with no API are `GAP` | Gap silently ignored |

**Evaluation method:** Re-extract `PLT-*` and index budgets. In `MODE_B`, enumerate every field in the re-fetched API spec and confirm exactly one §12 row.

### Gate 8 — Gaps, Assumptions & Source Validation

| Criterion | Pass | Fail |
| --- | --- | --- |
| Gaps complete | Every `GAP` cited anywhere appears once in full in §13.1 with impact, raise-with, and blocks-this-cycle | Cited gap missing from §13.1 or duplicated |
| Raise-with authentic | Raise-with names a real `PEND-*`, `OI-*`, or owner role | Fabricated item or blank |
| Assumptions confirmable | Every `ASSUMPTION` in §13.2 is confirmable or rejectable in one line | Vague or multi-decision assumption |
| Numbering sequential | `G-nn`, `A-nn` sequential with no gaps; in `CHANGE`, continuing from the baseline (`DM-47`) | Renumbered, skipped, or restarted keys |
| Validation items complete | §13.3 lists every `**Requires validation**` item a model element depends on | Dependent item missing |
| Real gaps not hidden | Missing facts are raised, never guessed (`AP-06`) | Guess presented as fact |

**Evaluation method:** Collect every `GAP` and `ASSUMPTION` reference across §1–§12 and §14; diff against §13. Confirm every raise-with item exists in the re-fetched source.

### Gate 9 — Cycle Integrity

| Criterion | Pass | Fail |
| --- | --- | --- |
| Build status present | Every entity and messaging table carries one build status (`DM-42`) | Missing or multiple statuses |
| Baseline builds nothing (`C0`) | No entity is **Built**; no `🆕` marker used (`DM-40`) | Table built or marker present in `C0` |
| Slice justified (`CHANGE`) | Every **Built in Cn** table is written or read by the feature's `AC-n` or change flow (`DM-43`) | Table built without feature need (`AP-08`) |
| Slice complete (`CHANGE`) | Every table the feature needs is **Built in Cn** or blocked by a named `GAP` | Needed table left **Planned** silently |
| Baseline preserved (`CHANGE`) | Every previous-cycle element survives unless the change brief or source drives the change (`DM-41`) | Element dropped, renamed, or altered without a §14.2 row (`AP-09`) |
| Markers accurate (`CHANGE`) | Every added or changed element carries `🆕 **Cn**`; unchanged elements carry none; previous-cycle markers removed (`DM-45`) | Missing, stale, or false marker |
| Expand only (`CHANGE`) | Tables built in earlier cycles change by expand only, or an expand-and-contract `GAP` is raised (`DM-46`) | Destructive change without `GAP` (`AP-10`) |
| AC coverage (`CHANGE`) | Every `AC-n` is realised in the model or raised as a `GAP` (`DM-49`) | `AC-n` with no model element and no `GAP` |
| Source wins over baseline (`CHANGE`) | Baseline rows contradicting the current source are corrected, marked, and raised as `GAP` (`DM-48`) | Contradiction carried forward silently |
| §14 complete | §14.1–§14.6 present; `C0` uses the "Cycle 0 baseline" fill rules; `CHANGE` §14.2 has one row per change and §14.3 names tables only | Sub-section missing, or §14.3 holds scripts |
| Gate set correct | §14.5 lists exactly the `GAP`s marked blocks-this-cycle in §13.1 | Gate set and §13.1 disagree |

**Evaluation method:** Diff the evaluated model against the re-fetched previous cycle Confluence page (pinned version) section by section, ignoring the Review status value. Every difference must carry a `🆕 **Cn**` marker and a §14.2 row. Map every `AC-n` of the re-fetched change brief to model elements or §13.1 gaps.

### Gate 10 — Content Boundary & Format

| Criterion | Pass | Fail |
| --- | --- | --- |
| Template exact | `# <Product> – Data Model`, subtitle, Review status legend, §1–§14 headings, and table headers match the template | Heading missing, renamed, reordered, or extra |
| Review status untouched | Architect output reads **Current review status:** `Pending evaluation`; review status appears nowhere else in the document | Other value set by the architect, or review status repeated elsewhere |
| No forbidden content | No `CREATE TABLE`, migrations, ORM, IaC, or OpenAPI fragments | Forbidden content present |
| No narration | No agent/run narration, front matter, gate banners, or self-checks beyond the template subtitle | Narration present |
| Mermaid only | Diagrams are fenced Mermaid `erDiagram` or `flowchart` | Image file or other diagram format |
| Style | Declarative present tense; ≤25-word table cells; ≤1 callout per section; status `DRAFT` | Style rule broken |
| Source IDs verbatim | Every source ID matches its source form exactly | Padded, reformatted, or altered ID |
| No example facts | Nothing copied from the reference example | Example fact, column, or ID present |
| JSON clean | Architect JSON holds no `data-model.md` content; storage location matches the S3 file read | Content embedded or storage mismatch |
| Single write target | Architect wrote only to S3 and claims no Confluence publication | Any other write claimed |

**Evaluation method:** Compare headings and table headers against the re-fetched template. Check the Review status legend and current value. Scan for `CREATE TABLE`, `ALTER TABLE`, `class `, `@Entity`, `openapi:`, `resource "`, and image links.

---

## Scoring Model

### Per-Gate Scoring

- **1.0** — All criteria pass
- **0.5–0.9** — Minor issues, mechanically fixable
- **0.1–0.4** — Significant failures; multiple criteria fail
- **0.0** — Complete gate failure

### Score Dimensions

| Dimension | Gate | Weight |
| --- | --- | --- |
| input_verification | G1 | 1.0 |
| entity_completeness | G2 | 2.0 |
| attribute_grounding | G3 | 2.0 |
| keys_and_constraints | G4 | 1.0 |
| lifecycle_and_governance | G5 | 1.5 |
| snapshots_and_messaging | G6 | 1.0 |
| physical_and_api_mapping | G7 | 1.0 |
| gaps_and_assumptions | G8 | 1.0 |
| cycle_integrity | G9 | 2.0 |
| content_boundary_and_format | G10 | 1.0 |

### Overall Score Computation

```
overall_score = (
    input_verification × 1.0 +
    entity_completeness × 2.0 +
    attribute_grounding × 2.0 +
    keys_and_constraints × 1.0 +
    lifecycle_and_governance × 1.5 +
    snapshots_and_messaging × 1.0 +
    physical_and_api_mapping × 1.0 +
    gaps_and_assumptions × 1.0 +
    cycle_integrity × 2.0 +
    content_boundary_and_format × 1.0
) / 13.5 × 10.0
```

Weights reflect downstream impact:

- **2.0x** — Entity completeness, attribute grounding, and cycle integrity. A missing entity, invented column, or broken baseline becomes wrong tables in the Data HLD and generated code.
- **1.5x** — Lifecycle and governance. Wrong classification, retention, or immutability becomes a compliance defect in live data.
- **1.0x** — Input verification, keys, snapshots, physical model, gaps, and format.

### Pass/Fail Threshold

- **Pass:** overall_score >= 7.0 AND zero ownership-fact changes in G2 AND zero fabricated tags or foreign-owned columns in G3 AND zero filled-in pending values in G5 AND zero minted `SN` keys in G6 AND zero forbidden content in G10 AND (`CHANGE`) zero dropped baseline elements and zero uncovered `AC-n` in G9.
- **Fail:** Any of the above conditions is not met.

### Final Decision Rules

| Condition | Decision | Publish to Confluence |
| --- | --- | --- |
| All gates pass, no fixes needed | approved | Yes |
| All gates pass after mechanical fixes | fixed_and_approved | Yes, fixed version |
| Any failure needing human judgment | escalate_to_hitl | Yes, as evaluated, for HITL review |
| `DAT-1` entity missing, or owner/table/classification/retention/residency changed | escalate_to_hitl | Yes, as evaluated, for HITL review |
| Fabricated tag, attribute, enum value, or source ID that cannot be mechanically removed | escalate_to_hitl | Yes, as evaluated, for HITL review |
| Pending value filled in, or source conflict resolved silently | escalate_to_hitl | Yes, as evaluated, for HITL review |
| (`CHANGE`) Baseline element dropped, `AC-n` uncovered, or destructive change without `GAP` | escalate_to_hitl | Yes, as evaluated, for HITL review |
| Forbidden content (DDL, migrations, ORM, IaC, OpenAPI) that cannot be removed without losing model content | escalate_to_hitl | Yes, as evaluated, for HITL review |
| Architect INSUFFICIENT_CONTEXT confirmed genuine | approved | No, nothing to publish |

### Review Status on Publish

The evaluator publishes to Confluence as `<Product-Name>-Data Model - Cn` and sets **Current review status** in the page's Review status legend. This value is the only place the decision appears in the document.

| final_decision | Current review status |
| --- | --- |
| approved | Approved |
| fixed_and_approved | Fixed and approved |
| escalate_to_hitl | Escalate to HITL |

The next cycle reads the page only when the status reads Approved or Fixed and approved (`DM-51`). After human review, the reviewer updates the status on the page.

---

## Mechanical Fix Policy

The evaluator MAY fix the following WITHOUT escalation:

- Restore a template heading or table header to its exact template text.
- Reorder §3.1 rows or §4 tables into exact `DAT-1` order when no row is missing or duplicated.
- Restore a source ID to its verbatim source form.
- Replace a paraphrased `**Requires validation**` tag or `**To be set**` value with the verbatim form.
- Add a missing source tag when exactly one re-fetched source section states the attribute.
- Retag an untagged, unsourced attribute as `ASSUMPTION` and add the matching §13.2 row.
- Add a §13.1 row for a `GAP` cited elsewhere but missing from §13.1, copying the cited wording.
- Remove a duplicate §13.1 or §13.2 row with identical content.
- Renumber `G-nn` and `A-nn` into sequence (`C0` only) and update every reference.
- Correct §14.5 so it lists exactly the `GAP`s marked blocks-this-cycle in §13.1.
- Remove agent/run narration, front matter, gate banners, or self-checks from `data-model.md`.
- Remove review status text repeated outside the Review status legend.
- Restore the Review status legend to its exact template text.
- Remove a stray `🆕` marker from an element identical to the baseline, or remove all `🆕` markers in `C0`.
- Add a missing `🆕 **Cn**` marker to an element that differs from the baseline and already has a §14.2 row.
- Shorten a table cell over 25 words without changing its meaning.
- Reduce callouts to one per section by converting extras to plain sentences.
- Replace an image diagram with nothing only when an equivalent Mermaid diagram already exists.

The evaluator MUST escalate the following:

- Any missing, merged, or renamed `DAT-1` entity. The evaluator never adds entities.
- Any owner, table, classification, retention, residency, or snapshot that differs from the source.
- Any fabricated source tag, source ID, `SN` key, `PEND` key, `FEAT-nn`, or `AC-n`.
- Any foreign-owned non-snapshot column, cross-schema FK, or floating-point money.
- Any invented enum value, constraint, or lifecycle rule presented as sourced.
- Any pending value filled in, or source conflict resolved silently.
- Any missing snapshot, projection, read model, outbox, or inbox. The evaluator never adds model content.
- Any `CREATE TABLE`, migration, ORM, IaC, or OpenAPI content.
- `MODE_B` API field with no §12 row, or a foreign API field given a column.
- (`CHANGE`) Any baseline element dropped, renamed, or altered without a §14.2 row.
- (`CHANGE`) Any `AC-n` with no model element and no `GAP`.
- (`CHANGE`) Any table built without feature need, or needed table left **Planned** without a `GAP`.
- (`CHANGE`) Any destructive change to a previously built table without an expand-and-contract `GAP`.
- (`CHANGE`) `G-nn` or `A-nn` keys renumbered or deleted from the baseline.
- Wrong mode, run mode, cycle, or baseline.
- (`CHANGE`) Baseline page not reviewed (status not `Approved` or `Fixed and approved`), or baseline version not pinned.
- Anything outside this policy.
