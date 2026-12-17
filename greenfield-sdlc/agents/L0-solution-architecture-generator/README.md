# L0-solution-architecture-generator

> **Status: built (Cycle 0 invocation).** This folder holds only
> `spec.yaml` and this README; the prompt is
> `prompts/L0-solution-architecture-generator/instructions.md`, and its EXPECTED OUTPUT
> section defines the output (there is no separate `output_schema.json`).
> The Document Template and the rubric (`evaluation.md`) are read from
> GitHub at fixed locations in `aava-skills` (branch `main`):
> `agents/L0-solution-architecture-generator/templates` and `agents/L0-solution-architecture-generator-evaluator/evaluation`.
> **Read "Relationship to the three viewpoint architects" before wiring
> this into a workflow.**

## Purpose

Cycle 0 of the ADLC architecture regime
([Architecture in the ADLC](../../foundational_arch_rationale_v2.html) § 6).
It writes `solution-architecture.md`: how each demand in the approved
`target-architecture.md` is met. It names technologies; the target never
does.

The document follows a fixed twelve-section shape (overview, drivers,
application, data, integration, flows, platform, security, traceability,
open items, decisions, glossary), written in an architect's voice with
Mermaid figures.

| Part | Sections | What it decides | Read by |
|---|---|---|---|
| Application | APL-1..4 | Component catalogue, service responsibilities and dependencies, shared patterns, failure policy | HLD agents |
| Data | DAT-1..4 | Entity model with retention and residency, data rules per invariant, snapshot register, event envelope, classification policy, planes | HLD agents, test data agents, baseline generator |
| Integration | INT-1..4 | One protocol decision per APP-2.3 edge, contract rules, planned contracts, topics and consumer declarations, end-to-end flows | API-spec and HLD agents, contract tests |
| Platform | PLT-1..6 | Runtime, environments, pipeline and **Cycle 0 exit proof**, observability, resilience and retention tiers, **capability register** | Impact assessor (every change), Platform Lead |
| Security | SEC | How each target SEC-* control and TB-* boundary is implemented | Security review, test agents |
| Index | Section 10 traceability, "Constraints honoured" | Every target REQ-* → **Met** or **Not yet built** with a reason; every CON-* → its realising rule | gr-L0-architecture-conformance |
| Open items | Section 11 PEND rows | Every decision not yet made, with its owner, the condition that resolves it, and what it blocks | Impact assessor, approvers |

It runs after the Enterprise Architect approves the target. A target that
is not yet approved always gives a dry run: the document carries the
draft-target line and `gate_ready` is false. There is no switch for it.

The cloud always comes from the enterprise architecture KB's group
default (EA11); there is no hosting input.

## Decisions worth knowing

**1. Cycle 0 decides only what Cycle 0 needs.** A capability is decided now
if it is band First, has High lead time, is part of the exit proof, or is a
policy every context needs before the first feature. Everything else is
**deferred**: its PLT-6 row is NOT PRESENT with the band that needs it, its
REQ is NOT_YET_BUILT, and the impact assessor raises the first change that
needs it to Tier 2. In the example, search, scheduled jobs and email are
deferred. That matches what HarvestLink actually did: search arrived at C2,
jobs at C4a, email at BF-2c.

**2. Technology is grounded or labelled PROPOSED.** Approval comes from
Enterprise Architecture KB **EA11**, the approved platform catalogue
(STD-TECH-01), added in KB v1.2.0. Selection order: estate mandate (EA9 API
gateway) → EA11 `adopt` → `contain` only with an exception → otherwise
**PROPOSED, lifecycle unverified**. `retire` is never selectable. The schema
enforces it: lifecycle `unverified` forces `decision_status: PROPOSED`, an
EA11 product can't be DECIDED unless EA11's catalogue status is APPROVED,
`contain` requires an `exception_ref`, and `retire` isn't in the enum. If
EA11 is missing or not approved, the document's first line says so.

**3. Every rejected alternative names what it lost on.** That is a REQ
budget, a lifecycle status or an estate rule, never "industry standard"
(PRIN-01). Examples: Service Bus can't meet the 24 h replay budget; Azure SQL
can't natively refuse overlapping validity windows (INV-08); B2C is `retire`.

**4. No invented numbers.** A timeout is the REQ-INT budget or an allocation
from a parent budget with the arithmetic shown (INT-1.06: 800 − 200 → 100 ms).
Anything else is PENDING with a condition trigger. RTO/RPO, Session
retention and catalogue retention are PENDING in the example, because no
source states them.

**5. Target questions are checked before being carried.** The agent asks
whether its design makes a target open question moot. In the example, local
token validation answers OQ-01 (there's no runtime call to budget), and
archiving the rendered statement alongside its figures answers OQ-03. OQ-02
is carried as PEND-05.

**6. The agent never certifies Cycle 0.** Every exit-proof criterion is
`NOT_YET_PROVEN` (a schema constant); the Platform Lead signs it.

**7. `items` keys match the baseline generator.** `entity_ownership`,
`classification_register`, `events`, `data_planes`, `flows`, `contracts`,
`capability_register`, `pending_decisions`, `exceptions_recorded` and
`cycle0_exit_proof` are the keys `L0-arch-baseline-generator` already reads
from the three viewpoint outputs, so one output from this agent can feed it.
`flows` holds the per-edge INT-1 decisions; the INT-4 register is
`end_to_end_flows`.

## Relationship to the three viewpoint architects

The repo already has `L0-design-data-architect`,
`L0-design-integration-architect` and `L0-design-platform-architect`, each
writing its own document (`data-architecture.md` DAT-1..10,
`integration-architecture.md` INT-1..13, `platform-architecture.md`
PLT-1..19). The v2 regime replaces them with **one** agent and **one** file,
as `harvestlink-docs/architecture/solution-architecture.md` shows. The
regime allows a split by viewpoint only when the file grows too large to
read, and only if the section IDs are kept.

This agent follows v2. The two section spines overlap but are not the same:

| | v2 (this agent) | Viewpoint agents |
|---|---|---|
| DAT-1..4 | entity model, envelope, classification, planes | same meaning |
| INT-1..4 | protocol rules, contracts, topics, flows | principles, styles, contract rules, flow register |
| PLT-2..5 | environments, pipeline, observability, resilience | topology, persistence, messaging, object storage |
| PLT-6 | capability register | capability register |

Running both in one workflow would give two answers for the same section ID.
Pick one. **Recommended: adopt this agent and mark the three viewpoint
agents superseded.** Their prompts hold good detailed guidance (the
templates in `DAT-/INT-/PLT-template.md` at the repo root) that could later
seed a split-by-viewpoint mode if the file outgrows a single read.

## Inputs

| Input | Required | Value | Used for |
|---|---|---|---|
| `product-name` | Yes | The product name as the other agents used it in Confluence titles | Reading the page `<product-name>-target-architecture`; the first part of the S3 folder `<product-name>/<workflow-execution-id>` |
| `confluence-space-key` | Yes | The Confluence space holding the target page | The Confluence read, with the page title |

The target architecture can also be **uploaded** to the run as a file; an
upload is used first and skips the Confluence read.

Not inputs:
- **Direct input:** there is no pasted target input.
- **PRD:** not read at all.
- **Document Template:** read from GitHub at a fixed location, `aava-skills`, branch `main`, `agents/L0-solution-architecture-generator/templates`.
- **KBs:** the three are attached in AAVA, not passed as input.
- **Cloud:** always the enterprise architecture KB's group default.
- **Workflow id:** `wf-` + the run id from the upload path `/app/<run-id>/`, an explicit id in the request, or a generated one.
- **S3 folder:** `<product-name>/<workflow-execution-id>`.
- **Draft target:** always a dry run, not an error.

## Tools (names as attached in AAVA)

| Tool | Calls per run | What it does here |
|---|---|---|
| `tool-L0-confluence-reader-using-page-title` | At most 2 (one page, one retry) | Reads `<product-name>-target-architecture` by `page_title` and `space_key`, only when no target was uploaded |
| `tool-L1-github-reader-secrets-manager-using-app` | At most 2 | Reads `solution-architecture-template.md` from `aava-skills` / `main` / `agents/L0-solution-architecture-generator/templates` |
| `tool-L1-s3-writer` | At most 2 | Saves `solution-architecture.md` to `<product-name>/<workflow-execution-id>/` |

Attached KBs: Enterprise Architecture KB (needs the approved platform catalogue, EA11), Enterprise Security KB (needs the residency standard ES9 and the encryption standard ES10) and Food Domain API Patterns KB.

## What it reads

| Input | Source | Required? | Why |
|---|---|---|---|
| `target-architecture.md` | An upload, else the Confluence page `<product-name>-target-architecture` | **Yes**, approved (status **Approved**, Enterprise Architect row signed) | Every entity, interaction (R-nn), registered read model, demand, QA, constraint, control and open item (OI-nn), and the resolved principles (Section 3). The older layout (front matter, APP-2.3 E-nn edges, § 4.2 bands) is still read |
| Enterprise Architecture KB v1.2.0+ | Knowledge base attached in AAVA | Must (not attached → `REFERENCE_UNAVAILABLE`) | **EA11 approved platform catalogue and regions**; BP8 lifecycle rule; PRIN-08; EA2/EA3/EA4/EA6/EA9/EA10 estate rules and mandates |
| Enterprise Security KB | Knowledge base attached in AAVA | Must (not attached → `REFERENCE_UNAVAILABLE`) | ES1, ES3, ES4, ES5, ES9, ES10 |
| Food Domain API Patterns KB | Knowledge base attached in AAVA | Should; swap per domain (not attached → degraded run) | FD4 sync table and degraded modes, FD5 versioning, FD7 consumer declarations, FD8 signals |
| Document Template `solution-architecture-template.md` | GitHub, fixed location: `aava-skills`, `main`, `agents/L0-solution-architecture-generator/templates` | Must (unreadable → `REFERENCE_UNAVAILABLE`) | **Headings, tables, callouts and every cell's fill rule.** Not embedded in the prompt; edit it in the repo |

The inputs are `product-name` and `confluence-space-key`; the target is an
upload or the page read by title in that space. The
three KBs are the knowledge bases attached to the agent in AAVA, never page
ids; the agent tells them apart by content, and the evaluator has the same
three attached. The template location is fixed in the prompt.

**Not inputs:** `binding-principles.json` (the approved target already
carries the resolved principles and deviations) and a per-run platform
catalogue file (the catalogue is enterprise-wide, so it lives in the KB as
EA11).

**Two ways in.** The target arrives as (1) an **uploaded file** (`.md`,
`.json`, or a Confluence `.html`/`.xml` export), identified by file name
or, if renamed, by its content, or (2) the **Confluence page**
`<product-name>-target-architecture`, read only when nothing was uploaded.
`items.document_control.target_source` records the route; the document
itself carries no front matter.

**Confluence specifics.** `tool-L0-confluence-reader-using-page-title`
finds the page by its exact title in the `confluence-space-key` space and
returns storage-format XHTML, not markdown. The prompt tells the agent to
read headings and tables and match section ids in their text.

**Output.** The full document is saved to S3 with `tool-L1-s3-writer`
(one call: `folder_name = <product-name>/<workflow-execution-id>`, the run
folder, `file_name = solution-architecture.md`). The folder is never an
input: the evaluator takes it from `artifacts[0].storage`, and the final JSON carries the S3 location in
`artifacts[0].storage` (`bucket`, `key`, `write_mode: saved`) with an empty
`content`. The document is written once, into the tool call, so the long
output is split over two model turns (document ~20k tokens, then items
~8k) instead of one ~27k-token answer. When the S3 writer is not
attached, or the save fails after one
retry, the full document is returned in `artifacts[0].content` instead
(`write_mode: not_saved | failed`), never as a file path.
`L0-solution-architecture-generator-evaluator` reads it from S3 (or from the JSON),
evaluates it, corrects it and publishes it to Confluence as
`<product-name>-solution-architecture`.

## Composition

```
greenfield-sdlc/agents/L0-solution-architecture-generator/
├── spec.yaml
└── README.md                                   # this file

greenfield-sdlc/prompts/L0-solution-architecture-generator/
└── instructions.md                             # the prompt; EXPECTED OUTPUT defines the output

aava-skills (branch main)
├── agents/L0-solution-architecture-generator/templates/solution-architecture-template.md   # the Document Template, read at runtime
└── agents/L0-solution-architecture-generator-evaluator/evaluation/evaluation.md                      # the rubric, read by the evaluator
```

## Open items

1. **Choose between this agent and the three viewpoint architects** (see
   above). Until then, don't wire both.
2. **EA11 is illustrative.** Like the rest of Enterprise Architecture KB,
   it describes the fictional Thornbury Foods scenario: Azure-based to match
   EA2, with one `contain` and one `retire` entry. Every DECIDED technology
   in the example rests on it. Replace it with the real organisation's
   catalogue, owned by Enterprise Architecture, on deployment.
3. **Per-change invocation not built.** After Cycle 0 this file is edited in
   place on change branches (Step 2). That mode reads a change brief and
   edits named sections; it is a separate build.
4. **Not wired into `L1-WF-greenfield-idea-to-pr.yaml`.** It belongs at
   Cycle 0, after roadmap planning: this agent, then
   `L0-solution-architecture-generator-evaluator` (which publishes to Confluence),
   then the Solution Architect and Platform Lead HITL gates, then
   `L0-arch-baseline-generator`. The workflow passes `product-name` and
   `confluence-space-key` to both agents, and `confluence-folder-name` to
   the evaluator; the KBs are attached in AAVA, GitHub locations are fixed,
   and the S3 run folder comes from the workflow id.
9. **The target architect still writes to blob** and still reads
   `binding-principles.json`. Its output needs to reach Confluence as
   `<product-name>-target-architecture`; until then, upload the target.
5. **Baseline generator inputs.** It currently requires four separate
   outputs. Pointing it at this agent means accepting one
   `solution_architecture_output` in place of the data, integration and
   platform outputs. The keys already line up (decision 7).
6. **`gr-L0-secret-scanner` and `gr-L0-architecture-conformance` aren't
   built.** The check script used on the example (entity, edge, demand,
   constraint and PEND cross-references against the target) could seed the
   conformance guardrail's mechanical half.
7. **Rubric and template location.** Both live in `aava-skills` (branch
   `main`), at `agents/L0-solution-architecture-generator-evaluator/evaluation` and
   `agents/L0-solution-architecture-generator/templates`; edit them there.
8. **No examples or golden set, for now.** The agent writes from the
   template and its writing rules.
10. **Tool names.** The tools above, and those in `spec.yaml`, are the
   names attached in AAVA.
