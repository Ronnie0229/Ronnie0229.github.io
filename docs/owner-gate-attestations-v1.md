# Owner Gate Attestations v1.0 — Website Consumer Contract

Status: canonical implementation accepted; independent canonical audit PASS_WITH_FINDINGS (2026-11-29).  
Package contract: `website-publication-package/v1.3`.

## Responsibility split

The Sermon project owns the business meaning and production of Intake Move, Project Bible, Source Coverage, and translation-fidelity evidence. Website does not recalculate those business judgments. Website validates the closed-world receipt structure, receipt status, package identity, source/candidate bindings, and the package digest before controlled import.

## Schema additions

New v1.3 packages include:

- `metadata.owner_gate_binding_version = "1.0"`
- `metadata.source_language` normalized to `zh`, `en`, `ja`, or `other`
- top-level `owner_gate_attestations`

The attestation object is closed-world and contains a subject plus a closed-world `gates` object. Every item requires Intake Move. Sermon also requires Project Bible. Chinese-origin Sermon additionally requires Source Coverage. Any translated Share or Sermon additionally requires Translation Fidelity.

Gate receipts carry only bounded PASS status and SHA-256 identities; they do not carry business decisions or replace the authoritative evidence files.

## Consumer checks

The v1.3 validator verifies:

1. Attestation interface and version.
2. Subject content type, source language, translation status, official Chinese candidate SHA, and prepublish SHA match the package.
3. Package payload digest recomputes exactly.
4. Every applicable gate is present and PASS.
5. Project Bible, Source Coverage, and Translation Fidelity candidate SHA values match the official Chinese candidate.
6. Project Bible dataset SHA and Source Coverage inventory SHA are well-formed.
7. Translation Fidelity source SHA matches the package English-source SHA, fidelity status matches the package, and paired-package SHA matches the paired package already bound by the content-presentation validator.

The package payload digest is SHA-256 over canonical UTF-8 JSON for the complete package with only the top-level `owner_gate_attestations` property omitted. Canonical JSON uses sorted keys and compact separators `(",", ":")`, with Unicode preserved.

## Legacy v1.3 behavior

Historical v1.3 packages without the marker remain readable by the standalone validator for historical inspection. The consumer blocks them in every controlled-import mode, including plan, dry-run, and publish, with `V13_OWNER_GATE_ATTESTATIONS_REQUIRED_FOR_CONTROLLED_IMPORT`. No historical package is migrated or rewritten as part of this change.

## Non-goals

Website does not verify the underlying Project Bible or Source Coverage business rules, re-run translation audits, move inbox files, or publish content. A passing validator report is not authorization to import, commit, push, deploy, notify, or publish.

## Verification

The Website tests cover valid Share, translated Sermon, Chinese-origin Sermon, missing applicable gates, stale package digest, and consumer rejection of legacy v1.3 packages without Owner gate receipts. See the task test report for exact commands and results.
