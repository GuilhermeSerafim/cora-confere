---
name: spec-anchored
description: Maintain a living product specification (SDD ancorado). Use when turning a product decision into a traceable requirement, changing a rule whose exceptions must survive, or auditing whether a spec, implementation, tests and architectural decisions still agree. Also applies to requests like “ancore esse requisito” and “o que foi validado?”. Leave standalone implementation plans, visual edits and code generation from schemas to their own workflows.
---

# Spec-anchored development

Help the next person find the current rule, why it exists, and what evidence would show that the product honors it. Match the project's language and preserve labels people actually see in the product.

## Locate the rule

Read the relevant part of the existing spec and its linked decision, scenario or test. Search by both requirement ID and user-facing behavior. Keep the established location and identifiers so earlier discussions still resolve. If there is no spec and the user wants a durable record, create a small Markdown section in the project's usual docs location. An audit or what-if request can stay entirely in the response.

Establish whose decision it is and where it came from. A user's interview, a product owner's choice and a suggestion from the agent carry different weight. Link a stable source when available. If the only source is the current exchange, attribute the decision to the speaker in plain language. Give a missing source or disputed rule an explicit open status.

## Write the smallest useful change

1. **Record the behavior.** Name the actor, triggering event and observable outcome. For a revision, identify what changes and preserve still-applicable exceptions. Examine existing records or in-flight work if old and new rules can overlap. When a material decision is missing, record the exact question and proceed with the settled part.
2. **Write the acceptance scenario.** Give a concrete starting state, action and expected result. Add a boundary example when two plausible interpretations lead to different outcomes. A useful scenario lets another person tell the difference without reading the implementation.
3. **Follow the rule into the product.** Inspect the relevant entry points, data rules, user-facing messages and tests. Record only affected paths. When implementation is in scope, update the behavior and verify the affected scenario using the project's normal workflow. When writing a spec or handing off to a plan, link the intended check and mark it pending.
4. **Record an architectural decision when it carries a lasting tradeoff.** Examples include which system owns a fact, how concurrent writers coordinate, or where a trust boundary sits. Prefer the existing ADR or reference. For a new decision, record its status, context, credible alternatives, choice, consequences and a link to the requirement. If an accepted choice is replaced, preserve the old record and cross-link the successor. A parameter adjustment within the existing design usually fits in the requirement alone.
5. **Close the evidence trail.** Link to the relevant test by file and case, an observed run by revision and result, or a dated field observation. Distinguish intended behavior, implementation inspected, behavior verified under test and outcomes observed with users. If the source, code and test disagree, show the discrepancy and the smallest correction consistent with the latest authorized decision.

For a single rule a short paragraph and its scenario may be enough. For multiple rules, reuse or extend the project's existing traceability table. A compact fallback follows.

| Rule and status | Source or decision | Observable acceptance | Evidence or open check |
|---|---|---|---|
| Existing ID and current behavior | Who decided and where | Concrete example | Test, actual result or specific gap |

For a measurement request, define the scope and denominator before counting. Traceability counts rules with a source and acceptance scenario. Verification counts rules whose claimed behavior is backed by a relevant check at the stated revision. Report partial coverage explicitly. Time saved or adoption requires field observations and a meaningful comparison.

## Example of a rule that changes

A team confirms an invitation was sent on Monday at 14:00. The participant requests entry on Tuesday at 13:50. The operator reviews it at 15:00. Under a 24-hour rule the participant acted in time. The panel marks the invitation **A conferir** at the deadline and holds the reservation for the operator. The participant's request time and the operator's review time answer different questions.

If the owner approves 48 hours for **new invitations**, change the duration in the same requirement. Trace the message, deadline calculation and review-state tests. Add a case for an invitation already sent under the old rule. Mark the new scenario verified only after observing supporting evidence. The example illustrates how to preserve a rule across a change. Use the actual project's evidence and vocabulary for each assignment.

## Method references

- [IBM on spec-anchored development](https://www.ibm.com/think/topics/spec-driven-development)
- [Martin Fowler on architecture decision records](https://martinfowler.com/bliki/ArchitectureDecisionRecord.html)
