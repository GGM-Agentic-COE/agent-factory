# L0-data-model-architect – Best Practices

Modelling rules the L0-data-model-architect applies. Cite the rule key (for example `[DM-07]`) where a rule shapes a modelling decision. If a source document conflicts with a rule here, the source document wins and the conflict is recorded as a GAP.

---

## 1. Ownership

| Key | Rule |
| --- | --- |
| **DM-01** | Every entity has exactly one owning service and one table location, taken from the source's entity register. |
| **DM-02** | A fact has one owner. A column holding another service's fact is allowed only as a registered snapshot or read model. |
| **DM-03** | Across services, hold the other entity's ID only. No foreign key, no join, no copied columns. |
| **DM-04** | An entity used by the source but missing from its register is modelled and raised as a GAP. It is never silently added. |

## 2. Traceability

| Key | Rule |
| --- | --- |
| **DM-05** | Every attribute carries a source: `[section id]`, `[API]`, `[FR-nn]`, `[FEAT-nn AC-n]`, `ASSUMPTION` or `GAP`. No untagged attribute. |
| **DM-06** | Attributes come from, in order: the source's entity and data rules, the flows, the PRD fields, the change brief (Cycle 1 onward), the API spec (Mode B). Anything else is an ASSUMPTION. |
| **DM-07** | When the source defines no types or keys, state one global assumption (A-01) instead of tagging every type. |
| **DM-08** | Keep source names exactly: entities, tables, columns, snapshot keys, event names, open item ids. |

## 3. Keys

| Key | Rule |
| --- | --- |
| **DM-09** | Every table has a surrogate primary key `<table>_id`. If the source names an ID (for example an event partition key), use it. |
| **DM-10** | Natural keys from the source (idempotency, one-per-buyer, one-rate-per-start-date) become UNIQUE constraints. |
| **DM-11** | Parent-child tables in the same schema use foreign keys. State cardinality, including "minimum one" where the source implies it. |

## 4. Money, Time and Codes

| Key | Rule |
| --- | --- |
| **DM-12** | Money is an integer in minor units, named `*_minor_units`, with a `currency` column (ISO 4217). Never floating point. |
| **DM-13** | Corrections and reversals are signed amounts on a new row, not updates. |
| **DM-14** | Timestamps are `timestamptz` and end in `_at`. Dates end in `_on` or are named by period. |
| **DM-15** | Country codes are ISO 3166-1 alpha-2 unless the source says otherwise. |
| **DM-16** | Rates and percentages are integers (basis points) unless the source says otherwise. |

## 5. Lifecycle

| Key | Rule |
| --- | --- |
| **DM-17** | **Append-only** tables: no update or delete. Corrections point at the original (`reversal_of`). |
| **DM-18** | **Immutable once final** tables: corrections are new documents pointing at the original (`credit_note_of`). If the source also describes a draft stage, raise the conflict as a GAP. |
| **DM-19** | **Effective-dated** tables: `valid_from`, `valid_to`, insert-only, no overlap for the same key. |
| **DM-20** | Every table has a lifecycle row in §7.1, even if it is "standard update and delete". |
| **DM-21** | Audit columns on every table: `created_at`, plus `updated_at` on mutable tables only. |

## 6. Snapshots and Projections

| Key | Rule |
| --- | --- |
| **DM-22** | A snapshot column is named `<field>_at_<event>`, carries its register key, and states the event that froze it. |
| **DM-23** | Only snapshots in the source register are registered. A snapshot the model needs but the source lacks is a GAP. |
| **DM-24** | A copied value used for display or comparison only (not for charging or legal records) is an explicit non-entry, listed in §9.3. |
| **DM-25** | Read models list every source table. Only those tables may be replicated. |

## 7. Messaging

| Key | Rule |
| --- | --- |
| **DM-26** | Every schema that publishes events gets an outbox table. Every schema that consumes events gets an inbox table. Derive both from the source's event catalogue. |
| **DM-27** | Outbox columns follow the source's event envelope exactly. |
| **DM-28** | Inbox primary key is (consumer group, processed key). |

## 8. Governance

| Key | Rule |
| --- | --- |
| **DM-29** | Classification, retention and encryption key come from the source. Never infer them. |
| **DM-30** | A column's classification follows its data. A PII column in a Financial table is flagged in §8. |
| **DM-31** | PII columns are marked for encryption at rest. |

## 9. Physical

| Key | Rule |
| --- | --- |
| **DM-32** | Every index names the query or API operation it serves. Equality columns first, then range or sort. |
| **DM-33** | Indexes named in the source are mandatory. Others are ASSUMPTIONS. |
| **DM-34** | snake_case, singular table names. |

## 10. API Mapping (Mode B)

| Key | Rule |
| --- | --- |
| **DM-35** | Treat every API response as a view, not a table. |
| **DM-36** | An API field owned by another service is a **Call**, **Snapshot** or **Read model**, never a column. |
| **DM-37** | Add storage-only columns the API never shows: keys, idempotency, snapshots, correction links, audit. |
| **DM-38** | Rename API fields where storage meaning differs (for example `price` → `unit_price_minor_units_at_placement`). |
| **DM-39** | Every API field gets a row in §12. Fields with no storage home, and entities with no API, are GAPs. |

## 11. Cycles

| Key | Rule |
| --- | --- |
| **DM-40** | Cycle 0 models every entity in the source register. Nothing is built in Cycle 0; every entity is **Planned** or **Not yet built**. |
| **DM-41** | Cycle 1 onward edits the previous cycle's model in place. Never regenerate it from scratch. |
| **DM-42** | Every entity and messaging table carries one build status: **Built in Cn**, **Planned** (a later feature builds it) or **Not yet built** (waits on a pending decision or GAP). |
| **DM-43** | A cycle builds only the tables its feature's acceptance criteria and flow need. |
| **DM-44** | A table built in a cycle gets all its modelled columns now. Columns a later feature first writes are recorded as an ASSUMPTION. |
| **DM-45** | Every element added or changed in a cycle carries `🆕 **Cn**`. Markers from earlier cycles are removed; Confluence page versions hold the history. |
| **DM-46** | A table built in an earlier cycle changes by expand only (add nullable column, add enum value, add index). Removing or renaming needs an expand-and-contract step and is raised as a GAP. |
| **DM-47** | `G-nn` and `A-nn` keys are never renumbered or deleted. Closed gaps read "Closed in Cn". New keys continue the sequence. |
| **DM-48** | If the current source contradicts the previous model, the source wins. Correct the row, mark it `🆕 **Cn**`, and raise a GAP. |
| **DM-49** | Every acceptance criterion of the cycle's feature is realised in the model or raised as a GAP. |
| **DM-50** | §14 is rewritten every cycle and records only that cycle's change, build order, gate and handoff. |
| **DM-51** | The previous cycle's model is read from its Confluence page (`<Product-Name>-Data Model - C(n-1)`) at a pinned page version, and only when its review status reads Approved or Fixed and approved. |

## 12. Anti-patterns – Always Reject

| Key | Anti-pattern |
| --- | --- |
| **AP-01** | A column holding another service's fact that is not a registered snapshot. |
| **AP-02** | A cross-schema foreign key or join. |
| **AP-03** | Floating-point money. |
| **AP-04** | Copying the API response shape straight into a table. |
| **AP-05** | An untagged attribute. |
| **AP-06** | Filling a gap by guessing instead of raising it. |
| **AP-07** | Renaming or merging source entities. |
| **AP-08** | Building a table in a cycle whose feature does not need it. |
| **AP-09** | Dropping, renaming or renumbering a previous cycle's element without a recorded change. |
| **AP-10** | Changing a built table by anything other than expand only, without an expand-and-contract GAP. |
| **AP-11** | Building on a previous cycle's page that has not passed review. |
