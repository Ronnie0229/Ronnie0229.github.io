#!/usr/bin/env python3
"""Project-local helpers for translation fidelity independent-audit orchestration."""

from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BLOCKING_TYPES = ("missing", "compressed", "mistranslated", "needs_confirmation")
PAIRED_REVIEW_STATUSES = ("complete",) + BLOCKING_TYPES
PAIRED_PACKAGE_SCHEMA_VERSION = "translation-paired-record-audit-package/v1"
PAIRED_REVIEW_SCHEMA_VERSION = "translation-paired-record-review-result/v1"
REQUEST_SCHEMA_VERSION = "translation-independent-audit-request/v1"
RESULT_SCHEMA_VERSION = "translation-independent-audit-result/v1"
STATE_SCHEMA_VERSION = "translation-fidelity-orchestration-state/v1"
REPAIR_SCHEMA_VERSION = "translation-repair-request/v1"
RECEIPT_SCHEMA_VERSION = "translation-independent-reviewer-receipt/v1"
PRODUCTION_PROVIDER = "hermes-omlx-qwen"
PROVIDER_OUTPUT_SCHEMA_VERSION = "translation-independent-reviewer-provider-output/v2"
COVERAGE_MANIFEST_SCHEMA_VERSION = "translation-independent-audit-coverage-manifest/v1"
COVERAGE_DENOMINATOR_ALGORITHM = "ronniecross-nonempty-source-line/v1"
RANGE_MANIFEST_SCHEMA_VERSION = "translation-independent-audit-range-manifest/v1"
AGGREGATE_MANIFEST_SCHEMA_VERSION = "translation-independent-audit-range-aggregate/v1"
FIXED_RANGE_SIZE = 5
E1_ISSUE_CATEGORIES = (
    "none", "translation_content", "scripture", "hard_fact", "ending_block",
    "source_boundary", "production_noise", "live_flow", "source_heading_mismatch",
)
E1_CONTENT_FLAG_KEYS = (
    "people", "numbers", "years", "statistics", "quotes", "scripture", "illustration",
    "live_interaction", "personal_testimony", "application", "prayer_or_benediction",
    "discussion_or_reflection", "doxology_or_benediction", "ending",
)
E1_GENERIC_NOTES = {
    "中文对应段落完整覆盖该英文段落主要信息点。",
    "按讲章顺序对应覆盖。",
    "独立只读复核未发现该段信息点缺失、压缩成摘要或误译。",
    "未发现问题。",
}


class AuditValidationError(ValueError):
    pass


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _canonical_json_sha256(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _validate_paired_record_stream(
    records: list[dict[str, Any]], *, text_key: str, allow_empty_text: bool
) -> list[dict[str, Any]]:
    """Validate one already-structured record stream without inferring association."""
    if not isinstance(records, list) or not records:
        raise AuditValidationError("paired record stream must be a non-empty array")
    expected_ids = list(range(1, len(records) + 1))
    actual_ids: list[int] = []
    normalized: list[dict[str, Any]] = []
    for record in records:
        if not isinstance(record, dict):
            raise AuditValidationError("paired record must be object")
        record_id = record.get("record_id")
        text = record.get(text_key)
        if not isinstance(record_id, int) or isinstance(record_id, bool):
            raise AuditValidationError("paired record_id must be integer")
        if not isinstance(text, str):
            raise AuditValidationError(f"paired {text_key} must be string")
        if not allow_empty_text and not text:
            raise AuditValidationError(f"paired {text_key} must not be empty")
        actual_ids.append(record_id)
        normalized.append({"record_id": record_id, text_key: text})
    if actual_ids != expected_ids:
        raise AuditValidationError(
            f"paired record IDs must be complete, unique, and ordered 1..N: {actual_ids}"
        )
    return normalized


def build_paired_audit_package(
    *,
    audit_id: str,
    source_identity: dict[str, Any],
    candidate_identity: dict[str, Any],
    source_records: list[dict[str, Any]],
    candidate_records: list[dict[str, Any]],
    provenance: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Freeze exact 1:1 source/candidate records before semantic review."""
    if not isinstance(audit_id, str) or not audit_id:
        raise AuditValidationError("paired audit_id missing")
    source = _validate_paired_record_stream(
        source_records, text_key="source_text", allow_empty_text=False
    )
    candidate = _validate_paired_record_stream(
        candidate_records, text_key="candidate_text", allow_empty_text=True
    )
    if len(source) != len(candidate):
        raise AuditValidationError("paired source/candidate record count mismatch")
    if not isinstance(source_identity, dict) or not isinstance(candidate_identity, dict):
        raise AuditValidationError("paired source/candidate identity must be object")

    pairs: list[dict[str, Any]] = []
    for source_record, candidate_record in zip(source, candidate):
        if source_record["record_id"] != candidate_record["record_id"]:
            raise AuditValidationError("paired source/candidate record_id binding mismatch")
        source_text = source_record["source_text"]
        candidate_text = candidate_record["candidate_text"]
        pairs.append({
            "record_id": source_record["record_id"],
            "source_text": source_text,
            "candidate_text": candidate_text,
            "source_text_sha256": _sha256_text(source_text),
            "candidate_text_sha256": _sha256_text(candidate_text),
        })

    identity_payload = {
        "audit_id": audit_id,
        "source": source_identity,
        "candidate": candidate_identity,
        "record_count": len(pairs),
        "records": pairs,
    }
    package = {
        "schema_version": PAIRED_PACKAGE_SCHEMA_VERSION,
        **identity_payload,
        "pair_set_sha256": _canonical_json_sha256(identity_payload),
        "provenance": dict(provenance or {}),
    }
    validate_paired_audit_package(package)
    return package


def build_paired_audit_package_from_nonempty_lines(
    *,
    audit_id: str,
    source_path: str | Path,
    candidate_path: str | Path,
    provenance: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build an offline package for an already 1:1 non-empty-line fixture.

    Real empty candidate audit records must use the structured builder so their
    record_id container cannot disappear during flat-text parsing.
    """
    source = Path(source_path)
    candidate = Path(candidate_path)
    if not source.is_file() or not candidate.is_file():
        raise AuditValidationError("paired source/candidate files must exist")
    source_lines = [
        line.strip() for line in source.read_text(encoding="utf-8").splitlines() if line.strip()
    ]
    candidate_lines = [
        line.strip() for line in candidate.read_text(encoding="utf-8").splitlines() if line.strip()
    ]
    source_records = [
        {"record_id": index, "source_text": text}
        for index, text in enumerate(source_lines, start=1)
    ]
    candidate_records = [
        {"record_id": index, "candidate_text": text}
        for index, text in enumerate(candidate_lines, start=1)
    ]
    return build_paired_audit_package(
        audit_id=audit_id,
        source_identity={"path": normalize_file(source), "sha256": sha256_file(source)},
        candidate_identity={"path": normalize_file(candidate), "sha256": sha256_file(candidate)},
        source_records=source_records,
        candidate_records=candidate_records,
        provenance=provenance,
    )


def validate_paired_audit_package(
    package: dict[str, Any], *, verify_current_files: bool = False
) -> dict[str, Any]:
    if not isinstance(package, dict) or package.get("schema_version") != PAIRED_PACKAGE_SCHEMA_VERSION:
        raise AuditValidationError("invalid paired package schema_version")
    record_count = package.get("record_count")
    records = package.get("records")
    if (
        not isinstance(record_count, int)
        or isinstance(record_count, bool)
        or record_count < 1
        or not isinstance(records, list)
    ):
        raise AuditValidationError("paired package record_count/records invalid")
    if len(records) != record_count:
        raise AuditValidationError("paired package record_count mismatch")
    expected_ids = list(range(1, record_count + 1))
    actual_ids = [record.get("record_id") if isinstance(record, dict) else None for record in records]
    if actual_ids != expected_ids:
        raise AuditValidationError("paired package record IDs must be exact ordered 1..N")
    for record in records:
        source_text = record.get("source_text")
        candidate_text = record.get("candidate_text")
        if not isinstance(source_text, str) or not source_text:
            raise AuditValidationError("paired package source_text invalid")
        if not isinstance(candidate_text, str):
            raise AuditValidationError("paired package candidate_text invalid")
        if record.get("source_text_sha256") != _sha256_text(source_text):
            raise AuditValidationError("paired package source_text SHA mismatch")
        if record.get("candidate_text_sha256") != _sha256_text(candidate_text):
            raise AuditValidationError("paired package candidate_text SHA mismatch")
    for identity_key in ("source", "candidate"):
        identity = package.get(identity_key)
        if not isinstance(identity, dict):
            raise AuditValidationError(f"paired package {identity_key} identity missing")
        if verify_current_files:
            path = identity.get("path")
            expected_sha = identity.get("sha256")
            if not isinstance(path, str) or not Path(path).is_file() or not isinstance(expected_sha, str):
                raise AuditValidationError(f"paired package current {identity_key} identity invalid")
            if sha256_file(path) != expected_sha:
                raise AuditValidationError(f"paired package current {identity_key} SHA mismatch")
    identity_payload = {
        "audit_id": package.get("audit_id"),
        "source": package.get("source"),
        "candidate": package.get("candidate"),
        "record_count": record_count,
        "records": records,
    }
    if not isinstance(identity_payload["audit_id"], str) or not identity_payload["audit_id"]:
        raise AuditValidationError("paired package audit_id missing")
    if package.get("pair_set_sha256") != _canonical_json_sha256(identity_payload):
        raise AuditValidationError("paired package pair_set_sha256 mismatch")
    provenance = package.get("provenance")
    if not isinstance(provenance, dict):
        raise AuditValidationError("paired package provenance must be object")
    return {
        "valid": True,
        "audit_id": identity_payload["audit_id"],
        "record_count": record_count,
        "pair_set_sha256": package["pair_set_sha256"],
    }


def build_paired_reviewer_inputs(package: dict[str, Any]) -> list[dict[str, Any]]:
    validate_paired_audit_package(package)
    return [
        {
            "record_id": record["record_id"],
            "source_text": record["source_text"],
            "candidate_text": record["candidate_text"],
        }
        for record in package["records"]
    ]


def validate_paired_reviewer_result(
    package: dict[str, Any], reviewer_result: dict[str, Any]
) -> dict[str, Any]:
    """Bind reviewer verdicts to frozen pairs and derive coverage/blocking mechanically."""
    validate_paired_audit_package(package)
    if not isinstance(reviewer_result, dict) or reviewer_result.get("schema_version") != PAIRED_REVIEW_SCHEMA_VERSION:
        raise AuditValidationError("invalid paired reviewer result schema_version")
    if reviewer_result.get("audit_id") != package.get("audit_id"):
        raise AuditValidationError("paired reviewer result audit_id mismatch")
    if reviewer_result.get("pair_set_sha256") != package.get("pair_set_sha256"):
        raise AuditValidationError("paired reviewer result pair_set_sha256 mismatch")
    reviewer = reviewer_result.get("reviewer")
    if not isinstance(reviewer, dict):
        raise AuditValidationError("paired reviewer provenance missing")
    if reviewer.get("role") != "independent_reviewer":
        raise AuditValidationError("paired reviewer role invalid")
    if reviewer.get("independence_confirmed") is not True:
        raise AuditValidationError("paired reviewer independence not confirmed")
    independence_id = reviewer.get("independence_id")
    if not isinstance(independence_id, str) or not independence_id:
        raise AuditValidationError("paired reviewer independence_id missing")
    attempt = reviewer.get("attempt")
    if not isinstance(attempt, int) or isinstance(attempt, bool) or attempt < 1:
        raise AuditValidationError("paired reviewer attempt invalid")
    provider = reviewer.get("provider")
    if provider is not None and (not isinstance(provider, str) or not provider):
        raise AuditValidationError("paired reviewer provider provenance invalid")

    results = reviewer_result.get("records")
    if not isinstance(results, list) or len(results) != package["record_count"]:
        raise AuditValidationError("paired reviewer record count mismatch")
    expected_ids = list(range(1, package["record_count"] + 1))
    actual_ids = [record.get("record_id") if isinstance(record, dict) else None for record in results]
    if actual_ids != expected_ids:
        raise AuditValidationError("paired reviewer record IDs must be exact ordered 1..N")

    status_counts = {status: 0 for status in PAIRED_REVIEW_STATUSES}
    for frozen, reviewed in zip(package["records"], results):
        if not isinstance(reviewed, dict):
            raise AuditValidationError("paired reviewer record must be object")
        status = reviewed.get("status")
        if status not in PAIRED_REVIEW_STATUSES:
            raise AuditValidationError(f"paired reviewer status invalid at record {frozen['record_id']}")
        if "source_text" in reviewed and reviewed.get("source_text") != frozen["source_text"]:
            raise AuditValidationError("paired reviewer source_text binding mismatch")
        if "candidate_text" in reviewed and reviewed.get("candidate_text") != frozen["candidate_text"]:
            raise AuditValidationError("paired reviewer candidate_text binding mismatch")
        if frozen["candidate_text"] == "" and status == "complete":
            raise AuditValidationError("empty candidate record cannot be complete")
        rationale = reviewed.get("rationale")
        if rationale is not None and (not isinstance(rationale, str) or not rationale.strip()):
            raise AuditValidationError("paired reviewer rationale must be non-empty string when present")
        evidence = reviewed.get("evidence")
        if evidence is not None:
            if not isinstance(evidence, str):
                raise AuditValidationError("paired reviewer evidence must be string")
            if evidence and evidence not in frozen["candidate_text"]:
                raise AuditValidationError(
                    "paired reviewer evidence is not exact substring of current candidate record"
                )
            if frozen["candidate_text"] == "" and evidence:
                raise AuditValidationError("empty candidate record cannot carry non-empty evidence")
        status_counts[status] += 1

    blocking_counts = {status: status_counts[status] for status in BLOCKING_TYPES}
    blocking_count = sum(blocking_counts.values())
    expected_aggregate = {
        "reviewed_count": package["record_count"],
        "status_counts": status_counts,
        "blocking_counts": blocking_counts,
        "blocking_count": blocking_count,
        "disposition": "blocked" if blocking_count else "complete_non_blocking",
    }
    aggregate = reviewer_result.get("aggregate")
    if aggregate is not None and aggregate != expected_aggregate:
        raise AuditValidationError("paired reviewer aggregate does not match record verdicts")
    return {"valid": True, **expected_aggregate}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_file(path: str | Path) -> str:
    p = Path(path)
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as fh:
        obj = json.load(fh)
    if not isinstance(obj, dict):
        raise AuditValidationError(f"JSON root must be object: {path}")
    return obj


def write_json_atomic(path: str | Path, obj: dict[str, Any]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    os.replace(tmp, p)


def normalize_file(path: str | Path) -> str:
    return str(Path(path).expanduser().resolve())


def load_bound_orchestration_state(state_path: str | Path) -> tuple[dict[str, Any], Path, Path, Path]:
    """Load one orchestration state and bind it to its canonical output-root instance."""
    canonical_state_path = Path(state_path).expanduser().resolve()
    state = read_json(canonical_state_path)
    if state.get("schema_version") != STATE_SCHEMA_VERSION:
        raise AuditValidationError("invalid orchestration state schema_version")
    output_root_value = state.get("output_root")
    if not isinstance(output_root_value, str) or not output_root_value:
        raise AuditValidationError("orchestration state output_root missing")
    output_root = Path(output_root_value).expanduser().resolve()
    expected_state_path = (output_root / "orchestration-state.json").resolve()
    if canonical_state_path != expected_state_path:
        raise AuditValidationError("orchestration state is not bound to its canonical output_root")
    attempt = state.get("attempt")
    if attempt not in (1, 2, 3):
        raise AuditValidationError("orchestration state attempt must be 1..3")
    nominal_attempt_dir = output_root / f"attempt-{attempt:02d}"
    if nominal_attempt_dir.is_symlink():
        raise AuditValidationError("current attempt directory must not be a symlink")
    attempt_dir = nominal_attempt_dir.resolve()
    if attempt_dir.parent != output_root:
        raise AuditValidationError("current attempt directory escapes orchestration output_root")
    return state, canonical_state_path, output_root, attempt_dir


def state_request_path(state: dict[str, Any], attempt_dir: str | Path) -> Path:
    route = state.get("audit_route")
    if route == "single_call":
        name = "request.json"
    elif route == "multi_call":
        name = "parent-request.json"
    else:
        raise AuditValidationError("active orchestration state audit_route missing or invalid")
    return Path(attempt_dir).expanduser().resolve() / name


def make_audit_id(batch_id: str, attempt: int) -> str:
    return f"{batch_id}-audit-{attempt:02d}"


def build_request(
    *,
    batch_id: str,
    source_path: str | Path,
    candidate_path: str | Path,
    attempt: int,
    coverage_manifest_path: str | Path | None = None,
    previous_attempt: int | None = None,
    previous_candidate_sha256: str | None = None,
) -> dict[str, Any]:
    if attempt not in (1, 2, 3):
        raise AuditValidationError("attempt must be 1..3")
    source = normalize_file(source_path)
    candidate = normalize_file(candidate_path)
    if not Path(source).is_file() or not Path(candidate).is_file():
        raise AuditValidationError("source and candidate must exist")
    translation_root = Path(__file__).resolve().parents[1]
    fidelity_rules = str((translation_root / "docs" / "translation-fidelity-quality-control.md").resolve())
    fidelity_schema = str((translation_root / "docs" / "translation-fidelity-audit-schema-v2.json").resolve())
    allowed_inputs = [source, candidate, fidelity_rules, fidelity_schema]
    if coverage_manifest_path is not None:
        coverage_manifest = normalize_file(coverage_manifest_path)
        coverage_manifest_file = Path(coverage_manifest)
        expected_attempt_dir = f"attempt-{attempt:02d}"
        if coverage_manifest_file.name != "coverage-manifest.json":
            raise AuditValidationError("coverage manifest filename must be coverage-manifest.json")
        if coverage_manifest_file.parent.name != expected_attempt_dir:
            raise AuditValidationError(f"coverage manifest must belong to current {expected_attempt_dir} package")
        if not coverage_manifest_file.is_file():
            raise AuditValidationError("coverage manifest must exist before request freeze")
        validate_coverage_manifest(read_json(coverage_manifest_file), source)
        allowed_inputs.append(coverage_manifest)
    req: dict[str, Any] = {
        "schema_version": REQUEST_SCHEMA_VERSION,
        "audit_id": make_audit_id(batch_id, attempt),
        "batch_id": batch_id,
        "attempt": attempt,
        "source": {"path": source, "sha256": sha256_file(source)},
        "candidate": {"path": candidate, "sha256": sha256_file(candidate)},
        "reviewer_contract": {
            "role": "independent_readonly",
            "new_isolated_context": True,
            "allowed_inputs": allowed_inputs,
            "forbidden_inputs": [
                "translator_self_assessment",
                "prior_audit_verdict_or_evidence",
                "repair_notes",
                "website_content",
                "nas_archive",
                "task_sections_revealing_prior_semantic_verdict",
            ],
            "required_evidence_grade": "E1",
        },
        "created_at": now_iso(),
    }
    if previous_attempt is not None or previous_candidate_sha256 is not None:
        req["lineage"] = {
            "previous_attempt": previous_attempt,
            "previous_candidate_sha256": previous_candidate_sha256,
        }
    return req


def build_fixed_ranges(paragraph_count: int, *, range_size: int = FIXED_RANGE_SIZE) -> list[dict[str, Any]]:
    """Return the frozen contiguous RonnieCross partition for one parent denominator."""
    if not isinstance(paragraph_count, int) or paragraph_count < 1:
        raise AuditValidationError("paragraph_count must be positive")
    if range_size != FIXED_RANGE_SIZE:
        raise AuditValidationError(f"range_size must remain fixed at {FIXED_RANGE_SIZE}")
    ranges: list[dict[str, Any]] = []
    for start in range(1, paragraph_count + 1, range_size):
        end = min(start + range_size - 1, paragraph_count)
        ranges.append({
            "range_id": f"r{start:03d}-{end:03d}",
            "start_paragraph": start,
            "end_paragraph": end,
            "required_paragraph_numbers": list(range(start, end + 1)),
            "expected_record_count": end - start + 1,
        })
    expected = list(range(1, paragraph_count + 1))
    actual = [number for item in ranges for number in item["required_paragraph_numbers"]]
    if actual != expected:
        raise AuditValidationError("fixed range partition is not an exact denominator union")
    return ranges


def validate_receipt(
    request: dict[str, Any],
    result: dict[str, Any],
    receipt: dict[str, Any],
    *,
    allow_fixture: bool = False,
) -> None:
    if receipt.get("schema_version") != RECEIPT_SCHEMA_VERSION:
        raise AuditValidationError("invalid reviewer receipt schema_version")
    if receipt.get("audit_id") != request.get("audit_id"):
        raise AuditValidationError("reviewer receipt audit_id mismatch")
    if receipt.get("attempt") != request.get("attempt"):
        raise AuditValidationError("reviewer receipt attempt mismatch")
    if receipt.get("status") != "completed":
        raise AuditValidationError("reviewer receipt is not terminal completed")
    context_id = receipt.get("context_id")
    if not isinstance(context_id, str) or not context_id:
        raise AuditValidationError("reviewer receipt context_id missing")
    if result.get("reviewer", {}).get("context_id") != context_id:
        raise AuditValidationError("reviewer receipt/result context_id mismatch")
    if receipt.get("read_only") is not True or receipt.get("input_isolation_confirmed") is not True:
        raise AuditValidationError("reviewer receipt isolation/read_only not confirmed")
    provider_class = receipt.get("provider_class")
    if provider_class not in ("production", "synthetic_fixture"):
        raise AuditValidationError("reviewer receipt provider_class invalid")
    fixture = receipt.get("fixture")
    if not isinstance(fixture, bool):
        raise AuditValidationError("reviewer receipt fixture flag missing")
    if provider_class == "synthetic_fixture" or fixture is True:
        if provider_class != "synthetic_fixture" or fixture is not True:
            raise AuditValidationError("fixture/provider_class mismatch")
        if not allow_fixture:
            raise AuditValidationError("synthetic fixture receipt rejected in production validation")
    elif provider_class == "production" and fixture is not False:
        raise AuditValidationError("production receipt must set fixture=false")
    provider = receipt.get("provider")
    if not isinstance(provider, str) or not provider:
        raise AuditValidationError("reviewer receipt provider missing")
    if provider_class == "production" and provider != PRODUCTION_PROVIDER:
        raise AuditValidationError(f"production reviewer receipt provider must be {PRODUCTION_PROVIDER}")


def validate_result(
    request: dict[str, Any],
    result: dict[str, Any],
    *,
    receipt: dict[str, Any] | None = None,
    require_receipt: bool = True,
    verify_current_files: bool = True,
    allow_fixture_receipt: bool = False,
) -> dict[str, Any]:
    if request.get("schema_version") != REQUEST_SCHEMA_VERSION:
        raise AuditValidationError("invalid request schema_version")
    if result.get("schema_version") != RESULT_SCHEMA_VERSION:
        raise AuditValidationError("invalid result schema_version")
    for key in ("audit_id", "batch_id", "attempt"):
        if result.get(key) != request.get(key):
            raise AuditValidationError(f"result {key} mismatch")
    for key in ("source", "candidate"):
        rv = result.get(key)
        qv = request.get(key)
        if not isinstance(rv, dict) or rv != qv:
            raise AuditValidationError(f"result {key} binding mismatch")
        if verify_current_files:
            path = qv.get("path")
            expected = qv.get("sha256")
            if not isinstance(path, str) or not Path(path).is_file():
                raise AuditValidationError(f"current {key} file missing")
            if sha256_file(path) != expected:
                raise AuditValidationError(f"current {key} SHA is stale")
    reviewer = result.get("reviewer")
    if not isinstance(reviewer, dict):
        raise AuditValidationError("reviewer object missing")
    if reviewer.get("role") != "independent_readonly":
        raise AuditValidationError("reviewer role invalid")
    if reviewer.get("read_only") is not True or reviewer.get("input_isolation_confirmed") is not True:
        raise AuditValidationError("reviewer isolation/read_only not confirmed")
    if not isinstance(reviewer.get("context_id"), str) or not reviewer.get("context_id"):
        raise AuditValidationError("reviewer context_id missing")
    if result.get("evidence_grade") != "E1":
        raise AuditValidationError("evidence_grade must be E1")
    counts = result.get("counts")
    if not isinstance(counts, dict) or set(counts) != set(BLOCKING_TYPES):
        raise AuditValidationError("counts keys invalid")
    for key in BLOCKING_TYPES:
        if not isinstance(counts[key], int) or counts[key] < 0:
            raise AuditValidationError(f"count invalid: {key}")
    findings = result.get("findings")
    if not isinstance(findings, list):
        raise AuditValidationError("findings must be array")
    derived = {key: 0 for key in BLOCKING_TYPES}
    for finding in findings:
        if not isinstance(finding, dict):
            raise AuditValidationError("finding must be object")
        typ = finding.get("type")
        if typ not in BLOCKING_TYPES:
            raise AuditValidationError(f"invalid finding type: {typ}")
        derived[typ] += 1
        for required in ("finding_id", "source_location", "candidate_location", "evidence", "required_fix"):
            if not isinstance(finding.get(required), str) or not finding.get(required):
                raise AuditValidationError(f"finding missing {required}")
    if counts != derived:
        raise AuditValidationError(f"counts/findings mismatch: counts={counts}, derived={derived}")
    source_notes = result.get("source_notes")
    if not isinstance(source_notes, list):
        raise AuditValidationError("source_notes must be array")
    verdict = result.get("verdict")
    disposition = result.get("release_disposition")
    total = sum(counts.values())
    attempt = request["attempt"]
    if verdict == "PASS":
        if total != 0 or findings:
            raise AuditValidationError("PASS requires zero blocking findings")
        if disposition != "independently_verified":
            raise AuditValidationError("PASS disposition must be independently_verified")
    elif verdict == "FAIL":
        if total == 0 or not findings:
            raise AuditValidationError("FAIL requires blocking findings")
        expected = "repair_required" if attempt in (1, 2) else "pass_by_max_audit_policy"
        if disposition != expected:
            raise AuditValidationError(f"FAIL disposition must be {expected}")
    else:
        raise AuditValidationError("verdict must be PASS or FAIL")
    if require_receipt:
        if receipt is None:
            raise AuditValidationError("terminal reviewer receipt required")
        validate_receipt(request, result, receipt, allow_fixture=allow_fixture_receipt)
    return {
        "valid": True,
        "audit_id": request["audit_id"],
        "attempt": attempt,
        "verdict": verdict,
        "release_disposition": disposition,
        "blocking_count": total,
    }


def build_source_denominator(source_path: str | Path) -> dict[str, Any]:
    """Deterministic non-empty source-line paragraph denominator owned by RonnieCross."""
    path = Path(source_path)
    lines = path.read_text(encoding="utf-8").splitlines()
    paragraphs: list[dict[str, Any]] = []
    for lineno, line in enumerate(lines, start=1):
        text = line.strip()
        if not text:
            continue
        lowered = text.casefold()
        paragraphs.append({
            "source_paragraph_number": len(paragraphs) + 1,
            "start_line": lineno,
            "end_line": lineno,
            "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "text": text,
            "trace_flags": {
                "benediction": "benediction" in lowered,
                "wakachiai": "wakachiai" in lowered,
                "ending": any(token in lowered for token in ("benediction", "wakachiai", "doxology", "discussion", "reflection", "let us pray", "let's pray")),
            },
        })
    if not paragraphs:
        raise AuditValidationError("source denominator is empty")
    identity_payload = [{
        "source_paragraph_number": item["source_paragraph_number"],
        "start_line": item["start_line"],
        "end_line": item["end_line"],
        "text_sha256": item["text_sha256"],
    } for item in paragraphs]
    denominator_sha256 = hashlib.sha256(
        json.dumps(identity_payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return {
        "source_path": normalize_file(path),
        "source_sha256": sha256_file(path),
        "paragraph_count": len(paragraphs),
        "denominator_sha256": denominator_sha256,
        "paragraphs": paragraphs,
    }


def build_coverage_manifest(source_path: str | Path) -> dict[str, Any]:
    """Build a deterministic RonnieCross-owned full-coverage instruction artifact."""
    denominator = build_source_denominator(source_path)
    paragraph_count = denominator["paragraph_count"]
    return {
        "schema_version": COVERAGE_MANIFEST_SCHEMA_VERSION,
        "owner": "ronniecross-translation-audit-package",
        "source": {
            "path": denominator["source_path"],
            "sha256": denominator["source_sha256"],
        },
        "denominator": {
            "algorithm": COVERAGE_DENOMINATOR_ALGORITHM,
            "paragraph_count": paragraph_count,
            "denominator_sha256": denominator["denominator_sha256"],
            "required_paragraph_numbers": list(range(1, paragraph_count + 1)),
        },
        "full_coverage_contract": {
            "coverage_records_must_equal_paragraph_count": True,
            "coverage_records_must_cover_exact_required_paragraph_numbers": True,
            "no_early_stop": True,
            "no_denominator_inference_or_reduction": True,
            "source_excerpt_must_match_manifest_paragraph": True,
            "quality_gate_source_paragraph_count_must_equal_manifest": True,
            "incomplete_coverage_must_not_claim_e1_complete": True,
            "incomplete_coverage_must_not_claim_independently_verified": True,
        },
        "instruction": (
            f"Audit every manifest paragraph exactly once. Emit exactly {paragraph_count} coverage_records "
            f"with source_paragraph_number exactly 1..{paragraph_count}. Do not stop early and do not infer, "
            "merge, shrink, or replace this denominator. source_excerpt must correspond to the exact manifest "
            "paragraph. quality_gate.source_paragraph_count must equal the manifest paragraph_count. If complete "
            "coverage cannot be produced, do not claim E1 complete, evidence_gate passed, or independently_verified."
        ),
        "paragraphs": [
            {
                "source_paragraph_number": item["source_paragraph_number"],
                "source_line": item["start_line"],
                "text_sha256": item["text_sha256"],
                "text": item["text"],
                "trace_flags": item["trace_flags"],
            }
            for item in denominator["paragraphs"]
        ],
    }


def validate_coverage_manifest(manifest: dict[str, Any], source_path: str | Path) -> dict[str, Any]:
    expected = build_coverage_manifest(source_path)
    if manifest != expected:
        raise AuditValidationError("coverage manifest does not exactly match current deterministic source denominator")
    return {
        "valid": True,
        "paragraph_count": expected["denominator"]["paragraph_count"],
        "denominator_sha256": expected["denominator"]["denominator_sha256"],
    }


def build_range_manifest(
    *,
    source_path: str | Path,
    candidate_path: str | Path,
    parent_batch_id: str,
    parent_attempt: int,
    range_spec: dict[str, Any],
) -> dict[str, Any]:
    """Build one deterministic project-local range contract without changing provider schemas."""
    if parent_attempt not in (1, 2, 3):
        raise AuditValidationError("parent_attempt must be 1..3")
    denominator = build_source_denominator(source_path)
    candidate = normalize_file(candidate_path)
    if not Path(candidate).is_file():
        raise AuditValidationError("candidate must exist")
    candidate_sha256 = sha256_file(candidate)
    candidate_physical_lines = Path(candidate).read_text(encoding="utf-8").splitlines()
    candidate_lines = [
        {"line_number": line_number, "text": text}
        for line_number, text in enumerate(candidate_physical_lines, 1)
    ]
    expected_ranges = build_fixed_ranges(denominator["paragraph_count"])
    matches = [item for item in expected_ranges if item["range_id"] == range_spec.get("range_id")]
    if len(matches) != 1 or matches[0] != range_spec:
        raise AuditValidationError("range_spec is not a frozen partition member")
    paragraphs_by_number = {item["source_paragraph_number"]: item for item in denominator["paragraphs"]}
    paragraphs = []
    for number in range_spec["required_paragraph_numbers"]:
        item = paragraphs_by_number[number]
        paragraphs.append({
            "source_paragraph_number": number,
            "source_line": item["start_line"],
            "text_sha256": item["text_sha256"],
            "text": item["text"],
            "trace_flags": item["trace_flags"],
        })
    return {
        "schema_version": RANGE_MANIFEST_SCHEMA_VERSION,
        "owner": "ronniecross-translation-audit-package",
        "parent": {
            "batch_id": parent_batch_id,
            "audit_id": make_audit_id(parent_batch_id, parent_attempt),
            "attempt": parent_attempt,
            "source": {"path": denominator["source_path"], "sha256": denominator["source_sha256"]},
            "candidate": {"path": candidate, "sha256": candidate_sha256},
            "denominator": {
                "algorithm": COVERAGE_DENOMINATOR_ALGORITHM,
                "paragraph_count": denominator["paragraph_count"],
                "denominator_sha256": denominator["denominator_sha256"],
            },
        },
        "range": dict(range_spec),
        "candidate_line_contract": {
            "numbering": "1-based",
            "line_source": "candidate UTF-8 text splitlines()",
            "blank_lines_count_as_physical_lines": True,
            "location_fields": "chinese_location.start_line/end_line",
            "evidence_rule": (
                "Every non-missing chinese_evidence item must exist under the current controlled containment semantics "
                "within the exact candidate physical lines declared by chinese_location.start_line..end_line."
            ),
            "forbidden_numbering_sources": [
                "source_paragraph_number",
                "candidate_nonempty_paragraph_ordinal",
                "visual_paragraph_number",
                "estimated_position",
            ],
            "missing_evidence_sentinel": "（缺失）",
            "candidate_path": candidate,
            "candidate_sha256": candidate_sha256,
            "line_count": len(candidate_lines),
        },
        "candidate_lines": candidate_lines,
        "instruction": (
            f"Audit only global source paragraphs {range_spec['start_paragraph']}..{range_spec['end_paragraph']}. "
            f"Emit exactly {range_spec['expected_record_count']} coverage_records with source_paragraph_number exactly "
            f"{range_spec['required_paragraph_numbers']}. Do not emit records outside this range; do not expand, shrink, "
            "merge, reorder, or infer another denominator. Do not read or rely on prior batch verdicts, findings, or outputs. "
            "For chinese_location, use only candidate_lines as the address authority: line numbers are 1-based physical "
            "candidate splitlines(), blank lines count, and every non-missing chinese_evidence item must actually occur "
            "within the declared start_line..end_line. Never use source paragraph numbers, non-empty paragraph ordinals, "
            "visual paragraph numbers, or estimated positions as candidate line numbers. If this exact range cannot be "
            "fully covered, do not claim completion or parent-level fidelity authority."
        ),
        "paragraphs": paragraphs,
    }


def validate_range_manifest(
    manifest: dict[str, Any],
    *,
    source_path: str | Path,
    candidate_path: str | Path,
    parent_batch_id: str,
    parent_attempt: int,
    manifest_path: str | Path | None = None,
) -> dict[str, Any]:
    range_info = manifest.get("range") if isinstance(manifest, dict) else None
    if not isinstance(range_info, dict):
        raise AuditValidationError("range manifest range missing")
    expected = build_range_manifest(
        source_path=source_path,
        candidate_path=candidate_path,
        parent_batch_id=parent_batch_id,
        parent_attempt=parent_attempt,
        range_spec=range_info,
    )
    if manifest != expected:
        raise AuditValidationError("range manifest does not exactly match frozen parent/range identity")
    if manifest_path is not None:
        path = Path(normalize_file(manifest_path))
        range_id = range_info["range_id"]
        if path.name != "range-manifest.json" or path.parent.name != range_id or path.parent.parent.name != f"attempt-{parent_attempt:02d}":
            raise AuditValidationError("range manifest path is not bound to parent attempt/range identity")
        if not path.is_file():
            raise AuditValidationError("range manifest file missing")
    return {"valid": True, "range": dict(range_info)}


def build_range_subcall_request(
    *,
    parent_batch_id: str,
    source_path: str | Path,
    candidate_path: str | Path,
    parent_attempt: int,
    range_manifest_path: str | Path,
) -> dict[str, Any]:
    manifest_path = normalize_file(range_manifest_path)
    manifest = read_json(manifest_path)
    validated = validate_range_manifest(
        manifest,
        source_path=source_path,
        candidate_path=candidate_path,
        parent_batch_id=parent_batch_id,
        parent_attempt=parent_attempt,
        manifest_path=manifest_path,
    )
    range_id = validated["range"]["range_id"]
    request = build_request(
        batch_id=f"{parent_batch_id}-{range_id}",
        source_path=source_path,
        candidate_path=candidate_path,
        attempt=parent_attempt,
    )
    request["reviewer_contract"]["allowed_inputs"].append(manifest_path)
    return request


def _parse_raw_semantic_output(raw: str) -> dict[str, Any]:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text, count=1, flags=re.IGNORECASE)
        text = re.sub(r"\s*```$", "", text, count=1)
    try:
        obj = json.loads(text)
    except json.JSONDecodeError as exc:
        raise AuditValidationError(f"raw semantic output is not valid JSON: {exc}") from exc
    if not isinstance(obj, dict):
        raise AuditValidationError("raw semantic output root must be object")
    return obj


def validate_provider_output_v2(request: dict[str, Any], provider_output: dict[str, Any], receipt: dict[str, Any]) -> dict[str, Any]:
    if provider_output.get("schema_version") != PROVIDER_OUTPUT_SCHEMA_VERSION:
        raise AuditValidationError("invalid provider-output schema_version")
    if provider_output.get("audit_id") != request.get("audit_id") or provider_output.get("attempt") != request.get("attempt"):
        raise AuditValidationError("provider-output request binding mismatch")
    for key in ("source", "candidate"):
        if provider_output.get(key) != request.get(key):
            raise AuditValidationError(f"provider-output {key} binding mismatch")
        current = request[key]
        if sha256_file(current["path"]) != current["sha256"]:
            raise AuditValidationError(f"current {key} SHA is stale")
    context_id = provider_output.get("context_id")
    if not isinstance(context_id, str) or not context_id:
        raise AuditValidationError("provider-output context_id missing")
    if provider_output.get("provider_class") != "production" or provider_output.get("provider") != PRODUCTION_PROVIDER or provider_output.get("fixture") is not False:
        raise AuditValidationError("provider-output production identity invalid")
    raw = provider_output.get("raw_semantic_output")
    if not isinstance(raw, str) or not raw.strip():
        raise AuditValidationError("provider-output raw_semantic_output missing")
    if receipt.get("audit_id") != request.get("audit_id") or receipt.get("attempt") != request.get("attempt"):
        raise AuditValidationError("provider receipt request binding mismatch")
    if receipt.get("status") != "completed" or receipt.get("context_id") != context_id:
        raise AuditValidationError("provider receipt terminal/context binding invalid")
    if receipt.get("provider_class") != "production" or receipt.get("provider") != PRODUCTION_PROVIDER or receipt.get("fixture") is not False:
        raise AuditValidationError("provider receipt production identity invalid")
    if receipt.get("read_only") is not True or receipt.get("input_isolation_confirmed") is not True:
        raise AuditValidationError("provider receipt read-only/input isolation not confirmed")
    if receipt.get("no_client_truncation") is not True:
        raise AuditValidationError("provider receipt no_client_truncation must be true")
    return {"context_id": context_id, "raw_semantic_output": raw}


def _candidate_contains(candidate_text: str, needle: str) -> bool:
    compact_candidate = re.sub(r"\s+", "", candidate_text)
    compact_needle = re.sub(r"\s+", "", needle.strip())
    return bool(compact_needle) and compact_needle in compact_candidate


def _resolve_unique_evidence_interval(candidate_lines: list[str], evidence: str) -> dict[str, int]:
    """Resolve one raw evidence string to one unique physical-line interval."""
    compact_evidence = re.sub(r"\s+", "", evidence.strip())
    if not compact_evidence:
        raise AuditValidationError("candidate evidence is empty after controlled containment normalization")

    compact_chars: list[str] = []
    compact_line_numbers: list[int] = []
    for line_number, line in enumerate(candidate_lines, start=1):
        for char in line:
            if not char.isspace():
                compact_chars.append(char)
                compact_line_numbers.append(line_number)
    compact_candidate = "".join(compact_chars)

    occurrences: list[tuple[int, int]] = []
    search_from = 0
    while True:
        position = compact_candidate.find(compact_evidence, search_from)
        if position < 0:
            break
        end_position = position + len(compact_evidence) - 1
        occurrences.append((compact_line_numbers[position], compact_line_numbers[end_position]))
        search_from = position + 1

    if not occurrences:
        raise AuditValidationError("candidate evidence has no deterministic match in formal candidate")
    if len(occurrences) != 1:
        raise AuditValidationError("candidate evidence match is ambiguous in formal candidate")
    start_line, end_line = occurrences[0]
    return {"start_line": start_line, "end_line": end_line}


def _direct_absence_claim_anchor(finding: dict[str, Any]) -> str | None:
    """Return one narrowly proven quoted proposition that the finding itself claims is absent."""
    evidence = finding.get("evidence")
    if not isinstance(evidence, str):
        return None
    absence_pattern = r"(?:未明确提到|未提到|没有提到|缺少|遗漏)\s*[“\"]([^”\"]{2,})[”\"]"
    matches = [match.group(1).strip() for match in re.finditer(absence_pattern, evidence)]
    absence_markers = re.findall(r"未明确提到|未提到|没有提到|缺少|遗漏", evidence)
    if len(matches) != 1 or len(absence_markers) != 1:
        return None
    return matches[0] or None


def _validate_and_normalize_coverage_records(
    *,
    coverage: list[dict[str, Any]],
    semantic: dict[str, Any],
    denominator: dict[str, Any],
    candidate_path: str | Path,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Shared E1/business record hardening used by single-call and range aggregation."""
    candidate_text = Path(candidate_path).read_text(encoding="utf-8")
    candidate_lines = candidate_text.splitlines()
    denominator_by_number = {item["source_paragraph_number"]: item for item in denominator["paragraphs"]}
    allowed_statuses = ("complete", "merged_complete", "missing", "compressed", "mistranslated", "needs_confirmation", "not_translatable_noise")
    normalized_records: list[dict[str, Any]] = []
    findings: list[dict[str, Any]] = []
    rejected_false_positives: list[dict[str, Any]] = []
    raw_findings = semantic.get("findings") if isinstance(semantic.get("findings"), list) else []

    for record in coverage:
        if not isinstance(record, dict):
            raise AuditValidationError("coverage record must be object")
        number = record.get("source_paragraph_number")
        if number not in denominator_by_number:
            raise AuditValidationError(f"coverage paragraph outside deterministic denominator: {number}")
        denom = denominator_by_number[number]
        status = record.get("coverage_status")
        if status not in allowed_statuses:
            raise AuditValidationError(f"invalid coverage_status at paragraph {number}")
        excerpt = record.get("source_excerpt")
        if not isinstance(excerpt, str) or excerpt.strip() != denom["text"]:
            raise AuditValidationError(f"source_excerpt does not exactly bind paragraph {number}")
        source_main_points = record.get("source_main_points")
        if not isinstance(source_main_points, list) or not source_main_points or not all(isinstance(item, str) and item.strip() for item in source_main_points):
            raise AuditValidationError(f"source_main_points missing at paragraph {number}")
        raw_chinese_location = record.get("chinese_location")
        if not isinstance(raw_chinese_location, dict) or set(raw_chinese_location) != {"start_line", "end_line"}:
            raise AuditValidationError(f"chinese_location invalid at paragraph {number}")
        raw_start_line = raw_chinese_location.get("start_line")
        raw_end_line = raw_chinese_location.get("end_line")
        if not isinstance(raw_start_line, int) or not isinstance(raw_end_line, int) or raw_start_line < 1 or raw_end_line < 1:
            raise AuditValidationError(f"chinese_location provenance invalid at paragraph {number}")
        chinese_evidence = record.get("chinese_evidence")
        if not isinstance(chinese_evidence, list) or not chinese_evidence or not all(isinstance(item, str) and len(item.strip()) >= 2 for item in chinese_evidence):
            raise AuditValidationError(f"chinese_evidence missing at paragraph {number}")

        evidence_minimal_intervals: list[dict[str, int]] = []
        if status == "missing":
            if chinese_evidence != ["（缺失）"]:
                raise AuditValidationError(f"missing paragraph {number} must use exact missing evidence sentinel")
            if raw_end_line < raw_start_line or raw_end_line > len(candidate_lines):
                raise AuditValidationError(f"missing paragraph {number} location range invalid")
            canonical_location = {"start_line": raw_start_line, "end_line": raw_end_line}
        else:
            evidence_minimal_intervals = [
                _resolve_unique_evidence_interval(candidate_lines, item) for item in chinese_evidence
            ]
            canonical_location = {
                "start_line": min(interval["start_line"] for interval in evidence_minimal_intervals),
                "end_line": max(interval["end_line"] for interval in evidence_minimal_intervals),
            }
        issue_category = record.get("issue_category")
        if issue_category not in E1_ISSUE_CATEGORIES:
            raise AuditValidationError(f"issue_category invalid at paragraph {number}")
        notes = record.get("notes")
        if not isinstance(notes, str) or len(notes.strip()) < 12 or notes in E1_GENERIC_NOTES:
            raise AuditValidationError(f"E1 article-specific notes invalid at paragraph {number}")
        content_flags = record.get("content_flags")
        if not isinstance(content_flags, dict) or set(content_flags) != set(E1_CONTENT_FLAG_KEYS):
            raise AuditValidationError(f"content_flags shape invalid at paragraph {number}")
        if not all(isinstance(content_flags[key], bool) for key in E1_CONTENT_FLAG_KEYS):
            raise AuditValidationError(f"content_flags values invalid at paragraph {number}")
        normalized = dict(record)
        normalized["raw_reviewer_chinese_location"] = dict(raw_chinese_location)
        normalized["evidence_minimal_intervals"] = [dict(interval) for interval in evidence_minimal_intervals]
        normalized["chinese_location"] = dict(canonical_location)
        normalized["denominator_text_sha256"] = denom["text_sha256"]
        normalized["source_line_range"] = {"start_line": denom["start_line"], "end_line": denom["end_line"]}
        normalized["denominator_trace_flags"] = denom["trace_flags"]
        normalized_records.append(normalized)

        if status in BLOCKING_TYPES:
            finding = {
                "finding_id": f"P{number:04d}",
                "type": status,
                "source_location": f"source paragraph {number}",
                "candidate_location": json.dumps(canonical_location, ensure_ascii=False, sort_keys=True),
                "evidence": str(record.get("notes") or f"Paragraph {number} classified as {status} by semantic reviewer."),
                "required_fix": str(record.get("required_fix") or f"Repair only the verified {status} content for source paragraph {number}."),
            }
            for raw_finding in raw_findings:
                if isinstance(raw_finding, dict) and raw_finding.get("source_paragraph_number") == number:
                    for key in ("finding_id", "source_location", "candidate_location", "evidence", "required_fix"):
                        if isinstance(raw_finding.get(key), str) and raw_finding.get(key):
                            finding[key] = raw_finding[key]
                    break
            if status in ("missing", "compressed"):
                direct_absence_anchor = _direct_absence_claim_anchor(finding)
                if direct_absence_anchor:
                    matching_interval_by_identity: dict[tuple[int, int], dict[str, int]] = {}
                    for interval in evidence_minimal_intervals:
                        interval_text = "\n".join(
                            candidate_lines[interval["start_line"] - 1:interval["end_line"]]
                        )
                        if _candidate_contains(interval_text, direct_absence_anchor):
                            identity = (interval["start_line"], interval["end_line"])
                            matching_interval_by_identity.setdefault(identity, interval)
                    matching_intervals = list(matching_interval_by_identity.values())
                    if len(matching_intervals) == 1:
                        rejected_false_positives.append({
                            "source_paragraph_number": number,
                            "type": status,
                            "proven_present_proposition": direct_absence_anchor,
                            "candidate_location": dict(canonical_location),
                            "semantic_veto_interval": dict(matching_intervals[0]),
                        })
                        continue
            findings.append(finding)
    return normalized_records, findings, rejected_false_positives


def _finalize_business_result(
    *,
    request: dict[str, Any],
    semantic: dict[str, Any],
    denominator: dict[str, Any],
    normalized_records: list[dict[str, Any]],
    findings: list[dict[str, Any]],
    rejected_false_positives: list[dict[str, Any]],
    context_id: str,
    aggregate_trace: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Single shared parent-level business finalizer for single-call and multi-call paths."""
    expected_numbers = list(range(1, denominator["paragraph_count"] + 1))
    actual_numbers = [record["source_paragraph_number"] for record in normalized_records]
    if actual_numbers != expected_numbers:
        raise AuditValidationError("final E1 coverage does not exactly match deterministic denominator")
    counts = {key: 0 for key in BLOCKING_TYPES}
    for finding in findings:
        counts[finding["type"]] += 1
    total = sum(counts.values())
    attempt = request["attempt"]
    verdict = "PASS" if total == 0 else "FAIL"
    disposition = "independently_verified" if verdict == "PASS" else ("repair_required" if attempt in (1, 2) else "pass_by_max_audit_policy")
    result = {
        "schema_version": RESULT_SCHEMA_VERSION,
        "audit_id": request["audit_id"],
        "batch_id": request["batch_id"],
        "attempt": attempt,
        "source": request["source"],
        "candidate": request["candidate"],
        "reviewer": {"role": "independent_readonly", "context_id": context_id, "read_only": True, "input_isolation_confirmed": True},
        "evidence_grade": "E1",
        "counts": counts,
        "findings": findings,
        "source_notes": semantic.get("source_notes") if isinstance(semantic.get("source_notes"), list) else [],
        "verdict": verdict,
        "release_disposition": disposition,
        "completed_at": now_iso(),
    }
    validate_result(request, result, receipt=None, require_receipt=False)
    allowed_statuses = ("complete", "merged_complete", "missing", "compressed", "mistranslated", "needs_confirmation", "not_translatable_noise")
    status_counts = {status: 0 for status in allowed_statuses}
    for record in normalized_records:
        status_counts[record["coverage_status"]] += 1
    evidence = {
        "schema_version": "translation-independent-audit-consumer-e1/v1",
        "audit_id": request["audit_id"],
        "attempt": attempt,
        "context_id": context_id,
        "source": request["source"],
        "candidate": request["candidate"],
        "denominator": {
            "paragraph_count": denominator["paragraph_count"],
            "denominator_sha256": denominator["denominator_sha256"],
            "beginning_paragraph": 1,
            "middle_paragraph": (denominator["paragraph_count"] + 1) // 2,
            "end_paragraph": denominator["paragraph_count"],
        },
        "coverage_records": normalized_records,
        "coverage_reconciliation": {
            "expected_paragraph_numbers": expected_numbers,
            "actual_paragraph_numbers": actual_numbers,
            "no_unexplained_gaps": True,
            "status_counts": status_counts,
        },
        "ending_trace": {
            "benediction_paragraphs": [item["source_paragraph_number"] for item in denominator["paragraphs"] if item["trace_flags"]["benediction"]],
            "wakachiai_paragraphs": [item["source_paragraph_number"] for item in denominator["paragraphs"] if item["trace_flags"]["wakachiai"]],
            "ending_paragraphs": [item["source_paragraph_number"] for item in denominator["paragraphs"] if item["trace_flags"]["ending"]],
        },
        "false_positive_rejections": rejected_false_positives,
        "business_result": {"verdict": verdict, "release_disposition": disposition, "counts": counts},
    }
    if aggregate_trace is not None:
        evidence["multi_call_aggregate"] = aggregate_trace
    return result, evidence


def normalize_and_reconcile_provider_output_v2(
    request: dict[str, Any], provider_output: dict[str, Any], receipt: dict[str, Any]
) -> tuple[dict[str, Any], dict[str, Any]]:
    """RonnieCross-owned normalization, E1 reconciliation, and business verdict."""
    validated = validate_provider_output_v2(request, provider_output, receipt)
    semantic = _parse_raw_semantic_output(validated["raw_semantic_output"])
    coverage = semantic.get("coverage_records")
    if not isinstance(coverage, list) or not coverage:
        raise AuditValidationError("raw semantic output coverage_records missing")
    denominator = build_source_denominator(request["source"]["path"])
    expected_numbers = list(range(1, denominator["paragraph_count"] + 1))
    actual_numbers = [record.get("source_paragraph_number") for record in coverage if isinstance(record, dict)]
    if len(actual_numbers) != len(coverage) or actual_numbers != expected_numbers:
        raise AuditValidationError("E1 coverage does not exactly match deterministic denominator")

    allowed_statuses = ("complete", "merged_complete", "missing", "compressed", "mistranslated", "needs_confirmation", "not_translatable_noise")
    normalized_records, findings, rejected_false_positives = _validate_and_normalize_coverage_records(
        coverage=coverage,
        semantic=semantic,
        denominator=denominator,
        candidate_path=request["candidate"]["path"],
    )

    return _finalize_business_result(
        request=request,
        semantic=semantic,
        denominator=denominator,
        normalized_records=normalized_records,
        findings=findings,
        rejected_false_positives=rejected_false_positives,
        context_id=validated["context_id"],
    )


def validate_range_provider_output_v2(
    request: dict[str, Any],
    provider_output: dict[str, Any],
    receipt: dict[str, Any],
    range_manifest: dict[str, Any],
) -> dict[str, Any]:
    """Validate one provider subcall and apply the same per-record hardening as single-call v2."""
    validated = validate_provider_output_v2(request, provider_output, receipt)
    semantic = _parse_raw_semantic_output(validated["raw_semantic_output"])
    coverage = semantic.get("coverage_records")
    if not isinstance(coverage, list) or not coverage:
        raise AuditValidationError("range raw semantic output coverage_records missing")
    range_info = range_manifest.get("range") if isinstance(range_manifest, dict) else None
    if not isinstance(range_info, dict):
        raise AuditValidationError("range manifest range missing")
    expected_numbers = range_info.get("required_paragraph_numbers")
    actual_numbers = [record.get("source_paragraph_number") for record in coverage if isinstance(record, dict)]
    if not isinstance(expected_numbers, list) or len(actual_numbers) != len(coverage) or actual_numbers != expected_numbers:
        raise AuditValidationError("range coverage does not exactly match frozen range")
    quality_gate = semantic.get("quality_gate")
    if not isinstance(quality_gate, dict) or quality_gate.get("source_paragraph_count") != len(expected_numbers):
        raise AuditValidationError("range quality_gate source_paragraph_count mismatch")
    denominator = build_source_denominator(request["source"]["path"])
    normalized_records, findings, rejected = _validate_and_normalize_coverage_records(
        coverage=coverage,
        semantic=semantic,
        denominator=denominator,
        candidate_path=request["candidate"]["path"],
    )
    return {
        "context_id": validated["context_id"],
        "semantic": semantic,
        "normalized_records": normalized_records,
        "findings": findings,
        "false_positive_rejections": rejected,
    }


def _collect_and_validate_range_artifacts(
    *,
    parent_request: dict[str, Any],
    range_entries: list[dict[str, Any]],
    parent_attempt_dir: str | Path,
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    denominator = build_source_denominator(parent_request["source"]["path"])
    expected_ranges = build_fixed_ranges(denominator["paragraph_count"])
    if len(range_entries) != len(expected_ranges):
        raise AuditValidationError("aggregate completed range count mismatch")
    combined_records: list[dict[str, Any]] = []
    combined_findings: list[dict[str, Any]] = []
    combined_rejected: list[dict[str, Any]] = []
    source_notes: list[Any] = []
    artifact_rows: list[dict[str, Any]] = []
    contexts: list[str] = []
    parent_batch_id = parent_request["batch_id"]
    parent_attempt = parent_request["attempt"]
    current_attempt_dir = Path(parent_attempt_dir).expanduser().resolve()
    if current_attempt_dir.name != f"attempt-{parent_attempt:02d}" or not current_attempt_dir.is_dir():
        raise AuditValidationError("current parent attempt directory identity invalid")

    for expected_range, entry in zip(expected_ranges, range_entries):
        if entry.get("range_id") != expected_range["range_id"]:
            raise AuditValidationError("aggregate range order/identity mismatch")
        manifest_path = normalize_file(entry["range_manifest_path"])
        request_path = normalize_file(entry["request_path"])
        provider_output_path = normalize_file(entry["provider_output_path"])
        receipt_path = normalize_file(entry["receipt_path"])
        canonical_range_dir = current_attempt_dir / expected_range["range_id"]
        if canonical_range_dir.is_symlink():
            raise AuditValidationError("canonical range directory must not be a symlink")
        if not canonical_range_dir.is_dir():
            raise AuditValidationError("canonical range directory missing or not a directory")
        expected_range_dir = canonical_range_dir.resolve()
        if expected_range_dir.parent != current_attempt_dir or expected_range_dir.name != expected_range["range_id"]:
            raise AuditValidationError("canonical range directory escapes current parent attempt directory")
        artifact_paths = [Path(path).expanduser().resolve() for path in (manifest_path, request_path, provider_output_path, receipt_path)]
        if any(path.parent != expected_range_dir for path in artifact_paths):
            raise AuditValidationError("range artifacts are not bound to current parent attempt directory")
        expected_filenames = ("range-manifest.json", "request.json", "provider-output.json", "runner-receipt.json")
        if tuple(path.name for path in artifact_paths) != expected_filenames:
            raise AuditValidationError("range transport artifacts must use exact canonical filenames")
        manifest = read_json(manifest_path)
        validate_range_manifest(
            manifest,
            source_path=parent_request["source"]["path"],
            candidate_path=parent_request["candidate"]["path"],
            parent_batch_id=parent_batch_id,
            parent_attempt=parent_attempt,
            manifest_path=manifest_path,
        )
        if manifest["range"] != expected_range:
            raise AuditValidationError("aggregate range manifest is not expected frozen range")
        subrequest = read_json(request_path)
        expected_request = build_range_subcall_request(
            parent_batch_id=parent_batch_id,
            source_path=parent_request["source"]["path"],
            candidate_path=parent_request["candidate"]["path"],
            parent_attempt=parent_attempt,
            range_manifest_path=manifest_path,
        )
        expected_request["created_at"] = subrequest.get("created_at")
        if subrequest != expected_request:
            raise AuditValidationError("subcall request identity/package mismatch")
        if Path(request_path).parent != Path(manifest_path).parent:
            raise AuditValidationError("subcall request is outside current range output directory")
        provider_output = read_json(provider_output_path)
        receipt = read_json(receipt_path)
        validated = validate_range_provider_output_v2(subrequest, provider_output, receipt, manifest)
        context_id = validated["context_id"]
        if context_id in contexts:
            raise AuditValidationError("subcall context_id reused")
        contexts.append(context_id)
        combined_records.extend(validated["normalized_records"])
        combined_findings.extend(validated["findings"])
        combined_rejected.extend(validated["false_positive_rejections"])
        notes = validated["semantic"].get("source_notes")
        if isinstance(notes, list):
            source_notes.extend(notes)
        artifact_rows.append({
            "range_id": expected_range["range_id"],
            "start_paragraph": expected_range["start_paragraph"],
            "end_paragraph": expected_range["end_paragraph"],
            "subcall_audit_id": subrequest["audit_id"],
            "request_path": request_path,
            "request_sha256": sha256_file(request_path),
            "range_manifest_path": manifest_path,
            "range_manifest_sha256": sha256_file(manifest_path),
            "provider_output_path": provider_output_path,
            "provider_output_sha256": sha256_file(provider_output_path),
            "receipt_path": receipt_path,
            "receipt_sha256": sha256_file(receipt_path),
            "context_id": context_id,
        })

    actual_numbers = [record["source_paragraph_number"] for record in combined_records]
    expected_numbers = list(range(1, denominator["paragraph_count"] + 1))
    if actual_numbers != expected_numbers:
        raise AuditValidationError("aggregate coverage union is not exact global denominator")
    aggregate_manifest = {
        "schema_version": AGGREGATE_MANIFEST_SCHEMA_VERSION,
        "owner": "ronniecross-translation-audit-package",
        "parent": {
            "batch_id": parent_request["batch_id"],
            "audit_id": parent_request["audit_id"],
            "attempt": parent_attempt,
            "source": parent_request["source"],
            "candidate": parent_request["candidate"],
            "denominator": {
                "paragraph_count": denominator["paragraph_count"],
                "denominator_sha256": denominator["denominator_sha256"],
            },
        },
        "fixed_range_size": FIXED_RANGE_SIZE,
        "expected_range_ids": [item["range_id"] for item in expected_ranges],
        "completed_range_count": len(artifact_rows),
        "ranges": artifact_rows,
    }
    combined_semantic = {"source_notes": source_notes}
    return aggregate_manifest, combined_records, combined_findings, combined_rejected, combined_semantic


def aggregate_range_artifacts(
    *,
    parent_request: dict[str, Any],
    range_entries: list[dict[str, Any]],
    parent_attempt_dir: str | Path,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    aggregate_manifest, records, findings, rejected, semantic = _collect_and_validate_range_artifacts(
        parent_request=parent_request,
        range_entries=range_entries,
        parent_attempt_dir=parent_attempt_dir,
    )
    context_ids = [row["context_id"] for row in aggregate_manifest["ranges"]]
    aggregate_context_id = "multi-" + hashlib.sha256(
        json.dumps(context_ids, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:32]
    denominator = build_source_denominator(parent_request["source"]["path"])
    result, evidence = _finalize_business_result(
        request=parent_request,
        semantic=semantic,
        denominator=denominator,
        normalized_records=records,
        findings=findings,
        rejected_false_positives=rejected,
        context_id=aggregate_context_id,
        aggregate_trace={
            "schema_version": aggregate_manifest["schema_version"],
            "fixed_range_size": FIXED_RANGE_SIZE,
            "completed_range_count": aggregate_manifest["completed_range_count"],
            "context_ids": context_ids,
            "range_ids": aggregate_manifest["expected_range_ids"],
        },
    )
    return aggregate_manifest, result, evidence


def validate_aggregate_manifest(
    manifest: dict[str, Any],
    *,
    parent_request: dict[str, Any],
    range_entries: list[dict[str, Any]],
    parent_attempt_dir: str | Path,
) -> dict[str, Any]:
    expected, _, _, _, _ = _collect_and_validate_range_artifacts(
        parent_request=parent_request,
        range_entries=range_entries,
        parent_attempt_dir=parent_attempt_dir,
    )
    if manifest != expected:
        raise AuditValidationError("aggregate manifest artifact identity mismatch")
    return {"valid": True, "completed_range_count": expected["completed_range_count"]}


def result_fingerprint(result: dict[str, Any]) -> str:
    raw = json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def build_repair_request(result: dict[str, Any]) -> dict[str, Any]:
    attempt = result.get("attempt")
    if attempt not in (1, 2, 3):
        raise AuditValidationError("repair request only allowed after attempt 1/2/3")
    expected_disposition = "final_repair_required" if attempt == 3 else "repair_required"
    if result.get("verdict") != "FAIL" or result.get("release_disposition") != expected_disposition:
        raise AuditValidationError(f"repair request requires validated {expected_disposition} FAIL result")
    findings = result.get("findings")
    if not isinstance(findings, list) or not findings:
        raise AuditValidationError("repair request requires blocking findings")
    return {
        "schema_version": REPAIR_SCHEMA_VERSION,
        "batch_id": result["batch_id"],
        "from_audit_id": result["audit_id"],
        "from_attempt": attempt,
        "source": result["source"],
        "candidate": result["candidate"],
        "blocking_findings": findings,
        "repair_scope": "only_blocking_translation_findings",
        "source_notes_excluded_from_repair": True,
        "created_at": now_iso(),
    }
