TEMPLATE NOTES: rules for the agent, not output. The document starts at the first # heading.
user-journeys-template.md — the Document Template for L0-user-journey-mapper. ONE DOCUMENT PER FEATURE.
Read by the agent with the GitHub reader at every run, from aava-skills, main, L0-user-journey-mapper/templates.
Everything after these notes is the document skeleton. Headings, table headers and callout titles are fixed;
each {…} block is a fill rule the agent must follow, not text to copy. Layout follows
solution-architecture-template.md: status line, Purpose and Scope, Document Control and Contents, numbered
sections with keys, Risks, Assumptions and Open Items, a closing summary, Appendix A.

Per-feature rules:
  - The document covers ONE feature: the journeys, steps, paths, screens and messages that realise that
    feature’s requirements and acceptance criteria. Other features have their own documents.
  - Ids are feature-scoped: <prefix>-<feature number>-<nn>, the feature number being F-01.4 without "F-".
    P-01.4-01, J-01.4-01, J-01.4-01.S1, J-01.4-01.A1, J-01.4-01.E1, SCR-01.4-01, MSG-01.4-01, UQ-01.4-01,
    AS-01.4-01.
  - Define once, reference later: a persona, screen or message an EARLIER feature’s journeys define is
    referenced with its own id ("SCR-01.1-01 Sign in · defined in F-01.1"), never redefined, renumbered or
    redrawn. A persona, screen or message no earlier feature defines is defined here.
Ids and section numbers are a contract read by L0-ux-wireframe, L0-ui-hld, the test-case writer
and the evaluator (Section 5 is the feature’s inventory): never rename or renumber them.
END OF TEMPLATE NOTES

# {Product} User Journeys: {feature id} {feature title}

**{Product} · User Journeys · {feature id}** · Status: **Draft · for review**{ · Wireframes blocked by `UQ-…`, one per open item that blocks wireframes}{ · Approval blocked by `UQ-…`, one per open item that blocks approval}

*Personas, journeys, screens and messages for {feature title}, a feature of the {product} {one-noun description, from the PRD executive summary}*

{PRD read as anything other than Approved: "**Written against a {draft |
in-review} PRD.** Journeys may change when it is approved." Feature with no
user interface (every requirement it implements is No UI): "**This feature
has no user interface.** Sections 2 to 5 are empty; Section 6 gives the
reasons."}

## 1. Purpose and Scope

> **PURPOSE**
>
> {2–3 sentences: what this feature lets which users do, in the words of
> the feature’s description; that the document maps the journeys that
> realise it and lists the screens and messages it adds, so that its
> wireframes, UI design, test cases and API design start from the same
> list.}

> **KEY DESIGN ASSUMPTION**
>
> {2–3 sentences: the feature’s requirements and acceptance criteria are
> the scope; Section 5 is closed for this feature — its wireframes draw
> exactly the screens and messages defined here; which personas and screens
> are reused from earlier features, by feature id; the channel, or which
> channel is still open, citing the `UQ-…`.}

### What this document covers

#### In scope
{Bold-led bullets: **Feature** (id, Jira key when known, parent epic);
**Requirements** (the FR ids it implements); **Acceptance criteria**
(count); **Journeys** (count, with alternate and error paths); **Screens
and messages** (counts defined here, and counts reused from earlier
features).}

#### Not attempted here
{Bold-led bullets: **Other features** (their journeys are in their own
documents; name any condition met in these journeys that another feature
handles, e.g. "the not-in-cohort response belongs to F-01.6"); **Visual
design**; **Client architecture**; **Business rules the PRD leaves open**
(carried as open items); **API and data design**.}

> **READING THIS DOCUMENT**
>
> {One "**Section n** gives …" per section, joined by " · ". Then: the keys
> minted here (P-, J-, SCR-, MSG-, UQ-, AS- with this feature’s number),
> that ids with another feature’s number are defined in that feature’s
> document, and that FR- ids refer to the PRD, F- and AC- ids to the
> feature backlog{, RISK-/OR- ids to the PRD’s risks}.}

---

## Document Control and Contents

*Identity, ownership and approval of this document, and how it is organised*

| Attribute | Value |
| --- | --- |
{Rows, in this order: **Document** ({Product} User Journeys: {feature
id}) · **Document type** (UX design: one feature’s journeys and screens) ·
**Feature** ("{feature id} {title} · {Jira key, when known} · epic
{parent epic id}") · **Requirements** (the FR ids the feature implements,
and the Rn ids they were resolved from: "FR-004 (R4)") · **Based on**
("{Product} PRD ({status as read})", "Jira {key}", else "feature backlog",
then, only when read: "user-context reference") · **Earlier features read** (the
feature ids whose journeys were read for reuse, e.g. "F-01.1", or "None —
first feature mapped" when none) · **Status** (Draft, for review, and what
blocks wireframes and approval, by `UQ-…`) · **Lifecycle** (written for
this feature; re-run when the feature, its requirements or an earlier
feature’s reused screens change; versioned by git) · **Section owners**
(UX Lead: 1–8 · Product Owner: coverage decisions in Section 6) ·
**Change control** (a change to Section 5 changes this feature’s wireframe
contract; a reused screen is changed only in the feature that defines it)
· **Classification** (Internal).}

### Approvals
| Role | Responsibility | Signature | Date |
| --- | --- | --- | --- |
{**UX Lead** (owner: personas, journeys, inventory) · **Product Owner**
(scope, coverage, the open items they own) · **User Research**
(reviewer: personas and context of use) · **Frontend Lead** (reviewer:
the inventory is buildable). Signature and Date are left blank.}

### How to read the status tags
> **Stated** a source names this persona. **Assumed** no source names the actor; a Product Owner open item asks who it is. **Defined here** this feature’s document defines the persona, screen or message. **Reused from F-…** an earlier feature’s document defines it; it is used here unchanged. **Covered** a step or path realises the requirement or acceptance criterion. **Cross-cutting** the requirement applies to every screen in a channel. **No UI** the requirement or criterion has no human who sees or does something. **Unresolved** a human must act or see something the sources leave undefined; an open item carries it. **MVP** or **Phase n** the release a journey or screen ships in. **To be set** or **To be decided** a value or a choice no source states, always with its open item.

### Contents
{Anchor links to every numbered section and the appendix.}

---

## 2. Personas

*Who uses this feature, what they need from it, and the conditions they use it in* · Keys: `P`

| Persona | Role | Goals | Pain points | Basis |
| --- | --- | --- | --- | --- |
{One row per persona this feature’s journeys use. Defined here: "`P-…`
Role name", Stated before Assumed; goals and pain points from the
source’s words; **Basis** "**Stated** — {FR ids or PRD section}", else
"**Assumed** — `UQ-…`". Reused: "`P-01.1-01` Role name", goals and pain
points copied, **Basis** "**Reused from F-01.1**". Never an invented
human name. A feature with no user interface writes "None." under the
table header.}

### Context of use

| Persona | Device | Channel | Connectivity | Language and literacy | Accessibility | Environment |
| --- | --- | --- | --- | --- | --- | --- |
{One row per persona DEFINED here. A field no source states reads "Not
stated", and one User Research open item covers all of them. Reused
personas keep the context their defining feature gives; write one line
under the table: "`P-01.1-01`: as in F-01.1."}

> **{CALLOUT TITLE, e.g. CONTEXT IS THE BIGGEST UNKNOWN}**
>
> {1–3 sentences: the persona fact that most shapes this feature’s design,
> or the context gap that most risks it, citing the open item.}

---

## 3. Journey Overview

*Every journey in this feature, who takes it, what starts it and what it achieves* · Keys: `J`

| Journey | Persona | Trigger | Outcome | Requirements | MVP |
| --- | --- | --- | --- | --- | --- |
{One row per journey, grouped by persona. **Journey**: "`J-…` verb-first
title". **Requirements**: this feature’s FR ids the journey realises,
then " · " and the feature id. **MVP**: Yes when every FR it covers is
MVP; No when none is; Partial otherwise.}

```mermaid
flowchart LR
{One node per persona and per journey; persona → journey edges; dashed
edges for every hand-off between journeys, labelled with the step id. A
journey of an earlier feature that hands off into this one (or receives
from it) is a node labelled with its id and feature, drawn dashed.}
```

***FIGURE 1** · Personas, this feature’s journeys and the hand-offs around them*

> **{CALLOUT TITLE, e.g. ONE RECORD, TWO SIGNATURES}**
>
> {1–3 sentences on the hand-off or the journey this feature’s value
> depends on.}

---

## 4. Journeys

*Each journey step by step, with the paths that branch from it* · Keys: `J-…-nn.Sn`, `J-…-nn.An`, `J-…-nn.En`

{One subsection per journey, in Section 3 order:}

### 4.{n} `J-…` {Journey title}

**Persona** `P-…` · **Trigger** {trigger} · **Outcome** {outcome} · **Channels** {channels, or "To be decided (`UQ-…`)"}

{Preconditions, only when there are any: "**Before this journey:** …",
citing the journey that establishes them, with its feature when it is
another feature’s ("`J-01.1-01`, F-01.1").}

```mermaid
flowchart LR
{The journey flow, in detail:
 - One subgraph per stage the journey uses, in stage order, titled with the
   stage name ("Trigger", "Orient", "Act", "Confirm", "Follow-up").
 - One node per happy-path step inside its stage, id the step’s short code
   (S1, S2 …), label on ONE line, its three parts joined by " · " (no line-break tags):
     "{step id} · {user action, short}"
     "{touchpoint id and name}" — or "Off-product: {act}"; a reused
       touchpoint adds "(F-…)"
     "Emotion {n} {word}"
 - Solid arrows between consecutive steps, labelled with the system
   response in at most five words.
 - One node per alternate or error path, outside the stages, id its short
   code (A1, E1 …), label "{path id} · {condition, short} → {landing
   touchpoint, or To be decided (UQ-…)}"; a dashed arrow from the step it
   branches from (-.->), labelled alternate for an alternate path and error for an error path.
 - A dashed node for a journey of another feature this one starts from or
   hands off to, labelled "{journey id} ({feature})".
 - classDef lines, always these four, then class assignments:
     classDef mot stroke-width:3px
     classDef alt stroke-dasharray:5 5
     classDef err stroke:#b3261e,color:#b3261e
     classDef ext stroke-dasharray:2 4
   mot on the moment-of-truth step; alt on alternate paths; err on error
   paths; ext on other features’ journeys and on off-product steps.
 Node labels hold no colon, no quotation mark and no square bracket.}
```

***FIGURE {n+1}a** · {Journey title}: flow, with its alternate and error paths*

```mermaid
journey
  title {Journey title}
  section {Stage}
    {User action, short}: {emotion 1–5}: {Persona role}
{One task per happy-path step, grouped into its stage sections, in step
order.}
```

***FIGURE {n+1}b** · {Journey title}: emotion by step*

| Step | Stage | User action | System response | Touchpoint | Requirements | Emotion | Pain point or opportunity |
| --- | --- | --- | --- | --- | --- | --- | --- |
{One row per happy-path step. **Touchpoint**: "`SCR-…` Name", "`MSG-…`
Name", else "Off-product: {act}", and a reused touchpoint adds " · F-01.1".
**Requirements**: FR ids, then " · " and the feature id and the AC ids the
step realises (AC ids only when the feature’s criteria were supplied; from
Jira they are not). **Emotion**: "{n} {word}". A score below 3 names its pain
point; otherwise give the design opportunity. Unknown content reads "To be
set (`UQ-…`)".}

#### Alternate and error paths

| Path | From | Condition | Handling | Touchpoint | Requirements |
| --- | --- | --- | --- | --- | --- |
{One row per path, alternates before errors. Consider: no network, not
signed in, no permission, no data yet, consent declined, action already
taken, the action failing. Write a path only for a condition THIS feature’s
requirements or acceptance criteria handle; a condition another feature
handles is named once in Section 1’s "Not attempted here", not drawn.
Handling no source defines reads "To be decided (`UQ-…`)". Touchpoint:
where the path lands, then any touchpoint it passes through after, joined
by " → ". Omit the table only when no path applies, and then say why in one
line.}

> **MOMENT OF TRUTH**
>
> {1–2 sentences: the step (by id) where this persona decides the feature
> is worth trusting, and what the screen must do there.}

---

## 5. Screen and Message Inventory

*Every screen and message this feature adds, and those it reuses: the closed list its wireframes draw* · Keys: `SCR`, `MSG`

### 5.1 Screens defined here

| Screen | Channels | Personas | Purpose | Data shown | Actions | States | Used by | Requirements | Release |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
{One row per screen this feature defines, in the order its journeys first
reach them. **Data shown**: named fields from FR statements, Usability
conditions and acceptance criteria only; unknown → "To be set (`UQ-…`)".
**Actions**: verbs the steps need. **States**: only those a step or path
reaches (default, loading, empty, error, success, offline,
no-permission). **Used by**: this feature’s step and path ids.
**Requirements**: FR ids, and AC ids when the criteria were supplied. **Release**: the later of the FRs’ MVP
flags and the channel’s own release: **MVP** or **Phase n**. "None." when
the feature defines no screen.}

### 5.2 Messages defined here

| Message | Channel | Recipients | Trigger | Must include | Used by | Requirements |
| --- | --- | --- | --- | --- | --- | --- |
{One row per message this feature defines. **Must include**: the FR’s
Usability boundary condition content, verbatim in meaning. Channel unknown →
"To be decided (`UQ-…`)". "None." when the feature defines no message.}

### 5.3 Reused from earlier features

| Touchpoint | Defined in | Used by here | Note |
| --- | --- | --- | --- |
{One row per screen or message an earlier feature defines that this
feature’s steps or paths use. **Note**: "Used as defined", or the need it
does not meet, carried as a UX Lead open item asking the defining feature
to extend it — never a change made here. "None." when nothing is reused.}

> **{CALLOUT TITLE, e.g. TWO SCREENS CANNOT BE DRAWN YET}**
>
> {1–3 sentences: how many of the screens defined here are blocked for
> wireframes and by which open items, or that all can be drawn.}

---

## 6. Requirements and Acceptance Coverage

*How this feature’s requirements and acceptance criteria reach a user, or why they do not*

### 6.1 Requirements

| Requirement | Title | Coverage | Where | Note |
| --- | --- | --- | --- | --- |
{One row per FR this feature implements, in FR order. **Coverage**:
**Covered**, **Cross-cutting**, **No UI** or **Unresolved**. **Where**:
journey and step ids, plus touchpoints, and "—" for No UI. **Note**: for No
UI, the reason (background processing, retention, encryption, model
logic, external report); for Unresolved, the open item.}

### 6.2 Acceptance criteria

| Criterion | Statement | Coverage | Where | Note |
| --- | --- | --- | --- | --- |
{One row per acceptance criterion of the feature, in id order, the
statement in one clause. Same coverage words and rules as 6.1. When the
feature’s criteria were not available (read from Jira without them),
write one line instead: "Acceptance criteria were not available for this
feature."}

> **COVERAGE**
>
> {One sentence with the counts for 6.1 and 6.2: n Covered, n
> Cross-cutting, n No UI, n Unresolved, of N.}

---

## 7. Risks, Assumptions and Open Items

*What could undermine this feature’s journeys, what they take for granted, and what remains to be decided* · Keys: `AS`, `UQ`

### Risks
| Key | Risk | Affects | How the journeys respond |
| --- | --- | --- | --- |
{One row per PRD or feature critical risk (RISK-, OR- ids, copied
verbatim) that changes what a user of THIS feature sees or does. Never
mint a risk. "None." when none applies.}

### Assumptions
| Key | Assumption | Affects |
| --- | --- | --- |
{AS-…-01 onward. "None." when there are none.}

### Open items
| Key | Question | Raised by | Owner | Resolved when | Blocks |
| --- | --- | --- | --- | --- | --- |
{UQ-…-01 onward, without gaps: wireframe blockers first, then approval,
then none. **Owner**: Product Owner, UX Lead, User Research, Compliance or
Solution Architect. **Resolved when**: a condition, never a date.
**Blocks**: **Wireframes** ({SCR and MSG ids defined here}) only when what
a screen shows or does is undecided, **Approval** for anything else,
including an undecided channel, or —. An open item an earlier feature already raises is cited by its id
in the cell that needs it, never restated here.}

---

## 8. Summary and Design Implications

*What these journeys settle, and what this feature’s wireframes, UI design, API and tests must do because of them*

#### Design implications
{Bold-led bullets, each restating a decision above: **Wireframes** (which
screens defined here can be drawn now, which are blocked, which reused
screens are not redrawn); **UI design** (channel and release; questions it
inherits); **API design** (the data the screens defined here show);
**Tests** (the error paths and the acceptance criteria they prove).}

#### What these journeys still must answer
{Bullets grouping this feature’s open items by theme, citing UQ keys.}

> **BOTTOM-LINE POSITION**
>
> {2 sentences: the step this feature’s value depends on, and the single
> gap most likely to change it.}

| Question | Journey answer |
| --- | --- |
{3–5 questions a UX or product reviewer would ask about this feature,
each answered in one or two sentences that cite ids.}

---

## Appendix A. Glossary and Abbreviations

*Terms and abbreviations used in this document*

| Term | Meaning |
| --- | --- |
{Every app name, product term and abbreviation this document uses, from
the PRD glossary or the source that names it; then the emotion scale (1
Frustrated · 2 Concerned · 3 Neutral · 4 Confident · 5 Relieved or
delighted). Alphabetical.}
