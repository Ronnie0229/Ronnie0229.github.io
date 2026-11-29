# Website Consumer v1.3 Owner Gate Integration

Date: 2026-11-29
Owner: Website Project Owner
Executor: MASTER_CONTROL
Status: CLOSED — canonical integration independently audited PASS_WITH_FINDINGS (A01–A10: 10 PASS / 0 FAIL / 0 BLOCKED; 20/20 SHA MATCH). Initial audit FAIL (A04), A04 remediation, and R1 PASS_WITH_FINDINGS chronology are preserved in their original reports. The separately authorized Share article release is tracked by the Sermon task `20261129-share-95-good-deeds`.

## Authority and target

- Exact repository: `/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目`
- Canonical baseline: `e33c356c931d154f07fcf70174eb8fafb88b0294` (`main` = `origin/main` at task start)
- Construction worktree: `/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目-v13-owner-gate-consumer-integration-20261129`
- Branch: `task/website-v13-owner-gate-consumer-integration-20261129`
- The earlier worktree `个人网页项目-v13-owner-gate-consumer-20261127` is stale and dirty. It is evidence/source material only and must not be cleaned, reset, rebased, committed, or retired as part of this task.

## Goal

Integrate and requalify Website's v1.3 Owner Gate Consumer implementation against the current Website canonical baseline and the newly accepted Sermon v1.3 canonical contract. Establish that Website validates receipt structure and exact package/evidence identities without re-deciding Sermon-owned business judgments.

## Bounded implementation scope

- Reconcile the prior Website Consumer implementation (previously 36/36 implementer tests and R1 independent re-audit 7/7 PASS) onto the current `e33c356` baseline.
- Align Website v1.3 schema, validator and consumer with Sermon Owner Gate contract, including the exact applicable gate matrix, source_language binding, package payload digest, candidate/prepublish SHA bindings, paired package identity, strict integer semantics (bool rejected), and fail-closed controlled import behavior.
- Preserve historical v1.0/v1.1/v1.2 and pre-existing v1.3 read-only compatibility as defined by current Website authority. Historical packages must not be silently migrated or rewritten.
- Preserve profile-specific rendered-structure gates, Share/Sermon distinction, import safety, archive/profile semantics and existing Stage F package-bound route.
- Add/update focused regression tests and consumer contract documentation.
- Update task evidence and status documents in this construction worktree only.

## Cross-project authority

Sermon canonical is read-only reference for the Owner Gate producer contract. Website must validate receipts and bindings only. Website must not reimplement or re-adjudicate Intake Move, Project Bible, Source Coverage, Translation Fidelity, or any Sermon Owner decision. Do not modify Sermon files.

## Allowed

- Local file edits within this construction worktree and this task's bounded write-set.
- Local test, syntax, schema parse, static validation and Astro build commands.
- Read-only inspection of Sermon canonical contract/evidence.
- Create/update this task's implementation/test/audit handoff documentation.

## Forbidden

- Do not modify Website canonical `main` directly.
- Do not modify Sermon canonical or any other project.
- Do not process/import any real article or inspect/move the Share inbox article the Owner explicitly excluded.
- Do not access or mutate NAS, archive, raw/processed production content, registries or production runtime.
- Do not commit, push, merge, rebase, deploy, trigger notifications/email, or run production publish mode.
- Do not enable new production defaults/routes beyond the already authorized v1.3 capability contract; this task is consumer implementation qualification only.

## Required verification

1. Re-run focused Website v1.3 validator/consumer tests, including all prior 36 cases plus new cross-contract cases discovered against Sermon canonical.
2. Run full Website Python suite and relevant Node/Tag/Knowledge checks where applicable.
3. Run Python compile checks, JSON parse and schema validation available in the environment; report any missing optional validator package without overstating validation.
4. Run `npm run build` and `git diff --check`.
5. Inspect changed files and confirm no production content, archive, registry, workflow dispatch or unrelated state was changed.
6. Prepare a fixed-denominator independent read-only audit request and freeze exact file SHA-256 manifest. Stop at independent audit authority breakpoint.

## Acceptance boundary

PASS means Website Consumer implementation is reconciled and independently reviewed on the current isolated baseline. It does not itself authorize commit/push/deploy, real article import, notification, NAS/archive, or publication. After independent audit acceptance, MASTER_CONTROL must return to Owner for any further authority not already explicitly granted.
