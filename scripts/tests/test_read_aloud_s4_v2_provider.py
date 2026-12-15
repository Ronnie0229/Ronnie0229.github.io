from __future__ import annotations

import hashlib
import unittest
from unittest import mock

from scripts.read_aloud_s4_v2_provider import (
    CONTRACT_ID,
    HTTP_CONTRACT_ID,
    HttpVoiceProvider,
    V2ArtifactIntegrityError,
    V2TransportUnknown,
    child_request_id,
)


class FakeHeaders(dict):
    def get_content_type(self):
        return self.get("Content-Type", "").split(";", 1)[0]


class FakeResponse:
    def __init__(self, data: bytes, headers: dict[str, str] | None = None, status: int = 200):
        self.data = data
        self.headers = FakeHeaders(headers or {})
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self):
        return self.data


class V2ProviderTests(unittest.TestCase):
    def test_child_request_ids_are_stable_and_operation_scoped(self):
        first = child_request_id("parent-1", "production.create", "root")
        replay = child_request_id("parent-1", "production.create", "root")
        other = child_request_id("parent-1", "chunk.regenerate", "chunk-1")
        self.assertEqual(first, replay)
        self.assertNotEqual(first, other)
        self.assertRegex(first, r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")

    def test_provider_rejects_non_loopback_base_urls(self):
        for value in ("https://127.0.0.1:8765", "http://192.0.2.10:8765", "http://example.com"):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "VOICE_AI_V2_LOOPBACK_URL_REQUIRED"):
                    HttpVoiceProvider(base_url=value)

    def test_ready_requires_native_v2_contract_and_running_worker(self):
        provider = HttpVoiceProvider()
        with mock.patch.object(
            provider,
            "_json",
            side_effect=[
                {"http_contract_id": HTTP_CONTRACT_ID, "contract_id": CONTRACT_ID},
                {"status": "READY", "worker": "RUNNING"},
            ],
        ):
            self.assertTrue(provider.ready())
        with mock.patch.object(
            provider,
            "_json",
            side_effect=[
                {"http_contract_id": "VOICE_AI_LOCAL_HTTP_V1", "contract_id": CONTRACT_ID},
                {"status": "READY", "worker": "RUNNING"},
            ],
        ):
            self.assertFalse(provider.ready())

    def test_speech_orchestrates_v2_create_generate_merge_and_lineage(self):
        provider = HttpVoiceProvider(poll_interval=0.001)
        parent = "website-parent-request-1"
        sha = hashlib.sha256(b"final-v2-wav").hexdigest()
        artifact_ref = "voice-ai-asset:sha256:" + sha
        responses = [
            {"job_ref": "job-create-1"},
            {"job_status": "SUCCEEDED", "result": {"production_id": "production-1"}},
            [{"chunk_id": "chunk-1", "active_generation_id": None}],
            {"job_ref": "job-generation-1"},
            {"job_status": "SUCCEEDED", "result": {"generation_id": "generation-1"}},
            {"chunk_id": "chunk-1", "active_generation_id": "generation-1", "manifest_revision": 2, "qc_status": "QC_PASS"},
            {"chunk_id": "chunk-1", "active_generation_id": "generation-1", "manifest_revision": 2, "qc_status": "QC_PASS"},
            {"manifest_revision": 2, "chunks": [{"chunk_id": "chunk-1", "generation_id": "generation-1", "qc_status": "QC_PASS"}]},
            {"job_ref": "job-merge-1"},
            {"job_status": "SUCCEEDED", "result": {"merge_id": "merge-1"}},
            {
                "merge_id": "merge-1",
                "output_artifact_ref": artifact_ref,
                "output_sha256": sha,
                "artifact_byte_size": len(b"final-v2-wav"),
                "media_identity": "audio/wav",
            },
        ]
        with mock.patch.object(provider, "_json", side_effect=responses) as request:
            result = provider.speech("精确文本", parent, "zh")

        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["request_id"], parent)
        self.assertEqual(result["contract_id"], CONTRACT_ID)
        self.assertEqual(result["artifact_ref"], artifact_ref)
        self.assertEqual(result["artifact_sha256"], sha)
        lineage = result["v2_lineage"]
        self.assertEqual(lineage["production_id"], "production-1")
        self.assertEqual(lineage["production_job_ref"], "job-create-1")
        self.assertEqual(lineage["manifest_revision"], 2)
        self.assertEqual(lineage["chunk_ids"], ["chunk-1"])
        self.assertEqual(lineage["generation_ids"], ["generation-1"])
        self.assertEqual(lineage["chunk_job_refs"], ["job-generation-1"])
        self.assertEqual(lineage["merge_id"], "merge-1")
        self.assertEqual(lineage["merge_job_ref"], "job-merge-1")
        self.assertEqual(request.call_count, len(responses))
        self.assertTrue(all(call.args[0] in {"GET", "POST"} for call in request.call_args_list))
        self.assertTrue(all("/v1/" not in call.args[1] for call in request.call_args_list))

    def test_unknown_job_status_stays_unknown(self):
        provider = HttpVoiceProvider()
        with mock.patch.object(
            provider,
            "_json",
            side_effect=[
                {"job_ref": "job-unknown"},
                {"job_status": "UNKNOWN"},
            ],
        ):
            with self.assertRaisesRegex(V2TransportUnknown, "VOICE_AI_V2_JOB_UNKNOWN"):
                provider._submit_and_poll(
                    "/v2/productions",
                    {"text": "x", "language": "zh", "request_id": "same-id"},
                    "production.create",
                    "same-id",
                )

    def test_artifact_download_checks_content_type_etag_sha_and_length(self):
        provider = HttpVoiceProvider()
        data = b"verified-v2-audio"
        sha = hashlib.sha256(data).hexdigest()
        response = FakeResponse(
            data,
            {
                "Content-Type": "audio/wav",
                "Content-Length": str(len(data)),
                "ETag": '"' + sha + '"',
                "X-Artifact-SHA256": sha,
            },
        )
        with mock.patch.object(provider, "_open", return_value=response):
            self.assertEqual(provider.artifact("voice-ai-asset:sha256:" + sha), data)

        bad = FakeResponse(
            data,
            {
                "Content-Type": "audio/wav",
                "Content-Length": str(len(data) + 1),
                "ETag": '"' + sha + '"',
                "X-Artifact-SHA256": sha,
            },
        )
        with mock.patch.object(provider, "_open", return_value=bad):
            with self.assertRaisesRegex(V2ArtifactIntegrityError, "VOICE_AI_V2_ARTIFACT_LENGTH_MISMATCH"):
                provider.artifact("voice-ai-asset:sha256:" + sha)


if __name__ == "__main__":
    unittest.main()
