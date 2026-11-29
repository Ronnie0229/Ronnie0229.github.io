# Website Consumer v1.3 Integration — Test Report

Date: 2026-11-29
Workspace: `/Volumes/DevSSD/RonnieWork/RonnieCross/个人网页项目-v13-owner-gate-consumer-integration-20261129`
Baseline: `e33c356c931d154f07fcf70174eb8fafb88b0294`

## Commands and outcomes

| Command | Result | Exit |
|---|---:|---:|
| `python3 -m unittest scripts.tests.test_validate_publication_package_v13 scripts.tests.test_consume_publication_package_v13` | Initial audit baseline: 38 tests, OK; remediation rerun: 40 tests, OK | 0 |
| `python3 -m unittest scripts.tests.test_stage_e_synthetic_e2e scripts.tests.test_unified_publication_contract_stage_a` | 12 tests, OK | 0 |
| `python3 -m unittest discover -s scripts/tests -q` | Initial audit baseline: 343 tests, OK; remediation rerun: 349 tests, OK | 0 |
| `python3 -m compileall -q scripts` | PASS | 0 |
| `python3 -m json.tool contracts/website-publication-package-v1.3.schema.json` | Valid JSON | 0 |
| `npm run build` | 355 pages built; complete | 0 |
| `npm run check:knowledge` | 311 posts; 0 errors; 0 warnings | 0 |
| `npm run check:tags` | 27/27 passed | 0 |
| `git diff --check` | PASS | 0 |

## Important test notes

- The focused suite now contains 40 tests. In addition to the prior coverage, two direct schema-level regressions prove that `authorized_exception` is rejected when `metadata.owner_gate_binding_version=1.0` and remains accepted for unbound historical v1.3 read-only compatibility.
- The 12 Stage E/schema tests include a synthetic Producer → Website Consumer dry-run for both Share and Sermon. Current Sermon Producer scripts are read from Sermon canonical and copied into a disposable temporary sandbox; all generated evidence/output files stay in the temporary directory. The final workflow dispatch is a stub; no importer or real publication is executed.
- Shared `content-presentation/v1` schema is checked byte-for-byte against Sermon canonical. The Owner Gate schema is checked semantically after resolving JSON Schema references because Website intentionally retains historical read-only compatibility while Sermon Producer requires the new marker for newly produced packages.
- Initial audit baseline: full Python suite 343 tests, exit 0. After A04 remediation: full Python suite 349 tests, exit 0.
- The optional Python `jsonschema` package is unavailable; full Draft 2020-12 meta-validation is not claimed.
- Remediation verification: Stage E/schema 12/12; Python compileall PASS; schema JSON parse PASS; Astro build 355 pages PASS; Knowledge Layer 311 posts / 0 errors / 0 warnings; Tag Pipeline 27/27; `git diff --check` PASS.
- The initial independent audit report remains unchanged and records 12 PASS / 1 FAIL (A04). The new results are remediation evidence only, not an independent audit verdict.
- No real article, NAS, inbox, archive, registry, deployment or notification was touched during this bounded remediation.
