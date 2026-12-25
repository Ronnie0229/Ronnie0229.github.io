#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

SHA256_RE = re.compile(r"^[a-f0-9]{64}$")

try:
    from publication_contract_invariants import validate_package_presentation_bindings
except ModuleNotFoundError:
    from scripts.publication_contract_invariants import validate_package_presentation_bindings


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read JSON {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def canonical_digest(value: Any) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _object(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


SCHEMA_KEYWORDS = {
    "$ref", "$defs", "type", "const", "enum", "minLength", "pattern", "format",
    "minimum", "required", "properties", "additionalProperties", "items",
    "minItems", "uniqueItems", "allOf", "if", "then",
}
SCHEMA_ANNOTATIONS = {"$schema", "$id", "title", "description", "default"}


def schema_definition_errors(schema: dict[str, Any], path: str = "$") -> list[str]:
    errors: list[str] = []
    for key, value in schema.items():
        if key in SCHEMA_ANNOTATIONS:
            continue
        if key not in SCHEMA_KEYWORDS:
            errors.append(f"{path}: unsupported JSON Schema keyword {key}")
            continue
        if key == "properties" and isinstance(value, dict):
            for name, child in value.items():
                if isinstance(child, dict):
                    errors.extend(schema_definition_errors(child, f"{path}.properties.{name}"))
        elif key == "$defs" and isinstance(value, dict):
            for name, child in value.items():
                if isinstance(child, dict):
                    errors.extend(schema_definition_errors(child, f"{path}.$defs.{name}"))
        elif key == "items" and isinstance(value, dict):
            errors.extend(schema_definition_errors(value, f"{path}.items"))
        elif key in {"if", "then"} and isinstance(value, dict):
            errors.extend(schema_definition_errors(value, f"{path}.{key}"))
        elif key == "allOf" and isinstance(value, list):
            for index, child in enumerate(value):
                if isinstance(child, dict):
                    errors.extend(schema_definition_errors(child, f"{path}.allOf[{index}]"))
        elif key == "format" and value != "date-time":
            errors.append(f"{path}: unsupported JSON Schema format {value}")
        elif key == "additionalProperties" and isinstance(value, dict):
            errors.append(f"{path}: schema-valued additionalProperties is not supported")
    return errors


def _type_ok(value: Any, expected: str) -> bool:
    return {
        "object": lambda v: isinstance(v, dict),
        "array": lambda v: isinstance(v, list),
        "string": lambda v: isinstance(v, str),
        "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
        "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
        "boolean": lambda v: isinstance(v, bool),
        "null": lambda v: v is None,
    }.get(expected, lambda _v: True)(value)


def validate_schema_node(value: Any, schema: dict[str, Any], root_schema: dict[str, Any], path: str, errors: list[str]) -> None:
    ref = schema.get("$ref")
    if isinstance(ref, str) and ref.startswith("#/$defs/"):
        target = root_schema.get("$defs", {}).get(ref.rsplit("/", 1)[-1])
        if not isinstance(target, dict):
            errors.append(f"{path}: unresolved schema ref {ref}")
        else:
            validate_schema_node(value, target, root_schema, path, errors)

    expected = schema.get("type")
    if isinstance(expected, str) and not _type_ok(value, expected):
        errors.append(f"{path or '$'}: expected {expected}")
        return

    if "const" in schema and value != schema["const"]:
        errors.append(f"{path or '$'}: expected const {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path or '$'}: value {value!r} is not in enum")

    if isinstance(value, str):
        if isinstance(schema.get("minLength"), int) and len(value) < schema["minLength"]:
            errors.append(f"{path}: string shorter than minLength")
        pattern = schema.get("pattern")
        if isinstance(pattern, str) and re.search(pattern, value) is None:
            errors.append(f"{path}: string does not match required pattern")
        if schema.get("format") == "date-time":
            try:
                dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
            except ValueError:
                errors.append(f"{path}: invalid date-time format")

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if isinstance(schema.get("minimum"), (int, float)) and value < schema["minimum"]:
            errors.append(f"{path}: below minimum")

    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path or '$'}: missing required field {key}")
        properties = schema.get("properties", {})
        if isinstance(properties, dict):
            for key, child in value.items():
                if key in properties and isinstance(properties[key], dict):
                    validate_schema_node(child, properties[key], root_schema, f"{path}.{key}" if path else key, errors)
                elif schema.get("additionalProperties") is False:
                    errors.append(f"{path or '$'}: unknown field {key}")

    if isinstance(value, list):
        if isinstance(schema.get("minItems"), int) and len(value) < schema["minItems"]:
            errors.append(f"{path}: fewer than minItems")
        if schema.get("uniqueItems") is True:
            try:
                if len({json.dumps(item, sort_keys=True, ensure_ascii=False) for item in value}) != len(value):
                    errors.append(f"{path}: items must be unique")
            except TypeError:
                errors.append(f"{path}: items are not JSON values")
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for index, item in enumerate(value):
                validate_schema_node(item, item_schema, root_schema, f"{path}[{index}]", errors)

    for condition in schema.get("allOf", []):
        if not isinstance(condition, dict):
            continue
        if_schema = condition.get("if")
        then_schema = condition.get("then")
        if isinstance(if_schema, dict) and isinstance(then_schema, dict):
            condition_errors: list[str] = []
            validate_schema_node(value, if_schema, root_schema, path, condition_errors)
            if not condition_errors:
                validate_schema_node(value, then_schema, root_schema, path, errors)


def resolve_ref(raw: Any, root: Path, label: str, errors: list[str]) -> Path | None:
    if not isinstance(raw, str) or not raw.strip():
        errors.append(f"{label}: missing path")
        return None
    candidate = Path(raw).expanduser()
    if not candidate.is_absolute():
        candidate = root / candidate
    try:
        resolved = candidate.resolve(strict=True)
    except OSError:
        errors.append(f"{label}: referenced file does not exist: {candidate}")
        return None
    try:
        resolved.relative_to(root.resolve(strict=True))
    except (ValueError, OSError):
        errors.append(f"{label}: path escapes content root: {resolved}")
        return None
    if not resolved.is_file():
        errors.append(f"{label}: path is not a regular file: {resolved}")
        return None
    return resolved


def check_sha(path: Path | None, expected: Any, label: str, errors: list[str]) -> None:
    if path is None:
        return
    if not isinstance(expected, str) or not re.fullmatch(r"[a-f0-9]{64}", expected):
        errors.append(f"{label}: missing or malformed SHA-256")
    elif sha256(path) != expected:
        errors.append(f"{label}: SHA-256 mismatch")


def validate_max_audit_policy_fidelity_binding(
    fidelity: dict[str, Any], candidate_sha: str, source_sha: str, root: Path,
    presentation_pair_path: Path | None, errors: list[str]
) -> None:
    repair = _object(fidelity.get("repair_release"))

    def ref_path(key: str, sha_key: str, label: str) -> Path | None:
        path = resolve_ref(repair.get(key), root, label, errors)
        check_sha(path, repair.get(sha_key), label, errors)
        return path

    def workspace_path_matches(raw: Any, target: Path | None) -> bool:
        if not isinstance(raw, str) or not raw.strip() or target is None:
            return False
        value = raw.split("]/", 1)[1] if raw.startswith("[workspace:") and "]/" in raw else raw
        try:
            path = Path(value)
            resolved = path.resolve(strict=True) if path.is_absolute() else (root / path).resolve(strict=True)
            return resolved == target
        except (OSError, RuntimeError, ValueError):
            return False

    state_path = ref_path("state_path", "state_sha256", "translation_fidelity.repair.state")
    result_path = ref_path("attempt3_result_path", "attempt3_result_sha256", "translation_fidelity.repair.attempt3_result")
    evidence_path = ref_path("attempt3_evidence_path", "attempt3_evidence_sha256", "translation_fidelity.repair.attempt3_evidence")
    final_pair_path = ref_path("final_paired_package_path", "final_paired_package_sha256", "translation_fidelity.repair.final_pair")
    receipt_pair_path = resolve_ref(fidelity.get("paired_package_path"), root, "translation_fidelity.paired_package", errors)
    check_sha(receipt_pair_path, fidelity.get("paired_package_sha256"), "translation_fidelity.paired_package", errors)
    source_records_path = ref_path("source_records_path", "source_records_sha256", "translation_fidelity.repair.source_records")
    final_records_path = ref_path("final_candidate_records_path", "final_candidate_records_sha256", "translation_fidelity.repair.final_candidate_records")
    if not all((state_path, result_path, evidence_path, final_pair_path, receipt_pair_path, source_records_path, final_records_path)):
        return

    try:
        state = _object(read_json(state_path))
        result = _object(read_json(result_path))
        evidence = _object(read_json(evidence_path))
        final_pair = _object(read_json(final_pair_path))
    except (OSError, ValueError, TypeError) as exc:
        errors.append(f"translation fidelity max-audit evidence could not be read: {exc}")
        return

    blocking = _object(state.get("attempt3_blocking_provenance"))
    state_repair = _object(state.get("final_repair_provenance"))
    findings = blocking.get("findings")
    mapping = state_repair.get("repair_mapping")
    count = repair.get("attempt3_blocking_count")
    state_history = state.get("history")
    events = [
        item for item in state_history
        if isinstance(item, dict)
        and item.get("event") == "paired_audit_result_and_evidence_accepted"
        and item.get("attempt") == 3
        and item.get("audit_id") == repair.get("attempt3_audit_id")
        and item.get("candidate_sha256") == repair.get("attempt3_candidate_sha256")
        and item.get("pair_set_sha256") == repair.get("attempt3_pair_set_sha256")
        and item.get("release_disposition") == "final_repair_required"
        and item.get("blocking_count") == count
    ] if isinstance(state_history, list) else []
    require = lambda condition, message: errors.append(message) if not condition else None

    require(state.get("schema_version") == "translation-fidelity-orchestration-state/v1", "translation fidelity repair state schema mismatch")
    require(state.get("status") == "release_ready" and state.get("release_disposition") == "pass_by_max_audit_policy", "translation fidelity repair state is not max-audit release-ready")
    require(_object(state.get("candidate")).get("sha256") == candidate_sha == repair.get("final_candidate_sha256"), "translation fidelity final candidate identity mismatch")
    require(_object(state.get("source")).get("sha256") == source_sha, "translation fidelity repair source identity mismatch")
    require(state_repair.get("from_attempt") == 3, "translation fidelity repair origin attempt mismatch")
    require(state_repair.get("from_attempt3_candidate_sha256") == repair.get("attempt3_candidate_sha256"), "translation fidelity attempt-03 candidate provenance mismatch")
    require(state_repair.get("from_attempt3_pair_set_sha256") == repair.get("attempt3_pair_set_sha256"), "translation fidelity attempt-03 pair-set provenance mismatch")
    require(state_repair.get("final_pair_set_sha256") == repair.get("final_pair_set_sha256") == state.get("current_pair_set_sha256"), "translation fidelity final pair-set mismatch")
    require(state_repair.get("attempt4_started") is False and repair.get("attempt4_started") is False, "translation fidelity attempt-04 status mismatch")
    require(type(state.get("repair_count")) is int and state.get("repair_count") == repair.get("repair_count"), "translation fidelity repair count mismatch")
    require(type(count) is int and count > 0 and isinstance(findings, list) and len(findings) == count and all(isinstance(item, dict) for item in findings), "translation fidelity original blocking denominator mismatch")
    require(isinstance(mapping, list) and mapping == repair.get("repair_mapping") and len(mapping) == count and all(isinstance(item, dict) for item in mapping), "translation fidelity final repair mapping mismatch")
    require(len(events) == 1, "translation fidelity accepted attempt-03 event is not unique")
    if len(events) == 1:
        event = events[0]
        require(event.get("result_sha256") == repair.get("attempt3_result_sha256") == sha256(result_path), "translation fidelity attempt-03 result event SHA mismatch")
        require(event.get("evidence_sha256") == repair.get("attempt3_evidence_sha256") == sha256(evidence_path), "translation fidelity attempt-03 evidence event SHA mismatch")
        require(workspace_path_matches(event.get("result_path"), result_path), "translation fidelity attempt-03 result locator mismatch")
        require(workspace_path_matches(event.get("evidence_path"), evidence_path), "translation fidelity attempt-03 evidence locator mismatch")
    require(result.get("schema_version") == "sermon-paired-record-review-result/v1", "translation fidelity original reviewer result schema mismatch")
    require(evidence.get("schema_version") == "sermon-paired-record-review-evidence/v1" and evidence.get("evidence_grade") == "E1", "translation fidelity original evidence is not E1")
    require(result.get("audit_id") == repair.get("attempt3_audit_id") == evidence.get("audit_id"), "translation fidelity attempt-03 audit identity mismatch")
    require(result.get("pair_set_sha256") == repair.get("attempt3_pair_set_sha256") == evidence.get("pair_set_sha256"), "translation fidelity attempt-03 pair-set identity mismatch")
    require(evidence.get("attempt") == 3 and evidence.get("source_sha256") == source_sha, "translation fidelity attempt-03 evidence source/attempt mismatch")
    require(evidence.get("candidate_sha256") == repair.get("attempt3_candidate_sha256"), "translation fidelity attempt-03 evidence candidate mismatch")
    accepted_fingerprints = state.get("accepted_result_fingerprints")
    require(canonical_digest(result) == blocking.get("result_fingerprint") and isinstance(accepted_fingerprints, list) and blocking.get("result_fingerprint") in accepted_fingerprints, "translation fidelity accepted reviewer fingerprint mismatch")
    result_rows = result.get("records")
    evidence_rows = evidence.get("records")
    final_rows = final_pair.get("records")
    require(type(final_pair.get("record_count")) is int and final_pair.get("record_count") == evidence.get("record_count"), "translation fidelity final pair denominator mismatch")
    valid_rows = all(isinstance(rows, list) and all(isinstance(row, dict) for row in rows) for rows in (result_rows, evidence_rows, final_rows))
    require(valid_rows and len(result_rows) == len(evidence_rows) == len(final_rows) == final_pair.get("record_count"), "translation fidelity original/final record rows mismatch")
    if valid_rows and len(result_rows) == len(evidence_rows) == len(final_rows):
        for old, ev, new in zip(result_rows, evidence_rows, final_rows):
            require(old.get("record_id") == ev.get("record_id") == new.get("record_id") and old.get("status") == ev.get("status"), "translation fidelity row identity/status mismatch")
        actual = [{"finding_id": f"record-{row.get('record_id')}", "record_id": row.get("record_id")} for row in result_rows if row.get("status") != "complete"]
        require(actual == mapping, "translation fidelity repair mapping does not match original E1 blocking rows")
    require(final_pair.get("schema_version") == "sermon-paired-record-audit-package/v1", "translation fidelity final paired package schema mismatch")
    require(receipt_pair_path == final_pair_path and presentation_pair_path is not None and final_pair_path == presentation_pair_path, "translation fidelity final paired package is not the Presentation-bound paired package")
    require(workspace_path_matches(state.get("current_paired_package_path"), final_pair_path), "translation fidelity state final paired-package locator mismatch")
    source_records_identity = _object(state_repair.get("source_records_identity"))
    final_records_identity = _object(state_repair.get("final_candidate_records_identity"))
    require(workspace_path_matches(source_records_identity.get("path"), source_records_path), "translation fidelity source-record locator mismatch")
    require(workspace_path_matches(final_records_identity.get("path"), final_records_path), "translation fidelity final-record locator mismatch")
    require(_object(final_pair.get("candidate")).get("sha256") == candidate_sha, "translation fidelity final paired package candidate mismatch")
    require(_object(final_pair.get("source")).get("sha256") == source_sha, "translation fidelity final paired package source mismatch")
    require(final_pair.get("pair_set_sha256") == repair.get("final_pair_set_sha256"), "translation fidelity final paired package pair-set mismatch")
    require(fidelity.get("fidelity_status") == "pass_by_max_audit_policy" and fidelity.get("release_basis") == "final_repair_after_max_audit", "translation fidelity release basis mismatch")
    require(fidelity.get("candidate_sha256") == candidate_sha and fidelity.get("source_sha256") == source_sha, "translation fidelity receipt candidate/source mismatch")
    require(fidelity.get("paired_package_sha256") == repair.get("final_paired_package_sha256"), "translation fidelity final pair SHA binding mismatch")
    require(repair.get("attempt3_candidate_sha256") != candidate_sha, "translation fidelity must preserve distinct pre-repair and final candidate identities")
    require(repair.get("attempt3_pair_set_sha256") != repair.get("final_pair_set_sha256"), "translation fidelity must preserve distinct pre-repair and final pair-set identities")
    require(source_records_identity.get("sha256") == repair.get("source_records_sha256"), "translation fidelity source-record identity mismatch")
    require(final_records_identity.get("sha256") == repair.get("final_candidate_records_sha256"), "translation fidelity final-record identity mismatch")
    require(source_records_path.is_file() and final_records_path.is_file(), "translation fidelity record identity files missing")


def validate_owner_gate_binding(
    package: dict[str, Any],
    paired_path: Path | None,
    root: Path,
    errors: list[str],
) -> bool | None:
    metadata = _object(package.get("metadata"))
    if metadata.get("owner_gate_binding_version") is None:
        return None
    attestation = _object(package.get("owner_gate_attestations"))
    subject = _object(attestation.get("subject"))
    gates = _object(attestation.get("gates"))
    candidate_sha = _object(package.get("official_chinese")).get("sha256")
    prepublish_sha = _object(package.get("prepublish")).get("sha256")
    expected_language = metadata.get("source_language")
    expected_payload = {
        key: value for key, value in package.items()
        if key != "owner_gate_attestations"
    }
    valid = True

    def require(condition: bool, message: str) -> None:
        nonlocal valid
        if not condition:
            errors.append(message)
            valid = False

    require(attestation.get("interface") == "ronniecross-owner-gate-attestations", "owner gate attestation interface mismatch")
    require(attestation.get("version") == metadata.get("owner_gate_binding_version"), "owner gate attestation version mismatch")
    require(subject.get("content_type") == package.get("content_type"), "owner gate content_type binding mismatch")
    require(expected_language in {"zh", "en", "ja", "other"}, "Owner-bound package metadata.source_language is missing or invalid")
    require(subject.get("source_language") == expected_language, "owner gate source_language binding mismatch")
    require(subject.get("translation_status") == package.get("translation_status"), "owner gate translation_status binding mismatch")
    require(
        (package.get("translation_status") == "not_translated" and expected_language == "zh")
        or (package.get("translation_status") == "translated" and expected_language in {"en", "ja", "other"}),
        "Owner-bound package source_language and translation_status combination is invalid",
    )
    require(subject.get("candidate_sha256") == candidate_sha, "owner gate candidate SHA does not match official Chinese")
    require(subject.get("prepublish_sha256") == prepublish_sha, "owner gate prepublish SHA does not match package")
    require(subject.get("package_payload_sha256") == canonical_digest(expected_payload), "owner gate package payload digest mismatch")

    required = {"intake_move"}
    if package.get("content_type") == "sermon":
        required.add("project_bible")
        if expected_language == "zh":
            required.add("source_coverage")
    if package.get("translation_status") == "translated":
        required.add("translation_fidelity")
    require(set(gates.keys()) == required, "owner gate receipts do not exactly match the applicable gate matrix")

    intake = _object(gates.get("intake_move"))
    require(intake.get("status") == "PASS", "Intake Move receipt is not PASS")
    require(bool(SHA256_RE.fullmatch(str(intake.get("evidence_sha256", "")))), "Intake Move evidence SHA is malformed")
    require(bool(SHA256_RE.fullmatch(str(intake.get("manifest_sha256", "")))), "Intake Move manifest SHA is malformed")

    for gate_name in ("project_bible", "source_coverage", "translation_fidelity"):
        gate = _object(gates.get(gate_name))
        if not gate:
            continue
        require(gate.get("status") == "PASS", f"{gate_name} receipt is not PASS")
        require(gate.get("candidate_sha256") == candidate_sha, f"{gate_name} candidate SHA mismatch")
        require(bool(SHA256_RE.fullmatch(str(gate.get("evidence_sha256", "")))), f"{gate_name} evidence SHA is malformed")
    bible = _object(gates.get("project_bible"))
    if bible:
        require(bool(SHA256_RE.fullmatch(str(bible.get("project_bible_sha256", "")))), "Project Bible dataset SHA is malformed")
    coverage = _object(gates.get("source_coverage"))
    if coverage:
        require(bool(SHA256_RE.fullmatch(str(coverage.get("source_inventory_sha256", "")))), "Source Coverage inventory SHA is malformed")
        require(type(coverage.get("source_record_count")) is int and coverage.get("source_record_count", 0) > 0, "Source Coverage denominator is invalid")
    fidelity = _object(gates.get("translation_fidelity"))
    if fidelity:
        require(fidelity.get("fidelity_status") == package.get("fidelity_status"), "translation fidelity status does not match package")
        require(fidelity.get("source_sha256") == _object(package.get("english_source")).get("sha256"), "translation fidelity source SHA does not match package English source")
        if metadata.get("owner_gate_binding_version") == "1.0":
            require(
                paired_path is not None and fidelity.get("paired_package_sha256") == sha256(paired_path),
                "translation fidelity paired-package SHA does not match presentation evidence",
            )
        elif metadata.get("owner_gate_binding_version") == "1.1":
            evidence_path = resolve_ref(fidelity.get("evidence_path"), root, "translation_fidelity.evidence", errors)
            result_path = resolve_ref(fidelity.get("result_path"), root, "translation_fidelity.result", errors)
            reviewer_result_path = resolve_ref(fidelity.get("reviewer_result_path"), root, "translation_fidelity.reviewer_result", errors)
            fidelity_pair_path = resolve_ref(fidelity.get("paired_package_path"), root, "translation_fidelity.paired_package", errors)
            check_sha(evidence_path, fidelity.get("evidence_sha256"), "translation_fidelity.evidence", errors)
            check_sha(result_path, fidelity.get("result_sha256"), "translation_fidelity.result", errors)
            check_sha(reviewer_result_path, fidelity.get("reviewer_result_sha256"), "translation_fidelity.reviewer_result", errors)
            check_sha(fidelity_pair_path, fidelity.get("paired_package_sha256"), "translation_fidelity.paired_package", errors)
            if evidence_path and result_path and reviewer_result_path and fidelity_pair_path:
                try:
                    evidence = read_json(evidence_path)
                    accepted_result = read_json(result_path)
                    reviewer_result = read_json(reviewer_result_path)
                    fidelity_pair = read_json(fidelity_pair_path)
                    pair_set_sha = fidelity_pair.get("pair_set_sha256")
                    count = fidelity_pair.get("record_count")
                    evidence_rows = evidence.get("records")
                    reviewer_rows = reviewer_result.get("records")
                    aggregate = _object(accepted_result.get("aggregate"))
                    require(fidelity_pair.get("schema_version") == "translation-paired-record-audit-package/v1", "translation fidelity paired package schema invalid")
                    require(fidelity_pair.get("candidate", {}).get("sha256") == candidate_sha, "translation fidelity paired package candidate mismatch")
                    require(fidelity_pair.get("source", {}).get("sha256") == fidelity.get("source_sha256"), "translation fidelity paired package source mismatch")
                    require(evidence.get("schema_version") == "sermon-paired-record-review-evidence/v1", "translation fidelity E1 evidence schema invalid")
                    require(evidence.get("evidence_grade") == "E1", "translation fidelity evidence grade is not E1")
                    require(evidence.get("audit_id") == reviewer_result.get("audit_id") == accepted_result.get("audit_id") == fidelity_pair.get("audit_id"), "translation fidelity audit identity mismatch")
                    require(evidence.get("pair_set_sha256") == reviewer_result.get("pair_set_sha256") == accepted_result.get("pair_set_sha256") == pair_set_sha, "translation fidelity pair-set identity mismatch")
                    require(evidence.get("source_sha256") == fidelity.get("source_sha256"), "translation fidelity evidence source SHA mismatch")
                    require(evidence.get("candidate_sha256") == candidate_sha, "translation fidelity evidence candidate SHA mismatch")
                    require(type(count) is int and count > 0 and evidence.get("record_count") == count, "translation fidelity evidence denominator mismatch")
                    require(isinstance(evidence_rows, list) and isinstance(reviewer_rows, list) and len(evidence_rows) == len(reviewer_rows) == count, "translation fidelity reviewer row count mismatch")
                    require(aggregate.get("blocking_count") == 0 and aggregate.get("reviewed_count") == count and aggregate.get("disposition") == "complete_non_blocking", "translation fidelity accepted result aggregate is not release-ready")
                    for evidence_row, reviewer_row in zip(evidence_rows, reviewer_rows):
                        require(evidence_row.get("record_id") == reviewer_row.get("record_id") and evidence_row.get("status") == reviewer_row.get("status"), "translation fidelity result/evidence row binding mismatch")
                except (OSError, ValueError, TypeError, AttributeError) as exc:
                    errors.append(f"translation fidelity evidence files could not be validated: {exc}")
                    valid = False
        elif metadata.get("owner_gate_binding_version") == "1.2":
            validate_max_audit_policy_fidelity_binding(fidelity, str(candidate_sha), str(_object(package.get("english_source")).get("sha256")), root, paired_path, errors)
        else:
            require(False, "unsupported owner gate binding version")
    return valid


def validate_v13(package_path: Path, schema_path: Path, content_root: Path) -> dict[str, Any]:
    errors: list[str] = []
    checks: dict[str, bool] = {}
    try:
        package = read_json(package_path)
        schema = read_json(schema_path)
    except ValueError as exc:
        return {"interface": "website-publication-package-consumer-validation", "version": "1.0", "read_only": True, "pass": False, "checks": {}, "errors": [str(exc)]}

    errors.extend(schema_definition_errors(schema))
    validate_schema_node(package, schema, schema, "", errors)
    checks["schema_valid"] = not errors
    if errors:
        return {
            "interface": "website-publication-package-consumer-validation",
            "version": "1.0",
            "contract_version": "1.3",
            "contract": str(package_path),
            "consumer": "个人网页项目",
            "read_only": True,
            "pass": False,
            "checks": checks,
            "errors": errors,
        }
    root = content_root.resolve(strict=True)
    file_paths: dict[str, Path | None] = {}
    for label in ("prepublish", "official_chinese", "english_source"):
        entry = package.get(label)
        path = resolve_ref(entry.get("path") if isinstance(entry, dict) else None, root, label, errors)
        file_paths[label] = path
        check_sha(path, entry.get("sha256") if isinstance(entry, dict) else None, label, errors)
    presentation = package.get("presentation", {})
    manifest_path = resolve_ref(presentation.get("manifest"), root, "presentation.manifest", errors)
    artifact_path = resolve_ref(presentation.get("artifact"), root, "presentation.artifact", errors)
    check_sha(manifest_path, presentation.get("manifest_sha256"), "presentation.manifest", errors)
    check_sha(artifact_path, presentation.get("artifact_sha256"), "presentation.artifact", errors)

    manifest: dict[str, Any] | None = None
    report: dict[str, Any] | None = None
    paired: dict[str, Any] | None = None
    report_path: Path | None = None
    paired_path: Path | None = None
    if manifest_path:
        try:
            manifest = read_json(manifest_path)
        except ValueError as exc:
            errors.append(str(exc))
    if manifest is not None:
        presentation_schema_path = schema_path.with_name("content-presentation-v1.schema.json")
        try:
            presentation_schema = read_json(presentation_schema_path)
            errors.extend(schema_definition_errors(presentation_schema, "$presentation"))
            validate_schema_node(manifest, presentation_schema, presentation_schema, "manifest", errors)
        except ValueError as exc:
            errors.append(str(exc))
        validator = _object(manifest.get("validator"))
        if validator.get("name") != "content-presentation-validator" or validator.get("version") != "1.0.0":
            errors.append("manifest validator identity/version mismatch")
        report_path = resolve_ref(validator.get("report_path"), root, "validator.report", errors)
        check_sha(report_path, validator.get("report_sha256"), "validator.report", errors)
        if report_path:
            try:
                report = read_json(report_path)
            except ValueError as exc:
                errors.append(str(exc))
        paired_ref = _object(report.get("paired_package")) if isinstance(report, dict) else {}
        paired_path = resolve_ref(paired_ref.get("path"), root, "paired_package", errors)
        check_sha(paired_path, paired_ref.get("sha256"), "paired_package", errors)
        if paired_path:
            try:
                paired = read_json(paired_path)
            except ValueError as exc:
                errors.append(str(exc))

    identity_paths = [file_paths.get("official_chinese"), artifact_path, manifest_path, report_path, paired_path]
    existing_identity_paths = [path for path in identity_paths if path is not None]
    checks["five_identity_paths_distinct"] = len(existing_identity_paths) == 5 and len(set(existing_identity_paths)) == 5
    if not checks["five_identity_paths_distinct"]:
        errors.append("candidate, artifact, manifest, validator report and paired package must be five distinct files")

    if manifest is not None and report is not None and paired is not None:
        try:
            errors.extend(validate_package_presentation_bindings(package, manifest))
        except (KeyError, TypeError, AttributeError, ValueError) as exc:
            errors.append(f"cross-document presentation binding validation failed closed: {exc}")
        identity = _object(manifest.get("record_identity"))
        manifest_candidate = _object(manifest.get("candidate"))
        manifest_artifact = _object(manifest.get("artifact"))
        report_candidate = _object(report.get("candidate"))
        report_artifact = _object(report.get("artifact"))
        report_paired = _object(report.get("paired_package"))
        paired_candidate = _object(paired.get("candidate"))
        official_candidate = _object(package.get("official_chinese"))
        records = paired.get("records")
        ids = identity.get("record_ids")
        if not isinstance(records, list) or not isinstance(ids, list):
            errors.append("paired package records and manifest record_ids are required")
        else:
            expected_ids = [f"r-{record.get('record_id'):03d}" for record in records if isinstance(record, dict) and type(record.get("record_id")) is int]
            if len(expected_ids) != len(records) or ids != expected_ids:
                errors.append("manifest record_ids do not match paired package record order")
            if type(identity.get("record_count")) is not int or type(paired.get("record_count")) is not int or identity.get("record_count") != len(records) or paired.get("record_count") != len(records):
                errors.append("record count does not match paired package records")
            if identity.get("record_order_sha256") != canonical_digest(ids):
                errors.append("record_order_sha256 mismatch")
        if report.get("status") != "PASS" or report.get("presentation_status") != "mechanically_verified":
            errors.append("validator report is not a PASS mechanically_verified report")
        if report.get("content_type") != package.get("content_type") or report.get("profile") != presentation.get("profile"):
            errors.append("validator report content_type/profile mismatch")
        if report_candidate.get("path") != manifest_candidate.get("path"):
            errors.append("validator report candidate path mismatch")
        if report_candidate.get("sha256") != official_candidate.get("sha256"):
            errors.append("validator report candidate SHA mismatch")
        if report_artifact.get("path") != manifest_artifact.get("path"):
            errors.append("validator report artifact path mismatch")
        if report_artifact.get("sha256") != presentation.get("artifact_sha256"):
            errors.append("validator report artifact SHA mismatch")
        if report.get("record_identity") != identity:
            errors.append("validator report record_identity mismatch")
        if report.get("allowed_transformations_used") != manifest.get("allowed_transformations"):
            errors.append("validator report allowed transformations mismatch")
        if report.get("restored_record_count") != paired.get("record_count"):
            errors.append("validator report restored record count mismatch")
        if report_paired.get("sha256") != (sha256(paired_path) if paired_path else None):
            errors.append("validator report paired package SHA mismatch")
        if report_paired.get("pair_set_sha256") != paired.get("pair_set_sha256"):
            errors.append("validator report paired package pair_set mismatch")
        if report_paired.get("audit_id") != paired.get("audit_id"):
            errors.append("validator report paired package audit_id mismatch")
        if paired.get("pair_set_sha256") != identity.get("pair_set_sha256"):
            errors.append("paired package pair_set_sha256 does not match manifest identity")
        if paired_candidate.get("path") != manifest_candidate.get("path"):
            errors.append("paired package candidate path does not match manifest candidate")
        if paired_candidate.get("sha256") != official_candidate.get("sha256"):
            errors.append("paired package candidate SHA does not match official Chinese SHA")

    # The prepublish body must be exactly the bound presentation artifact; frontmatter is metadata only.
    prepublish_path = file_paths.get("prepublish")
    if prepublish_path and artifact_path:
        text = prepublish_path.read_text(encoding="utf-8-sig")
        if not text.startswith("---\n") and not text.startswith("---\r\n"):
            errors.append("prepublish Markdown must contain frontmatter")
        else:
            lines = text.splitlines(keepends=True)
            closing = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
            if closing is None:
                errors.append("prepublish frontmatter is not closed")
            else:
                body_lines = lines[closing + 1:]
                if body_lines and not body_lines[0].strip():
                    body_lines = body_lines[1:]
                body = "".join(body_lines)
                artifact_text = artifact_path.read_text(encoding="utf-8-sig")
                if body != artifact_text:
                    errors.append("prepublish body is not text-identical to the bound presentation artifact")

    # Website verifies TTS display normalization; it never rewrites frozen candidate bytes.
    if artifact_path:
        try:
            try:
                from scripture_reference_normalizer import find_compact_chinese_references, normalize_scripture_references
            except ModuleNotFoundError:
                from scripts.scripture_reference_normalizer import find_compact_chinese_references, normalize_scripture_references
            artifact_text = artifact_path.read_text(encoding="utf-8-sig")
            compact = find_compact_chinese_references(artifact_text)
            normalized = normalize_scripture_references(artifact_text)
            english_compact = re.findall(
                r"(?i)\b(?:Genesis|Gen|Exodus|Exod?|Ex|Leviticus|Lev|Numbers|Num|Deuteronomy|Deut|Deu|Joshua|Josh|Judges|Judg|Jdg|Ruth|1\s*Samuel|2\s*Samuel|1\s*Sam|2\s*Sam|1\s*Kings|2\s*Kings|1\s*Kin|2\s*Kin|1\s*Chronicles|2\s*Chronicles|1\s*Chron|2\s*Chron|1\s*Chr|2\s*Chr|Ezra|Nehemiah|Neh|Esther|Esth|Job|Psalms?|Ps|Proverbs|Prov|Ecclesiastes|Eccl|Song\s+of\s+(?:Solomon|Songs)|Canticles|Isaiah|Isa|Jeremiah|Jer|Lamentations|Lam|Ezekiel|Ezek|Daniel|Dan|Hosea|Hos|Joel|Amos|Obadiah|Obad|Jonah|Micah|Mic|Nahum|Nah|Habakkuk|Hab|Zephaniah|Zeph|Haggai|Hag|Zechariah|Zech|Malachi|Mal|Matthew|Matt|Mt|Mark|Mk|Luke|Lk|John|Jn|Acts|Romans|Rom|1\s*Corinthians|2\s*Corinthians|1\s*Cor|2\s*Cor|Galatians|Gal|Ephesians|Eph|Philippians|Phil|Colossians|Col|1\s*Thessalonians|2\s*Thessalonians|1\s*Thess|2\s*Thess|1\s*Timothy|2\s*Timothy|1\s*Tim|2\s*Tim|Titus|Tit|Philemon|Phlm|Hebrews|Heb|James|Jas|1\s*Peter|2\s*Peter|1\s*Pet|2\s*Pet|1\s*John|2\s*John|3\s*John|Jude|Revelation|Rev)\.?\s+\d{1,3}\s*:\s*\d{1,3}",
                artifact_text,
            )
            if compact or normalized != artifact_text or english_compact:
                errors.append(f"presentation contains compact/non-normalized scripture references: Chinese={compact[:8]}, English={english_compact[:8]}")
        except Exception as exc:
            errors.append(f"scripture display normalizer unavailable or failed: {exc}")

    content_type = package.get("content_type")
    fidelity = package.get("fidelity_status")
    translation = package.get("translation_status")
    checks["translation_fidelity_pair_valid"] = (
        (translation == "translated" and fidelity in {"independently_verified", "pass_by_max_audit_policy", "authorized_exception"})
        or (translation == "not_translated" and fidelity == "not_required")
    )
    if not checks["translation_fidelity_pair_valid"]:
        errors.append("translation_status and fidelity_status combination is invalid")

    checks["archive_semantics_valid"] = (
        (content_type == "share" and package.get("archive_status") == "not_applicable")
        or (content_type == "sermon" and package.get("archive_status") in {"pending", "archived", "pending_mount", "verification_failed"})
    )
    if not checks["archive_semantics_valid"]:
        errors.append("archive_status does not match content_type semantics")

    owner_gate_binding = validate_owner_gate_binding(package, paired_path, root, errors)
    checks["owner_gate_binding_present"] = owner_gate_binding is not None
    checks["owner_gate_binding_valid"] = owner_gate_binding is not False

    passed = not errors
    return {
        "interface": "website-publication-package-consumer-validation",
        "version": "1.0",
        "contract_version": "1.3",
        "contract": str(package_path),
        "consumer": "个人网页项目",
        "read_only": True,
        "pass": passed,
        "checks": checks,
        "errors": errors,
        "normalized": {
            "slug": package.get("metadata", {}).get("slug"),
            "content_type": content_type,
            "profile": presentation.get("profile"),
            "notification_policy": package.get("notification_policy"),
            "archive_status": package.get("archive_status"),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only Website validation for website-publication-package/v1.3.")
    parser.add_argument("--contract", required=True, type=Path)
    parser.add_argument("--schema", required=True, type=Path)
    parser.add_argument("--content-root", required=True, type=Path)
    args = parser.parse_args()
    try:
        report = validate_v13(args.contract, args.schema, args.content_root)
    except (OSError, ValueError) as exc:
        report = {"interface": "website-publication-package-consumer-validation", "version": "1.0", "read_only": True, "pass": False, "checks": {}, "errors": [str(exc)]}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report.get("pass") is True else 1


if __name__ == "__main__":
    raise SystemExit(main())
