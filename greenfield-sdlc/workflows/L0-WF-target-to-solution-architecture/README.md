# L0-WF-target-to-solution-architecture

Turns an approved target architecture into a solution architecture for
Cycle 0, checks it, and publishes it to Confluence for the Solution
Architect and Platform Lead to review.

## Agents, in order

| Step | Agent | Does | Reads | Writes |
|---|---|---|---|---|
| 1 | [`L0-solution-architecture-generator`](../../agents/L0-solution-architecture-generator/README.md) | Writes `solution-architecture.md` from the target, the PRD, the three KBs and the Document Template | Confluence: `<product_name>-target-architecture`, `<product_name>-prd` · GitHub: the template · attached KBs | S3: `<product_name>/<workflow_execution_id>/solution-architecture.md` |
| 2 | [`L0-solution-architecture-generator-evaluator`](../../agents/L0-solution-architecture-generator-evaluator/README.md) | Checks the document against the target by set membership, fixes what it can, and escalates the rest | S3: the generator's file · Confluence: the target and PRD · GitHub: the rubric · attached KBs | Confluence: `<product_name>-solution-architecture` |
| 3 | `L0-workflow-summariser` | Summarises both agents' outputs for stakeholders | The two agents' outputs only | Nothing |

```
target + PRD (Confluence), template (GitHub), KBs
        │
        ▼
L0-solution-architecture-generator ──► S3: <product_name>/<wf-id>/solution-architecture.md
                                   │
        target + PRD (Confluence), rubric (GitHub), KBs
                                   │
                                   ▼
                   L0-solution-architecture-generator-evaluator ──► Confluence: <product_name>-solution-architecture
                                   │
                                   ▼
                         L0-workflow-summariser
```

The evaluator finds the document through the generator's
`artifacts[0].storage`; nobody passes the S3 folder.

## Inputs

These are all the inputs the workflow asks for. Give both agents the
same values.

| Input | Agent | Required | Value | Used for |
|---|---|---|---|---|
| `product_name` | Both | Yes | The product name as the other agents used it in Confluence titles, e.g. `HarvestLink` | Finding `<product_name>-target-architecture` and `<product_name>-prd`. It also names the S3 folder `<product_name>/<workflow_execution_id>` and the published page `<product_name>-solution-architecture` |
| `confluence_space_key` | Solution architect | Yes | The space holding the target and PRD pages, e.g. `AAVAKB` | Reading the target and PRD by title. In AAVA this field is named `confluence_space_key_target_architecture` |
| `confluence_space_key` | Evaluator | Yes | The same space, e.g. `AAVAKB` | Reading the target and PRD, and publishing the corrected document. In AAVA this field is named `confluence_space_key_solution_architecture` |
| `target_architecture_output` | Solution architect | No | The target architect's JSON output or the pasted document | Skips the Confluence read of the target |
| `prd_output` | Solution architect | No | The PRD agent's JSON output or the pasted document | Skips the Confluence read of the PRD |

Not inputs:

| Item | Where it comes from |
|---|---|
| Target and PRD pages | Read by title: `<product_name>-target-architecture`, `<product_name>-prd` |
| Document Template | GitHub, fixed: `aava-skills`, branch `main`, `L0-solution-architect/templates` |
| Rubric | GitHub, fixed: `aava-skills`, branch `main`, `L0-solution-architect/evaluation` |
| Knowledge bases | Attached to both agents in AAVA |
| Cloud and regions | The enterprise architecture KB's approved platform catalogue (group default cloud) |
| S3 folder | `<product_name>/<workflow_execution_id>`, passed between the agents in `artifacts[0].storage` |
| Draft target | Not an error: the run is a dry run, the document says so, and `gate_ready` is false |

## Tools (names as attached in AAVA)

| Tool | Agent | Calls per run | What it does here |
|---|---|---|---|
| `tool-L0-confluence-reader-using-page-title` | Both | At most 4 each | Reads the target and PRD by `page_title` and `space_key` |
| `tool-L1-github-reader-secrets-manager-using-app` | Both | At most 2 each | Solution architect: the template. Evaluator: the rubric |
| `tool-L1-s3-writer` | Solution architect | At most 2 | Saves `solution-architecture.md` to the run folder |
| `tool-L1-s3-files-reader` | Evaluator | At most 2 | Reads `solution-architecture.md` from the run folder |
| `tool-L1-confluence-writer` | Evaluator | One per chunk (usually 5–6), plus one retry for a failed chunk | Publishes the corrected document |
| `KnowledgeRAGTool` | Both | Only for a section the excerpts lack; one retry | Searches the attached KBs. AAVA adds it when a KB is attached |

## Knowledge bases (attached to both agents)

| KB | Must contain | Without it |
|---|---|---|
| `kb-L0-enterprise-architecture` | The approved platform catalogue (EA11): catalogue status, group default cloud, approved regions, products per capability class | No technology can be **Approved**, the cloud and regions stay open, and the evaluator escalates |
| `kb-L0-enterprise-security` | Retention (ES3), availability tiers (ES4), residency (ES9) and encryption (ES10) | Retention, residency and encryption values become "To be set" or open items |
| `kb-L0-food-domain-api-patterns` | The sync/async decision table and the event taxonomy | Integration decisions follow only the target's rules, at lower confidence |

AAVA supplies KB sections to each agent as excerpts. Both agents use the
excerpts first and search only for a section the excerpts lack.

## Outputs

| Output | Where |
|---|---|
| Draft `solution-architecture.md` | S3: `<product_name>/<workflow_execution_id>/solution-architecture.md` (the generator's copy, never changed by the evaluator) |
| Corrected document | Confluence: `<product_name>-solution-architecture` in the `confluence_space_key` space, always published, including when escalated |
| Evaluation | The evaluator's JSON: scores, findings, fixes and `final_decision` (`approved`, `fixed_and_approved` or `escalate_to_hitl`) |
| Workflow summary | The summariser's JSON |

## Before a run

1. **Pages:** check that `<product_name>-target-architecture` and `<product_name>-prd` exist in the space.
2. **GitHub:** check that `aava-skills` (branch `main`) has `L0-solution-architect/templates/solution-architecture-template.md` and `L0-solution-architect/evaluation/evaluation.md`.
3. **KBs:** check that the attached KBs contain the sections in the table above. A KB search for "Catalogue status" should return the catalogue.
4. **Confluence page:** clear or delete the old `<product_name>-solution-architecture` page. The writer appends to an existing page with the same title, so earlier runs stay on the page.

## Known limits

- **Target approval:** a target that is not yet approved always gives a dry run, and the document cannot be approved until the target is.
- **Diagrams:** Mermaid diagrams are published as code blocks, so they show as text in Confluence.
- **Tool names:** each agent's `spec.yaml` still lists older tool names; the names above are the ones attached in AAVA.
