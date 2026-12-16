# L0-solution-architecture-generator-evaluator

## Purpose

`L0-solution-architecture-generator`'s own Reflection block covers what the
generator thought it did. This evaluator checks whether it actually did it.
A schema-valid solution-architecture.md can drop an entity from DAT-1, omit
an APP-2.3 edge from INT-1, leave a REQ-* out of the satisfaction index, or
mark a technology DECIDED when EA11 was absent — and none of those failures
would show up in the generator's own self-check count. This agent catches
them before the Solution Architect and Platform Lead gates by running every
completeness check as set membership against the original target.

## What does it do?

Reads `solution-architecture.md` from the generator's JSON output (or an
upload), the original `target-architecture.md` it was built from (upload or
the Confluence page `<product_name>-target-architecture`), the three KBs
(attached in AAVA, the same KBs the generator has) and the rubric (GitHub,
fixed location), and produces:
- **Six set-membership completeness checks**, each derived independently from
  the target: entities → DAT-1, edges → INT-1, REQ-* → satisfaction index,
  CON-* → constraint realisation table, § 4.2 capability classes → PLT-6,
  SEC-*/TB-* → security controls
- **Technology grounding check**: every technology traces to EA11 (source,
  lifecycle, decision status); no DECIDED claim where EA11 was absent or
  not APPROVED; every `contain` has a recorded exception; nothing marked
  `retire`
- **Number grounding check**: every retention, residency, timeout, RTO, RPO
  traces to a target budget, KB section or arithmetic allocation, or is
  PENDING with a condition trigger in a PEND row
- **Scope check**: only band-First, high-lead-time, exit-proof and
  cross-context-policy capabilities are DECIDED; everything else is NOT
  PRESENT with its band
- **Cross-section consistency check**: DAT-1 classifications match DAT-3
  classes; INT-1 sync edges align with INT-2 contracts; INT-1 event edges
  align with INT-3 topics; PLT-6 AVAILABLE rows appear in the Cycle 0 exit
  proof
- Fixes what is mechanically recoverable from the upstream target; escalates
  genuine judgment calls
- **Publishes** the corrected document to Confluence for every final_decision,
  including `escalate_to_hitl` — the Solution Architect and Platform Lead
  review it there

## How does it work?

```
generator JSON (artifacts[0].content) ──► this evaluator (evaluate + fix) ──► Confluence: <product>-solution-architecture
   target from Confluence (by title), KBs attached ─┘   rubric from GitHub ─┘
```

1. Takes `solution-architecture.md` from **S3** with `tool-L1-s3-files-reader`
   (the run folder `<Product>/<workflow_execution_id>`, from the generator
   JSON's `artifacts[0].storage`; never an input), else from the generator JSON's
   `artifacts[0].content`, else from an upload,
   and `target-architecture.md` / `prd.md` from an upload or the Confluence
   pages `<product_name>-target-architecture` / `<product_name>-prd`
2. Searches the three KBs attached in AAVA (the same KBs the generator
   has), and reads the scoring rubric (`evaluation.md`) from **GitHub**
   with `tool-L1-github-reader-secrets-manager-using-app` — one call, at the fixed location
   `aava-skills`, `main`, `L0-solution-architect/evaluation`.
   An unreadable rubric fails with `REFERENCE_UNAVAILABLE`
3. Builds six id sets from `target-architecture.md` (entities, edges,
   REQ-*, CON-*, capability classes, SEC-*/TB-*) and checks each by set
   membership against the corresponding section of `solution-architecture.md`
4. Verifies technology grounding section by section (PLT-1 decisions first,
   then data and integration choices)
5. Verifies every PEND row has a condition trigger; checks every PENDING
   value has a PEND row
6. Re-derives cross-section consistency independently (DAT-1 ↔ DAT-3,
   INT-1 ↔ INT-2/INT-3, PLT-6 ↔ exit proof)
7. Fixes mechanically-recoverable gaps (a missing satisfaction-index row
   restorable from the target's REQ-* text; a corrected decision status
   where EA11 was absent). Never invents a technology, entity or constraint
   not grounded in the target
8. **Publishes** the corrected document to Confluence with
   `tool-L1-confluence-writer` — `title = <product_name>-solution-architecture`,
   content converted to XHTML, `space_key` from the request — for **every**
   final_decision. Issues that could not be fixed are in findings

## Inputs

| Input | Required | Value | Used for |
|---|---|---|---|
| `product_name` | Yes | Same value as the generator's, e.g. `HarvestLink` | Finding the target and PRD pages by title; the published page title `<product_name>-solution-architecture` |
| `confluence_space_key` | Yes | Same value as the generator's, e.g. `AAVAKB` | Reading the target and PRD pages, and publishing the corrected document |

Not inputs:
- **The document:** `solution-architecture.md` comes from S3, from the run folder in the generator JSON's `artifacts[0].storage`. Failing that, it comes from the generator JSON's `artifacts[0].content`, then from an upload.
- **Confluence pages:** read by title: `<product_name>-target-architecture` and `<product_name>-prd`.
- **Rubric:** read from a fixed location, `aava-skills`, branch `main`, `L0-solution-architect/evaluation`.
- **KBs:** the three are attached in AAVA, the same as the generator's.

## Tools (names as attached in AAVA)

| Tool | Calls per run | What it does here |
|---|---|---|
| `tool-L1-s3-files-reader` | At most 2 | Reads `solution-architecture.md` from the generator's run folder |
| `tool-L0-confluence-reader-using-page-title` | At most 4 | Reads the target and PRD by `page_title` and `space_key`, when not uploaded |
| `tool-L1-github-reader-secrets-manager-using-app` | At most 2 | Reads the rubric `evaluation.md` from `aava-skills` / `main` / `L0-solution-architect/evaluation` |
| `tool-L1-confluence-writer` | One per chunk (usually 5–6), plus one retry for a failed chunk | Publishes the corrected document to `<product_name>-solution-architecture`. An existing page with that title gets the content **appended**, so clear it between test runs |
| `KnowledgeRAGTool` | Only for a section the excerpts lack; one retry | Searches the attached KBs. The excerpts AAVA supplies count as KB content |

Attached KBs: `kb-L0-enterprise-architecture`, `kb-L0-enterprise-security` and `kb-L0-food-domain-api-patterns`.

## Output

- **Type:** `solution_architecture` — the generator's own type, re-emitted
  with the evaluation under `items.evaluation`
- **Items:** the generator's full item sections, plus `evaluation` carrying
  `scores`, `overall_score`, `findings[]`, `fixes_applied[]`,
  `coverage_check`, `final_decision` — see EXPECTED OUTPUT in the prompt
- **Artifacts:** the Confluence page `<product>-solution-architecture`,
  always published, in chunks of whole sections (one writer call each, about
  12,000 characters of markdown) so no single call times out
- **Summary:** overall score, completeness check results per dimension,
  grounding findings, cross-section consistency results, guardrail results

## Composition

```
agents/L0-solution-architecture-generator-evaluator/
├── spec.yaml
└── README.md

prompts/L0-solution-architecture-generator-evaluator/
└── instructions.md        # the prompt; EXPECTED OUTPUT defines the output
```

The rubric it scores against, L0-solution-architecture-generator's `evaluation.md`,
lives in `aava-skills` (branch `main`), at
`L0-solution-architect/evaluation`.
This evaluator has no rubric of its own.
