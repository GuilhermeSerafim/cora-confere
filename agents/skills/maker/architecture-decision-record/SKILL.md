---
name: architecture-decision-record
description: Create, review, or supersede an Architecture Decision Record (ADR). Use when someone wants to document why a team chose a technical approach, turn a design discussion into a decision record, or record a change to an earlier architectural choice.
---

# Architecture Decision Record

Write for the engineer or stakeholder who will later ask “Given what we knew then, why did this choice make sense?”

## Establish the decision

Identify the choice, its scope, and its status from the supplied discussion and relevant project records. Code can establish what runs today. Attribute the reasons for that design and the team's acceptance only where the evidence supports them. If the team is still choosing, identify the proposed direction or the open question. Ask for a missing fact only if it materially changes the record and the available evidence cannot resolve it.

## Draft the record

Follow the project's language and ADR conventions. In their absence, use the user's language and this compact Markdown outline. Aim for one page per decision.

    # [Choice in a short, active phrase]
    Status: [Proposed | Accepted | Superseded]

    ## Decision
    [What will change, for whom, and where it applies.]

    ## Context and rationale
    [What prompted the choice? Which constraint tipped the balance?]

    ## Consequences
    [What becomes easier, what gets harder, and who bears the cost?]

In the rationale, compare the serious alternatives the team actually considered. Give the benefit and drawback that mattered for each. Keep a recommendation from the writer identifiable as a recommendation. When a choice rests on an uncertain assumption, name the evidence or change that would justify revisiting it. Summarize relevant stakeholder advice if available and link to detailed discussions or measurements.

For example, “Use a nightly export for billing reconciliation” tells the reader more than “Billing integration.” If finance closes the books daily and accepts next-day corrections, that deadline explains why a batch process fits. It also makes same-day corrections an explicit reason to revisit the choice.

## Place and maintain the record

For a requested repository edit, inspect the existing ADR directory, numbering, and index first. Update a matching proposal in place. Give each new record the next unused number above the highest existing one and a filename that names the choice. If starting a log for one codebase, use `doc/adr/0001-<choice>.md`. For a decision spanning repositories, use the team's shared log if one exists. Deliver the Markdown in the conversation when the user asks for a draft or the shared destination is unknown.

When replacing an accepted decision, write a successor that links back and explains what changed. While the successor is proposed, the earlier record stays active. Once acceptance is established, mark the earlier record superseded and link it forward, preserving its original reasoning. Check that both links resolve and the status of each record reflects the decision currently in force.

## Review an existing ADR

For a review request, return specific findings and suggested edits. Check whether a future reader can identify the choice immediately, trace its decisive trade-off to the evidence, and tell whether it still governs the system. Flag ambiguous scope, unsupported claims of agreement, and consequences that could change the decision. Direct substantive changes to accepted decisions through a successor.

Source: [Architecture Decision Record, Martin Fowler](https://martinfowler.com/bliki/ArchitectureDecisionRecord.html)
