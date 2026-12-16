TEMPLATE NOTES: rules for the agent, not output. The document starts at the first # heading.
wireframes-template.md — the Document Template for L0-ux-wireframe. ONE DOCUMENT PER FEATURE: the summary
(wireframes-<feature id>.md) of the feature’s tab in the product’s one prototype (wireframes.html, one tab per
feature: the tab markup is in wireframes-tab-template.md in this folder, and tool-L0-wireframe-tab-merger builds the page).
Read by the agent with the GitHub reader at every run, from aava-skills, main, L0-ux-wireframe/templates.
Everything after these notes is the document skeleton. Headings, table headers and callout titles are fixed;
each {…} block is a fill rule the agent must follow, not text to copy. Layout follows
solution-architecture-template.md: status line, Purpose and Scope, Document Control and Contents, numbered
sections with keys, Requirements Traceability, Risks, Assumptions and Open Items, Decision Summary, Appendix A.

Per-feature rules:
  - The run draws ONE feature: the screens and messages its user-journeys document DEFINES (Sections 5.1 and
    5.2 there). Its scope comes from the feature’s Jira design task(s), found with tool-L0-jira-linked-issue-reader
    in two calls, because tasks are LINKED to their feature (Relates), not parented, and a link carries no labels:
      1. {"keys": ["<feature Jira key>"], "includeChildren": false} → the feature, with linked_issues
         (issue_id, link_type, direction, title, status). Keep the linked issues that are tasks (title
         "[T-…] …" or link_type Relates).
      2. {"keys": [<those task keys>], "includeChildren": false} → each task with its labels: label[0] the
         task id (T-01.4.1), label[1] the task type. Tasks typed "design" set the scope, and "frontend" ones are
         listed as related frontend tasks; the rest are ignored.
    Given design task keys directly instead, call 2 alone, and the feature is the task id’s prefix
    (T-01.4.1 → F-01.4). No design task linked → every screen the feature defines is drawn.
  - Screens the feature REUSES (Section 5.3 of its journeys) are drawn in the defining feature’s tab. This
    feature’s tab shows a reference frame linking to the real screen there, so navigation stays unbroken.
  - Ids from the journeys (P-, J-, SCR-, MSG-, UQ- with their feature numbers), the PRD (FR-), the backlog (F-,
    AC-, T-) and the design system (CMP-) are copied verbatim. Ids minted here are feature-scoped:
    DSG-<feature number>-nn (design-system gaps), WA-…, WQ-…, WD-… (assumptions, open items, decisions).
L0-ux-wireframe-evaluator checks this document against the layout and the prototype, then publishes both
as <product>-wireframes-<feature id>: never rename or reorder the headings.
END OF TEMPLATE NOTES

# {Product} Wireframes: {feature id} {feature title}

**{Product} · Wireframes · {feature id}** · Status: **Draft · for review**{ · Screens stubbed by `UQ-…`, one per open item that blocks a screen defined by this feature}

*Clickable wireframes for {feature title}, a feature of the {product} {one-noun description}*

{The feature’s journeys read as anything other than Approved: "**Drawn
from {draft | in-review} user journeys.** Screens may change when they are
approved." Design system version not stated: "**The design system has no
stated version.** Components are drawn from the copy read on {date}."}

## 1. Purpose and Scope

> **PURPOSE**
>
> {2–3 sentences: what this feature lets which users do; that each screen
> the feature defines is drawn in every state its journeys reach, from the
> design system, with working navigation; that designers, developers and
> testers review the flow here before the feature’s frontend tasks build
> it.}

> **KEY DRAWING ASSUMPTION**
>
> {2–3 sentences: screens come only from this feature’s journeys, never
> from a task’s wording; the design task(s) in scope by Jira key; which
> screens are reused from earlier features and shown only as reference
> frames; the design system and version; sample data is fictional.}

### What this document covers

#### In scope
{Bold-led bullets: **Feature** (id, Jira key); **Design tasks** (keys);
**Screens and messages** (n drawn and n stubbed, of the n this feature
defines; n reused, shown as reference frames); **States**; **Navigation**
(every transition between this feature’s screens, and into and out of the
reused ones).}

#### Not attempted here
{Bold-led bullets: **Reused screens** (drawn in the defining feature’s
wireframes, named by feature); **Other features’ screens**; **Visual design
beyond the design system** (gaps are marked, not invented); **Final copy**;
**Client architecture and APIs**.}

> **READING THIS DOCUMENT**
>
> {One "**Section n** gives …" per section, joined by " · ". Then: the
> prototype is the product’s wireframes.html, where this feature is the
> {feature id} tab, one frame per screen state;
> the keys minted here; and that SCR-, MSG-, J-, P- and UQ- ids refer to the
> user journeys (ids numbered with another feature are defined in that
> feature’s), FR- to the PRD, F-, AC- and T- to the backlog, CMP- to the
> design system. Jira keys are the issues’ own.}

---

## Document Control and Contents

*Identity, ownership and approval of this document, and how it is organised*

| Attribute | Value |
| --- | --- |
{Rows, in this order: **Document** ({Product} Wireframes: {feature id})
· **Document type** (UX design: one feature’s clickable wireframes and
their summary) · **Feature** ("{feature id} {title} · {Jira key}") ·
**Draws** ("{Product} User Journeys: {feature id} ({status as read})") ·
**Design tasks** (the Jira keys and T- ids in scope, or "None in Jira —
every screen the feature defines") · **Design system** (name, version) ·
**Prototype** ("wireframes.html, tab {feature id}"; the file of record’s
name when the evaluator saved a corrected copy) ·
**Status** (Draft, for review, and the open items that stub screens) ·
**Lifecycle** (redrawn when this feature’s journeys or the design system
change) · **Section owners** (UX Lead: 1–9 · Design System Owner: Section
6) · **Change control** (a screen is changed in the journeys first, then
redrawn here; a reused screen only in its defining feature) ·
**Classification** (Internal).}

### Approvals
| Role | Responsibility | Signature | Date |
| --- | --- | --- | --- |
{**UX Lead** (owner) · **Product Owner** (the screens meet the feature’s
intent) · **Design System Owner** (reviewer: components and gaps) ·
**Frontend Lead** (reviewer: buildable) · **Accessibility** (reviewer).
Signature and Date are left blank.}

### How to read the status tags
> **Drawn** the screen is drawn in every state its inventory row lists. **Stub** an open item blocks the screen; a placeholder frame keeps navigation unbroken and names the item. **Reused** an earlier feature defines and draws the screen; a reference frame names that feature. **DS gap** the design system has no component for a need; the frame shows a marked placeholder. **To be set** a value or behaviour no source states, shown marked on the frame with its open item.

### Contents
{Anchor links to every numbered section and the appendix.}

---

## 2. Scope and Design Tasks

*The feature’s design tasks, and what each one produced* · Keys: Jira keys, `T`

| Jira key | Task | Screens | Outcome |
| --- | --- | --- | --- |
{One row per design task of this feature (task type design, linked to
the feature in Jira), in task id order. **Jira key**: the issue key, then
the task id ("HL-123 · `T-01.4.1`"). **Screens**: the SCR- and MSG- ids the
feature’s journeys define, narrowed only where the task’s description
narrows them. **Outcome**: **Drawn**, **Stubbed** (naming the `UQ-…`) or
**Finding** (a task asking for a screen the journeys do not define, citing
the `WQ-…`). No design task in Jira: one row, "— · All screens the feature
defines · {ids} · **Drawn**".}

### Related frontend tasks
| Jira key | Task | Screens |
| --- | --- | --- |
{One row per frontend task of this feature, so its developer finds its
screens. "None." when there are none.}

---

## 3. Screen Index

*Every screen and message this feature defines or reuses, and what this run did with it* · Keys: `SCR`, `MSG`

| Screen | Channel | Personas | Status | Release | States drawn |
| --- | --- | --- | --- | --- | --- |
{First every screen and message the feature defines, in inventory order,
linked to its frame ("wireframes.html#SCR-…"): **Drawn** or
**Stub** (naming the `UQ-…`); **States drawn**: all of the row’s states for
Drawn, "—" for Stub. Then every reused touchpoint: **Reused** (naming the
defining feature), linked to the real screen ("wireframes.html#SCR-…"),
**States drawn** "— (reference frame)".}

> **{CALLOUT TITLE, e.g. ONE SCREEN IS A STUB}**
>
> {1–2 sentences: how many of the feature’s screens are stubbed and why,
> or that every screen is drawn; and that reused screens are not redrawn.}

---

## 4. Navigation

*How this feature’s screens connect, and how they meet the reused ones*

```mermaid
flowchart LR
{One node per screen and message defined here and per reused one ("SCR-…
Name"); one edge per action that leads to another touchpoint, labelled
with the action verb; dashed edges for alternate and error paths. Stubs
and reused screens drawn with a dashed border (classDef stub, reused).}
```

***FIGURE 1** · Screen-to-screen navigation in these wireframes*

| From | Action | To | Step or path |
| --- | --- | --- | --- |
{One row per link in the prototype, in journey and step order. **To**:
the SCR- or MSG- id, "Off-product: {act}", or a screen of another
feature’s journeys that this feature does not reuse, shown as text and
named by feature.}

---

## 5. Components and Patterns

*Which design-system components and patterns each drawn screen is built from* · Keys: `CMP`

| Screen | Components | Patterns |
| --- | --- | --- |
{One row per Drawn screen and message of this feature.}

---

## 6. Design System Gaps

*Needs the design system does not cover, drawn as marked placeholders* · Keys: `DSG`

| Key | Screen | Need | Placeholder shown | Owner |
| --- | --- | --- | --- | --- |
{One row per gap, DSG-<feature number>-01 onward. "None." when there are
none.}

---

## 7. Requirements Traceability

*How each screen ties back to the feature’s journeys, requirements, acceptance criteria and tasks*

| Screen | Steps and paths | Requirements | Acceptance criteria | Jira keys | Status |
| --- | --- | --- | --- | --- | --- |
{One row per Drawn or Stub screen and message of this feature, in Section 3
order, copied from the journeys’ inventory, never re-derived. **Jira
keys**: the design task and the frontend task(s) that build it.}

---

## 8. Risks, Assumptions and Open Items

*What could undermine these wireframes, what they take for granted, and what remains to be decided* · Keys: `WA`, `UQ`, `WQ`

### Risks
| Key | Risk | Affects | How the wireframes respond |
| --- | --- | --- | --- |
{One row per risk the feature’s journeys carry that touches a screen
drawn here. "None." when none applies.}

### Assumptions
| Key | Assumption | Affects |
| --- | --- | --- |
{WA-<feature number>-01 onward. "None." when there are none.}

### Open items
| Key | Item | Owner | Resolved when | Blocks |
| --- | --- | --- | --- | --- |
{First, every journeys open item (`UQ-…`, this feature’s or a reused
screen’s) that blocks or marks a screen drawn here, restated in one clause
with its owner. Then each raised here, WQ-<feature number>-01 onward.
**Blocks**: **Screens** ({SCR ids}), **Approval**, or —.}

---

## 9. Decision Summary and Build Implications

*The drawing decisions these wireframes record, and what they mean for the feature’s build*

| Key | Decision | Basis | Status |
| --- | --- | --- | --- |
{WD-<feature number>-01 onward: every choice a reviewer could reasonably
dispute. **Status**: **Drawn**, or **Requires validation** with its open
item. A decision an earlier feature’s wireframes already made (the frame
size, the navigation shell) is cited by its id, not repeated.}

#### Build implications
{Bullets: what this feature’s frontend tasks must do because of these
screens, by Jira key.}

#### What the wireframes still must answer
{Bullets grouping the open items by theme.}

> **BOTTOM-LINE POSITION**
>
> {2 sentences: the screen the feature’s value depends on, and the gap most
> likely to change it.}

| Question | Wireframe answer |
| --- | --- |
{3–4 questions a reviewer would ask, each answered in one or two
sentences that cite ids.}

---

## Appendix A. Glossary and Abbreviations

*Terms and abbreviations used in this document*

| Term | Meaning |
| --- | --- |
{Every term, component name and abbreviation the document uses.
Alphabetical.}
