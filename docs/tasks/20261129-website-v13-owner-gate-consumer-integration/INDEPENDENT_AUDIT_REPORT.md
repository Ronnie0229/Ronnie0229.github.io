# Website Consumer v1.3 Owner Gate Integration — Independent Audit Report

Date: 2026-11-29
Role: INDEPENDENT_AUDITOR (not MASTER_CONTROL)
Workspace: `/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目-v13-owner-gate-consumer-integration-20261129`
Branch: `task/website-v13-owner-gate-consumer-integration-20261129`
HEAD: `e33c356c931d154f07fcf70174eb8fafb88b0294`
Audit contract: `docs/tasks/20261129-website-v13-owner-gate-consumer-integration/INDEPENDENT_AUDIT_REQUEST.md`
Contract SHA-256: `edd90ef4d3a81de8e1db58d17549a1f4124ff4e549613c232b7ce87cb1ceb523`

## 1. Executive result

**Final verdict: FAIL — 12 PASS / 1 FAIL / 0 BLOCKED.**

The exact target worktree, branch and HEAD match the frozen request. All 15 frozen SHA-256 entries match. The fixed denominator A01–A13 is preserved without addition, removal, merging or substitution. Focused tests, Stage E/schema tests, the full Python suite, compileall, JSON parse, Astro build, Knowledge Layer, Tag Pipeline and `git diff --check` all completed successfully.

**Blocking finding A04:** Website's v1.3 schema still admits `authorized_exception` as the top-level translated `fidelity_status` for an Owner-Gate-bound package, while the current Sermon canonical schema and Owner Gate producer contract reject that value for v1.3. An independently constructed counterexample with `metadata.owner_gate_binding_version=1.0` and a valid `independently_verified` receipt was accepted by the Website schema after only the package-level fidelity status was changed to `authorized_exception`. The runtime identity validator would reject the mismatch, so this audit did not demonstrate a controlled-import bypass; it demonstrates that schema-level contract parity is incomplete and A04 cannot pass.

No repair or waiver was attempted. The optional Python `jsonschema` package is unavailable; Draft 2020-12 meta-validation is not claimed.

## 2. Startup and exact identity

- First `open_current_workspace` opened `/Volumes/DevSSD/RonnieWork/RonnieCross`, which did not match the requested Root.
- Immediately switched to the exact requested Root and confirmed it.
- `git rev-parse --show-toplevel --abbrev-ref HEAD` confirmed the exact Root and branch.
- `git rev-parse HEAD` returned the expected full HEAD `e33c356c931d154f07fcf70174eb8fafb88b0294`.
- `git worktree list --porcelain` confirmed the requested worktree is a separate worktree at that HEAD; canonical Website main is a distinct worktree at the same baseline. The stale 2026-11-27 construction worktree remains listed and was not opened or modified.
- Workspace change inventory contains the expected 16-path bounded implementation/task evidence write-set: 10 modified paths and 6 untracked paths. No staged changes were reported by the staged-change inspection. The same bounded inventory remained after verification; no test/build output appeared as a tracked or untracked worktree change.

## 3. Fixed denominator A01–A13

| ID | Result | Evidence and finding |
|---|---|---|
| A01 | PASS | Exact Root, branch and HEAD match. Worktree listing confirms separate construction and canonical Website worktrees. Expected dirty write-set only; staged inventory empty. Stale prior worktree untouched. |
| A02 | PASS | Recomputed all 15 entries in the request §4 manifest: **15/15 MATCH, 0 mismatches**. The request itself independently read back with the expected SHA-256. |
| A03 | PASS | Website implementation consumes the receipt and validates shape/identity; it does not implement Sermon business judgments. Website docs `docs/website-owner-gate-consumer-v1.md:7-9,44-46` and `docs/owner-gate-attestations-v1.md:6-8,40-42` preserve Sermon as producer authority. Current Sermon canonical `docs/owner-gate-attestations-v1.md:6-10,12-21` assigns Intake Move, Project Bible, Source Coverage and Translation Fidelity to Sermon. Prior R1 is treated only as historical provenance in the implementation result. |
| A04 | **FAIL** | Shared `content-presentation/v1` schema parity and Owner Gate semantics were inspected against Sermon canonical. Website schema `contracts/website-publication-package-v1.3.schema.json:43-50` allows top-level `authorized_exception`; its translated conditional `:371-392` also allows it without conditioning that allowance on absence of Owner Gate marker. Sermon canonical schema `docs/contracts/website-publication-package-v1.3.schema.json:44-50` excludes it, and Sermon Owner Gate contract `docs/owner-gate-attestations-v1.md:62-68` explicitly rejects it for Owner-Gate-bound v1.3. Website's nested Translation Fidelity receipt enum `contracts/website-publication-package-v1.3.schema.json:160-171` excludes it, but that does not constrain the top-level value at schema level. Counterexample executed in a temporary directory: a translated Sermon package with marker `1.0`, receipt status `independently_verified`, and top-level status changed to `authorized_exception` produced `schema_errors=[]`; the Website schema therefore accepted the Owner-bound mismatch. Runtime validator `scripts/validate_publication_package_v13.py:269-275` checks equality and should fail closed, but the schema-level mismatch violates the A04 requirement. No files were changed by the counterexample. |
| A05 | PASS | Website schema and runtime validator implement the applicability matrix: Share = Intake Move; Sermon adds Project Bible; Chinese-origin Sermon adds Source Coverage; translated Share/Sermon adds Translation Fidelity. Runtime exact gate-key equality at `scripts/validate_publication_package_v13.py:241-248` rejects missing and extra receipts; schema uses closed-world gate properties and conditional required gates. |
| A06 | PASS | Runtime binds interface/version, content type, source language, translation status, candidate SHA, prepublish SHA and canonical payload digest. `scripts/validate_publication_package_v13.py:200-239` computes digest over the complete package excluding only top-level `owner_gate_attestations` and checks exact subject bindings. |
| A07 | PASS | Runtime checks PASS statuses, SHA-256 formats and candidate/source/paired-package bindings at `scripts/validate_publication_package_v13.py:250-275`; Source Coverage denominator uses `type(value) is int` and positive-value check, rejecting booleans. Paired record ID/count strict integer semantics are covered by the shared presentation binding validator and the focused regression tests. Source-language/translation-status consistency is enforced at `:229-236`. |
| A08 | PASS | Controlled consumer selects the v1.3 validator and requires marker version 1.0 plus `owner_gate_binding_valid is True` before any mode proceeds: `scripts/consume_publication_package.py:367-380`. This applies to plan, dry-run and publish. Historical unbound v1.3 read-only validator inspection remains distinct from controlled consumption; v1.1/v1.2 follow the legacy validator branch. |
| A09 | PASS | Stage E synthetic test suite passed 12/12. The updated test reads current Sermon Producer code, copies it into a temporary sandbox, uses synthetic Share/Sermon inputs and a stubbed dry-run dispatch; no Website importer or real publication is executed. Evidence: `scripts/tests/test_stage_e_synthetic_e2e.py`, `scripts/tests/test_unified_publication_contract_stage_a.py`, and implementation result §2. |
| A10 | PASS | Independently reran both focused groups: 38/38 v1.3 validator/consumer tests PASS; 12/12 Stage E/schema tests PASS. |
| A11 | PASS_WITH_FINDING | Full Python suite 343/343 PASS; `python3 -m compileall -q scripts` PASS; v1.3 schema JSON parse PASS; `npm run build` PASS with 355 pages; Knowledge Layer 311 posts / 0 errors / 0 warnings; Tag Pipeline 27/27 PASS; `git diff --check` PASS. Optional `jsonschema` package is not installed, so full Draft 2020-12 meta-validation was not performed or claimed. |
| A12 | PASS | `TASK.md`, `IMPLEMENTATION_RESULT.md`, `TEST_REPORT.md`, `CONTENT_WORKFLOW.md`, `STATUS.md` and `docs/tasks/current.md` distinguish implementation completion / independent audit pending from production route activation and article release. Existing historical chronology is retained; no historical record was edited. |
| A13 | PASS | No canonical Website or Sermon file was written. No real article, inbox, NAS, archive, registry or production runtime was accessed. No import, publish, notification, deployment, staging, commit, push, merge, rebase, reset, stash, clean or worktree retirement occurred. Only this designated audit report is written by this audit. Verification ran local synthetic tests and local build/check commands only. |

## 4. Finding

### F-01 — Owner-Gate-bound Website schema admits a translated status outside Sermon v1.3 policy

**Severity: blocking contract parity defect. A04 FAIL.**

Evidence:
- Website schema top-level fidelity enum: `contracts/website-publication-package-v1.3.schema.json:43-50`.
- Website translated conditional: `contracts/website-publication-package-v1.3.schema.json:371-392`.
- Website nested Translation Fidelity receipt enum: `contracts/website-publication-package-v1.3.schema.json:160-171`.
- Website runtime equality binding: `scripts/validate_publication_package_v13.py:269-275`.
- Sermon canonical top-level fidelity enum: `docs/contracts/website-publication-package-v1.3.schema.json:44-50`.
- Sermon Owner Gate decision: `docs/owner-gate-attestations-v1.md:62-68`.

Reproduction (temporary in-memory package, no repository file write):
- `metadata.owner_gate_binding_version = "1.0"`
- `owner_gate_attestations.gates.translation_fidelity.fidelity_status = "independently_verified"`
- top-level `fidelity_status = "authorized_exception"`
- Website schema result: `schema_errors=[]`, `schema_accepts_mismatched_owner_bound_package=True`.

The runtime equality check should reject this mismatch, so the finding is specifically a schema-contract parity failure, not evidence that controlled import succeeds. Website's historical unbound v1.3 compatibility may preserve legacy enum values, but the schema must condition the compatibility allowance so it cannot apply to Owner-Gate-bound v1.3 packages. The current contract requires the bound v1.3 policy to reject `authorized_exception`.

Required disposition belongs to the original Website MASTER_CONTROL / Owner. This Auditor did not modify schema, validator, tests, task documents or any other file.

## 5. Independently executed verification

| Command | Result |
|---|---|
| `python3 -m unittest scripts.tests.test_validate_publication_package_v13 scripts.tests.test_consume_publication_package_v13` | 38 tests, OK |
| `python3 -m unittest scripts.tests.test_stage_e_synthetic_e2e scripts.tests.test_unified_publication_contract_stage_a` | 12 tests, OK |
| `python3 -m unittest discover -s scripts/tests -q` | 343 tests, OK |
| `python3 -m compileall -q scripts` | PASS |
| `python3 -m json.tool contracts/website-publication-package-v1.3.schema.json` | Valid JSON |
| `npm run build` | 355 pages built; complete |
| `npm run check:knowledge` | 311 posts; 0 errors; 0 warnings |
| `npm run check:tags` | 27/27 passed |
| `git diff --check` | PASS |

The full Python suite emitted temporary-path test fixture activity under the system temporary directory; it did not access Website production content, inbox, NAS or archive. The Stage E synthetic dispatch output explicitly identified itself as synthetic dry-run only.

## 6. Frozen SHA-256 manifest

All **15/15** entries in request §4 matched exactly; no mismatch was found. The three task evidence files and both Owner Gate contract documents also read back with their frozen digests.

## 7. Read-only boundary and handoff

- Only the designated report path was written.
- No implementation, schema, test, task, status, workflow or other file was modified by this audit.
- No Git staging, commit, push, merge, rebase, reset, stash, clean or worktree retirement.
- No canonical Website write and no Sermon write.
- No real article/inbox/NAS/archive/registry/production access, import, publish, notification or deployment.
- Final result: **12 PASS / 1 FAIL / 0 BLOCKED; verdict FAIL**.

Stop condition reached. Return control to the original Website MASTER_CONTROL. This report does not authorize remediation, merge, commit, push, deployment, production route activation, real article processing or publication.
