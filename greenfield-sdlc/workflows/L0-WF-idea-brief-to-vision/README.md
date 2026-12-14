# L0-WF-idea-brief-to-vision

Takes an approved idea brief, assesses its regulatory feasibility in the brief's target country, derives the viability
score that gates the vision, checks that assessment, then writes the product vision from the brief and the
assessment, checks it, and publishes it to Confluence for the Product Lead to review.

The workflow runs **once per idea**. It normally runs right after `L0-idea-intake`, but it can also start from an
idea brief already in S3 or pasted in.

## Agents, in order

| Step | Agent | Does | Reads | Writes |
|---|---|---|---|---|
| 1 | [`L0-regulatory-feasibility-checker`](../../agents/L0-regulatory-feasibility-checker/README.md) | Classifies every applicable obligation Green, Amber or Red with a citation and a mitigation, and derives the viability score | The brief (intake output, S3 or pasted) · attached KBs · GitHub: the template · the date tool | S3: `<run folder>/regulatory-feasibility.md` |
| 2 | [`L0-regulatory-feasibility-checker-evaluator`](../../agents/L0-regulatory-feasibility-checker-evaluator/README.md) | Re-checks coverage, severity and jurisdiction, re-derives the score, fixes what it can, escalates the rest | S3: step 1's file and the brief · attached KBs · GitHub: the rubric | S3: the same file, only when it corrected it · Confluence: `<idea title> - Regulatory Feasibility - Need Review`, only when it escalates |
| 3 | [`L0-vision-statement-generator`](../../agents/L0-vision-statement-generator/README.md) | Writes the product vision from the brief, the assessment and any market analysis; reports the score unchanged | S3: step 2's file, the brief, any market analysis · GitHub: the template | S3: `<run folder>/vision.md` |
| 4 | [`L0-vision-statement-generator-evaluator`](../../agents/L0-vision-statement-generator-evaluator/README.md) | Checks that every Amber and Red obligation reaches the risks and roadmap, that numbers are sourced and the name is right, fixes what it can, and publishes | S3: step 3's file, step 2's file, the brief, any market analysis · GitHub: the rubric | Confluence: `<Product>-vision` |

```
idea brief (L0-idea-intake output, S3 folder, or pasted)
        │                 regulatory KBs (attached), template (GitHub)
        ▼
L0-regulatory-feasibility-checker ──► S3: <run folder>/regulatory-feasibility.md
        │
        ▼
L0-regulatory-feasibility-checker-evaluator ──► S3: same file, re-saved when corrected
        │                                       Confluence: "<idea> - Regulatory Feasibility - Need Review" (escalation only)
        │                 template (GitHub), market analysis (optional)
        ▼
L0-vision-statement-generator ──► S3: <run folder>/vision.md
        │
        ▼
L0-vision-statement-generator-evaluator ──► Confluence: <Product>-vision
```

Two S3 folders travel through the run, each agent taking them from the previous agent's `artifacts[0].storage`:

- **Run folder**, where this run's documents are saved. After `L0-idea-intake` it is the intake's folder,
  `<Product>/wf-<id>`, next to the brief. Without the intake, step 1 creates a new workflow id and uses
  `<Product>/<new wf id>`; it never writes into an earlier run's folder.
- **Source folder**, where `idea-brief.json` sits. The brief is never copied: every agent reads it from there,
  unless it was pasted or uploaded. With a brief given that way and no folder, the source folder is null.

## Inputs

These are all the inputs the workflow asks for. AAVA shows an input once when several agents use the same name.

| Input | Agents | Required | Value | Used for |
|---|---|---|---|---|
| `idea-brief-optional` | 1, 2, 3, 4 | No | The idea brief JSON, pasted, or `idea-brief.json` uploaded instead (a paste and an upload count the same). Empty after `L0-idea-intake`, or when the brief is in S3 | The brief, when it is not read from S3. Neither pasted nor uploaded → every agent reads `idea-brief.json` from the source folder |
| `idea-brief-s3-folder-name` | 1 | No | The S3 folder holding `idea-brief.json`, e.g. `HarvestLink`, `HarvestLink/wf-1a2b`, `wf-001` or `s3://<bucket>/HarvestLink/wf-1a2b/idea-brief.json` | Standalone runs only: where to read the brief, and the product part of the new run folder. Ignored after `L0-idea-intake`. Empty with a pasted brief → the product name comes from the brief |
| `regulatory-feasibility-optional.md` | 3 | No | Leave empty in the workflow (or upload `regulatory-feasibility.md` when step 3 runs alone) | Only when step 3 runs on its own; in the workflow it reads the file from the run folder |
| `market-analysis-optional.md` | 3 | No | A market analysis, pasted or uploaded as `market-analysis.md`, or empty | Section 7 Market Context. Empty, and no `market-analysis.md` in the source folder → Market Context is "Not assessed" and no market risks are added |
| `confluence-space-key` | 2, 4 | Yes | The space key itself, e.g. `AAVAKB`; never a page or folder id | Step 4 publishes `<Product>-vision` there on every run; step 2 publishes its review page there only when it escalates |

Give the brief one way: from `L0-idea-intake` (leave `idea-brief-optional` and `idea-brief-s3-folder-name`
empty), pasted into `idea-brief-optional` or uploaded as `idea-brief.json`, or as `idea-brief-s3-folder-name`.
After `L0-idea-intake` all four agents use the intake's brief: a brief pasted or uploaded as well is ignored, and each
agent says so in its summary. Step 1 records where the brief came from in `artifacts[0].storage.brief_source`
(`intake`, `direct` or `s3`), and every later step reads it from there.
Every input uses hyphens, and every direct input (a document you can paste) ends in `-optional`. The input names in
AAVA must match the names above, which are the placeholders in the prompts; renaming one in AAVA means renaming it in
the prompts too.

Passed by the workflow, not typed in:

| Input | Agent | From |
|---|---|---|
| `L0-idea-intake` output | 1 | `workflow_execution_id` and `document_reference.folder`, when the intake runs first |
| `original_input`, `generator_output` | 2 | Step 1's input and JSON output: items, viability, the run and source folders |
| Step 2 output | 3 | The corrected items, `viability_score`, the run and source folders |
| `generator_output` | 4 | Step 3's JSON output: the run and source folders; the whole `vision.md` only when step 3 could not save it |
| `workflow_execution_id` | 1–4 | From `L0-idea-intake`, or created by step 1 when it runs without the intake; copied by every later step |

Not inputs:

| Item | Where it comes from |
|---|---|
| Regulatory KBs | The two KBs attached in AAVA to steps 1 and 2 (see Knowledge bases) |
| Regulatory template | GitHub, fixed: `aava-skills`, branch `main`, `L0-regulatory-feasibility-checker/templates` (`regulatory-feasibility-template.md`) |
| Regulatory rubric | GitHub, fixed: `aava-skills`, branch `main`, `L0-regulatory-feasibility-checker/evaluation` (`evaluation.md`) |
| Vision template | GitHub, fixed: `aava-skills`, branch `main`, `L0-vision-statement-generator/template` (`vision-template.md`) |
| Vision rubric | GitHub, fixed: `aava-skills`, branch `main`, `L0-vision-statement-generator/evaluation` (`evaluation.md`) |
| Run and source folders | Built by step 1, passed between agents in `artifacts[0].storage` |
| Viability score | Derived by step 1, re-derived by step 2; steps 3 and 4 report it unchanged |
| Run date | The current date tool, in step 1 |
| Confluence titles | `<Product>-vision`; `<idea title> - Regulatory Feasibility - Need Review` |

## Tools (names as attached in AAVA)

| Tool | Agents | Calls per run | What it does here |
|---|---|---|---|
| `tool-L1-s3-files-reader` | 1, 2, 3, 4 | Step 1 ≤ 2, steps 2–4 ≤ 4 | Reads the brief, `regulatory-feasibility.md`, `vision.md` and any `market-analysis.md`. One folder per call |
| `tool-L1-s3-writer` | 1, 2, 3 | ≤ 2 each | Step 1 saves `regulatory-feasibility.md`; step 2 re-saves it only when it corrected it; step 3 saves `vision.md` |
| `tool-L1-github-reader-secrets-manager-using-app` | 1, 2, 3, 4 | ≤ 2 each | Steps 1 and 3: the template. Steps 2 and 4: the rubric. Returns every file in the folder |
| `tool-L1-current-date` | 1 | 1 | The run date for the document. Without it, the brief's date or "not available" |
| `tool-L1-confluence-writer` | 2, 4 | ≤ 2 each | Step 2: the review page, only on escalation. Step 4: `<Product>-vision`, every run |
| `KnowledgeRAGTool` | 1, 2 | Only for a section the excerpts lack; one retry | Searches the attached KBs. AAVA adds it when a KB is attached |

There is no regulatory lookup tool: the two KBs are the only regulatory source, and an obligation they do not cover
becomes `requires_legal_review` plus an open item.

No agent reads Confluence: the brief and documents come from S3, and the KBs are attached.

## Knowledge bases

| KB | Attached to | Must contain | Without it |
|---|---|---|---|
| `kb-L0-regulatory-frameworks-index-ind` | Steps 1 and 2 | "Jurisdiction" (India, IN, with states and municipal bodies), "Cross-Domain Index" (activity to regulator) and "Coverage Categories" (the sweep list) | Step 1 stops with `REFERENCE_UNAVAILABLE`; step 2 fails the same way |
| `kb-L0-domain-regulatory-ind` | Steps 1 and 2 | "Jurisdiction", then the food rules: Registration and Licensing, Food Hygiene and Safety, Labelling, Distribution and Cold Chain, Cross-Cutting | Step 1 runs degraded on the index alone, with `requires_legal_review` on affected obligations; step 2 marks the domain checks as not performed |

AAVA supplies the KB sections to each agent as excerpts. Both regulatory agents use the excerpts first and search
only for a section the excerpts lack, such as a cut-off part of the sweep list; a failed search does not stop the
run. Attach both KBs to both steps: step 2 audits step 1's coverage against the same sweep list. Both KBs must declare the
same country, and the brief's `target_geography` must be that country or one of its states; otherwise step 1 stops
with `JURISDICTION_MISMATCH`. Suggested ingestion: chunking by Markdown heading, chunk size 1000 tokens, overlap 100,
so each section, above all the sweep list, stays in one chunk.

## Outputs

| Output | Where |
|---|---|
| Regulatory feasibility | S3: `<run folder>/regulatory-feasibility.md`, re-saved at the same key when step 2 corrected it |
| Viability score | In the document and both regulatory agents' JSON. Below 7 → `human_review_required` |
| Regulatory review page | Confluence: `<idea title> - Regulatory Feasibility - Need Review`, only when step 2 escalates |
| Draft vision | S3: `<run folder>/vision.md` (step 3's copy, never changed by step 4) |
| Product vision | Confluence: `<Product>-vision`, always published, including when escalated. Status stays "Draft" |
| Evaluations | Each evaluator's JSON: scores, findings, fixes and `final_decision` (`approved`, `fixed_and_approved` or `escalate_to_hitl`) |

## Before a run

1. **Brief:** decide how it arrives (intake, pasted or uploaded, or `idea-brief-s3-folder-name`). It must have a problem statement and a
   `target_geography`.
2. **KBs:** check that both regulatory KBs are attached to steps 1 and 2, their ingestion is complete, and both declare
   India.
3. **GitHub:** check that `aava-skills` (branch `main`) has:
   - `L0-regulatory-feasibility-checker/templates/regulatory-feasibility-template.md`
   - `L0-regulatory-feasibility-checker/evaluation/evaluation.md`
   - `L0-vision-statement-generator/template/vision-template.md`
   - `L0-vision-statement-generator/evaluation/evaluation.md`

   Each folder must hold only its own file, because the GitHub reader returns every file in the folder.
4. **Confluence:** set `confluence-space-key` to the space key, and clear or delete an old `<Product>-vision` page. The
   writer appends to an existing page with the same title, so earlier runs stay on the page.
5. **Market analysis (optional):** paste it into `market-analysis-optional.md`, upload it, or place `market-analysis.md` next to the brief
   in the source folder.

## Known limits

- **Target geography after the intake:** the `L0-idea-intake` brief has no `target_geography` field, so a run that
  starts from the intake stops at step 1 with `INSUFFICIENT_CONTEXT` until the intake adds it.
- **KB excerpts:** a KB counts as attached when its excerpts or a search show its content. If the excerpts miss part
  of the sweep list and the search fails too, step 1 records the gap and runs degraded rather than inventing categories.
- **No lookup tool:** anything the two KBs do not cover is flagged for legal review, never cited from memory. A country
  the KBs do not declare stops the run with `JURISDICTION_MISMATCH`.
- **Pasted brief, no folder:** there is no S3 copy of the brief, so every step depends on the shared `idea-brief-optional`
  input or the uploaded file, and a market analysis is used only if it is pasted or uploaded too.
- **Guardrail on GitHub reads:** AAVA's system guardrail blocks a template or rubric containing SQL-like text, such as
  `) or (`, pairs of apostrophes or `; delete`. Keep the four files in plain wording.
- **Tool names:** each agent's `spec.yaml` lists repo tool names; the names above are the ones attached in AAVA.
