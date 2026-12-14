# L0-WF-feature-to-wireframes

Maps one feature's user journeys, checks them, draws the feature's screens as a tab in the product's clickable
prototype, checks those, and publishes both to Confluence for the UX Lead and Product Owner to review.

The workflow runs **once per feature**, in feature-cycle-plan order. Each feature builds on the journeys and the
prototype of the features before it.

## Agents, in order

| Step | Agent | Does | Reads | Writes |
|---|---|---|---|---|
| 1 | [`L0-user-journey-mapper`](../../agents/L0-user-journey-mapper/README.md) | Writes the feature's personas, journeys, screens and messages | Jira: the feature · Confluence: `<product_name>-prd` and earlier features' `<product_name>-user-journeys-<feature id>` · GitHub: the template · attached KB | S3: `<Product>/<workflow_execution_id>/user-journeys-<feature id>.md` |
| 2 | [`L0-user-journey-mapper-evaluator`](../../agents/L0-user-journey-mapper-evaluator/README.md) | Checks the journeys by set membership, fixes what it can, escalates the rest | S3: step 1's file · Jira: the feature · Confluence: the PRD and the journeys it reuses from · GitHub: the rubric · attached KB | Confluence: `<product_name>-user-journeys-<feature id>` |
| 3 | [`L0-ux-wireframe`](../../agents/L0-ux-wireframe/README.md) | Draws the feature's screens, in every state, as its tab in the product prototype, and writes the tab's summary | Confluence: step 2's page · Jira: the feature's design and frontend tasks · GitHub: the design system and two templates | S3: `wireframes.html` and `wireframes-<feature id>.md` in the run folder |
| 4 | [`L0-ux-wireframe-evaluator`](../../agents/L0-ux-wireframe-evaluator/README.md) | Checks the tab and the summary, fixes what it can, and publishes | S3: step 3's two files · Confluence: step 2's page · Jira: the tasks · GitHub: the design system and the rubric | Confluence: `<product_name>-wireframes-<feature id>` · S3: `wireframes-evaluated.html`, only when it corrected the tab |

```
feature (Jira), PRD (Confluence), template (GitHub), journey KB
        │
        ▼
L0-user-journey-mapper ──► S3: <Product>/<wf-id>/user-journeys-<feature id>.md
        │
        ▼
L0-user-journey-mapper-evaluator ──► Confluence: <product_name>-user-journeys-<feature id>
        │                                          │
        │            design system + templates (GitHub), design tasks (Jira)
        ▼                                          ▼
L0-ux-wireframe ──► S3: <Product>/<wf-id>/wireframes.html, wireframes-<feature id>.md
        │
        ▼
L0-ux-wireframe-evaluator ──► Confluence: <product_name>-wireframes-<feature id>
                               S3: wireframes-evaluated.html (only when the tab was corrected)
```

Each evaluator finds its generator's files through the generator's `artifacts[].storage`; nobody passes the S3
folder. The wireframe agent does **not** take the journeys from step 2's output: it reads the page step 2 published,
so step 2 must publish before step 3 starts.

## Inputs

These are all the inputs the workflow asks for. Give every agent the same `product_name` and
`confluence_space_key`.

| Input | Agents | Required | Value | Used for |
|---|---|---|---|---|
| `feature_key` | 1, 3 | Yes | The feature's **Jira key**, e.g. `AS-1428` | Step 1 reads the feature from Jira; a feature id (`F-01.1`) is refused there. Step 3 also accepts the feature id, but give it the same Jira key |
| `product_name` | 1, 2, 3, 4 | Yes | The product name exactly as the other agents used it in Confluence titles, e.g. `HarvestLink` | Finding `<product_name>-prd` and `<product_name>-user-journeys-<feature id>`, and naming the published pages. Spaces removed, it is the S3 folder `<Product>/<workflow_execution_id>` |
| `confluence_space_key` | 1, 2, 3, 4 | Yes | The space holding the PRD and where the pages are published, e.g. `AAVAKB` | Reading every page by title, and both evaluators' publishing. Give the space key itself, not a page or folder id: the title reader needs the key |
| `prior_feature_ids` | 1 | No | Comma-separated ids of earlier features this feature may reuse screens from, e.g. `F-01.1, F-01.2` | Reading those features' journeys pages. Absent → the features the Jira feature names as dependencies; none → this is the first feature mapped |
| `prior_wireframes_output` | 3 | No for the first feature, **yes for every later one** | The previous feature's `L0-ux-wireframe-evaluator` JSON output | The prototype of record's S3 key and its tabs, so this feature's tab is merged into it. Absent → the run creates a new `wireframes.html` holding only this feature |
| `task_keys` | 3, 4 | No | Jira keys of the feature's design and frontend tasks, e.g. `AS-1501, AS-1503` | Skips finding the tasks from the feature's Jira links. Absent, and the feature has no linked tasks → every screen the journeys define is drawn |

Passed by the workflow, not typed in:

| Input | Agent | From |
|---|---|---|
| `generator_output` | 2 | Step 1's JSON output: the S3 folder and file name, the feature |
| `generator_output` | 4 | Step 3's JSON output: the S3 folder and file names, the feature, the prototype action and tabs |
| `workflow_execution_id` | 1–4 | Inherited from the upstream output |

Not inputs:

| Item | Where it comes from |
|---|---|
| PRD | Confluence, by title: `<product_name>-prd` (an upload only if that read fails) |
| Earlier features' journeys | Confluence, by title: `<product_name>-user-journeys-<feature id>` |
| This feature's journeys (steps 3–4) | Confluence, by title: the page step 2 published. Never the journey agents' JSON |
| Journeys template | GitHub, fixed: `aava-skills`, branch `main`, `L0-user-journey-mapper/templates` |
| Journeys rubric | GitHub, fixed: `aava-skills`, branch `main`, `L0-user-journey-mapper/evaluation` |
| Design system | GitHub, fixed: `aava-skills`, branch `main`, `L0-ux-wireframe/design-system/generic` (`design-system.md` and `design-system.css`) |
| Wireframe templates | GitHub, fixed: `aava-skills`, branch `main`, `L0-ux-wireframe/templates` (`wireframes-template.md` and `wireframes-tab-template.md`) |
| Wireframe rubric | GitHub, fixed: `aava-skills`, branch `main`, `L0-ux-wireframe/evaluation` |
| Journey mapping standard | The KB attached in AAVA |
| S3 folder | `<Product>/<workflow_execution_id>`, passed between agents in `artifacts[].storage` |
| Vision and target architecture | Not read: they would overload the run |

## Tools (names as attached in AAVA)

| Tool | Agents | Calls per run | What it does here |
|---|---|---|---|
| `tool-L0-confluence-reader-using-page-title` | 1, 2, 3, 4 | Step 1 ≤ 12, step 2 ≤ 10, steps 3–4 ≤ 4 | Reads pages by `page_title` and `space_key`: the PRD, journeys pages |
| `tool-L1-github-reader-secrets-manager-using-app` | 1, 2, 3, 4 | ≤ 2 (steps 1–2), ≤ 4 (steps 3–4) | Step 1: the template. Step 2: the rubric. Step 3: the design system and both templates. Step 4: the design system and the rubric |
| `tool-L1-s3-writer` | 1, 3 | Step 1 ≤ 2, step 3 ≤ 4 | Saves the journeys document; saves the first feature's whole `wireframes.html` and every run's summary |
| `tool-L1-s3-files-reader` | 2, 4 | ≤ 2 | Reads the generator's files from the run folder |
| `tool-L1-confluence-writer` | 2, 4 | One per chunk (usually 2–3), plus one retry for a failed chunk | Publishes the evaluated journeys, and the wireframes summary |
| `tool-L0-jira-linked-issue-reader` * | 1, 2, 3, 4 | ≤ 2 (steps 1–3), ≤ 3 (step 4) | Reads the feature; then its linked tasks and their labels (task id, task type). Read-only |
| `tool-L0-wireframe-tab-merger` * | 3, 4 | ≤ 2 | Step 3, every feature after the first: merges the tab into the prototype of record. Step 4: merges a corrected tab into `wireframes-evaluated.html` |
| `tool-L0-confluence-attach-from-s3` * | 4 | ≤ 2 | **Not registered yet.** Attaches the prototype to the published page. The prompt calls it only when it is attached |
| `KnowledgeRAGTool` | 1, 2 | Only for a section the excerpts lack; one retry | Searches the attached KB. AAVA adds it when a KB is attached |

\* Repo name. Check the name AAVA shows for it once it is attached, and update this table.

## Knowledge bases

| KB | Attached to | Must contain | Without it |
|---|---|---|---|
| `kb-L0-ux-journey-mapping-standard` | Steps 1 and 2 | The UJ1–UJ12 sections, including "UJ1 Persona Form" and "UJ9 Screen and Message Inventory" | Step 1 stops with `REFERENCE_UNAVAILABLE`; step 2 escalates the method checks |
| `kb-L1-<usecase>-user-context` | Step 1, optional | Who the users are, their channels and context | Persona context fields read "Not stated" under one open item |

AAVA supplies KB sections to each agent as excerpts. Both journey agents use the excerpts first and search only for
a section the excerpts lack; a failed search does not stop the run. The wireframe agents use no KB: the design
system is read from GitHub.

## Outputs

| Output | Where |
|---|---|
| Draft journeys | S3: `<Product>/<workflow_execution_id>/user-journeys-<feature id>.md` (step 1's copy, never changed by step 2) |
| Evaluated journeys | Confluence: `<product_name>-user-journeys-<feature id>`, always published, including when escalated |
| Prototype | S3: `<Product>/<workflow_execution_id>/wireframes.html`, one tab per feature so far. Becomes `wireframes-evaluated.html` beside it when step 4 corrected the tab. Each output gives its full URL, `https://<bucket>.s3.amazonaws.com/<key>` |
| Wireframes summary | Confluence: `<product_name>-wireframes-<feature id>`, always published. Its Document Control links the prototype's URL |
| Evaluations | Each evaluator's JSON: scores, findings, fixes and `final_decision` (`approved`, `fixed_and_approved` or `escalate_to_hitl`) |

The next feature's run takes step 4's JSON output as its `prior_wireframes_output`.

## Before a run

1. **Feature:** check that the feature's Jira key exists, and link its design and frontend tasks to it (Relates) with
   the task id and type as labels, e.g. `T-01.1.1`, `design`. Without linked tasks every screen is drawn.
2. **PRD:** check that `<product_name>-prd` exists in the space.
3. **GitHub:** check that `aava-skills` (branch `main`) has:
   - `L0-user-journey-mapper/templates/user-journeys-template.md`
   - `L0-user-journey-mapper/evaluation/evaluation.md`
   - `L0-ux-wireframe/design-system/generic/design-system.md` and `design-system.css`
   - `L0-ux-wireframe/templates/wireframes-template.md` and `wireframes-tab-template.md` (two different files: the
     summary layout and the tab markup)
   - `L0-ux-wireframe/evaluation/evaluation.md`
4. **KB:** check that `kb-L0-ux-journey-mapping-standard` is attached to steps 1 and 2 and its ingestion is complete.
5. **Confluence pages:** clear or delete old `<product_name>-user-journeys-<feature id>` and
   `<product_name>-wireframes-<feature id>` pages for this feature. The writer appends to an existing page with the
   same title, so earlier runs stay on the page.
6. **Later features:** have the previous feature's wireframe evaluator output ready for `prior_wireframes_output`.

## Known limits

- **Acceptance criteria:** the Jira reader does not return them, so the journeys' coverage of acceptance criteria
  (Section 6.2) says they are not available.
- **Draft PRD or journeys:** the run completes, but `gate_ready` stays false until they are approved.
- **Prototype in Confluence:** Confluence strips the prototype's styles and links, so the page is the summary. The
  prototype opens from its S3 URL only for people the bucket lets read it; a private bucket returns "Access Denied".
- **Diagrams:** Mermaid diagrams are published as code blocks, so they show as text in Confluence.
- **Tool names:** each agent's `spec.yaml` lists repo tool names; the names above are the ones attached in AAVA.
