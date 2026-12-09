# L0-design-ux-wireframe

> **Status: built, version 1.1 (one feature per run; one tabbed prototype per product).** `spec.yaml`, `output_schema.json`, `evaluation.md`,
> `prompts/L0-design-ux-wireframe/instructions.md`, the two templates (`wireframes-template.md`,
> `wireframes-tab-template.md`), the generic design system KB and three examples exist: HarvestLink `F-01.1` (first
> feature; three screens drawn, the sign-in method a marked placeholder), HarvestLink `F-01.4` (scoped from Jira by its feature key; one reused reference frame) and
> `INSUFFICIENT_CONTEXT` (another feature's journeys supplied). Both happy-path outputs validate against
> `output_schema.json`, and a script checks them against their prototypes, summaries and the features' journeys:
> one section per defined touchpoint, states equal to the inventory rows, stubs equal to the blocking open items,
> components and task keys consistent between prototype and summary, every link resolving.
> `L0-design-ux-wireframe-evaluator` is built; `golden/` is not built.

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

**4. Only the design system, and no HTML or CSS read through a tool.** Screens use the design system's component
classes. The agent reads only Markdown (`design-system.md`, the two templates). AAVA's system guardrail blocks HTML and
CSS in tool output, so the page head, chrome and stylesheet are in the prompt itself, as its PAGE FRAME: the
generic design system stylesheet and the fixed chrome, copied verbatim by the first feature's run. A need it doesn't cover (an icon, a mobile shell) is a marked `DSG-` gap, never improvised
markup. HarvestLink has no design system of its own, so the examples use the generic one in agentic-sdlc-knowledge-bases, `3. design-and-architecture/design-system/generic`.

**5. Blocked is drawn as blocked.** A screen an open item blocks is a stub naming it; a "To be set" value is the
design system's placeholder naming its open item. Nothing undecided is guessed.

**6. A no-UI feature draws nothing.** It returns success with `no_ui_feature` true and saves no file.

## What it reads

| Input | Source | Required? | Why |
|---|---|---|---|
| `feature_key` | Direct | **Yes** | The one feature drawn: its id (F-01.4) or Jira key (HL-104) |
| The feature's user journeys | `journeys_output` (in a workflow, the journey evaluator's output: its page id is passed on as `journeys_source`), upload (`user-journeys-F-*.md`), or Confluence (`journeys_page_id`) | **Yes** | Personas, steps, paths, the defined and reused touchpoints, open items |
| Design and frontend tasks | Jira via `tool-L0-jira-linked-issue-reader` (from the feature key, or `task_keys`) | Expected; without them every defined screen is drawn | Scope; the Jira keys stamped on frames |
| Design system KB | Upload, or GitHub (`design_system_repo`, `_branch`, `_folder`) | **Must** | `design-system.md` (DS1–DS7, `CMP-` ids). The stylesheet is in the prompt (PAGE FRAME) |
| Templates | Upload, or GitHub (`template_repo`, `_branch`, `_folder`) | **Must** | `wireframes-template.md` (the summary), `wireframes-tab-template.md` (the tab markup) |

**Output.** The first feature writes `<Product>/<workflow_execution_id>/wireframes.html` whole with
`tool-L0-s3-writer`: the PAGE FRAME from the prompt with its tab inside. Later features send only the tab to
`tool-L0-wireframe-tab-merger`, which merges it into the prototype of record. The prototype artifact always returns
the tab itself, so the evaluator never reads HTML through a tool. Every run writes `wireframes-<feature id>.md` with `tool-L0-s3-writer`. The evaluator publishes
the summary as `<Product>-wireframes-<feature id>` and names the prototype of record the next feature builds on.

## Composition

```
greenfield-sdlc/agents/L0-design-ux-wireframe/
├── spec.yaml · output_schema.json · evaluation.md · README.md
└── examples/
    ├── input-01-harvestlink-F-01.1.json      # task_keys HL-111, HL-113 given; journeys uploaded
    ├── output-01-harvestlink-F-01.1.json     # 3 drawn; sign-in method a placeholder (UQ-01.1-01)
    ├── input-02-harvestlink-F-01.4.json      # feature_key HL-104 → two Jira calls; journeys page id
    ├── output-02-harvestlink-F-01.4.json     # 3 drawn, 1 reused frame (SCR-01.1-01 from F-01.1)
    ├── input-03-wrong-journeys.json          # F-01.4 requested, F-01.1 journeys supplied
    ├── output-03-wrong-journeys.json         # INSUFFICIENT_CONTEXT
    └── artifacts/wireframes-after-F-01.1.html   # the product file after F-01.1's run (created, one tab)
                  wireframes-after-F-01.4.html   # after F-01.4's run (its tab merged in; F-01.1 unchanged)
                  wireframes-F-01.1.md, wireframes-F-01.4.md

tools/s3/tool-L0-wireframe-tab-merger/          # merges a feature's tab into the product file (12 offline tests)

greenfield-sdlc/prompts/L0-design-ux-wireframe/instructions.md
agentic-sdlc-knowledge-bases: 3. design-and-architecture/design-system/generic/   # the generic design system
greenfield-sdlc/example-artifacts/Harvestlink-use-case/HarvestLink-jira-linked-reader-F-01.4.json   # the two Jira calls
agentic-sdlc-knowledge-bases/3. design-and-architecture/wireframes/
├── templates/wireframes-template.md, wireframes-tab-template.md   # read at runtime
├── L0-design-ux-wireframe/evaluation.md                             # rubric copy the evaluator reads
└── examples/                                                        # copies of the examples
```

## Open items

1. **Evaluator built.** `L0-design-ux-wireframe-evaluator` re-checks both files, publishes the summary, saves a
   corrected prototype when it changed, and links the page from the feature's tasks by embedding them as Jira issue
   macros on the page (no Jira write tool).
2. **Product design systems.** The generic design system is the default. A product with its own adds
   `design-system/<product>/` beside it, with DS1–DS7 and the same `CMP-` ids, and its stylesheet in
   `design-system/stylesheets/<product>/design-system.css`.
3. **Publishing HTML to Confluence.** Storage format strips `<style>` and anchors unless the HTML macro is enabled;
   the evaluator should publish the summary as the page and attach or link the prototype.
4. **Workflow wiring.** `L1-WF-greenfield-idea-to-pr.yaml` Phase 4 step 2 still names a whole-product run with a
   Figma tool; it must loop over features in cycle-plan order after each feature's journeys step.
5. **Task type label.** The scope relies on `label[1]` = task type on Jira tasks. The task uploader must set it.
6. **Old folder.** The empty `agents/L1-design-ux-wireframe/` folder can be deleted; this agent is L0.
7. **`golden/` is not built.** It should hold a run with a stub, a run with a reused frame and a no-UI feature.
