from __future__ import annotations

import hashlib
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TARGET = ROOT / "scripts" / "read_aloud_s4_runner.py"
EXPECTED_SHA256 = "9e693b860b55776b59dc4c797c052d9cf662bb348c07414c0e0f5697cfac88ed"


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one source match, got {count}")
    return source.replace(old, new, 1)


raw = TARGET.read_bytes()
actual = hashlib.sha256(raw).hexdigest()
if actual != EXPECTED_SHA256:
    raise RuntimeError(f"source SHA mismatch: {actual}")
source = raw.decode("utf-8")

old_constants = (
    'SCHEMA = "ronniecross-readaloud-generation-operation/v1"\n'
    'VOICE_CONTRACT_ID = "' + "VOICE" + "_AI_LOCAL_HTTP_" + "V1" + '"'
)
new_constants = (
    'LEGACY_SCHEMA = "ronniecross-readaloud-generation-operation/v1"\n'
    'SCHEMA = "ronniecross-readaloud-generation-operation/v2"\n'
    'LEGACY_VOICE_CONTRACT_ID = "VOICE" + "_AI_LOCAL_HTTP_" + "V1"\n'
    'VOICE_CONTRACT_ID = "VOICE" + "_AI_TTS_" + "CONSUMER_CONTRACT_" + "V2"\n'
    'SUPPORTED_LANGUAGE_MODES = frozenset({"zh", "ja", "zh-ja-mixed"})\n'
    'MAX_V2_CHUNKS = 512'
)
source = replace_once(source, old_constants, new_constants, "contract constants")

source = replace_once(
    source,
    'from pathlib import Path, PurePosixPath\nfrom typing import Any, Protocol',
    'from pathlib import Path, PurePosixPath\nfrom typing import Any, Protocol\n\n'
    'import sys\nsys.path.insert(0, str(Path(__file__).resolve().parent))\n'
    'from read_aloud_s4_v2_provider import HttpVoiceProvider, child_request_id',
    "provider import",
)

source = replace_once(
    source,
    '    def speech(self, text: str, request_id: str) -> dict[str, Any]: ...',
    '    def speech(self, text: str, request_id: str, language: str = "zh") -> dict[str, Any]: ...',
    "provider protocol",
)

old_descriptor = '''def canonical_descriptor(descriptor: dict[str, str]) -> bytes:
    required = {
        "schema",
        "authorization_ref",
        "generation_epoch",
        "operation_id",
        "article_id",
        "render_sha256",
        "voice_contract_id",
    }
    if set(descriptor) != required:
        raise RunnerError("DESCRIPTOR_SCHEMA_INVALID")
    if descriptor["schema"] != SCHEMA:
        raise RunnerError("DESCRIPTOR_SCHEMA_INVALID")
    if descriptor["voice_contract_id"] != VOICE_CONTRACT_ID:
        raise RunnerError("VOICE_CONTRACT_ID_INVALID")
    if not re.fullmatch(r"[0-9a-f]{64}", descriptor["render_sha256"]):
        raise RunnerError("RENDER_SHA256_INVALID")
    for key, value in descriptor.items():
        if not isinstance(value, str) or not value:
            raise RunnerError("DESCRIPTOR_FIELD_INVALID", key)
    return json.dumps(
        descriptor, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("utf-8")
'''
new_descriptor = '''def canonical_descriptor(descriptor: dict[str, str]) -> bytes:
    if not isinstance(descriptor, dict):
        raise RunnerError("DESCRIPTOR_SCHEMA_INVALID")
    common = {
        "schema", "authorization_ref", "generation_epoch", "operation_id",
        "article_id", "render_sha256", "voice_contract_id",
    }
    schema = descriptor.get("schema")
    if schema == LEGACY_SCHEMA:
        required = common
        expected_contract = LEGACY_VOICE_CONTRACT_ID
    elif schema == SCHEMA:
        required = common | {"language"}
        expected_contract = VOICE_CONTRACT_ID
    else:
        raise RunnerError("DESCRIPTOR_SCHEMA_INVALID")
    if set(descriptor) != required:
        raise RunnerError("DESCRIPTOR_SCHEMA_INVALID")
    for key, value in descriptor.items():
        if not isinstance(value, str) or not value:
            raise RunnerError("DESCRIPTOR_FIELD_INVALID", key)
    if descriptor["voice_contract_id"] != expected_contract:
        raise RunnerError("VOICE_CONTRACT_ID_INVALID")
    if not re.fullmatch(r"[0-9a-f]{64}", descriptor["render_sha256"]):
        raise RunnerError("RENDER_SHA256_INVALID")
    if schema == SCHEMA and descriptor["language"] not in SUPPORTED_LANGUAGE_MODES:
        raise RunnerError("LANGUAGE_NOT_ENABLED")
    return json.dumps(
        descriptor, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("utf-8")
'''
source = replace_once(source, old_descriptor, new_descriptor, "canonical descriptor")

source = replace_once(
    source,
    '    request_id = "rc-readaloud-v1:" + descriptor_sha256(descriptor)',
    '    prefix = "rc-readaloud-v1:" if descriptor.get("schema") == LEGACY_SCHEMA else "rc-readaloud-v2:"\n'
    '    request_id = prefix + descriptor_sha256(descriptor)',
    "request id version",
)

old_claim = '''def _claim_payload(descriptor: dict[str, str], request_id: str) -> dict[str, str]:
    return {
        "authorization_ref": descriptor["authorization_ref"],
        "generation_epoch": descriptor["generation_epoch"],
        "descriptor_sha256": descriptor_sha256(descriptor),
        "request_id": request_id,
        "operation_id": descriptor["operation_id"],
        "article_id": descriptor["article_id"],
        "render_sha256": descriptor["render_sha256"],
        "voice_contract_id": descriptor["voice_contract_id"],
    }
'''
new_claim = '''def _claim_payload(descriptor: dict[str, str], request_id: str) -> dict[str, str]:
    payload = {
        "authorization_ref": descriptor["authorization_ref"],
        "generation_epoch": descriptor["generation_epoch"],
        "descriptor_sha256": descriptor_sha256(descriptor),
        "request_id": request_id,
        "operation_id": descriptor["operation_id"],
        "article_id": descriptor["article_id"],
        "render_sha256": descriptor["render_sha256"],
        "voice_contract_id": descriptor["voice_contract_id"],
    }
    if "language" in descriptor:
        payload["language"] = descriptor["language"]
    return payload
'''
source = replace_once(source, old_claim, new_claim, "claim payload")

source = replace_once(
    source,
    ') -> dict[str, Any]:\n    request_id = _validate_supplied_request_id(descriptor, supplied_request_id)',
    ') -> dict[str, Any]:\n    if not isinstance(descriptor, dict) or descriptor.get("schema") != SCHEMA:\n'
    '        raise RunnerError("LEGACY_V1_SUBMIT_DISABLED")\n'
    '    request_id = _validate_supplied_request_id(descriptor, supplied_request_id)',
    "new submit only",
)

source = replace_once(
    source,
    '"schema": "ronniecross-readaloud-s4-job/v1",',
    '"schema": "ronniecross-readaloud-s4-job/v2",',
    "job schema version",
)

# Replace the provider result evidence/validation block with strict V2 lineage binding.
start = source.index("def _provider_result_evidence(")
end = source.index("\n\ndef _finalize_artifact(", start)
old_evidence_block = source[start:end]
new_evidence_block = '''def _validate_v2_lineage(job: dict[str, Any], provider_result: dict[str, Any]) -> dict[str, Any]:
    descriptor = job.get("descriptor")
    lineage = provider_result.get("v2_lineage")
    if not isinstance(descriptor, dict) or descriptor.get("schema") != SCHEMA:
        raise RunnerError("PROVIDER_CONTRACT_ID_MISMATCH")
    if provider_result.get("contract_id") != VOICE_CONTRACT_ID or not isinstance(lineage, dict):
        raise RunnerError("PROVIDER_V2_LINEAGE_MISSING")

    string_fields = (
        "contract_id", "language", "production_id", "merge_id",
        "merge_job_ref", "artifact_ref", "artifact_sha256", "production_job_ref",
    )
    for key in string_fields:
        value = lineage.get(key)
        if not _bounded_nonempty_string(value, max_length=MAX_PROVIDER_ID_LENGTH):
            raise RunnerError("PROVIDER_V2_LINEAGE_INVALID")
        if "/" in value or "\\\\" in value:
            raise RunnerError("PROVIDER_V2_LINEAGE_INVALID")
    if lineage["contract_id"] != VOICE_CONTRACT_ID:
        raise RunnerError("PROVIDER_V2_CONTRACT_ID_MISMATCH")
    if lineage["language"] != descriptor.get("language"):
        raise RunnerError("PROVIDER_V2_LANGUAGE_MISMATCH")
    revision = lineage.get("manifest_revision")
    if isinstance(revision, bool) or not isinstance(revision, int) or revision < 1:
        raise RunnerError("PROVIDER_V2_MANIFEST_REVISION_INVALID")

    arrays = {}
    for key in ("chunk_ids", "generation_ids", "chunk_job_refs"):
        value = lineage.get(key)
        if not isinstance(value, list) or not 1 <= len(value) <= MAX_V2_CHUNKS:
            raise RunnerError("PROVIDER_V2_LINEAGE_ARRAY_INVALID")
        if any(not _bounded_nonempty_string(item, max_length=MAX_PROVIDER_ID_LENGTH) or "/" in item or "\\\\" in item for item in value):
            raise RunnerError("PROVIDER_V2_LINEAGE_ARRAY_INVALID")
        arrays[key] = value
    if not (len(arrays["chunk_ids"]) == len(arrays["generation_ids"]) == len(arrays["chunk_job_refs"])):
        raise RunnerError("PROVIDER_V2_LINEAGE_CARDINALITY_MISMATCH")

    child_ids = lineage.get("child_request_ids")
    if not isinstance(child_ids, list) or len(child_ids) != len(arrays["chunk_ids"]) + 2:
        raise RunnerError("PROVIDER_V2_CHILD_REQUEST_IDS_INVALID")
    if any(not isinstance(item, str) or REQUEST_ID_RE.fullmatch(item) is None for item in child_ids):
        raise RunnerError("PROVIDER_V2_CHILD_REQUEST_IDS_INVALID")
    expected_child_ids = [
        child_request_id(job["request_id"], "production.create", "root"),
        *[
            child_request_id(job["request_id"], "chunk.regenerate", chunk_id)
            for chunk_id in arrays["chunk_ids"]
        ],
        child_request_id(
            job["request_id"], "production.merge",
            lineage["production_id"] + ":" + str(revision),
        ),
    ]
    if child_ids != expected_child_ids:
        raise RunnerError("PROVIDER_V2_CHILD_REQUEST_IDENTITY_MISMATCH")
    if (
        lineage["production_id"] != provider_result.get("run_id")
        or lineage["artifact_ref"] != provider_result.get("artifact_ref")
        or lineage["artifact_sha256"] != provider_result.get("artifact_sha256")
        or lineage["merge_job_ref"] != provider_result.get("receipt_ref")
        or provider_result.get("artifact_ref") != "voice-ai-asset:sha256:" + str(provider_result.get("artifact_sha256"))
    ):
        raise RunnerError("PROVIDER_V2_LINEAGE_IDENTITY_MISMATCH")
    return {
        "contract_id": lineage["contract_id"],
        "language": lineage["language"],
        "production_id": lineage["production_id"],
        "production_job_ref": lineage["production_job_ref"],
        "manifest_revision": revision,
        "chunk_ids": list(arrays["chunk_ids"]),
        "generation_ids": list(arrays["generation_ids"]),
        "chunk_job_refs": list(arrays["chunk_job_refs"]),
        "merge_id": lineage["merge_id"],
        "merge_job_ref": lineage["merge_job_ref"],
        "child_request_ids": list(child_ids),
        "artifact_ref": lineage["artifact_ref"],
        "artifact_sha256": lineage["artifact_sha256"],
    }


def _provider_result_evidence(
    job: dict[str, Any],
    provider_result: dict[str, Any],
) -> dict[str, Any]:
    status = provider_result.get("status")
    if not isinstance(status, str) or status not in {"PASS", "BLOCKED", "FAIL_CLOSED"}:
        return {}
    evidence: dict[str, Any] = {"status": status}
    request_id = provider_result.get("request_id")
    if (
        not isinstance(request_id, str)
        or REQUEST_ID_RE.fullmatch(request_id) is None
        or request_id != job["request_id"]
    ):
        return evidence
    evidence["request_id"] = request_id
    if status == "PASS":
        for key in ("run_id", "artifact_ref", "receipt_ref"):
            value = provider_result.get(key)
            if _bounded_nonempty_string(value, max_length=MAX_PROVIDER_ID_LENGTH):
                evidence[key] = value
        artifact_sha256 = provider_result.get("artifact_sha256")
        if isinstance(artifact_sha256, str) and re.fullmatch(r"[0-9a-f]{64}", artifact_sha256):
            evidence["artifact_sha256"] = artifact_sha256
        try:
            evidence["contract_id"] = VOICE_CONTRACT_ID
            evidence["v2_lineage"] = _validate_v2_lineage(job, provider_result)
        except RunnerError:
            evidence.pop("contract_id", None)
            evidence.pop("v2_lineage", None)
        return evidence
    failure_code = provider_result.get("failure_code")
    if _bounded_nonempty_string(failure_code, max_length=MAX_FAILURE_CODE_LENGTH):
        evidence["failure_code"] = failure_code
    return evidence


def _validate_provider_terminal_result(job: dict[str, Any], provider_result: dict[str, Any]) -> None:
    provider_status = provider_result.get("status")
    if not isinstance(provider_status, str) or provider_status not in {"PASS", "BLOCKED", "FAIL_CLOSED"}:
        raise RunnerError("PROVIDER_RESULT_STATUS_INVALID")
    request_id = provider_result.get("request_id")
    if (
        not isinstance(request_id, str)
        or REQUEST_ID_RE.fullmatch(request_id) is None
        or request_id != job["request_id"]
    ):
        raise RunnerError("PROVIDER_RESULT_REQUEST_ID_MISMATCH")
    if provider_status == "PASS":
        for key in ("run_id", "artifact_ref", "receipt_ref"):
            if not _bounded_nonempty_string(provider_result.get(key), max_length=MAX_PROVIDER_ID_LENGTH):
                raise RunnerError(f"PROVIDER_PASS_{key.upper()}_INVALID")
        artifact_sha256 = provider_result.get("artifact_sha256")
        if not isinstance(artifact_sha256, str) or re.fullmatch(r"[0-9a-f]{64}", artifact_sha256) is None:
            raise RunnerError("PROVIDER_ARTIFACT_SHA_INVALID")
        if provider_result.get("failure_code") not in (None, ""):
            raise RunnerError("PROVIDER_PASS_FAILURE_CODE_INVALID")
        _validate_v2_lineage(job, provider_result)
        return
    failure_code = provider_result.get("failure_code")
    if not _bounded_nonempty_string(failure_code, max_length=MAX_FAILURE_CODE_LENGTH):
        raise RunnerError("PROVIDER_FAILURE_CODE_INVALID")
'''
source = source[:start] + new_evidence_block + source[end:]

source = replace_once(
    source,
    '    data = provider.artifact(artifact_ref)\n    actual = hashlib.sha256(data).hexdigest()',
    '    try:\n        data = provider.artifact(artifact_ref)\n    except RunnerError:\n        raise\n    except Exception as exc:\n        raise RunnerError("ARTIFACT_READBACK_FAILED") from exc\n'
    '    actual = hashlib.sha256(data).hexdigest()',
    "artifact readback error handling",
)

source = replace_once(
    source,
    '        try:\n            is_ready = provider.ready()',
    '        if job.get("descriptor", {}).get("schema") != SCHEMA:\n'
    '            job["status"] = "TERMINAL_FAIL_CLOSED"\n'
    '            job["last_error"] = "LEGACY_V1_JOB_NOT_REPLAYED"\n'
    '            job["provider_result"] = None\n'
    '            job["artifact"] = None\n'
    '            persisted = _persist_job(path, job)\n'
    '            safe_release = True\n'
    '            return persisted\n\n'
    '        try:\n            is_ready = provider.ready()',
    "legacy V1 pending job guard",
)

source = replace_once(
    source,
    '            provider_result = provider.speech(text, job["request_id"])',
    '            provider_result = provider.speech(text, job["request_id"], job["descriptor"]["language"])',
    "language passed to provider",
)

start = source.index("class HttpVoiceProvider:")
end = source.index("\n\ndef _descriptor_from_args", start)
source = source[:start] + source[end:]

source = replace_once(
    source,
    '        "voice_contract_id": VOICE_CONTRACT_ID,\n    }\n\n\ndef _runtime_root',
    '        "voice_contract_id": VOICE_CONTRACT_ID,\n        "language": args.language,\n    }\n\n\ndef _runtime_root',
    "language in descriptor",
)
source = replace_once(
    source,
    '    parser.add_argument("--render-sha256", required=True)\n',
    '    parser.add_argument("--render-sha256", required=True)\n'
    '    parser.add_argument("--language", choices=sorted(SUPPORTED_LANGUAGE_MODES), default="zh")\n',
    "language CLI argument",
)

mode = TARGET.stat().st_mode & 0o777
fd, temp_name = tempfile.mkstemp(prefix=".read_aloud_s4_runner.", suffix=".tmp", dir=TARGET.parent)
try:
    with os.fdopen(fd, "wb") as handle:
        handle.write(source.encode("utf-8"))
        handle.flush()
        os.fsync(handle.fileno())
    os.chmod(temp_name, mode)
    os.replace(temp_name, TARGET)
    dir_fd = os.open(TARGET.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(dir_fd)
    finally:
        os.close(dir_fd)
except Exception:
    try:
        os.unlink(temp_name)
    except FileNotFoundError:
        pass
    raise

updated = hashlib.sha256(TARGET.read_bytes()).hexdigest()
print(f"patched={TARGET.relative_to(ROOT)}")
print(f"before_sha256={actual}")
print(f"after_sha256={updated}")
