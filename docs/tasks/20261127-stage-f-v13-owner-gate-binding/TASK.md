# Stage F v1.3 Owner Gate Binding — Website Consumer

Status: MASTER_ACCEPTED_R1_INDEPENDENT_REAUDIT_PASS_7_OF_7. Website Owner Gate Consumer implementation remains isolated and unintegrated.  
Owner: Ronnie. Implementer: MASTER_CONTROL. Independent audit: PASS 7/7.

## Goal

The Website v1.3 schema, validator, and consumer must enforce the bounded Owner gate receipts produced by the Sermon project before any controlled import.

## Scope

- Extend the closed-world v1.3 schema with the Owner gate attestation structure and applicability conditions.
- Validate subject/package digest and candidate/prepublish/source/paired-package identity consistency.
- Require marker and valid receipts in plan, dry-run, and publish consumer modes.
- Preserve historical v1.3 packages unchanged for standalone read-only validation; block them from controlled import.
- Add tests and consumer contract documentation.

## Boundaries

- Website validates receipt structure and identities only.
- Sermon remains authority for Intake Move, Project Bible, Source Coverage, and translation fidelity business judgments.
- No historical package migration.
- No Website import, commit, push, deploy, notification, or publication.

## Worktree

- Root: `/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目-v13-owner-gate-consumer-20261127`
- Branch: `task/website-v13-owner-gate-consumer-20261127`
- Base HEAD: `88007f5`.
