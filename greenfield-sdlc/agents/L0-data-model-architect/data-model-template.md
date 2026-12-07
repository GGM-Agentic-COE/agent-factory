# {{Product}} – Data Model

> **Cycle:** {{C0 / Cn}} · **Run mode:** {{Baseline / Change}} · **Mode:** {{A – No API spec (data-first) / B – API spec present (contract-first)}}
> **Primary source:** {{Solution Architecture page title}} ({{page id}} v{{page version}})

### Review status

**Current review status:** {{Pending evaluation}}

| Review status | Meaning |
| --- | --- |
| Pending evaluation | Written by the data model architect. Not yet evaluated |
| Approved | Passed every evaluation gate with no fixes |
| Fixed and approved | Passed every evaluation gate after mechanical fixes |
| Escalate to HITL | Published with findings that need human review. The next cycle does not read this page until the status reads Approved or Fixed and approved |

---

## 1. Document Control

| Attribute | Value |
| --- | --- |
| **Document** | {{Product}} Data Model |
| **Confluence page** | {{Product-Name}}-Data Model - {{Cn}} |
| **Cycle** | {{C0 / Cn}} |
| **Run mode** | {{Baseline – full model, nothing built / Change – previous cycle's model edited in place}} |
| **Change** | {{FEAT-nn – feature name, or `None – Cycle 0 baseline`}} |
| **Baseline** | {{{{Product-Name}}-Data Model - C(n-1), page id and version, or `None – Cycle 0`}} |
| **Status** | Draft – generated, awaiting evaluation |
| **workflow_execution_id** | {{inherited from upstream, never generated}} |
| **Mode** | {{A or B, with one line on why}} |
| **Source documents** | {{Solution Architecture page id and version}} · {{PRD page id and version}} · {{API spec name and version, or `Not supplied`}} · {{Change brief page id and version, or `None – Cycle 0`}} |
| **Source sections used** | {{list, for example PLT-1, DAT-1 to DAT-4, INT-2, INT-3, FLOW-01 to FLOW-nn}} |
| **Best-practices KB** | {{KB name and version}} |
| **Downstream consumers** | Data HLD agent, Data Code Generator agent, API Contract agent |

### Tagging convention

| Tag | Meaning |
| --- | --- |
| `[REF]` | Traced to a named source section, written as `[<section id>]`, for example `[DAT-1]`, `[FLOW-03]` |
| `[API]` | Traced to the API spec (Mode B only) |
| `[FR-nn]` | Traced to a PRD functional requirement |
| `[FEAT-nn AC-n]` | Traced to an acceptance criterion of the cycle's feature (Cycle 1 onward) |
| `ASSUMPTION` | Not stated in any source. Proposed by the agent and must be confirmed |
| `GAP` | Required by a source rule but missing from the source registers |
| `🆕 **Cn**` | Added or changed in this cycle. Unmarked elements are unchanged from the previous cycle (Cycle 1 onward) |

### Build status

| Status | Meaning |
| --- | --- |
| **Built in Cn** | Table is built by the cycle named. Code exists from that cycle on |
| **Planned** | Modelled. A later feature builds it |
| **Not yet built** | Modelled. Waits on a pending decision or GAP named in the row |

> **Global assumption A-01.** {{State here if the source defines no data types or primary keys, so every type and key is proposed. Remove if not applicable.}}

---

## 2. Scope and Inputs

| Item | Value |
| --- | --- |
| **Database** | {{engine, version, instance layout}} `[ref]` |
| **Schemas in scope** | {{list}} `[ref]` |
| **Built this cycle** | {{schemas and tables built in this cycle, or `None – Cycle 0 baseline`}} |
| **Out of scope** | {{services or stores that own no entities, with reason}} `[ref]` |
| **Other stores** | {{object store, search index, analytical store}} `[ref]` |
| **Controlling principle** | {{the source's ownership rule, for example "one owner per fact"}} `[ref]` |

---

## 3. Conceptual Model

### 3.1 Entity catalogue

| Entity | Owner | Table | Classification | Retention | Status |
| --- | --- | --- | --- | --- | --- |
| {{Entity}} | {{owning service}} | `{{schema.table}}` | {{class}} | {{period}} | {{Built in Cn / Planned / Not yet built – reason}} |

> {{One callout naming this cycle's slice and why. Cycle 0: state that nothing is built.}}

### 3.2 Entity relationship diagram

Solid lines are foreign keys within a schema. Dashed lines are **references by ID only** across schemas.

```mermaid
erDiagram
  %% PARENT ||--o{ CHILD : "same schema FK"
  %% OWNER ||..o{ REFERRER : "ref by id"
  %% SOURCE ||..o{ CAPTURER : "SN-nn or capturing column"
```

---

## 4. Logical Model – Data Dictionary

Every table also gets the audit columns in §7.3. They are not repeated below.

### 4.n Schema `{{schema}}`

**{{schema.table}}** · {{Built in Cn / Planned / Not yet built}}

| Attribute | Type | Req | Source |
| --- | --- | --- | --- |
| {{table}}_id | {{type}}, PK | Y | {{[ref] or ASSUMPTION}} |
| {{attribute}} | {{type}} | {{Y/N}} | {{[ref] / [API] / [FR-nn] / [FEAT-nn AC-n] / ASSUMPTION / GAP G-nn}} |

{{Repeat per table. Tables with no defined fields list the key only, then a row: `— | — | — | GAP G-nn`.}}

---

## 5. Keys and Relationships

### 5.1 Within a schema (database foreign keys)

| Child | Parent | Cardinality | Source |
| --- | --- | --- | --- |
| {{schema.table.column}} | {{schema.table}} | {{N : 1}} | {{ref}} |

### 5.2 Across schemas (by ID only, no foreign key, no grant)

| Column | Refers to | Kind |
| --- | --- | --- |
| {{schema.table.column}} | {{schema.table}} | {{Reference / Snapshot SN-nn or capturing column}} |

### 5.3 Natural and unique keys

| Table | Unique key | Source |
| --- | --- | --- |
| {{schema.table}} | {{columns}} | {{ref}} |

---

## 6. Constraints and Enums

### 6.1 Constraints

| Table | Constraint | Source |
| --- | --- | --- |
| {{schema.table}} | {{CHECK / UNIQUE / EXCLUDE ...}} | {{ref}} |

### 6.2 Enums

| Enum | Values | Source |
| --- | --- | --- |
| `{{enum_name}}` | {{values}} | {{ref}} |

### 6.3 Reference data

| Data | Owner | Source |
| --- | --- | --- |
| {{data}} | {{schema.table}} | {{ref}} |

---

## 7. Lifecycle Rules

### 7.1 By table

| Table | Lifecycle | Source |
| --- | --- | --- |
| {{schema.table}} | {{Append-only / Immutable once issued / Effective-dated / Soft state / Hard delete after n}} | {{ref}} |

> {{Open points where two source rules conflict. Each must also appear as a GAP in §13.}}

### 7.2 Delete policy

| Classification | Erasure request |
| --- | --- |
| {{class}} | {{Honoured / Overridden by statutory retention}} |

### 7.3 Audit columns (all tables)

| Column | Type | Source |
| --- | --- | --- |
| {{column}} | {{type}} | {{ref or ASSUMPTION}} |

---

## 8. Governance

| Schema / table | Classification | Retention | Encryption key | Notes |
| --- | --- | --- | --- | --- |
| {{schema.table}} | {{class}} | {{period}} | {{key}} | {{residency, erasure, column-level rules}} |

---

## 9. Snapshots and Projections

### 9.1 Snapshot register

| Key | Capturing column | Source (owner) | Frozen by | DB comment |
| --- | --- | --- | --- | --- |
| {{SN-nn, or capturing column where the source register has no key}} | {{schema.table.column}} | {{Entity.field (Owner)}} | {{event}} | {{`SN-nn` or capturing column}} |

### 9.2 Projections and read models

| Name | Store | Sources | Owner | Freshness | Source |
| --- | --- | --- | --- | --- | --- |
| {{name}} | {{store}} | {{tables}} | {{owner}} | {{SLA}} | {{ref}} |

### 9.3 Explicit non-entries

{{Columns that look like snapshots but must never be registered, with the reason. Write `None` if there are none.}}

---

## 10. Messaging Tables

| Table | Schema | Why | Status | Source |
| --- | --- | --- | --- | --- |
| outbox | {{schema}} | {{events published}} | {{Built in Cn / Planned}} | {{ref}} |
| inbox | {{schema}} | {{events consumed}} | {{Built in Cn / Planned}} | {{ref}} |

**outbox (per publishing schema)**

| Attribute | Type | Source |
| --- | --- | --- |
| {{envelope field}} | {{type}} | {{ref}} |

**inbox (per consuming schema)**

| Attribute | Type | Source |
| --- | --- | --- |
| {{field}} | {{type}} | {{ref}} |

---

## 11. Physical Model

### 11.1 Placement and access

| Item | Value | Source |
| --- | --- | --- |
| Engine | {{value}} | {{ref}} |
| Isolation | {{value}} | {{ref}} |
| Authentication | {{value}} | {{ref}} |
| Analytical plane | {{value}} | {{ref}} |
| Scale trigger | {{value}} | {{ref}} |

### 11.2 Indexes

| Table | Index | Query it serves | Source |
| --- | --- | --- | --- |
| {{schema.table}} | {{columns}} | {{query or API operation}} | {{ref or ASSUMPTION}} |

### 11.3 Grants and triggers

```sql
-- Only for tables with lifecycle rules in §7.1. Cite the rule in each comment.
```

---

## 12. API ↔ Storage Mapping

{{Mode A: state that no API spec was supplied and that rows are provisional, drawn from the source's operation catalogue, flows, and the change brief.}}
{{Mode B: full mapping. Every API field must have one row.}}

| API operation / field | Storage home | Kind | Source |
| --- | --- | --- | --- |
| {{operation · field}} | {{schema.table.column / read model / owning service}} | {{Column / Snapshot / Call / Read model / Derived / Must not get a column}} | {{ref}} |

---

## 13. Assumptions and Open Questions

### 13.1 Gaps against the source

| Key | Gap | Impact | Raise with | Blocks this cycle |
| --- | --- | --- | --- | --- |
| G-nn | {{gap}} | {{what cannot be modelled or is provisional}} | {{role or open item id}} | {{Yes / No / Closed in Cn}} |

### 13.2 Assumptions

| Key | Assumption |
| --- | --- |
| A-nn | {{assumption}} |

### 13.3 Items requiring validation in the source

{{Source elements marked as unratified, and the model elements that depend on them. Write `None` if there are none.}}

---

## 14. Cycle Change Record

{{Rewritten every cycle. Cycle 0 fills §14.1, §14.5 and §14.6 only and writes `Not applicable – Cycle 0 baseline` under §14.2 to §14.4.}}

### 14.1 Change source

| Item | Value |
| --- | --- |
| **Feature** | {{FEAT-nn – name, or `None – Cycle 0 baseline`}} |
| **Flow** | {{FLOW-nn}} `[ref]` |
| **Services touched** | {{services}} `[ref]` |
| **AC-n** | {{acceptance criterion, verbatim}} |

### 14.2 Model changes

| Element | Change | Driven by |
| --- | --- | --- |
| {{schema.table.column / enum / index / table}} | {{Added / Changed / Status set / Corrected / GAP raised / GAP closed}} | {{[FEAT-nn AC-n] / [ref] / DM-nn}} |

### 14.3 Tables built in this cycle

| Order | Item | Depends on | Blocked by |
| --- | --- | --- | --- |
| {{n}} | {{schema and roles / enum / schema.table / outbox / inbox}} | {{order numbers}} | {{G-nn or None}} |

> {{One callout: expand only, or the expand-and-contract step needed for a table built in an earlier cycle.}}

### 14.4 Events and snapshots in this cycle

| Event / snapshot / projection | State this cycle | Source |
| --- | --- | --- |
| {{name}} | {{Written / Read / Untouched – reason}} | {{ref}} |

### 14.5 Gate for code generation

{{The `G-nn` set that must close before this cycle's tables reach the Data HLD and code generator. Cycle 0: `No code generation in Cycle 0`.}}

### 14.6 Handoff

| Consumer | Uses |
| --- | --- |
| Data HLD agent | {{sections and rows; Cycle 0: foundation decisions only}} |
| Data Code Generator agent | {{sections and rows; Cycle 0: none}} |
| API Contract agent | {{sections and rows, Mode A only}} |
