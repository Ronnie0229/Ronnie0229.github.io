# Website Owner Gate Consumer v1.3

Status: v1.0 retained for historical compatibility; v1.1 remains the independently-verified translated-package binding; v1.2 adds explicit final-repair-after-max-audit evidence binding for `pass_by_max_audit_policy`. Share integration validation PASS on 2026-12-24.
Owner: Website.
Producer authority: Sermon canonical.

## Responsibility boundary

The Sermon Producer owns and evaluates Intake Move, Project Bible, Source Coverage, Translation Fidelity, and the evidence that justifies those decisions. Website consumes the emitted `owner_gate_attestations` receipt and validates its closed-world shape, applicability, and package/evidence identity bindings. Website does not re-run or re-decide Sermon business gates.

## Applicability matrix

| Package | Required receipts |
|---|---|
| Share | Intake Move |
| Sermon | Intake Move + Project Bible |
| Chinese-origin Sermon (`source_language=zh`) | Sermon requirements + Source Coverage |
| Translated Share or Sermon | Above applicable receipts + Translation Fidelity |

Only applicable receipts are accepted. Missing or extra receipts fail closed.

For Owner-Gate-bound packages, normalized source language is one of `zh`, `en`, `ja`, or `other`. `not_translated` requires `zh`; `translated` requires a non-Chinese language (`en`, `ja`, or `other`).

## Identity checks

The consumer verifies:

- marker `metadata.owner_gate_binding_version=1.0` and the `ronniecross-owner-gate-attestations/1.0` interface;
- subject content type, source language and translation status exactly match package metadata;
- subject candidate SHA matches `official_chinese.sha256` and subject prepublish SHA matches `prepublish.sha256`;
- canonical package payload SHA-256 matches the full package with only top-level `owner_gate_attestations` omitted (UTF-8 JSON, sorted keys, compact separators, Unicode preserved);
- every applicable receipt has `status=PASS`, well-formed SHA-256 values, and candidate/source/paired-package identity bindings as applicable;
- Source Coverage `source_record_count` is a positive exact integer; booleans are rejected;
- paired-record IDs and counts use exact integer semantics; booleans are rejected.

### v1.1 translated-package evidence binding

- Producer emits explicit paths and SHA-256 values for the E1 reviewer evidence, accepted paired-result, original reviewer result, and frozen fidelity paired package. The fidelity paired-package binding is independent of the Presentation identity package.
- Consumer resolves each path inside the supplied content root, verifies the actual file SHA-256, and cross-checks audit ID, pair-set SHA, source SHA, candidate SHA, E1 grade, exact record denominator, row IDs/statuses, and accepted-result release-ready aggregate.
- The v1.0 receipt shape remains readable for historical packages; newly generated translated v1.3 packages use marker/receipt version 1.1. Website validates file identity and linkage only; it does not redo the independent translation review.

The Translation Fidelity receipt is accepted only for `independently_verified` or `pass_by_max_audit_policy`. `authorized_exception` remains a v1.2 compatibility value and is not accepted as a v1.3 Owner Gate PASS.

### v1.2 final-repair-after-max-audit binding

- v1.2 is used only when the Sermon Owner's orchestration state is `release_ready / pass_by_max_audit_policy`; v1.1 remains unchanged for `independently_verified`.
- The receipt binds the original accepted attempt-03 reviewer result and E1 evidence, their original candidate/pair-set identities, the final candidate and final paired package, the exact repair mapping, the orchestration-state SHA, and source/final record identity files.
- The consumer verifies the accepted attempt-03 event, reviewer fingerprint, E1 denominator and row identities, exact one-to-one repair mapping for every original blocking finding, final package identity, and `attempt4_started=false`.
- The original reviewer result is not relabelled as zero-blocking or as an independent review of the repaired candidate. The release basis remains explicitly `final_repair_after_max_audit`; historical findings and chronology are preserved.
- The final repaired paired package must be the same exact package bound by Presentation. Any missing, stale, mismatched, or out-of-root evidence fails closed.
- Package-bound Sermon import consumes the prepublish frontmatter's confirmed title, publication date, category, speaker, scripture, description and tags, and uses the package-bound slug. It does not re-infer public identity from the source-folder name or the current date. An already-exported prepublish target is reusable only when its identity fields and body exactly match the package-bound artifact; legacy slug migration preserves a SHA-bound migration receipt before removing the obsolete duplicate.

## Controlled import

The v1.3 consumer requires the Owner Gate marker and a valid receipt in `plan`, `dry-run`, and `publish` modes. The validator may inspect historical v1.3 packages without the marker for read-only compatibility, but the controlled consumer rejects those packages. Historical packages are not migrated or rewritten.

The consumer continues to enforce existing package schema, source paths and hashes, presentation manifest/artifact/paired identity, prepublish-body exactness, profile-aware rendered structure, archive semantics, and import workflow checks.

## Explicit limitation

Website verifies the receipt's declared structure and cryptographic identity bindings. It does not independently re-evaluate the source evidence files or the Sermon Owner's business judgments. A structurally valid receipt is not a substitute for the Sermon Producer's own evidence validation, and a Website build is not a fidelity or Project Bible approval.
