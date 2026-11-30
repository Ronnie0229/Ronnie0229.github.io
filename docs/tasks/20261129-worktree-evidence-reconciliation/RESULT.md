# Website absorbed worktree evidence reconciliation

Date: 2026-11-29
Owner: Website
Canonical root: `/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目`
Canonical branch: `main`

## Verdict

`ABSORBED_IMPLEMENTATIONS_RECONCILED / HISTORICAL_EVIDENCE_ARCHIVED / NO_WORKTREE_RETIRED`

Three Website worktrees whose implementations are already present in canonical were reconciled. No source implementation was reintegrated and no current canonical implementation was overwritten.

### 1. Consumer candidate alias fix

Source: `个人网页项目-consumer-alias-fix-20261129`
Branch: `fix/v13-byte-identical-candidate-alias-20261129`

- Both modified implementation/test files are byte-identical to canonical:
  - `scripts/publication_contract_invariants.py` — SHA-256 `a4dbd1533c6feb3730a57789c18ea3301ca40b77b6323c528594d2bce2ea3ee5`
  - `scripts/tests/test_unified_publication_contract_stage_a.py` — SHA-256 `0e4a0817b7360200e6acb3a54c7438aabb4b8d89c9277949349b74e8034c4ba7`
- The three unique task artifacts were absent from canonical and are now archived at `docs/tasks/20261129-v13-candidate-alias-consumer-fix/`:
  - `TASK.md` — SHA-256 `eedd7f4ecfa872e0c7139bff4ebdd91b65b50fe52e5748b0aabcc934b89d90f1`
  - `INDEPENDENT_AUDIT_REQUEST.md` — SHA-256 `54c6a23b7defcae023ea567b0d63992d454fbdf11a3f6350687cd28b6333e17f`
  - `INDEPENDENT_AUDIT_RESULT.md` — SHA-256 `f27a25f8b837ac342c37cb6c82b8f94b950df1ec2ba3251f6312c0d405a729f9`
- The independent audit verdict remains 10/10 PASS. No implementation integration was necessary.

### 2. Earlier Stage F Owner Gate Consumer implementation

Source: `个人网页项目-v13-owner-gate-consumer-20261127`
Branch: `task/website-v13-owner-gate-consumer-20261127`

The source had 12 dirty paths. The current Consumer and Consumer test files already match canonical. The older schema, validator, validator test, status/index snapshots and Owner Gate documentation differ from the later canonical integration. They were not copied over current files.

Archived four missing task documents at `docs/tasks/20261127-stage-f-v13-owner-gate-binding/`:
- `TASK.md` — SHA-256 `26335b37339021c0da03c000e9eefdaad87e0f4f64549b18385eb111de945089`
- `IMPLEMENTATION_RESULT.md` — SHA-256 `7f7c6d8cc1e364a2ee27f9e86482cc4dcf569e1194a73fc0393ff71fd2603f46`
- `TEST_REPORT.md` — SHA-256 `94e5974cc7a34540afd3061d1c079309563565baaa8dd29144914acc33ab3e50`
- `NEXT_HANDOFF.md` — SHA-256 `ba7b5c980a08835c88417352b194f286a92a4ee71a56a6829db3376e85b3cea7`

Preserved six exact older source snapshots under `docs/tasks/20261127-stage-f-v13-owner-gate-binding/provenance/source-snapshot/`:
- `STATUS.md` — `599d42c42e3ab400ded5c1db94c87714a6c8e2490b6de1141955cb2695524e38`
- `docs/tasks/current.md` — `bde61b0e105eb98d2b2cddf91d47e392542d38107a2d6a2bd66e4932e57cf309`
- `contracts/website-publication-package-v1.3.schema.json` — `fcc9533a0d6aacf81e53fb3e935086979b191fa74d26d9eaa7d9d805d03ad54d`
- `scripts/tests/test_validate_publication_package_v13.py` — `ebce31b2db21c57cededb6f107e6c90e249e3dcf8150a3ba1199b90461bc5e9e`
- `scripts/validate_publication_package_v13.py` — `2aa7ae713f4641def4512739b03020ce9600b803a80beb9c0b53c66136a55798`
- `docs/owner-gate-attestations-v1.md` — `d54b51a5ad2f35556be0c3f43e256558856dcff39bf2fcc3c7824da7593f77b2`

The two Consumer files that already matched canonical were not duplicated. No old implementation was re-integrated.

### 3. Website v1.3 Owner Gate Consumer integration

Source: `个人网页项目-v13-owner-gate-consumer-integration-20261129`
Branch: `task/website-v13-owner-gate-consumer-integration-20261129`

The source contained 45 dirty paths:
- 25 historical package artifacts from two Share publication attempts (`20261129-share-95-good-deeds` and `20261129-share-95-good-deeds-r2`) were absent from canonical and are now preserved at their original relative paths under `data/publication-packages/`. Their per-file SHA-256 values were verified by the write results against the source inventory. They remain historical attempt bundles, not replacements for the canonical R1 package.
- Seven of the eight task documents already existed byte-identically in canonical. The older source `TASK.md` snapshot is preserved at `docs/tasks/20261129-website-v13-owner-gate-consumer-integration/provenance/source-snapshot/TASK.md`.
- Six source state/document/test files that differ from current canonical were preserved under `docs/tasks/20261129-website-v13-owner-gate-consumer-integration/provenance/source-snapshot/`:
  - `STATUS.md` — `f92b480dcc75da1da82e979151e53aa3b733f272f3f76f326b2f29e5fc283a4a`
  - `docs/tasks/current.md` — `c5291820aeb2375d2250edd3c8902986e181ee193342a98b19c67a785ab1acd9`
  - `scripts/tests/test_stage_e_synthetic_e2e.py` — `feda75381fef18fa5733f936e9ba59ed25d27c118694c663025fce14098de96e`
  - `scripts/tests/test_unified_publication_contract_stage_a.py` — `cad64aa0406efe392d42216b9a8553bda5d938bd463216347f103bb94f5cc90e`
  - `docs/owner-gate-attestations-v1.md` — `d54b51a5ad2f35556be0c3f43e256558856dcff39bf2fcc3c7824da7593f77b2`
  - source `TASK.md` — `08606bf3592b8584f0fb18d15abc016bf61bdb12b383c7c6c8fae49585ae084b`
- All current canonical Consumer implementation files were left unchanged. No code re-integration was needed.

### 4. Aggregate reconciliation

Across these three source worktrees, all 45 source paths are now accounted for:
- 14 files were already byte-identical to canonical;
- 25 historical package artifact paths (some files are byte-identical across the two attempt directories and are retained at their original paths to preserve attempt context) were archived;
- 6 older source snapshots were archived.

No unique task/audit chronology was dropped. The alias audit, original Owner Gate implementation/test reports, A04 remediation, original independent FAIL, R1 independent re-audit and final canonical integration audit remain distinguishable. Earlier FAIL states were not rewritten as if they had passed at the time.

## 5. Archive manifest

- Exact archive manifest: `docs/tasks/20261129-worktree-evidence-reconciliation/ARCHIVE_SHA256_MANIFEST.txt`.
- `shasum -a 256 -c` verified all 44/44 archived Website files with zero mismatches and no warnings.

## 6. Boundaries

- No source worktree was deleted, moved, cleaned, stashed, reset or retired.
- No current canonical implementation/schema/test was overwritten by an older snapshot.
- No commit, push, deploy, article import, production change, email/notification or NAS operation occurred.
- The separate email-notification edit-boundary policy decision remains pending; this archive does not change notification behavior.
- Worktree retirement is a separate destructive action and was not authorized by this task.

