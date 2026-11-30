# Email notification on edits to already-published articles — decision record

Date opened: 2026-11-29
Owner: Website Owner
Status: **CLOSED — NO_CHANGE_REQUIRED**
Implementation status: **NO IMPLEMENTATION REQUIRED / NO CODE CHANGES**
Priority: Non-blocking operational policy follow-up

## Observed behavior

The existing published-post push detector processes newly added published-post files. Editing an already-published article does not trigger that automatic notification path.

Evidence from 2026-11-29:
- Psalm 77 article correction was an edit to an existing post.
- Automatic push workflow run `46265199704` completed successfully but reported no changed published posts; no email was sent by that automatic run.
- After the Owner explicitly authorized this exact article's notification, manual check-only run `46266342625` found no prior send, and manual send run `46267118084` succeeded for 1 post / 2 recipients / 2 successes / 0 failures.
- Post-send check-only run `46267153900` detected the existing sent record and prevented a duplicate send.
- The earlier unauthorized cancellation incident, run `46238688691`, remains permanently recorded in the publication-remediation chronology.

## Owner decision — 2026-11-30

The Owner explicitly decided to retain the current policy: **`NO_CHANGE_REQUIRED`**.

- Editing an already-published article does not automatically send an email notification.
- Important edits may be notified only when the Owner separately authorizes the specific send.
- Notifications for newly published articles remain unchanged under the existing workflow.
- No notification workflow, script, recipient list, D1 rule, duplicate guard, or notification content is to be changed for this decision.

This is an explicit policy decision, not an inferred default.

## Hard boundaries

- No workflow trigger, script, recipient list, D1 rule, duplicate guard, or notification content is changed by this task.
- No test expectation is weakened and no automatic/manual path is bypassed.
- No email is sent as part of this decision record.
- Any implementation requires a later exact Owner decision and a separately bounded task with tests and independent verification where appropriate.
- Existing new-article notification behavior remains unchanged.

## Closure

Closed on 2026-11-30 as **`NO_CHANGE_REQUIRED`** after the explicit Owner decision above. The existing notification behavior is retained without implementation changes. New-article notification behavior is unchanged; notifications for important edits remain subject to separate, exact Owner authorization. No email was sent as part of this decision record.
