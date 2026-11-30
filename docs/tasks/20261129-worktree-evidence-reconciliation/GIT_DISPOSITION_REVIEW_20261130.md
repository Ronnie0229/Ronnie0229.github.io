# Website canonical Git disposition review — 2026-11-30

## 1. Scope and baseline

- Exact root: `/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目`
- Branch: `main`
- HEAD at review: `c17b09d1bd31edec61287dde33e7bd0f4053786a`
- Tracking state at open: `main...origin/main` (in sync)
- No Git write operation was performed. No files were staged or committed.

At initial review, the workspace showed 3 modified tracked files and 60 untracked files; this report itself adds one untracked report file, so the final review shows 61 untracked files. This report defines only bounded archive candidates; it does not authorize a blanket add/commit of all dirty paths. `git diff --check` returned no whitespace errors.

## 2. Exact archive payload candidate — 44 files

**SHA-256 recheck: 44/44 MATCH**

The exact path allowlist is the 44-entry manifest:

`docs/tasks/20261129-worktree-evidence-reconciliation/ARCHIVE_SHA256_MANIFEST.txt`

A fresh `shasum -a 256 -c` run in this review returned 44 `OK` results and zero mismatches.

The 44 paths comprise:
- 25 historical Share package artifacts from the two separately retained attempts `20261129-share-95-good-deeds` and `20261129-share-95-good-deeds-r2`;
- 7 historical task/audit documents (3 alias-fix artifacts and 4 earlier Owner Gate artifacts);
- 12 provenance source snapshots (6 earlier Owner Gate snapshots and 6 later Consumer integration snapshots).

The two Share package directories are historical attempt evidence, not replacements for the final production package. Their retention must not be interpreted as permission to re-import or re-publish either attempt.

**Exact payload rule:** the manifest's 44 paths only. No directory wildcard, no additional task files, no Website post/processed/raw content, and no production configuration.

Suggested commit grouping:
- Archive payload: exactly those 44 manifest paths.
- Companion archive-control evidence (separate companion group): `ARCHIVE_SHA256_MANIFEST.txt`, `RESULT.md`, and `RETIREMENT_APPROVAL.md` in this same task directory.
- Current status/index updates are a separate documentation group, not part of the 44 payload paths.

## 3. Retirement truth and chronology

- Three absorbed Website source worktrees were actually retired 3/3 after separate Owner authorization.
- Post-check confirmed all three exact source directories ABSENT; all three source branch refs remain.
- Read-only retirement evidence: `docs/tasks/20261129-worktree-evidence-reconciliation/RETIREMENT_APPROVAL.md`.
- The older `RESULT.md` states `NO_WORKTREE_RETIRED` as a correct point-in-time result of the archive-reconciliation step. The later retirement record supersedes that state for current truth; neither document should be rewritten to erase its chronology.
- `STATUS.md` and `docs/tasks/current.md` now explicitly distinguish the archive-time snapshot from the later retirement execution.

## 4. Separate candidates and hold list

Not part of the 44-file archive payload:
- `STATUS.md` and `docs/tasks/current.md`: current-state documentation updates; separate documentation commit candidate.
- `tasks/current/20261115-unified-share-sermon-publication-governance/TASK_INDEX.md` and `tasks/current/20261115-unified-share-sermon-publication-governance/CLOSURE_ADDENDUM_20261129.md`: separate Stage F / Master closure documentation; review as their own group.
- `docs/tasks/20261129-email-notification-edit-boundary/DECISION_REQUIRED.md`: at the time of this Git disposition review, the policy decision was still pending. The Owner subsequently closed it on 2026-11-30 as `NO_CHANGE_REQUIRED`; see the decision record. No implementation was authorized or made.
- Other unmanifested task/provenance files: HOLD until individually attributed and reviewed. Do not add them by parent directory.

## 5. Disposition

- 44-file archive payload: **READY AS AN EXACT COMMIT CANDIDATE**, subject to a later explicit COMMIT authorization and exact path staging.
- Companion control evidence and current-state documents: separate commit groups; do not silently expand the 44-file payload.
- Unmanifested task artifacts and pending email-policy work: HOLD.
- No commit, push, merge, deployment, publication, notification, or NAS action was performed during the initial disposition review.

## 6. Subsequent archive payload checkpoint — 2026-11-30

- The exact 44-file archive payload was subsequently committed as `1f7e5669ebdd36fd9dd8b4a459de7da33e14e3e0` (`chore: archive absorbed Website worktree evidence`). `git show --stat --oneline --summary HEAD` confirms exactly 44 files changed and 8,206 insertions.
- Current `HEAD` and `origin/main` both resolve to `1f7e5669ebdd36fd9dd8b4a459de7da33e14e3e0`; remote-tracking state is synchronized (`0/0`). This records the observed repository state and does not claim that a push was performed in this follow-up.
- The 44-file SHA-256 manifest was rechecked again: 44/44 `OK`, zero mismatches.
- Companion archive-control evidence remains a separate uncommitted group: `ARCHIVE_SHA256_MANIFEST.txt`, `GIT_DISPOSITION_REVIEW_20261130.md`, `RESULT.md`, and `RETIREMENT_APPROVAL.md`. The other Website dirty documentation paths remain outside this archive group and are not included by directory wildcard.
- No staging, commit, push, merge, deployment, publication, notification, or NAS action was performed for the companion evidence group in this follow-up.
