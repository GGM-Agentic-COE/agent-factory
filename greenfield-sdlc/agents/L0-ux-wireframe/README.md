# L0-ux-wireframe

> **Status: built, version 1.1 (one feature per run; one tabbed prototype per product).** `spec.yaml`, `output_schema.json`, `evaluation.md`,
> `prompts/L0-ux-wireframe/instructions.md`, the two templates (`wireframes-template.md`,
> `wireframes-tab-template.md`), the generic design system KB and three examples exist: HarvestLink `F-01.1` (first
> feature; three screens drawn, the sign-in method a marked placeholder), HarvestLink `F-01.4` (scoped from Jira by its feature key; one reused reference frame) and
> `INSUFFICIENT_CONTEXT` (another feature's journeys supplied). Both happy-path outputs validate against
> `output_schema.json`, and a script checks them against their prototypes, summaries and the features' journeys:
> one section per defined touchpoint, states equal to the inventory rows, stubs equal to the blocking open items,
> components and task keys consistent between prototype and summary, every link resolving.
> `L0-ux-wireframe-evaluator` is built; `golden/` is not built.

## Purpose

Phase 4 (design), step 2, **run once per feature**, after the feature's user journeys are evaluated. It produces:

- **its tab in `wireframes.html`**, the product's one self-contained, clickable prototype with **a tab per
  feature**. The tab holds one frame per state of every screen the feature defines; stubs for blocked screens;
  reference frames for screens reused from earlier features, linking into their tabs; an annotation strip on each
  frame (Jira keys, steps, FR ids, AC ids only if the journeys cite any, release); links between screens. Tabs switch with no JavaScript, and a link
  to a screen in another tab opens that tab. The first feature's run creates the file; every later run writes only
  its own tab and `tool-L0-wireframe-tab-merger` puts it in, copying every other tab byte for byte.
- **`wireframes-<feature id>.md`**: the tab's summary in the solution-architecture layout: design tasks and outcomes,
  screen index, navigation, components, design-system gaps, traceability, open items and drawing decisions.

## Decisions worth knowing

**0. One file, one tab per feature, merged by a tool.** The run writes only its tab (~2–4k tokens whatever the
product size). Writing the whole file every run would grow to ~19k output tokens at 8 features and ~67k at 30;
the merger keeps the cost constant and makes it impossible for a run to alter another feature's tab. Each run merges
into the previous feature's *evaluated* file, so the product file grows one reviewed tab at a time.

**1. The journeys decide; Jira only scopes.** The screens, their fields, actions, states and links come only from
the feature's user journeys (its Section 5 inventory and Section 4 steps). A Jira design task picks which of those
screens a run draws, normally all of them. A task asking for a screen the journeys don't define is a finding
(`WQ-`), never a drawing.

**2. Two Jira calls, because tasks are linked, not parented.** The task generator's tasks are linked (Relates) to
their feature, and a link carries no labels. So `tool-L0-jira-linked-issue-reader` is called twice: the feature's key
returns its `linked_issues`; those task keys return their labels, `[T-01.4.1, design]`. `design` tasks set the scope;
`frontend` tasks are listed so their developers find their screens. Task keys given directly skip the first call.

**3. Reused screens are never redrawn.** A screen an earlier feature defines (sign-in, reused by F-01.4 from F-01.1)
gets a dashed reference frame naming that feature, so the flow stays walkable but the screen has one owner.

**4. Only the design system.** Screens use the design system's component classes. The design system is two files
read from GitHub: `design-system.md` (the rules) and `design-system.css` (the stylesheet). The page head and the fixed
prototype chrome are in the prompt, as its PAGE FRAME; the first feature's run copies the frame with
`design-system.css` pasted in verbatim, so a product with its own design system changes only its GitHub folder. A need it doesn't cover (an icon, a mobile shell) is a marked `DSG-` gap, never improvised
markup. The design system is the generic one in `aava-skills`, `L0-ux-wireframe/design-system/generic`.

**5. Blocked is drawn as blocked.** A screen an open item blocks is a stub naming it; a "To be set" value is the
design system's placeholder naming its open item. Nothing undecided is guessed.

**6. A no-UI feature draws nothing.** It returns success with `no_ui_feature` true and saves no file.

## What it reads

| Input | Source | Required? | Why |
|---|---|---|---|
| `feature_key` | Direct | **Yes** | The one feature drawn: its id (F-01.4) or Jira key (HL-104) |
| `product_name` | Direct | **Yes** | Names the journeys page and the S3 folder |
| `confluence_space_key` | Direct | **Yes** | The Confluence space the journeys page is read from, passed with its title |
| The feature's user journeys | The Confluence page `<product_name>-user-journeys-<feature id>`, read by title; an upload (`user-journeys-F-*.md`) only if that read fails | **Yes** | Personas, steps, paths, the defined and reused touchpoints, open items |
| Design and frontend tasks | Jira via `tool-L0-jira-linked-issue-reader` (from the feature key, or `task_keys`) | Expected; without them every defined screen is drawn | Scope; the Jira keys stamped on frames |
| Design system KB | Upload, or GitHub at a fixed location in the prompt: `aava-skills`, `main`, `L0-ux-wireframe/design-system/generic` | **Must** | `design-system.md` (DS1–DS7, `CMP-` ids) and `design-system.css` (the stylesheet the first feature's page uses) |
| Templates | Upload, or GitHub at a fixed location in the prompt: `aava-skills`, `main`, `L0-ux-wireframe/templates` (one read returns both) | **Must** | `wireframes-template.md` (the summary), `wireframes-tab-template.md` (the tab markup) |

**Output.** The first feature writes `<Product>/<workflow_execution_id>/wireframes.html` whole with
`tool-L0-s3-writer`: the PAGE FRAME from the prompt, `design-system.css` and its tab. Later features send only the tab to
`tool-L0-wireframe-tab-merger`, which merges it into the prototype of record. Every run writes `wireframes-<feature id>.md`
with `tool-L0-s3-writer`. Each saved file's artifact carries its full URL, `https://<bucket>.s3.amazonaws.com/<key>`,
and the summary's Document Control gives the prototype's URL. The evaluator reads both files from S3. The evaluator publishes
the summary as `<product_name>-wireframes-<feature id>` and names the prototype of record the next feature builds on.

## Composition

```
greenfield-sdlc/agents/L0-ux-wireframe/
├── spec.yaml · output_schema.json · evaluation.md · README.md
└── examples/
    └── artifacts/wireframes-after-F-01.1.html   # the product file after F-01.1's run (created, one tab)
                  wireframes-after-F-01.4.html   # after F-01.4's run (its tab merged in; F-01.1 unchanged)
                  wireframes-F-01.1.md, wireframes-F-01.4.md

tools/s3/tool-L0-wireframe-tab-merger/          # merges a feature's tab into the product file (12 offline tests)

greenfield-sdlc/prompts/L0-ux-wireframe/instructions.md
greenfield-sdlc/example-artifacts/Harvestlink-use-case/HarvestLink-jira-linked-reader-F-01.4.json   # the two Jira calls
aava-skills (branch main)/L0-ux-wireframe/
├── design-system/generic/design-system.md, design-system.css      # read at runtime by both agents
├── templates/wireframes-template.md, wireframes-tab-template.md   # read at runtime by the wireframe agent
└── evaluation/evaluation.md                                       # read at runtime by the evaluator
```

## Open items

1. **Evaluator built.** `L0-ux-wireframe-evaluator` re-checks both files, publishes the summary, saves a
   corrected prototype when it changed, and links the page from the feature's tasks by embedding them as Jira issue
   macros on the page (no Jira write tool).
2. **Product design systems.** The generic design system is the default. A product with its own adds
   `design-system/<product>/` beside it, with DS1–DS7, the same `CMP-` ids and its own `design-system.css`.
   The prompts read the fixed `generic` folder, so a product design system also needs that path changed.
3. **Publishing HTML to Confluence.** Storage format strips `<style>` and anchors, so the page is the summary, and its
   Document Control links the prototype's S3 URL. Attaching the file needs `tool-L0-confluence-attach-from-s3`
   attached to the evaluator; the prompt calls it only when it is.
4. **Workflow wiring.** `L1-WF-greenfield-idea-to-pr.yaml` Phase 4 step 2 still names a whole-product run with a
   Figma tool; it must loop over features in cycle-plan order after each feature's journeys step.
5. **Task type label.** The scope relies on `label[1]` = task type on Jira tasks. The task uploader must set it.
6. **Old folder.** The empty `agents/L1-design-ux-wireframe/` folder can be deleted; this agent is L0.
7. **`golden/` is not built.** It should hold a run with a stub, a run with a reused frame and a no-UI feature.
