# Website Consumer v1.3 — A04 Remediation Independent Re-Audit Request R1

Date: 2026-11-29
Role: INDEPENDENT_AUDITOR only; not MASTER_CONTROL
Lifecycle: ONE_READ_ONLY_REAUDIT
Target report: `docs/tasks/20261129-website-v13-owner-gate-consumer-integration/INDEPENDENT_REAUDIT_REPORT_R1.md`

## 1. Exact target

- Workspace: `/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目-v13-owner-gate-consumer-integration-20261129`
- Branch: `task/website-v13-owner-gate-consumer-integration-20261129`
- Expected base HEAD: `e33c356c931d154f07fcf70174eb8fafb88b0294`
- Current worktree is intentionally dirty; do not stage or change any file.
- First run `open_current_workspace`; if root differs, immediately open the exact target above and confirm it.
- Sermon canonical `/Volumes/DevSSD/RonnieWork/RonnieCross/讲道整理` is read-only reference only.
- Website canonical main and stale prior construction worktree must not be modified.

## 2. Purpose

Independently determine whether the single initial blocking finding A04 is actually closed by the bounded Schema change, while preserving historical unbound v1.3 compatibility and all prior audit chronology.

Initial audit remains **FAIL — 12 PASS / 1 FAIL / 0 BLOCKED**. Do not edit or replace:
- `INDEPENDENT_AUDIT_REPORT.md`
- Initial report SHA-256: `ca8d841371a7fff6230f041a18d30e202da88b0297b0ff625c534240b9a85ef1`

## 3. Fixed denominator A01–A08

Do not add, remove, merge or substitute checks. Report PASS / FAIL / BLOCKED with exact evidence.

- **A01 — Exact workspace and Git identity.** Confirm Root, branch, HEAD, worktree identity, expected bounded dirty set and no staged changes.
- **A02 — Frozen remediation correspondence.** Recompute every SHA-256 in §4; confirm the original audit report remains unchanged.
- **A03 — Schema condition correctness.** Inspect the new conditional rule. It must apply only when `metadata.owner_gate_binding_version=1.0` and `translation_status=translated`, and must restrict top-level `fidelity_status` to `independently_verified` or `pass_by_max_audit_policy`.
- **A04 — Original counterexample closure.** Independently reconstruct a translated Owner-Gate-bound v1.3 package with marker 1.0, a valid Translation Fidelity receipt status `independently_verified`, then mutate only top-level `fidelity_status` to `authorized_exception`. Website schema must reject it. Do not rely solely on runtime receipt-equality rejection.
- **A05 — Historical compatibility preservation.** Confirm an unbound historical v1.3 package with `translation_status=translated` and top-level `fidelity_status=authorized_exception` remains schema-inspectable. Confirm the new condition does not affect v1.2 or earlier paths.
- **A06 — Regression and existing consumer behavior.** Run the 40 focused Website v1.3 validator/consumer tests and 12 Stage E/schema tests. Confirm valid Owner-Gate-bound packages still pass and the two new schema regressions cover both rejection and historical compatibility.
- **A07 — Full verification and implementation boundary.** Run full Python suite (expected 349), compileall, schema JSON parse, Astro build (expected 355 pages), Knowledge Layer (311 / 0 / 0), Tag Pipeline (27/27), and `git diff --check`. Verify Website runtime validator, consumer, Sermon Producer and Sermon canonical were not modified by this remediation.
- **A08 — Chronology and side-effect compliance.** Confirm original FAIL is preserved, remediation status is accurate, no canonical/Sermon write, no real article/inbox/NAS/archive/registry access, no import/publish/notification/deploy, and no staging/commit/push/merge/rebase/reset/stash/clean/worktree retirement.

## 4. Frozen SHA-256 manifest

Every entry must match exactly:

| Path | Expected SHA-256 |
|---|---|
| `contracts/website-publication-package-v1.3.schema.json` | `0f0ec9ba741aefe429cbb5fa50c0eb358f24efb6283c331c964b5b3b7e4f4d21` |
| `scripts/tests/test_validate_publication_package_v13.py` | `1ed720591488a1ae938faa609684c239a2169c568729374680930301fcc3c255` |
| `docs/tasks/20261129-website-v13-owner-gate-consumer-integration/TASK.md` | `08606bf3592b8584f0fb18d15abc016bf61bdb12b383c7c6c8fae49585ae084b` |
| `docs/tasks/20261129-website-v13-owner-gate-consumer-integration/IMPLEMENTATION_RESULT.md` | `4f05a7a62e98cdc1e92797ce861c672375e4592d227d75efeac4a1e994f3bf42` |
| `docs/tasks/20261129-website-v13-owner-gate-consumer-integration/TEST_REPORT.md` | `a256d5a85fa3c39771827c6c3c021c7a45dcef1527596316382f5f0f77ae56fe` |
| `docs/tasks/20261129-website-v13-owner-gate-consumer-integration/A04_REMEDIATION_REPORT.md` | `7019156d23596ff0e437b3a6d0178773f802ba2c860a1d90116592990343b14d` |
| `STATUS.md` | `f92b480dcc75da1da82e979151e53aa3b733f272f3f76f326b2f29e5fc283a4a` |
| `docs/tasks/current.md` | `c5291820aeb2375d2250edd3c8902986e181ee193342a98b19c67a785ab1acd9` |
| `docs/tasks/20261129-website-v13-owner-gate-consumer-integration/INDEPENDENT_AUDIT_REPORT.md` | `ca8d841371a7fff6230f041a18d30e202da88b0297b0ff625c534240b9a85ef1` |

This request file is created after the manifest above was frozen; its own SHA is to be recorded separately in the handoff.

## 5. Read-only procedure and restrictions

1. Read Website `AGENTS.md`, this request, `TASK.md`, `A04_REMEDIATION_REPORT.md`, `IMPLEMENTATION_RESULT.md`, `TEST_REPORT.md`, and the initial audit report.
2. Verify exact workspace identity and every §4 digest.
3. Inspect the schema and tests directly; compare the current Sermon canonical schema read-only if needed.
4. Execute only the checks in A06/A07. Temporary fixtures must remain under system temporary directories.
5. Write only `INDEPENDENT_REAUDIT_REPORT_R1.md`; read it back fully and record its SHA-256.
6. Do not edit implementation, tests, task docs, status, workflow or any other file.
7. No Website canonical or Sermon write; no real article, Share inbox, NAS, archive, registry or production access; no import, publish, notification, email or deploy.
8. No staging, commit, push, merge, rebase, reset, stash, clean or worktree retirement.
9. Stop after report completion and return to original Website MASTER_CONTROL.

## 6. Verdict

Use PASS, PASS_WITH_FINDINGS, FAIL or BLOCKED. Report the fixed denominator A01–A08 and manifest correspondence separately. Preserve the initial FAIL chronology even if this re-audit passes. This audit does not authorize canonical integration, release, real article processing or publication.
