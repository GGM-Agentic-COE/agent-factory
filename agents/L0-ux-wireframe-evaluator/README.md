# L0-ux-wireframe-evaluator

> **Status: built, version 1.0.** `spec.yaml`, `output_schema.json`,
> `evaluation.md`, `agents/L0-ux-wireframe-evaluator/prompt/instructions.md` and three examples exist. The examples
> were produced by a script that implements the evaluator's checks (rules 2–8): it finds nothing in the clean F-01.1
> and F-01.4 files, finds both defects seeded in the F-01.1 drafts (the two real defects caught while building the
> wireframe agent), and finds nothing in the corrected files. Both outputs validate against the generator's schema
> and this one. `golden/` is not built.

## Purpose

Runs immediately after `L0-ux-wireframe`, **once per feature**. It re-checks the prototype and its summary
independently, fixes what is mechanical, and:

- **reads both files from S3** in one call: the product's `wireframes.html` (this feature's tab, the tab list and the
  design-system stylesheet are checked; the tab merger verifies the other tabs byte for byte on every merge) and the
  summary. Classes are checked against DS3 and the classes `design-system.css` defines;
- **publishes the summary to Confluence** as `<product_name>-wireframes-<feature id>`, on every run;
- **merges a corrected tab** into `wireframes-evaluated.html` beside the generator's file with `tool-L0-wireframe-tab-merger`,
  only when the tab changed; that copy becomes the prototype of record the next feature builds on (Confluence storage
  format strips the prototype's styles and anchors, so the prototype stays a file);
- **attaches the prototype of record to the published page** as `wireframes.html`, with
  `tool-L0-confluence-attach-from-s3`, which copies it from S3 itself, so the HTML never passes through the agent. A
  "Clickable prototype" link is added once at the top of the page; download the file and open it in a browser;
- **links the page from the feature's design and frontend tasks** without any Jira write: Section 2's task keys are
  published as Jira issue macros, and Confluence adds the page to each embedded issue's links ("mentioned in").

## What it checks, independently

The journeys it checks against are the feature's published page, `<product_name>-user-journeys-<feature id>`, read by
title (an upload only if that read fails). No page id is entered. Inputs: `product_name` and `confluence_space_key` (the space the journeys page is read from and the summary published to), plus
the generator's output. design-system.md and the rubric are read from GitHub at fixed locations in the prompt:
`aava-skills`, `main`, `L0-ux-wireframe/design-system/generic` and `L0-ux-wireframe/evaluation`.

| Check | Rebuilt from | Fixable? |
|---|---|---|
| Every other tab, the head and the stylesheet unchanged | The file the tab was merged into | No: escalate |
| The tab's sections = the screens the journeys define, plus reused frames | The feature's published journeys (5.1–5.3) | No: escalate |
| Stub exactly when an open item blocks the screen | The journeys' open items | No: escalate |
| Each screen's states = its inventory row; content complete | The journeys' inventory | No: escalate |
| Only design-system classes; no style or raw colour in the tab | `design-system.md` and the chrome class list in the prompt | Style or raw colour removed: **yes** |
| Every link resolves; every journey transition is a link | The journeys' steps and paths | Broken anchor with a valid target: **yes** |
| Labels, roles, one `<main>` | The prototype | **Yes** |
| Design tasks = the feature's `design` tasks in Jira | `tool-L0-jira-linked-issue-reader` | No: escalate |
| Strips' Jira keys | The feature's design and frontend tasks | **Yes** |
| Summary Sections 3, 5, 7 agree with the prototype and the journeys | Both | **Yes**: set from the source |

## Examples

| Scenario | Shows |
|---|---|
| HarvestLink F-01.1 | **fixed_and_approved.** The drafts (`examples/artifacts/wireframes-F-01.1-generator-draft.*`) lack HL-113 on `SCR-01.1-01`'s strip and `CMP-03` in Section 5. Both are fixed; the corrected tab is merged into `wireframes-F-01.1-evaluated.html` (stands for S3's `wireframes-evaluated.html`) and the summary published (`wireframes-F-01.1-published.md`) |
| HarvestLink F-01.4 | **approved.** Tasks re-read from Jira (two calls); the F-01.1 tab is verified byte-identical to the file it was merged into; the prototype is unchanged, so only the summary is published |
| Rubric unavailable | **REFERENCE_UNAVAILABLE.** No rubric, no verdict: nothing published or linked |

In both happy-path examples the four task keys (HL-111/HL-113, HL-123/HL-125) are `embedded` as Jira issue macros.

## Open items

1. **Confirm the Jira link on the first real run.** The link appears on the issue only when the Jira and Confluence
   sites are connected (the default on one Atlassian Cloud site). The evaluator can't see Jira's side, so it records
   `embedded`, never `linked`. If the link doesn't appear, the fallback is a small tool calling
   `POST /rest/api/3/issue/{key}/remotelink`.
2. **Publishing the prototype.** It stays a file in S3. Options: enable Confluence's HTML macro and embed it, attach
   the file to the page (needs an attachment-capable writer), or host it. The page currently names the file only.
3. **Confluence pages append** on a re-run, as for the journeys evaluator.
4. **`golden/` is not built.**
