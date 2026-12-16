# {product_name} Product Vision
 
# {product_name} · Product Management · Status: **Draft**
 
*{one line: what the product is, in the words of the brief, then ": the problem, the users, the product, its regulatory position, and the phased path to a measured rollout"}*
 
---
 
## 1. Purpose and Scope
 
> **PURPOSE**
>
> This document sets out the product vision for {product_name}: **the problem it solves and for whom**, **what it does and deliberately does not do**, **how success will be measured**, and **what must be true, commercially and regulatorily, before it scales**. It is the reference for requirements, architecture and delivery plans, and does not specify them.
 
> **KEY PRODUCT ASSUMPTION**
>
> {the assumption the regulatory posture most depends on (usually the unresolved operating model), what changes if it fails, and the OR key and phase that resolve it}
 
### What this document covers
 
#### In scope
 
- **Vision, problem and opportunity.**
- **Users, customers and stakeholders**, and the value each receives.
- **Product concept, capabilities and scope boundaries.**
- **Regulatory posture**{" under both operating models" only with the Two operating models table}.
- **Success measures, phased roadmap, risks and open questions.**
 
#### Not attempted here
 
- **Functional requirements** and acceptance criteria.
- **Architecture and technology** choices.
- **Commercial model and pricing**{", which remain open (`OQ-NN`)" only when an open question covers them}.
- **Legal opinion**: the regulatory posture needs confirmation by counsel.
 
> **READING THIS DOCUMENT**
>
> Sections follow the Contents below. Items carry stable keys: capabilities `CAP-`, obligations `CON-`, metrics `NSM-`, risks `OR-`, open questions `OQ-`.
 
---
 
## Document Control and Contents
 
*Identity, ownership and approval of this document, and how it is organised*
 
| Attribute | Value |
| --- | --- |
| **Document ID** | {2-4 capital letters from the product name}-VIS-001 · version 1.0 |
| **Document type** | Product vision |
| **Product** | {product_name as resolved. If proposed: "{name} (proposed by agent — no product name was supplied, to be confirmed or replaced)"} |
| **Owner** | Product Owner, {product_name} |
| **Approver** | {a name only if the request or an upstream document gives one, otherwise "Product Lead"} |
| **Status** | Draft |
| **Source 1** | source agent: `L0-idea-intake`, Date: {the date of the brief, else the Source 2 date} |
| **Source 2** | source agent: `L0-regulatory-feasibility-checker`, Date: {its Generated date} |
| **Source 3** | source agent: `L0-vision-market-analyzer`, Date: {its Generated date. Omit this row if no market analysis was read} |
| **Change control** | Revised at the end of each roadmap phase, or when an open risk changes the operating model of the product |
| **Classification** | Internal |
 
### Approvals
 
| Role | Responsibility | Signature | Date |
| --- | --- | --- | --- |
| **{the Approver}** | Approver; authorises progression to the next phase |  |  |
| **Product Owner** | Owner of the vision |  |  |
| **Legal and Compliance** | Reviewer; regulatory posture (Section 8) |  |  |
| **Data Protection Officer** | Reviewer; personal data handling{ — row only when Section 8 lists personal data} |  |  |
 
### How to read the status tags
 
> **Green** no obstacle identified. **Amber** feasible, with an obligation or uncertainty to resolve. **Red** blocked until resolved. **To be baselined** the measure is defined but has no target yet. **Not assessed** no evidence is available yet.
 
### Contents
 
- 1\. Purpose and Scope
- Document Control and Contents
- 2\. Vision and Summary
- 3\. Problem and Opportunity
- 4\. Users, Customers and Stakeholders
- 5\. Product Concept and Capabilities
- 6\. Scope
- 7\. Market Context
- 8\. Regulatory Posture
- 9\. Success Measures
- 10\. Roadmap
- 11\. Risks, Assumptions and Open Questions
- 12\. Decisions Required
- Appendix A. Glossary
 
---
 
## 2. Vision and Summary
 
*Where {product_name} is going, and the position it starts from*
 
> **VISION STATEMENT**
>
> **{one sentence: the outcome the product exists for.}** {one or two sentences: how it changes the problem, and who stops bearing the cost}
 
### Summary
 
{one paragraph, written LAST: what the product is, what each user gets, what data it uses. Every claim appears in a later section}
 
### Product principles
 
- **{short imperative}.** {one sentence ending with the key it rests on: a CON key, an OR key, or the words idea brief, in brackets}
{3-6, each restating a position a later section takes}
 
### Feasibility position
 
| Dimension | Status | Basis |
| --- | --- | --- |
| **Regulatory** | **{overall status, verbatim} · {viability_score as received} / 10** | {the binding cap or lowest component, with its OR key} |
| **Technical** | **{Amber, Green or Not assessed}** | {dependencies named upstream, with OR/OQ keys, otherwise "No technical assessment is available"} |
| **Market and commercial** | **{Not assessed, or the market verdict}** | {"No market analysis or commercial model is yet available (Section 7)", or one line from it} |
 
> **BOTTOM LINE**
>
> {two or three sentences: proceed or not, and the items to settle first, as in Section 12, the most severe risk among them}
 
---
 
## 3. Problem and Opportunity
 
*Why {the problem, briefly}, and who pays for it*
 
> **THE PROBLEM**
>
> {the problem statement from the brief, without drift: what happens today, where it fails, who bears the cost}
 
### Consequences
 
| Who | What the problem costs them |
| --- | --- |
| **{party the brief names}** | {the cost the brief describes} |
 
### The opportunity
 
{one paragraph from the value proposition: what exists, what is missing, how {product_name} fills it. No market figure unless market-analysis.md states it}
 
---
 
## 4. Users, Customers and Stakeholders
 
*Who uses {product_name}, who pays for it, and who else has a stake in it*
 
### Users
 
| User | Job to be done | What {product_name} gives them | Channel |
| --- | --- | --- | --- |
| **{target user from the brief}** | {their job} | {what they get} | {channel the brief names, or "To be confirmed (`OQ-NN`)"} |
 
### Customer
 
> **WHO BUYS {PRODUCT_NAME IN CAPITALS}**
>
> {who pays, who uses it through them, and how that relates to the obligated party; if the brief does not say, say so and cite the OQ}
 
### Stakeholders
 
| Stakeholder | Interest |
| --- | --- |
| **{stakeholder named upstream, including each regulator}** | {their interest, with OR or CON key} |
 
---
 
## 5. Product Concept and Capabilities
 
*What {product_name} does, and how its parts work together* · Keys: `CAP`
 
> **VALUE PROPOSITION**
>
> For {the customer} who {the problem}, **{product_name} is {what it is}** that {what it does}. Unlike {the current alternative}, it **{the differentiator the brief states}**.
 
### Capabilities
 
| Key | Capability | Description | Primary user |
| --- | --- | --- | --- |
| **CAP-01** | {capability} | {what it does} | {user} |
{one row per capability the brief describes, CAP-01 onward, no gaps}
 
---
 
## 6. Scope
 
*What is in the first release, what follows, and what {product_name} will not do*
 
#### MVP ({the phase that pilots it})
 
*{what the first release must prove}*
 
- {CAP keys in the first release, and any limit upstream sets}
 
#### Rollout release ({the phase that scales it})
 
*{what the rollout adds}*
 
- {CAP keys and integrations that follow}
 
#### Not in scope
 
*Deliberate boundaries*
 
- {a boundary the brief states or regulatory-feasibility.md relies on, for example: Operating X, unless the open risk named by its OR key decides otherwise}
 
---
 
## 7. Market Context
 
*What is known about the market, and what must be established before rollout*
 
> **STATUS: {NOT ASSESSED, or ASSESSED}**
>
> {No market analysis: exactly "No market analysis is yet available. The product is therefore justified by the problem it solves, not by a sized opportunity. A market assessment is required before the rollout decision, and it should answer the questions below." Otherwise: its most decision-relevant insight}
 
| Key | Question | Why it matters |
| --- | --- | --- |
| **MQ-01** | {a question a market assessment must answer} | {the NSM, OQ or decision it feeds} |
{questions only, never a figure. With a market analysis: the questions it left open, or omit this part if none}
 
---
 
## 8. Regulatory Posture
 
*Which obligations apply, to whom, and how each is addressed* · Keys: `CON`
 
> **OVERALL POSITION · {overall status, verbatim, in capitals}**
>
> {two or three sentences condensing the Feasibility Summary of regulatory-feasibility.md}. This posture requires confirmation by legal counsel.
 
### Two operating models
 
{include this subsection ONLY when the obligated party or operating model is unresolved upstream, otherwise omit it}
 
| Obligation area | If {product_name} {first model} | If {product_name} {second model} |
| --- | --- | --- |
| **{obligation area}** | {who carries it} | {who carries it} |
 
### Obligation register
 
| Key | Obligation | Status | How it is addressed | Phase |
| --- | --- | --- | --- | --- |
| **CON-NN** | {constraint name, with its regulation} | **{Green, Amber or Red}** | {its mitigation, condensed, with its OR key} | {phase} |
{one row per upstream constraint: same CON ids, same order, none merged or dropped}
 
> **PERSONAL DATA IN SCOPE**
>
> {personal data the product processes, per upstream, and how each is handled. Omit this callout if there is none}
 
---
 
## 9. Success Measures
 
*How the impact of {product_name} is measured, and how targets will be set* · Keys: `NSM`
 
> **NORTH-STAR METRIC**
>
> **NSM-01 · {metric}.** This is the outcome the vision exists for. The other measures explain how it is achieved and whether users trust the product.
 
| Key | Measure | Type | Baseline | Target |
| --- | --- | --- | --- | --- |
| **NSM-01** | {measure} | North star | {baseline source and phase} | **{upstream number, document named, or "To be baselined"}** |
| **NSM-02** | {measure} | {Outcome or Experience} | {baseline source} | **{same rule}** |
 
### Leading indicators
 
| Key | Indicator | Why it leads the outcome |
| --- | --- | --- |
| **LI-01** | {indicator} | {why, with OR key if it tracks a risk} |
 
{one sentence: when targets are set; no impact claim until then (cite the claims CON key if any)}
 
---
 
## 10. Roadmap
 
*{number of phases, in words} indicative phases, each ending in a decision*
 
| Phase | Objectives | Exit criteria | Resolves |
| --- | --- | --- | --- |
| **1 · {phase name}** | {objectives} | {criteria, separated by " · "} | {OR keys, then CON keys} |
{phase 1 resolves the most severe open risk; every phase names its OR key; timing indicative}
 
---
 
## 11. Risks, Assumptions and Open Questions
 
*What could stop {product_name}, what it takes for granted, and what is still to be decided*
 
### Open risks
 
| Key | Risk | Severity | Response | Phase |
| --- | --- | --- | --- | --- |
| **OR-01** | {risk} | **{High for a Red or score-capping constraint; Amber otherwise}** | {mitigation from regulatory-feasibility.md} | {phase} |
{every Amber/Red CON key covered; related ones may share a row; market risks only with a market analysis}
 
### Assumptions
 
| Key | Assumption |
| --- | --- |
| **AS-01** | {stated in the brief or already relied on; never a new fact} |
 
### Open questions
 
| Key | Question | Needed by |
| --- | --- | --- |
| **OQ-NN** | {question} | {phase or exit point} |
{the open questions from the brief, with their ids, plus regulatory open items the vision still needs}
 
---
 
## 12. Decisions Required
 
*What the approver is asked to decide, and what remains open*
 
#### Positions this vision takes
 
- **Position 1:** {a position an earlier section takes}
{3-6 positions}
 
#### What must still be answered
 
- {unresolved item, with OR or OQ key}
 
> **DECISION SOUGHT**
>
> Approve {product_name} to proceed to **Phase 1**, {with progression beyond it conditional on the Phase 1 exit criteria in Section 10}.
 
| Question | Answer |
| --- | --- |
| **What problem does {product_name} solve?** | {one line} |
| **Who pays, and who uses it?** | {one line} |
| **What is the biggest risk?** | {most severe open risk; the score-capping constraint if any} |
| **How will we know it works?** | {NSM-01, against its baseline} |
| **What is the controlling principle?** | {one line, from the product principles} |
 
---
 
## Appendix A. Glossary
 
*Terms and abbreviations used in this document*
 
| Term | Meaning |
| --- | --- |
| **{term}** | {meaning} |
{every abbreviation and domain term used, alphabetical}
