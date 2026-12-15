from __future__ import annotations

import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any
from urllib.parse import urlsplit

CONTRACT_ID = "VOICE" + "_AI_TTS_" + "CONSUMER_CONTRACT_" + "V2"
HTTP_CONTRACT_ID = "VOICE" + "_AI_LOCAL_HTTP_" + "V2"
LANGUAGE_MODES = frozenset({"zh", "ja", "zh-ja-mixed"})
REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$", re.ASCII)
SHA256_RE = re.compile(r"^[0-9a-f]{64}$", re.ASCII)


class V2TransportUnknown(RuntimeError):
    """The request may have reached VOICE_AI; reconcile using the same IDs."""


class V2ArtifactIntegrityError(RuntimeError):
    pass


class V2ApiError(RuntimeError):
    def __init__(self, status_code: int, failure_code: str):
        self.status_code = status_code
        self.failure_code = failure_code
        super().__init__(failure_code)


class V2OperationFailed(RuntimeError):
    def __init__(self, failure_code: str):
        self.failure_code = failure_code
        super().__init__(failure_code)


def child_request_id(parent_request_id: str, operation: str, resource_id: str) -> str:
    material = json.dumps(
        [parent_request_id, operation, resource_id],
        ensure_ascii=True,
        separators=(",", ":"),
    ).encode("utf-8")
    value = "rc-readaloud-v2-child:" + hashlib.sha256(material).hexdigest()
    if REQUEST_ID_RE.fullmatch(value) is None:
        raise ValueError("V2_CHILD_REQUEST_ID_INVALID")
    return value


class HttpVoiceProvider:
    """Website S4 adapter for the native asynchronous VOICE_AI V2 contract."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:8765",
        timeout: float = 10.0,
        poll_interval: float = 0.25,
    ) -> None:
        parsed = urlsplit(base_url)
        if (
            parsed.scheme != "http"
            or parsed.hostname not in {"127.0.0.1", "::1", "localhost"}
            or parsed.username is not None
            or parsed.password is not None
            or parsed.path not in {"", "/"}
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError("VOICE_AI_V2_LOOPBACK_URL_REQUIRED")
        if timeout <= 0 or poll_interval <= 0:
            raise ValueError("VOICE_AI_V2_TIMEOUT_INVALID")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.poll_interval = poll_interval

    def _open(self, method: str, path: str, payload: dict[str, Any] | None = None):
        data = None
        headers = {"Accept": "application/json"}
        if payload is not None:
            data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(
            self.base_url + path, data=data, headers=headers, method=method
        )
        try:
            return urllib.request.urlopen(request, timeout=self.timeout)
        except urllib.error.HTTPError as exc:
            try:
                raw = exc.read()
                try:
                    body = json.loads(raw.decode("utf-8"))
                except Exception:
                    body = {}
                code = body.get("failure_code") if isinstance(body, dict) else None
                raise V2ApiError(exc.code, code if isinstance(code, str) else "VOICE_AI_V2_HTTP_ERROR") from exc
            finally:
                exc.close()
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise V2TransportUnknown("VOICE_AI_V2_TRANSPORT_UNKNOWN") from exc

    def _json(self, method: str, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any] | list[Any]:
        with self._open(method, path, payload) as response:
            if response.status not in {200, 202}:
                raise V2TransportUnknown("VOICE_AI_V2_HTTP_STATUS_UNEXPECTED")
            if response.headers.get_content_type() != "application/json":
                raise V2TransportUnknown("VOICE_AI_V2_JSON_CONTENT_TYPE_INVALID")
            try:
                value = json.loads(response.read().decode("utf-8"))
            except Exception as exc:
                raise V2TransportUnknown("VOICE_AI_V2_JSON_RESPONSE_INVALID") from exc
        if not isinstance(value, (dict, list)):
            raise V2TransportUnknown("VOICE_AI_V2_JSON_RESPONSE_INVALID")
        return value

    def ready(self) -> bool:
        try:
            health = self._json("GET", "/health")
            ready = self._json("GET", "/ready")
            return (
                health.get("http_contract_id") == HTTP_CONTRACT_ID
                and health.get("contract_id") == CONTRACT_ID
                and ready.get("status") == "READY"
                and ready.get("worker") == "RUNNING"
            )
        except Exception:
            return False

    def _submit_and_poll(
        self,
        path: str,
        payload: dict[str, Any],
        operation: str,
        request_id: str,
    ) -> tuple[dict[str, Any], str]:
        submitted = self._json("POST", path, payload)
        job_ref = submitted.get("job_ref")
        if not isinstance(job_ref, str) or not job_ref:
            raise V2TransportUnknown("VOICE_AI_V2_JOB_REF_MISSING")
        encoded = urllib.parse.quote(job_ref, safe="")
        query = urllib.parse.urlencode({"operation": operation, "request_id": request_id})
        while True:
            job = self._json("GET", "/v2/jobs/" + encoded + "?" + query)
            status = job.get("job_status")
            if status == "SUCCEEDED":
                result = job.get("result")
                if not isinstance(result, dict):
                    raise V2TransportUnknown("VOICE_AI_V2_JOB_RESULT_MISSING")
                return result, job_ref
            if status == "FAILED":
                result = job.get("result")
                code = result.get("failure_code") if isinstance(result, dict) else None
                raise V2OperationFailed(code if isinstance(code, str) else "VOICE_AI_V2_JOB_FAILED")
            if status == "UNKNOWN":
                raise V2TransportUnknown("VOICE_AI_V2_JOB_UNKNOWN")
            if status not in {"QUEUED", "CLAIMED", "RUNNING"}:
                raise V2TransportUnknown("VOICE_AI_V2_JOB_STATUS_INVALID")
            time.sleep(self.poll_interval)

    def speech(self, text: str, request_id: str, language: str = "zh") -> dict[str, Any]:
        if not isinstance(language, str) or language not in LANGUAGE_MODES:
            return {
                "status": "BLOCKED",
                "request_id": request_id,
                "failure_code": "LANGUAGE_NOT_ENABLED",
            }
        child_ids: list[str] = []
        chunk_ids: list[str] = []
        generation_ids: list[str] = []
        chunk_job_refs: list[str] = []
        try:
            create_id = child_request_id(request_id, "production.create", "root")
            child_ids.append(create_id)
            created, create_job_ref = self._submit_and_poll(
                "/v2/productions",
                {"text": text, "request_id": create_id, "language": language},
                "production.create",
                create_id,
            )
            production_id = created.get("production_id")
            if not isinstance(production_id, str) or not production_id:
                raise V2TransportUnknown("VOICE_AI_V2_PRODUCTION_ID_MISSING")

            chunks = self._json("GET", "/v2/productions/" + urllib.parse.quote(production_id, safe="") + "/chunks")
            if isinstance(chunks, list):
                chunk_records = chunks
            elif isinstance(chunks, dict):
                chunk_records = chunks.get("chunks")
            else:
                chunk_records = None
            if not isinstance(chunk_records, list) or not chunk_records or len(chunk_records) > 512:
                raise V2TransportUnknown("VOICE_AI_V2_CHUNK_LIST_INVALID")

            for record in chunk_records:
                if not isinstance(record, dict):
                    raise V2TransportUnknown("VOICE_AI_V2_CHUNK_RECORD_INVALID")
                chunk_id = record.get("chunk_id")
                if not isinstance(chunk_id, str) or not chunk_id:
                    raise V2TransportUnknown("VOICE_AI_V2_CHUNK_ID_MISSING")
                chunk_ids.append(chunk_id)
                generation_id = child_request_id(request_id, "chunk.regenerate", chunk_id)
                child_ids.append(generation_id)
                generation_result, generation_job_ref = self._submit_and_poll(
                    "/v2/chunks/" + urllib.parse.quote(chunk_id, safe="") + "/generations",
                    {"request_id": generation_id},
                    "chunk.regenerate",
                    generation_id,
                )
                chunk_job_refs.append(generation_job_ref)
                state = self._json("GET", "/v2/chunks/" + urllib.parse.quote(chunk_id, safe=""))
                active_generation_id = state.get("active_generation_id") or generation_result.get("generation_id")
                if not isinstance(active_generation_id, str) or not active_generation_id:
                    raise V2TransportUnknown("VOICE_AI_V2_ACTIVE_GENERATION_MISSING")
                generation_ids.append(active_generation_id)

            chunk_states = [
                self._json("GET", "/v2/chunks/" + urllib.parse.quote(chunk_id, safe=""))
                for chunk_id in chunk_ids
            ]
            revisions = [state.get("manifest_revision") for state in chunk_states]
            if any(isinstance(value, bool) or not isinstance(value, int) or value < 1 for value in revisions):
                raise V2TransportUnknown("VOICE_AI_V2_MANIFEST_REVISION_MISSING")
            manifest_revision = max(revisions)
            manifest_path = (
                "/v2/productions/" + urllib.parse.quote(production_id, safe="")
                + "/manifest?" + urllib.parse.urlencode({"revision": manifest_revision})
            )
            manifest = self._json("GET", manifest_path)
            if manifest.get("manifest_revision") != manifest_revision:
                raise V2TransportUnknown("VOICE_AI_V2_MANIFEST_REVISION_MISMATCH")
            manifest_chunks = manifest.get("chunks")
            if not isinstance(manifest_chunks, list) or len(manifest_chunks) != len(chunk_ids):
                raise V2TransportUnknown("VOICE_AI_V2_MANIFEST_COVERAGE_INVALID")
            for expected_id, expected_generation, item in zip(chunk_ids, generation_ids, manifest_chunks):
                if (
                    not isinstance(item, dict)
                    or item.get("chunk_id") != expected_id
                    or item.get("generation_id") != expected_generation
                    or item.get("qc_status") != "QC_PASS"
                ):
                    raise V2TransportUnknown("VOICE_AI_V2_MANIFEST_CHUNK_IDENTITY_INVALID")

            merge_id_request = child_request_id(
                request_id, "production.merge", production_id + ":" + str(manifest_revision)
            )
            child_ids.append(merge_id_request)
            merged, merge_job_ref = self._submit_and_poll(
                "/v2/productions/" + urllib.parse.quote(production_id, safe="") + "/merges",
                {"request_id": merge_id_request, "manifest_revision": manifest_revision},
                "production.merge",
                merge_id_request,
            )
            merge_id = merged.get("merge_id")
            if not isinstance(merge_id, str) or not merge_id:
                raise V2TransportUnknown("VOICE_AI_V2_MERGE_ID_MISSING")
            merge = self._json("GET", "/v2/merges/" + urllib.parse.quote(merge_id, safe=""))
            artifact_ref = merge.get("output_artifact_ref")
            artifact_sha256 = merge.get("output_sha256")
            if (
                not isinstance(artifact_ref, str)
                or not isinstance(artifact_sha256, str)
                or SHA256_RE.fullmatch(artifact_sha256) is None
                or merge.get("media_identity") != "audio/wav"
            ):
                raise V2TransportUnknown("VOICE_AI_V2_MERGE_ARTIFACT_IDENTITY_INVALID")

            lineage = {
                "contract_id": CONTRACT_ID,
                "language": language,
                "production_id": production_id,
                "production_job_ref": create_job_ref,
                "manifest_revision": manifest_revision,
                "chunk_ids": chunk_ids,
                "generation_ids": generation_ids,
                "chunk_job_refs": chunk_job_refs,
                "merge_id": merge_id,
                "merge_job_ref": merge_job_ref,
                "child_request_ids": child_ids,
                "artifact_ref": artifact_ref,
                "artifact_sha256": artifact_sha256,
            }
            return {
                "status": "PASS",
                "request_id": request_id,
                "run_id": production_id,
                "artifact_ref": artifact_ref,
                "artifact_sha256": artifact_sha256,
                "receipt_ref": merge_job_ref,
                "contract_id": CONTRACT_ID,
                "v2_lineage": lineage,
            }
        except V2ApiError as exc:
            if exc.status_code >= 500 or exc.status_code == 503:
                raise V2TransportUnknown(exc.failure_code) from exc
            return {
                "status": "BLOCKED",
                "request_id": request_id,
                "failure_code": exc.failure_code,
            }
        except V2OperationFailed as exc:
            return {
                "status": "FAIL_CLOSED",
                "request_id": request_id,
                "failure_code": exc.failure_code,
            }

    def artifact(self, artifact_ref: str) -> bytes:
        encoded = urllib.parse.quote(artifact_ref, safe="")
        try:
            with self._open("GET", "/v2/artifacts/" + encoded) as response:
                if response.status != 200:
                    raise V2ArtifactIntegrityError("VOICE_AI_V2_ARTIFACT_STATUS_INVALID")
                if response.headers.get_content_type() != "audio/wav":
                    raise V2ArtifactIntegrityError("VOICE_AI_V2_ARTIFACT_MEDIA_INVALID")
                expected_sha = response.headers.get("X-Artifact-SHA256")
                etag = response.headers.get("ETag", "").strip('"')
                content_length = response.headers.get("Content-Length")
                data = response.read()
                if content_length is not None and content_length != str(len(data)):
                    raise V2ArtifactIntegrityError("VOICE_AI_V2_ARTIFACT_LENGTH_MISMATCH")
        except V2ApiError:
            raise
        actual_sha = hashlib.sha256(data).hexdigest()
        if (
            not isinstance(expected_sha, str)
            or SHA256_RE.fullmatch(expected_sha) is None
            or etag != expected_sha
            or actual_sha != expected_sha
        ):
            raise V2ArtifactIntegrityError("VOICE_AI_V2_ARTIFACT_SHA_MISMATCH")
        return data
