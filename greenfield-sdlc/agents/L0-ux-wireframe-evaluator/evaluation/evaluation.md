# Evaluation — L0-ux-wireframe

> **Self-check and evaluator rubric, ONE FEATURE PER RUN.** The real gates are human: the UX Lead and the Product
> Owner approve each feature’s wireframes. The prompt’s Reflection block runs these gates before saving, and
> L0-ux-wireframe-evaluator re-runs them independently against the same journeys, design tasks, design system
> and templates. The workflow gate is `qg-L0-ux-completeness`. Reference renderings:
> `examples/artifacts/wireframes-after-F-01.1.html` (the product file created with one tab; a stub) and
> `examples/artifacts/wireframes-after-F-01.4.html` (F-01.4’s tab added; a reference frame linking into F-01.1’s
> tab), each with its feature’s `.md` summary.

## Quality Gates

**Fidelity to the journeys (BLOCKING)**
- [ ] The feature’s tab (`<section class="wf-tab" id="<feature id>">` in the product’s `wireframes.html`) has exactly one section per screen and message the feature’s journeys define (Sections 5.1 and 5.2), with the journeys’ ids, and no other drawn or stubbed section
- [ ] Every touchpoint the feature reuses (journeys Section 5.3) has a reference frame (`ref-<feature id>-<id>`) naming its defining feature, linking to the real screen when that feature’s tab exists, and is not redrawn
- [ ] Every other tab, the head and the stylesheet are byte-identical to the file the tab was merged into; tabs are in feature-id order with one tab-bar link each
- [ ] Every drawn screen has one figure per state its inventory row lists, in that order; its first state shows every Data shown field and every Action of the row
- [ ] Every screen an open item blocks is a stub naming that open item; no other screen is a stub
- [ ] Nothing is drawn because a Jira task’s wording asked for it; a task naming an undefined screen is a `WQ` finding

**Scope (BLOCKING)**
- [ ] The run draws one feature, named in both files and in `items.document_control.feature`
- [ ] The design tasks in scope are the feature’s tasks with task type `design`, `frontend` tasks are listed as related; other types are ignored
- [ ] With no Jira key or no design task, every screen the feature defines is drawn, and the summary says so

**Design system (BLOCKING)**
- [ ] The tab holds no style, script or raw colour; the page head, stylesheet and chrome come only from the PAGE FRAME in the instructions
- [ ] Screens use only the design system’s component classes and tokens; no raw colour value outside `:root`; no invented class or icon
- [ ] Every need the design system does not cover is a marked `DSG-` placeholder with a row in Section 6

**Navigation (BLOCKING)**
- [ ] Every `href="#…"` resolves to a section of the prototype
- [ ] Every step and path transition between the feature’s touchpoints, and into or out of a reused one, is a link
- [ ] A link to a screen of another feature that this feature does not reuse is plain text naming that feature, never a broken link
- [ ] No JavaScript and no external request other than the design system’s stated icon source

**Accessibility (BLOCKING)**
- [ ] Every input has a label; every status has text, never colour alone; alerts use `role="alert"`, confirmations `role="status"`
- [ ] One `<main>` for the whole file, none inside a frame; frame titles are headings

**Grounding (BLOCKING)**
- [ ] No "To be set" value, undecided channel or undecided outcome is filled with a guess; each shows the design system’s placeholder with its open item
- [ ] Sample data is fictional: no real person, company, phone number or id

**Summary (BLOCKING)**
- [ ] `wireframes-<feature id>.md` follows `wireframes-template.md`: status line, Purpose and Scope, Document Control and Contents, Sections 2–9 and Appendix A, with fixed headings and subtitles
- [ ] Section 3 lists every defined touchpoint with the status the prototype gives it, then every reused one; Section 5 lists the components each drawn screen actually uses; Section 7 is copied from the journeys
- [ ] Every annotation strip carries the screen’s design and frontend task keys, steps, FR and AC ids, the feature id and the release, matching Section 7
- [ ] Every minted id (`DSG-`, `WA-`, `WQ-`, `WD-`) carries the feature’s number; every other id exists in the journeys, the design system or the backlog
- [ ] No narration about the agent, its run or its inputs; inputs named only in Document Control

## Scores (>= threshold to pass)
| Evaluator | >= | Checks |
| --- | --- | --- |
| Faithfulness | 0.95 | Every field, action, state and message content on the frames matches the journeys’ inventory rows |
| Hallucination | <= 0.05 | No screen, field, value, component or link that the journeys or the design system do not supply |
| Consistency | 0.95 | Prototype, summary and items agree: sections, statuses, components, links, task keys |
| Relevance | 0.85 | A frontend developer can build each drawn screen from its frames and Section 7 row alone |
| Design-system conformance | 1.00 | Only design-system classes and tokens; every gap marked. Binary |
| Navigation integrity | 1.00 | Every link resolves; every journey transition is linked. Binary |
| Accessibility | 0.90 | Labels, text statuses, roles and headings as DS7 requires |
| Readability | 0.85 | The summary reads as written by the UX lead |

## Reflection Checklist
- [ ] No screen is drawn that the feature’s journeys do not define; none of another feature is redrawn
- [ ] Every stub and reference frame keeps the flow walkable with Continues to and Back to links
- [ ] items.inventory_check and items.screens_rendered match the prototype’s sections
- [ ] No `*_summary` field in items silently contains either file’s text

## Reflection Process
1. Generate → 2. Check all items above → 3. Fix silently → 4. Record honest results in items.self_check → 5. Save and deliver
