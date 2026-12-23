# L0-tasks-decomposer

## Purpose

A Feature is still too coarse to hand to a team. This agent reads an Epic from Jira, finds the Features under it, and plans each Feature as one five-day **feature cycle** (the Feature Cycle Model): a set of **Work Units** covering strategy, design, build, test, review and ship. Each unit has an owner role, the agents that help, a day in the cycle and the output it produces. Units are grounded in the product's solution architecture page in Confluence. Every unit belongs to one Feature, never to the Epic. The result is saved to S3.

## What does it do?

1. Checks the three inputs. If any is missing, it fails with `INSUFFICIENT_CONTEXT`.
2. Reads one example Feature cycle from `aava-skills` (branch `main`, `agents/L0-tasks-decomposer/examples`) with `tool-L0-github-reader-using-app`. It uses the example only to match format, level of detail and wording, and never copies its content. If the example can't be read, the run carries on without it.
3. Reads the page titled `<product-name>-solution-architecture` from the given Confluence space with `tool-L0-confluence-reader-using-page-title`. Without it the run fails with `REFERENCE_UNAVAILABLE`.
4. Reads the Epic and its children from Jira with `tool-L0-jira-reader`.
5. Keeps only children with real Feature content (Feature ID, parent Epic, description or Acceptance Criteria). Being a child is not enough. When two Features share a Feature ID, it plans only the one the Epic's Feature list names (else the highest Jira key) and reports the other as a "Duplicate Feature" gap.
6. For each Feature, builds the standard cycle:
   - **Day 1:** decompose, scope and refined ACs, change brief (PLT-6 check, risk tier, viewpoints), scenarios, adversarial cases, case IDs, component design, design approval and verification binding.
   - **Days 2 to 3:** build, scripts and fixtures, and the first run with triage.
   - **Day 4:** code review, the full pack, and the change set checked against the design.
   - **Day 5:** go/no-go, merge, deploy and demo, promote cases, docs and retro, and closing the cycle.
7. Adds the conditional units only when the Feature and the page call for them:
   - data design
   - integration design
   - screen design
   - platform design
   - contract verification
8. Derives the build units from the Feature and the page. Each unit passes the right-sizing tests T1 to T5 and is at most 8 hours. Every build unit is blocked by design approval and carries a `verification_ref`.
9. Sets the risk tier, which decides who approves the design:
   - Tier 1: Tech Lead.
   - Tier 2: Solution Architect, when a PLT-6 capability is PARTIAL or NOT PRESENT.
   - Tier 3: Enterprise Architect.
10. Adds a "Does not fit one cycle" gap when build effort exceeds 48 hours.
11. Gives each unit acceptance criteria:
    - Build units: 3 to 6 detailed criteria in Given/when/then form, naming the endpoint, screen, field, entity, event and result, with at least one failure or boundary case, tagged `(<feature_key> AC-n)`.
    - Test units: 2 to 4 criteria naming the cases covered and the pass condition, tagged `(<feature_key> AC-n)`.
    - Other units: 2 to 4 criteria naming the output, its required content and the pass condition, tagged `(cycle)`.

    Design and build units also get 1 to 6 technical criteria from the page, one per area (Component, Interface, Data, Security, Performance, Observability, Platform), each naming the specific component, interface, store or control and the value the page states. Build units get testing lines tagged with their tier (`feature` or `contract`). Integration and regression + NFR testing run centrally and are never units.
12. Runs a self-check. Then it saves `task-breakdown.md` and `tasks.json` to `<product-name>/<workflow_execution_id>` in S3 with `tool-L0-s3-writer`.
13. Returns the cycles, units, gaps and both S3 locations in `artifacts[].storage`.

This agent starts the run: it generates a new `workflow_execution_id`.

## Inputs

These three are the only inputs.

| Input | Placeholder | Required | Description |
|-------|-------------|----------|-------------|
| Confluence space key | `{{confluence-space-key}}` | ✓ | Space that holds the `<product-name>-solution-architecture` page. |
| Jira Epic id | `{{jira-epic-id}}` | ✓ | Jira key of the Epic, e.g. `AS-626`. Only the first key is used. |
| Product name | `{{product-name}}` | ✓ | The product's name exactly as used in Confluence page titles and S3 folders, e.g. `HarvestLink`. |

Everything else is derived:

- The page title is `<product-name>-solution-architecture`.
- The example is read from a fixed GitHub location: `aava-skills`, branch `main`, `agents/L0-tasks-decomposer/examples`. It is a trimmed copy of `Document/tasks-decomposer-example/aava-skills-examples/feature-cycle-example.md`; edit both together.
- The S3 folder is `<product-name>/<workflow_execution_id>`.
- The unit effort ceiling is 8 hours and the cycle build capacity is 48 hours, unless the request text states other numbers.

## Tools

| AAVA tool | Calls | Purpose |
|-----------|-------|---------|
| `tool-L0-github-reader-using-app` | 1 (retry 1) | Reads the example Feature cycle from `aava-skills`, branch `main`, `agents/L0-tasks-decomposer/examples` |
| `tool-L0-confluence-reader-using-page-title` | 1 (retry 1) | Reads `<product-name>-solution-architecture` from the given space |
| `tool-L0-jira-reader` | 1 (retry 1) | Reads the Epic and its children, `{"keys": ["<epic_key>"], "maxDepth": 2}` |
| `tool-L0-s3-writer` | 2 (retry 1 each) | Saves `task-breakdown.md` and `tasks.json` to `<product-name>/<workflow_execution_id>` |

## Output

- **Type:** `task_breakdown` (schema 2.0)
- **Items:**
  - `cycles[]`: one per Feature, with the risk tier, platform capabilities built, unit and kind counts, and build effort.
  - `tasks[]`: the Work Units. Each has:
    - `task_id` (`T-<feature ref>.<unit seq>`, in cycle order) and `feature_key`
    - `kind`, `layer`, `owner_role`, `agents`, `day`, `effort_hours` and `output`
    - `blocks` and `blocked_by`
    - `acceptance_criteria`, `technical_criteria`, `testing` and `verification_ref`
    - `confidence` and `citation`
  - `gaps[]`.
- **Artifacts in S3:**
  - `task-breakdown.md`: one section per Feature, with a unit table by day and detail for the design and build units.
  - `tasks.json`: the cycles, units and gaps, with the product name, space key and Epic key. The evaluator and the Jira uploader read it.
- **Status:** `success`, `partial` or `failed`.
  - `partial`: an S3 save failed.
  - `failed`, with one of these reasons:
    - `INSUFFICIENT_CONTEXT`: an input is missing or there is no valid Feature.
    - `REFERENCE_UNAVAILABLE`: the solution architecture page was not read.
    - `SOURCE_UNAVAILABLE`: the Jira read failed.
- **Summary:** plain-text `execution_summary`.

## Composition

```
agents/L0-tasks-decomposer/
├── spec.yaml
├── evaluation.md
└── README.md

prompts/L0-tasks-decomposer/
└── instructions.md
```
