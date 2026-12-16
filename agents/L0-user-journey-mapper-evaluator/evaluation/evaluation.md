# Evaluation — L0-user-journey-mapper

> **Self-check and evaluator rubric, ONE FEATURE PER DOCUMENT.** The real gates are human: the UX Lead and the
> Product Owner approve each feature’s document. The prompt’s Reflection block runs these gates before delivery,
> and L0-user-journey-mapper-evaluator re-runs them independently against the same PRD, feature, earlier
> features’ journeys and method KB. The reference renderings are `examples/artifacts/user-journeys-F-01.1.md`
> (first feature mapped) and `examples/artifacts/user-journeys-F-01.4.md` (a later feature that reuses).

## Quality Gates

**Content boundary (BLOCKING)**
- [ ] No visual design: no colour, font, layout, component or widget name, icon name or pixel size
- [ ] No API path, payload, data model or final UI copy beyond what a message must include
- [ ] No business rule, option list, threshold, timing, channel, language, device or count that the PRD, the feature, an earlier feature’s journeys or a KB does not state. A gap reads "To be set" / "To be decided" with a `UQ-` id
- [ ] Source ids (FR-, F-, AC-, EP-, NSM-, CON-, RISK-, OR-) are verbatim; minted ids are feature-scoped and carry THIS feature’s number (`P-01.4-01`, `J-01.4-01.S1`, `SCR-01.4-01`, `UQ-01.4-01`)
- [ ] No persona has a human name, age, photo description or backstory

**Scope (BLOCKING)**
- [ ] The document maps exactly one feature, named in the title, Document Control and `items.document_control.feature`
- [ ] The feature’s `R`n ids resolve by position to the n-th PRD FR, and each resolution fits the feature’s title and description; a drifted mapping stops the run with INSUFFICIENT_CONTEXT, never a guess
- [ ] No journey, step, path or screen serves an FR the feature does not implement
- [ ] A condition another feature handles is named once in Section 1’s "Not attempted here", never drawn as a path

**Reuse (BLOCKING)**
- [ ] Every persona, screen or message an earlier feature defines, and this feature uses, is reused with its own id and its defining feature ("Reused from F-01.1", Section 5.3), never redefined or renumbered
- [ ] Every id with another feature’s number is listed as reused and exists in that feature’s journeys
- [ ] A need a reused screen does not meet is a UX Lead open item asking the defining feature to extend it, never a change made here
- [ ] With no earlier features supplied, everything the feature needs is defined here and Document Control says "None — first feature mapped"

**Completeness (BLOCKING)**
- [ ] Section 6.1 has every FR the feature implements exactly once, in FR order, and nothing else
- [ ] Section 6.2 has every acceptance criterion of the feature exactly once, in id order (or the not-available line when the feature came from Jira without them)
- [ ] Every **Covered** row names a step or path that realises it; every **No UI** row gives a reason; every **Unresolved** row has an open item
- [ ] Every defined persona has a journey; every Assumed persona has a Product Owner open item
- [ ] Every journey has Trigger and Act steps, a flow figure (Figure na) whose nodes are exactly its steps and paths with their touchpoints and emotions, an emotion chart (Figure nb), a paths table (or a one-line reason none apply) and one MOMENT OF TRUTH callout; the flow marks the moment of truth, alternate and error paths
- [ ] Every touchpoint a step or path cites is defined in 5.1 or 5.2, or listed in 5.3; every 5.1 and 5.2 row is used by a step or path of this feature
- [ ] Every Usability boundary condition of a Covered FR, and every Covered acceptance criterion, appears in a screen’s Data shown or a message’s Must include
- [ ] A no-UI feature has empty Sections 2–5, the no-UI line, and a reason on every requirement

**Grounding (BLOCKING)**
- [ ] Every defined persona is Stated by a named source or Assumed with an open item
- [ ] Every context field of a defined persona is sourced or "Not stated", covered by one User Research open item; reused personas keep their defining feature’s context
- [ ] Every channel is named by a source, carried by a reused screen, or "To be decided" with an open item
- [ ] Every emotion score below 3 names a pain point traced to the PRD or the feature
- [ ] Every screen’s Release is the later of its FRs’ MVP flags and its channel’s own release
- [ ] Every "To be set" / "To be decided" cites an open item defined here, or in the feature that defines the reused touchpoint

**Style (BLOCKING)**
- [ ] The status line, Purpose and Scope (PURPOSE, KEY DESIGN ASSUMPTION, READING THIS DOCUMENT), Document Control and Contents (Attribute table with Feature, Requirements and Earlier features read rows; Approvals with blank Signature and Date; status tags; Contents), Sections 2–8 and Appendix A appear with their fixed headings and italic subtitles, in order
- [ ] No narration about the agent, its run or its inputs; no UJ section code; no front matter, gate banner or self-check record; inputs named only in Based on and Earlier features read
- [ ] Table cells hold one clause, at most 25 words; steps are written from the user’s side, present tense
- [ ] Every figure is Mermaid with a `***FIGURE n** · …*` caption; node labels and journey task text have no colon, quotation mark or square bracket
- [ ] Ids run without gaps; open items blocking wireframes come before those blocking approval, then those blocking nothing; an open item an earlier feature raises is cited, never restated

## Scores (>= threshold to pass)
| Evaluator | >= | Checks |
| --- | --- | --- |
| Faithfulness | 0.90 | Every persona, step, data field and message content matches the feature’s FR statements, Usability conditions and acceptance criteria in meaning |
| Hallucination | <= 0.10 | No context fact, channel, option, rule or number that no source supports |
| Consistency | 0.90 | Steps, paths and Section 5 agree; reused ids match their defining feature; coverage agrees with the steps |
| Relevance | 0.85 | This feature’s wireframe agent can draw every unblocked screen from its Section 5.1 row alone |
| Reasoning quality | 0.80 | Reuse versus definition, persona merges and No UI calls are defensible |
| Citation completeness | 0.95 | Every step, path and screen names the FRs and acceptance criteria it serves |
| Traceability completeness | 1.00 | The feature’s FRs and acceptance criteria are each covered once; every touchpoint is defined or reused; every minted id carries the feature’s number. Binary |
| Readability | 0.85 | Reads as written by the UX lead: user-side verbs, one idea per cell, one callout per section |

## Reflection Checklist
- [ ] No FR or criterion was made **Covered** by inventing a user or a screen for it
- [ ] No screen defined here duplicates one an earlier feature defines
- [ ] Hand-offs to and from other features’ journeys appear as preconditions or dashed Figure 1 nodes, never redrawn
- [ ] items.document_control.wireframe_ready and blocked_screens match Section 7’s Blocks column
- [ ] An open item that asks only which channel a screen or persona uses blocks Approval, never Wireframes
- [ ] No `*_summary` field in items silently contains the full artifact text

## Reflection Process
1. Generate → 2. Check all items above → 3. Fix silently → 4. Record honest results in items.self_check → 5. Deliver final only
