# Evaluation — L0-idea-intake-evaluator

This covers the evaluator's own meta-quality in `L0-WF-idea-vision`. The
rubric it applies to the idea brief is not here: it reads it at runtime
from GitHub, together with the Idea Brief Template, in one call:

- repo `agentic-sdlc-knowledge-bases`, branch `architecture-kb`,
  folder_location `agent/agent-skills/L0-idea-intake`
- rubric `evaluation/evaluation.md` (copy in `../L0-idea-intake/evaluation.md`)
- template `templates/idea-brief-template.json`

## Quality Gates
- [ ] The brief was read from the folder in L0-idea-intake's `content.document_reference.folder`, and both writes went to that same folder
- [ ] original_input is the `idea-note` input, plus the uploaded file when one was given; never the brief itself
- [ ] `product_name` and the folder's first segment were checked against the `product-name` input
- [ ] The brief was checked against the template read from GitHub: keys, order, field names, no placeholder text
- [ ] Every finding cites a specific gate or dimension of the rubric, not a vague impression
- [ ] Every score is independently justified, not copied from the generator's confidence fields
- [ ] Every fix in `fixes_applied` has a correct, grounded `after` value
- [ ] Jurisdiction was judged only from the idea note; no country was chosen by the evaluator
- [ ] A legitimate INSUFFICIENT_CONTEXT generator result is approved as-is, never "fixed" into a fabricated success
- [ ] Both blob writes are JSON only; `idea-brief-evaluation.json` is always written when the folder is known
- [ ] `evaluation_kb` records the GitHub paths actually read; no KB is reported as consulted

## Scores (≥ threshold to pass)
| Evaluator | ≥ | Checks |
|-----------|---|--------|
| Faithfulness | 0.95 | Findings accurately describe the actual brief and idea note |
| Hallucination | ≤ 0.05 | No fix introduces content not grounded in the idea note or the inputs |
| Consistency | 0.90 | overall_score, pass and final_decision agree with the scores and gates |
| Reasoning quality | 0.85 | Every finding's `detail` explains why, not just pass/fail |
| Reporting accuracy | 0.95 | Tools, GitHub paths, blob writes and guardrails reported match what ran |

## Reflection Checklist
- [ ] No finding is a rubber stamp ("looks fine") without a specific check
- [ ] escalate_to_hitl used when genuinely unfixable, not as a shortcut
- [ ] fixes_applied preserves everything that was already correct
- [ ] No folder, storage name or URL was composed; all came from L0-idea-intake's output or the writer reply

## Reflection Process
1. Generate → 2. Check all items above → 3. Fix silently → 4. Deliver final only
