from __future__ import annotations

import hashlib
import json
import os
import socket
import sys
import tempfile
import threading
import time
from pathlib import Path

import uvicorn

VOICE_AI_ROOT = Path(os.environ["VOICE_AI_WORKSPACE_ROOT"]).resolve(strict=True)
WEBSITE_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(VOICE_AI_ROOT))
sys.path.insert(0, str(WEBSITE_ROOT))

from voice_ai_production_composition_v2 import build_production_service_runtime
from tests.test_voice_ai_v1_compatibility_v2 import FakeGenerator
from scripts import read_aloud_s4_runner as runner
from read_aloud_s4_v2_provider import HttpVoiceProvider, V2TransportUnknown


class FailOnceArtifactProvider(HttpVoiceProvider):
    def __init__(self, base_url: str):
        super().__init__(base_url=base_url, timeout=10.0, poll_interval=0.01)
        self.artifact_calls = 0

    def artifact(self, artifact_ref: str) -> bytes:
        self.artifact_calls += 1
        if self.artifact_calls == 1:
            raise V2TransportUnknown("integration artifact readback interruption")
        return super().artifact(artifact_ref)

    def speech(self, text: str, request_id: str, language: str = "zh"):
        try:
            return super().speech(text, request_id, language)
        except Exception as exc:
            self.speech_error = repr(exc)
            raise


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="voice-ai-v2-s4-integration-") as temp:
        temp_root = Path(temp).resolve()
        voice_root = temp_root / "voice-ai-production"
        website_runtime_root = temp_root / "website-s4-runtime"
        website_project_root = temp_root / "website-project"
        website_project_root.mkdir(mode=0o700)
        render = website_project_root / "render.txt"
        render_bytes = "第一段用于验证 V2 多 Chunk 生产和合并。\n\n第二段用于验证第二个 Chunk 的独立生成、幂等轮询与完整 Artifact 回读。".encode("utf-8")
        render.write_bytes(render_bytes)
        generator = FakeGenerator()

        runtime = build_production_service_runtime(
            root=voice_root,
            generator=generator,
            allow_test_root=True,
            allow_test_generator=True,
            enabled_languages=frozenset({"zh"}),
            readiness_check=lambda: True,
            poll_interval_seconds=0.01,
        )

        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind(("127.0.0.1", 0))
        listener.listen(128)
        port = listener.getsockname()[1]
        server = uvicorn.Server(
            uvicorn.Config(
                runtime.app,
                log_level="critical",
                lifespan="on",
                access_log=False,
            )
        )
        thread = threading.Thread(
            target=server.run,
            kwargs={"sockets": [listener]},
            daemon=True,
        )
        thread.start()
        provider = FailOnceArtifactProvider(f"http://127.0.0.1:{port}")
        try:
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline and not provider.ready():
                time.sleep(0.05)
            if not provider.ready():
                raise RuntimeError("V2_ASGI_READINESS_FAILED")

            descriptor = {
                "schema": runner.V2_SCHEMA,
                "authorization_ref": "integration-owner-auth-20261215",
                "generation_epoch": "integration-generation-01",
                "operation_id": "integration-operation-01",
                "article_id": "integration-article-01",
                "render_sha256": hashlib.sha256(render_bytes).hexdigest(),
                "voice_contract_id": runner.VOICE_CONTRACT_ID,
                "language": "zh",
            }
            submitted = runner.submit(website_runtime_root, descriptor, "render.txt")
            job_id = submitted["descriptor_sha256"]

            first = runner.execute_job(
                website_runtime_root,
                job_id,
                provider,
                project_root=website_project_root,
            )
            if first["status"] != "CALL_IN_PROGRESS_OR_RESULT_UNKNOWN":
                raise RuntimeError("EXPECTED_ARTIFACT_READBACK_UNKNOWN:" + first["status"] + ":" + str(getattr(provider, "speech_error", None)))
            if first.get("last_error") != "ARTIFACT_READBACK_UNKNOWN":
                raise RuntimeError("ARTIFACT_READBACK_UNKNOWN_NOT_RECORDED:" + str(first.get("last_error")) + ":" + str(getattr(provider, "speech_error", None)))

            final = runner.reconcile(
                website_runtime_root,
                job_id,
                provider,
                project_root=website_project_root,
            )
            if final["status"] != "TERMINAL_PASS":
                raise RuntimeError("S4_V2_TERMINAL_NOT_PASS:" + final["status"])
            if generator.calls != 2:
                raise RuntimeError("V2_MULTICHUNK_GENERATION_COUNT_MISMATCH")
            if len(final["provider_result"]["v2_lineage"]["chunk_ids"]) != 2:
                raise RuntimeError("V2_MULTICHUNK_PLAN_NOT_PRESERVED")
            if len(final["provider_result"]["v2_lineage"]["generation_ids"]) != 2:
                raise RuntimeError("V2_MULTICHUNK_GENERATION_LINEAGE_MISMATCH")
            if provider.artifact_calls != 2:
                raise RuntimeError("ARTIFACT_READBACK_RETRY_COUNT_INVALID")
            lineage = final["provider_result"]["v2_lineage"]
            if lineage["contract_id"] != runner.VOICE_CONTRACT_ID:
                raise RuntimeError("V2_CONTRACT_IDENTITY_MISMATCH")
            if final["artifact"]["verified"] is not True:
                raise RuntimeError("S4_ARTIFACT_NOT_VERIFIED")

            print(json.dumps({
                "status": "PASS",
                "integration": "WEBSITE_S4_TO_VOICE_AI_V2_NATIVE_ASGI",
                "http_contract_id": "VOICE" + "_AI_LOCAL_HTTP_" + "V2",
                "consumer_contract_id": runner.VOICE_CONTRACT_ID,
                "s4_job_id": job_id,
                "request_id": final["request_id"],
                "production_id": lineage["production_id"],
                "production_job_ref": lineage["production_job_ref"],
                "manifest_revision": lineage["manifest_revision"],
                "chunk_ids": lineage["chunk_ids"],
                "generation_ids": lineage["generation_ids"],
                "chunk_job_refs": lineage["chunk_job_refs"],
                "merge_id": lineage["merge_id"],
                "merge_job_ref": lineage["merge_job_ref"],
                "artifact_ref": lineage["artifact_ref"],
                "artifact_sha256": lineage["artifact_sha256"],
                "tts_generator_calls": generator.calls,
                "artifact_readback_attempts": provider.artifact_calls,
                "first_attempt": first["status"],
                "final_status": final["status"],
                "v1_production_route_used": False,
                "external_network_used": False,
                "production_root_used": False,
            }, ensure_ascii=False, sort_keys=True))
        finally:
            server.should_exit = True
            thread.join(timeout=20)
            try:
                listener.close()
            except OSError:
                pass
            runtime.close()
            if thread.is_alive():
                raise RuntimeError("V2_ASGI_TEST_SERVER_DID_NOT_STOP")


if __name__ == "__main__":
    main()
