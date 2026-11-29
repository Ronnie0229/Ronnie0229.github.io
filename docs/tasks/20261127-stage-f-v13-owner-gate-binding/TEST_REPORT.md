# Test Report — Website Consumer

## Latest verification — 2026-11-28 (Remediation R1)

Command:

```bash
python3 -m unittest \
  scripts.tests.test_validate_publication_package_v13 \
  scripts.tests.test_consume_publication_package_v13
```

Result: PASS, 36 tests (exit code 0).

New regression cases reject known but inapplicable extra Owner gate receipts, missing metadata.source_language on Owner-bound Share, boolean Source Coverage denominators, and boolean paired-package record_id values. Consumer paired record_count checks also require exact integer types.

The earlier 32-test run remains implementation chronology, not independent audit evidence.

## Prior verification — 2026-11-28

Command:

```bash
python3 -m unittest \
  scripts.tests.test_validate_publication_package_v13 \
  scripts.tests.test_consume_publication_package_v13
```

Result: PASS, 32 tests (exit code 0).

Coverage includes:
- Valid Share with Intake Move and Translation Fidelity receipts.
- Valid translated Sermon with Project Bible and Translation Fidelity.
- Valid Chinese-origin Sermon with Project Bible and Source Coverage.
- Missing Project Bible / Source Coverage requirements fail.
- Stale package payload digest fails.
- Candidate/source/paired-package identity checks.
- Historical v1.3 package remains validator-readable but consumer rejects it in plan mode.

This is implementation test evidence, not independent audit evidence.
