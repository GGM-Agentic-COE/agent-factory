# L0-user-journey-mapper

> **Status: built, version 2.0 (one feature per run).** `spec.yaml`, `output_schema.json`, `evaluation.md`,
> `prompts/L0-user-journey-mapper/instructions.md`, the method KB `kb-L0-ux-journey-mapping-standard`,
> the Document Template and three examples exist: HarvestLink `F-01.1` (the first feature mapped, read from Jira as
> HL-101), HarvestLink `F-01.4` (HL-104, (a later feature that reuses `F-01.1`'s persona and sign-in screen), and `INSUFFICIENT_CONTEXT` (no
> feature named). Both happy-path outputs validate against `output_schema.json`, and a script checks them against
> their documents: every minted id carries the feature's number, every reused id exists in the earlier feature's
> output, every touchpoint is defined or reused, and the feature's requirements are each covered once. Both
> features come from Jira, so neither example has acceptance criteria and none cites an AC id. `L0-user-journey-mapper-evaluator` is built (it checks each feature's document and
> publishes it to Confluence); `golden/` is not built. The version 1.0
> whole-product DairyShield examples are archived in `Document/archive/user-journeys-v1-whole-product/`.

## Purpose

Phase 4 (design), step 1, **run once per feature**, in the order of the feature cycle plan. Each run writes
`user-journeys-<feature id>.md` for one feature:

- who uses the feature: personas defined here, or reused from an earlier feature
- the journeys that realise the feature's requirements and acceptance criteria, from trigger to outcome
- every step, with an emotion score, and the alternate and error paths the feature handles
- the **closed list of screens and messages the feature adds**, and the screens it reuses

It designs the flow, never the look.

| Section | What it decides | Read by |
|---|---|---|
| 2 Personas | Personas defined here (Stated or Assumed) or reused from an earlier feature | This feature's wireframes and UI design |
| 3 Journey overview | The feature's journeys, MVP flag, hand-offs to and from other features' journeys | Product Owner |
| 4 Journeys | Steps, emotion 1–5, alternate and error paths, moment of truth | Wireframes (navigation), test-case writer |
| 5 Inventory | 5.1 screens and 5.2 messages defined here; 5.3 touchpoints reused from earlier features | **This feature's wireframe agent (draws 5.1 and 5.2 only)**, UI design, API spec |
| 6 Coverage | 6.1 the feature's FRs; 6.2 its acceptance criteria: **Covered**, **Cross-cutting**, **No UI**, **Unresolved** | Product Owner, test-case writer |
| 7 Open items | `UQ-<n>-nn` raised by this feature, with owner, condition and what they block | Product Owner, UX Lead |

## Decisions worth knowing

**1. One feature per run, one document per feature.** The run's scope is the FRs the feature implements
(resolved from its `R`n ids) and its acceptance criteria. Nothing else is mapped. A condition another feature
handles, such as the not-in-cohort response at sign-in, is named in Section 1 and left to that feature.

**2. Define once, reuse after.** The first feature that needs a persona or screen defines it. A later run reads
the earlier features' journeys and reuses what they define, with the defining feature's id: `F-01.4` reuses
`P-01.1-01` Producer and `SCR-01.1-01` Sign in. A reused screen is never changed by a later feature; a need it
does not meet becomes an open item asking the defining feature to extend it. So features run in cycle order.

**3. Feature-scoped ids.** Every id carries its feature's number: `P-01.4-01`, `J-01.4-01.S1`, `SCR-01.4-01`,
`UQ-01.4-01`. They are unique across the product with no coordination between runs, and an id says which
feature's document defines it.

**4. Acceptance criteria when they exist.** Section 6.2 classifies every acceptance criterion of the feature when
they are supplied. Normally they are not: the feature is read from Jira and the reader returns no custom fields, so
6.2 is one not-available line and coverage rests on the FRs and their boundary conditions.

**5. Two readiness flags.** `gate_ready` is about approval: false if a blocking check fails, the PRD is not
Approved, or an open item blocks approval. `wireframe_ready` is about drawing: false if an open item blocks a
screen defined here, and `blocked_screens` lists those screens.

**6. No-UI features.** A feature whose requirements are all background, retention or reporting work gets a
short document with empty Sections 2–5 and a reason per requirement, so every feature has a document and none is
silently skipped.

**7. A draft PRD is allowed.** Journeys are cheap to redo; the document carries a draft line and `gate_ready`
is false.

## What it reads

| Input | Source | Required? | Why |
|---|---|---|---|
| The feature (`feature_key`) | Its Jira key, read with `tool-L0-jira-linked-issue-reader`: Jira is the feature's only stored copy. A feature id is refused | **Yes** | Scope: title, description, `requirements_implemented` (no acceptance criteria) |
| `product_name` | Direct | **Yes** | Every Confluence page is found by title from it; also the S3 folder's product part |
| `confluence_space_key` | Direct | **Yes** | The Confluence space the pages are read from, passed with each title |
| `prd.md` | Confluence page `<product_name>-prd`; an upload only if that read fails | **Yes** | The feature's FR statements, Usability conditions, MVP flags, glossary |
| Earlier features' journeys | Upload (`user-journeys-F-*.md`), or Confluence pages `<product_name>-user-journeys-<feature id>` for the ids in `prior_feature_ids` (else the feature's dependencies) | No; none means first feature mapped | Personas, screens and messages to reuse |
| `kb-L0-ux-journey-mapping-standard` | The knowledge base attached to the agent in AAVA | **Must** | UJ1–UJ12 method |
| User-context KB | Attached in AAVA | No | Devices, connectivity, language per user group |
| Template `user-journeys-template.md` | Upload, or GitHub at a fixed location in the prompt: `aava-skills`, `main`, `L0-user-journey-mapper/templates` | **Must** | Headings, tables, callouts and fill rules |

Confluence pages are read **by title** with the title-reading version of the Confluence reader; no page id is entered.
The vision and the target architecture are **not** read: the PRD and the feature carry what the journeys need, and
more input would overload the run.

**Output.** One `tool-L0-s3-writer` call saves `<Product>/<workflow_execution_id>/user-journeys-<feature id>.md`;
`artifacts[0].storage` holds the key. The evaluator publishes it to Confluence as
`<product_name>-user-journeys-<feature id>`, the page a later feature's run reads by title for reuse.

## Composition

```
greenfield-sdlc/agents/L0-user-journey-mapper/
├── spec.yaml · output_schema.json · evaluation.md · README.md
└── examples/
    └── artifacts/user-journeys-F-01.1.md, user-journeys-F-01.4.md

greenfield-sdlc/example-artifacts/Harvestlink-use-case/   # PRD, epics, features, tasks used by the examples
aava-skills (branch main)/L0-user-journey-mapper/
├── templates/user-journeys-template.md       # read at runtime by the mapper
└── evaluation/evaluation.md                  # read at runtime by the evaluator
```

## Open items

1. **Evaluator built.** `L0-user-journey-mapper-evaluator` re-checks each feature's document, fixes what is
   mechanical and publishes it as `<Product>-user-journeys-<feature id>`.
2. **Attach the method KB in AAVA.** `kb-L0-ux-journey-mapping-standard` must be attached to the agent as a
   knowledge source; there is no page id input. AAVA puts its sections into the agent's context as excerpts, and the
   agent uses those first; it searches (`KnowledgeRAGTool`) only for a UJ section the excerpts lack, retries once,
   and a failed search does not stop the run. Attached means the excerpts or a search show "UJ1 Persona Form" or
   "UJ9 Screen and Message Inventory"; neither → `REFERENCE_UNAVAILABLE`.
3. **Workflow wiring.** `L1-WF-greenfield-idea-to-pr.yaml` Phase 4 step 1 must loop over the features with a
   user interface in cycle-plan order, passing `product_name` and, when reuse goes beyond the feature's
   dependencies, `prior_feature_ids`.
4. **Title-reading Confluence reader.** The prompt reads pages by title; it needs the new version of the reader.
5. **Re-running an earlier feature** after later features reused its screens changes their contract. The
   evaluator should flag a changed reused screen to the features that reuse it.
6. **No acceptance criteria (decided).** There is no `features.json`: the decomposer's output goes straight into Jira,
   and the criteria sit in `customfield_10240`, which `tool-L0-jira-linked-issue-reader` doesn't return. Runs go without
   them: Section 6.2 is the not-available line and coverage is proved on the FRs. AC-level gaps are not caught. If the
   reader later returns that field, the criteria flow in with no prompt change beyond the route.
   The HarvestLink examples follow this: features read by Jira key, no AC ids anywhere downstream.
7. **`golden/` is not built.** It should hold a first-feature run, a reuse run and a no-UI feature.
7. **`R`n ids are positional.** The epics creator numbers requirements instead of carrying FR ids; carrying
   `FR-nnn` through epics and features would remove the position mapping.
