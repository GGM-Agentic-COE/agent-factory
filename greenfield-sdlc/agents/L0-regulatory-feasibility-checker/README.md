# L0-regulatory-feasibility-checker

## Purpose

A viable-looking idea can be dead on arrival for licensing, data-residency,
or consumer-protection reasons. This needs to surface before roadmap
commitment, not after a team has already built against it. This agent
exists because "someone should check the regulations" is exactly the kind
of step that gets skipped under deadline pressure — this makes it
mandatory, structured, and impossible to silently drop a serious finding.

## Jurisdiction

**The agent is jurisdiction-neutral. The KBs are not.** Nothing in the prompt
names a country. Both KBs, the Regulatory Frameworks Index KB and
the Domain Regulatory KB, are **attached to the agent in AAVA**. Their sections arrive as excerpts in the
agent's context, and a knowledge search is used only for a section the excerpts lack:
no page id, no Confluence read, and no regulatory lookup tool. The two KBs are told apart
by their anchors, never by name, and are kept separate so their jurisdiction
declarations can be compared. Each regulatory KB declares the jurisdiction it
covers in its own `#jurisdiction` section, and the agent resolves that at
runtime against the brief's `jurisdiction.country` (written by `L0-idea-intake`;
an older brief's `target_geography`) **before assessing anything**.

| Case | Behaviour |
|---|---|
| Brief's country = KB's declared country | Proceed |
| Brief names a state/province/city within the KB's country | Proceed — assess national law, raise the sub-national layer separately |
| Brief names a country the KBs don't declare | **Fail**: `JURISDICTION_MISMATCH`, naming both |
| Brief names several countries, some covered | Assess the covered ones; the rest become open items, with nothing cited for them |
| Brief is vague ("global") | The KBs' jurisdiction is the assessable scope; state it as the basis, open item for the rest |
| The two KBs declare different countries | **Fail**: `JURISDICTION_MISMATCH` |
| A KB declares no jurisdiction | Don't guess — lower confidence and flag the limitation |

Swapping the deployment to another country means swapping the KBs. The prompt
does not change.

### Why this is a blocker, not a nicety

An out-of-jurisdiction citation passes every other check in the pipeline.
`gr-L0-citation-verifier` confirms a regulation exists and is specific — a
real foreign statute is both. The KB plausibility check confirms it suits the
category — genuine food law suits a food idea. So the output reads as
complete, confident and well-sourced while binding nothing at all. Only the
jurisdiction check catches it, which is why it's a BLOCKER in the rubric and
why the evaluator re-derives it independently.

The subtler variant is **false equivalence**: the correct local regime named,
but reasoned through the mechanics of the better-known foreign regime it
resembles. Data protection regimes are the usual trap — they borrow each
other's vocabulary while differing on exactly the mechanics that decide a
classification. Both agents are told to take the mechanics from the KB for
the jurisdiction in hand, never from the analogue they know best.

## What does it do?

Accepts `idea-brief.json` from `L0-idea-intake` and produces:
- A list of applicable regulatory constraints, each classified Green/Amber/Red
- A citation to a specific regulation/section for every constraint — no
  generic "comply with regulations" statements
- A concrete mitigation for every Amber/Red constraint, or an explicit
  `requires_legal_review` flag when no precedented mitigation exists
- An overall feasibility verdict, justified by the specific constraints
  driving it
- The **viability score** that gates the pipeline at `qg-L0-viability-score`

Zero tolerance for omitting a Red-classified constraint — the output schema
itself structurally rejects a Red or Amber constraint that has neither a
mitigation nor a legal-review flag.

## Why the viability score lives here (v2.0)

It used to be a separate agent, `L0-vision-viability-scorer`. It is now
derived here, for two reasons. The score's binding term is always the
regulatory posture — an unresolved blocker caps it below the gate no matter
what else is true — so the gate belongs with the agent holding that
evidence. And the second component, market opportunity, could not be relied
on: `L0-vision-market-analyzer` runs in parallel and is optional, so the
score would have been derived from an input that may not exist.

The score is derived from two components, then capped:

| Component | Weight | Source |
|---|---|---|
| Regulatory posture | 0.60 | This agent's own constraints and `overall_status` |
| Idea clarity | 0.40 | `idea-brief.json` — problem specificity, reachable segment, differentiated value |

| Cap | Value | Fires when |
|---|---|---|
| `red_constraint` | 6.0 | Any constraint is Red |
| `regulatory_overall_red` | 6.0 | `overall_status` is Red |
| `requires_legal_review` | 6.5 | Any constraint requires legal review |

A cap is a ceiling, never an average, and `final_score` is the lowest of the
weighted score and every cap that fired. `L0-vision-statement-generator`
receives the number as an input parameter and is forbidden from computing or
adjusting it — the agent whose auto-publish depends on the score must never
be the agent that sets it.

## How does it work?

1. Decides its mode, then the workflow id and folders:
   - **After `L0-idea-intake`** (the normal combined run): the intake turns
     the idea text into `idea-brief.json`, saves it to
     `<product>/wf-<id>/` and owns the workflow id. The checker **copies**
     `workflow_execution_id` and `document_reference.folder` from the
     intake's output — one id for the whole run, never a second — and saves
     `regulatory-feasibility.md` in that same folder, next to the brief. A
     brief that reaches the checker is already approved, so its status is
     not checked. After the intake, a brief pasted or uploaded as well is
     ignored: the checker records `brief_source: intake` in its storage, and
     the three later agents read the same intake brief.
   - **Standalone** (no intake output): normalizes the optional `s3-idea-brief-folder-path`
     input into **source_folder** — a bare name (`HarvestLink`), a path
     (`HarvestLink/wf-<earlier id>`), only a workflow id (`wf-1a2b`) or a full
     location (`s3://<bucket>/…/idea-brief.json`). It takes the workflow id
     from the run id in AAVA's `/app/<run-id>/` upload path (or a fresh one) and
     writes to a new run folder `<product-name>/<workflow-execution-id>`, never to
     the earlier folder. Without the `product-name` input, the product comes from
     the brief's product name or idea title, so the document is still saved; source_folder is then null, and the later
     agents take the same brief from the `OPTIONAL-idea-brief-json` input, or the same uploaded
     `idea-brief.json`: a paste and an upload count the same.
   Either way it reads and parses `idea-brief.json` from source_folder
   (`tool-L0-s3-files-reader`) — by key path, never scanned as markdown
1b. Reads the Document Template, `regulatory-feasibility-template.md`, from
   GitHub with `tool-L0-github-reader-using-app` at a fixed location in the
   prompt (not an input): repo `aava-skills`, branch `main`, folder
   `agent/agent-skills/L0-regulatory-feasibility-checker/templates`. The template is not
   embedded in the prompt; changing the document layout means editing that
   file. Unreadable → `REFERENCE_UNAVAILABLE`
1a. Reads the two knowledge bases (the frameworks index and the domain
   regulatory facts), the knowledge bases **attached in AAVA**, from the excerpts AAVA supplies, with a
   search only for a missing section; anchors are matched as headings. They are identified by their anchors —
   `#coverage-categories` / `#cross-domain-index` for the index, domain facts
   for the other — never by name, and are never merged, since each declares its
   own `#jurisdiction`. The sweep list must be retrieved in full; a fragment is
   a degraded run, never the whole list. No KB carrying `#coverage-categories`
   or `#jurisdiction` fails the run with `REFERENCE_UNAVAILABLE` rather than
   falling back on remembered categories; the index KB alone is a degraded run,
   with `requires_legal_review: true` on every affected constraint.
   The only output is `regulatory-feasibility.md` in S3
2. Uses the regulatory frameworks index KB to identify which regulator
   categories apply at all
3. Walks the **sweep list** in that KB's `#coverage-categories` section —
   licensing, data protection, international transfer, automated
   decision-making, consumer protection, advertising claims, product safety
   and labelling, sector safety regimes, AML/payments, employment,
   environmental, accessibility, IP and third-party data, sanctions, tax,
   competition, age-restricted supply. A category that does not apply is
   recorded as assessed-and-not-applicable, never silently dropped.
   The list lives in the KB, not this prompt, so the evaluator's coverage
   audit reads the identical list — see below
4. Reads the domain regulatory KB for the specific applicable rules. A category the
   KBs say nothing about becomes `requires_legal_review` plus an open item: there is
   no lookup tool, and nothing is cited from memory
5. Classifies each constraint Green/Amber/Red with a citation, applying the
   scenario patterns in the prompt's Edge Cases Section D — rules not yet in
   force, transition and grandfathering, unresolved thresholds, de minimis
   carve-outs, extraterritorial reach, sandboxes, soft law, third-party
   permissions, pre-approval regimes, ongoing duties, overlapping
   regulators, post-divergence regimes, and design-dependent application.
   These stay in the prompt rather than the KB: each names a *behaviour*
   when a rule applies awkwardly, and a KB states what is true while a
   prompt states what to do about it
6. Provides a mitigation for every Amber/Red item — `requires_legal_review`
   is reserved for genuinely unprecedented cases, not a default
7. Sets `overall_status` from the worst constraint, unless every Amber/Red
   item has a precedented mitigation — in which case it explicitly justifies
   why the verdict is one level better than the worst individual item
8. Derives `viability_score` from the two components and applies every
   qualifying cap
9. Self-checks that no Red item was silently dropped and that the score
   derivation is arithmetically sound before returning (full scoring
   delegated to `L0-regulatory-feasibility-checker-evaluator`, per S6)
10. Saves `regulatory-feasibility.md` to the run folder with
   `tool-L0-s3-writer` — one call, one retry. `idea-brief.json` is never
   copied. `artifacts[0].storage` carries both `folder` (the run folder) and
   `source_folder`; the evaluator and the vision generator take both from
   there, reading the document from the run folder and the brief from its
   original folder

## Inputs

| Input | Required | Value | Used for |
|---|---|---|---|
| `product-name` | Yes | The product name, e.g. `HarvestLink` | The S3 run folder `<product-name>/<workflow-execution-id>`, where this agent and the later ones save their documents. Empty → the brief's product name or idea title |
| `OPTIONAL-idea-brief-json` | No | The idea brief JSON, pasted, or `idea-brief.json` uploaded instead (an upload counts the same). Leave empty after `L0-idea-intake` | The brief, when it is not read from S3. Ignored after the intake: the intake's brief is used |
| `s3-idea-brief-folder-path` | No | The S3 folder holding `idea-brief.json`, e.g. `HarvestLink/wf-1a2b`, `wf-001` or `s3://<bucket>/HarvestLink/wf-1a2b/idea-brief.json` | Standalone runs only: where the brief is read from. Ignored after the intake |

Give the brief one way: from `L0-idea-intake`, pasted or uploaded, or as a folder. The brief must carry
`problem_statement` and `jurisdiction.country` (`target_geography` in a brief written before the intake carried jurisdiction). `product_category`, `target_users` and `value_proposition` are optional:
they narrow the regulator categories and feed the `idea_clarity` component.

Passed by the workflow: `L0-idea-intake`'s output (`workflow_execution_id`, `document_reference.folder`), when the
intake runs first.

Not inputs:
- **KBs:** the Regulatory Frameworks Index KB and the Domain Regulatory KB, attached in AAVA.
- **Template:** read from a fixed location, `aava-skills`, branch `main`, `agent/agent-skills/L0-regulatory-feasibility-checker/templates`.
- **Run folder:** `<product-name>/<workflow-execution-id>`: the intake's folder after the intake, otherwise a new one.
- **Workflow id:** copied from the intake; without it, `wf-` plus the run id from AAVA's `/app/<run-id>/` path, or a fresh one.
- **Run date:** from the current date tool.

## Tools (names as attached in AAVA)

| Tool | Calls per run | What it does here |
|---|---|---|
| `tool-L1-s3-files-reader` | At most 2 | Reads `idea-brief.json` from the source folder, only when it was not pasted or uploaded |
| `tool-L1-current-date` | 1 | The run date for the document's Generated row |
| `tool-L1-github-reader-secrets-manager-using-app` | At most 2 | Reads `regulatory-feasibility-template.md` from `aava-skills` / `main` / `agent/agent-skills/L0-regulatory-feasibility-checker/templates` |
| `tool-L1-s3-writer` | At most 2 | Saves `regulatory-feasibility.md` to the run folder |

There is no regulatory lookup tool: an obligation the two KBs do not cover becomes `requires_legal_review` plus an
open item, never a citation from memory.

Attached KBs, both also attached to the evaluator:

| KB | Must contain |
|---|---|
| the Regulatory Frameworks Index KB | "Jurisdiction" (India, IN), "Cross-Domain Index" and "Coverage Categories" (the sweep list) |
| the Domain Regulatory KB | "Jurisdiction", then Registration and Licensing, Food Hygiene and Safety, Labelling, Distribution and Cold Chain, Cross-Cutting |

## Output

- **Type:** `regulatory_feasibility`
- **Items:** `constraints[]` (id, status, citation, rationale, mitigation,
  requires_legal_review), `overall_status`, `categories_not_applicable[]`,
  `viability` (score, recommendation, derivation, components, caps),
  `open_items[]` — see `output_schema.json`
- **Artifacts:** `regulatory-feasibility.md` — now carrying a Viability Score
  section and the score in its Document Control table and Section 2
- **Metadata:** every constraint carries `citation` (BLOCKER guardrail
  `gr-L0-citation-verifier`, 100% required, not just scored) and `reasoning`
- **Summary:** constraint counts by status, overall verdict rationale, the
  score with its weighted value and every cap that fired, categories swept
  and found not applicable, KB content used, guardrail results, open items

## Composition

```
agents/L0-regulatory-feasibility-checker/
├── spec.yaml
├── evaluation.md
├── output_schema.json
├── README.md
├── examples/
│   ├── input-01-typical.json
│   ├── output-01-typical.json
│   ├── input-02-novel-question.json
│   └── output-02-novel-question.json
└── golden/v1.0.0/
    ├── input-golden-01-harvestlink.json
    ├── golden-01-harvestlink.json
    ├── input-golden-02-insufficient.json
    └── golden-02-insufficient.json

prompts/L0-regulatory-feasibility-checker/
└── instructions.md
```
