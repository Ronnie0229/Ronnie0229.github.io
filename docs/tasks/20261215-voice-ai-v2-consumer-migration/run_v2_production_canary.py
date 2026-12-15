from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import signal
import sqlite3
import tempfile
import time
import sys

WEBSITE_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(WEBSITE_ROOT))

from scripts import read_aloud_s4_runner as runner
from scripts.read_aloud_s4_v2_provider import HttpVoiceProvider

TASK_ROOT = Path(__file__).resolve().parent
VOICE_AI_ROOT = Path(os.environ["VOICE_AI_WORKSPACE_ROOT"]).resolve()
VOICE_AI_PRODUCTION = VOICE_AI_ROOT / "outputs" / "voice-ai-production-runtime"
PRODUCTION_DB = VOICE_AI_PRODUCTION / "production.sqlite3"
ASSET_ROOT = VOICE_AI_PRODUCTION / "AssetStore"
RECEIPT_PATH = VOICE_AI_PRODUCTION / "receipts" / "generation-receipts.jsonl"
RESULT_PATH = TASK_ROOT / "V2_PRODUCTION_CANARY_RECEIPT.json"
CANARY_TEXT = "这是语音模型 V2 正式切换验收语句，仅用于本地服务与音频完整性验证，不用于文章发布。"


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def execute_bounded(callable_, timeout_seconds: int = 180):
    previous_handler = signal.getsignal(signal.SIGALRM)

    def timeout_handler(_signum, _frame):
        raise TimeoutError("S4_V2_CANARY_ATTEMPT_TIME_BUDGET_EXCEEDED")

    signal.signal(signal.SIGALRM, timeout_handler)
    signal.setitimer(signal.ITIMER_REAL, timeout_seconds)
    try:
        return callable_()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)


def production_counts() -> dict[str, int]:
    conn = sqlite3.connect(f"file:{PRODUCTION_DB}?mode=ro", uri=True, timeout=10)
    try:
        names = [
            row[0] for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
        ]
        counts = {}
        for name in names:
            safe = name.replace('"', '""')
            counts[name] = conn.execute(f'SELECT COUNT(*) FROM "{safe}"').fetchone()[0]
        statuses = conn.execute("SELECT status,COUNT(*) FROM jobs GROUP BY status ORDER BY status").fetchall()
        counts["__jobs_by_status__"] = statuses
        counts["__active_jobs__"] = conn.execute(
            "SELECT COUNT(*) FROM jobs WHERE status IN ('QUEUED','CLAIMED','RUNNING','UNKNOWN','RECOVERY_REQUIRED')"
        ).fetchone()[0]
        return counts
    finally:
        conn.close()


def receipt_state() -> dict:
    raw = RECEIPT_PATH.read_bytes()
    return {
        "bytes": len(raw),
        "sha256": sha256_bytes(raw),
        "lines": sum(1 for line in raw.splitlines() if line.strip()),
    }


def asset_state() -> dict:
    files = [p for p in ASSET_ROOT.rglob("*.asset") if p.is_file() and not p.is_symlink()]
    return {
        "count": len(files),
        "total_bytes": sum(p.stat().st_size for p in files),
    }


def main() -> None:
    if RESULT_PATH.exists():
        raise RuntimeError("V2_CANARY_RECEIPT_ALREADY_EXISTS")
    if not PRODUCTION_DB.is_file() or not ASSET_ROOT.is_dir() or not RECEIPT_PATH.is_file():
        raise RuntimeError("VOICE_AI_PRODUCTION_STORE_NOT_FOUND")

    provider = HttpVoiceProvider(base_url="http://127.0.0.1:8765", timeout=10.0, poll_interval=0.25)
    if not provider.ready():
        raise RuntimeError("V2_PROVIDER_NOT_READY_BEFORE_CANARY")

    before_counts = production_counts()
    if before_counts["__active_jobs__"] != 0:
        raise RuntimeError(f"VOICE_AI_ACTIVE_JOBS_BEFORE_CANARY:{before_counts}")
    before_receipts = receipt_state()
    before_assets = asset_state()

    render_bytes = CANARY_TEXT.encode("utf-8")
    render_sha = sha256_bytes(render_bytes)
    descriptor = {
        "schema": runner.V2_SCHEMA,
        "authorization_ref": "OWNER_APPROVED_VOICE_AI_V2_NATIVE_CUTOVER_CANARY_20261215",
        "generation_epoch": "voice-ai-v2-native-cutover-canary-20261215-01",
        "operation_id": "voice-ai-v2-native-cutover-canary-20261215-01",
        "article_id": "voice-ai-v2-native-cutover-canary-20261215",
        "render_sha256": render_sha,
        "voice_contract_id": runner.VOICE_CONTRACT_ID,
        "language": "zh",
    }
    request_id = runner.derive_request_id(descriptor)
    job_id = runner.descriptor_sha256(descriptor)
    job_path = runner.job_path(runner.PRODUCTION_ROOT, descriptor)
    claim_path = runner.claim_path(runner.PRODUCTION_ROOT, descriptor)
    lock_path = runner.PRODUCTION_ROOT / runner.EXECUTION_LOCK_NAME
    if job_path.exists() or claim_path.exists():
        raise RuntimeError("CANARY_IDENTITY_ALREADY_EXISTS")
    if lock_path.exists():
        raise RuntimeError("S4_EXECUTION_OWNER_ALREADY_EXISTS")

    execution_count = 0
    reconcile_count = 0
    with tempfile.TemporaryDirectory(prefix="voice-ai-v2-s4-canary-") as temp:
        project_root = Path(temp)
        (project_root / "render.txt").write_bytes(render_bytes)
        submitted = runner.submit(
            runner.PRODUCTION_ROOT,
            descriptor,
            "render.txt",
            supplied_request_id=request_id,
        )
        if submitted.get("status") != "QUEUED" or submitted.get("request_id") != request_id:
            raise RuntimeError(f"CANARY_SUBMIT_IDENTITY_INVALID:{submitted}")
        result = execute_bounded(
            lambda: runner.execute_job(
                runner.PRODUCTION_ROOT,
                job_id,
                provider,
                project_root=project_root,
            )
        )
        execution_count += 1
        if result.get("status") == "CALL_IN_PROGRESS_OR_RESULT_UNKNOWN":
            result = execute_bounded(
                lambda: runner.reconcile(
                    runner.PRODUCTION_ROOT,
                    job_id,
                    provider,
                    project_root=project_root,
                )
            )
            reconcile_count += 1
        if result.get("status") != "TERMINAL_PASS":
            failure = {
                "schema": "WEBSITE_S4_V2_PRODUCTION_CANARY_V1",
                "status": "STOPPED_NOT_PASS",
                "job_id": job_id,
                "request_id": request_id,
                "job_status": result.get("status"),
                "last_error": result.get("last_error"),
                "execution_count": execution_count,
                "reconcile_count": reconcile_count,
                "no_publish": True,
                "created_unix": time.time(),
            }
            RESULT_PATH.write_text(json.dumps(failure, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
            raise RuntimeError(f"CANARY_NOT_TERMINAL_PASS:{result.get('status')}:{result.get('last_error')}")

        first_result = result
        first_job_sha = sha256_file(job_path)
        counts_after_first = production_counts()
        receipts_after_first = receipt_state()
        assets_after_first = asset_state()

        provider_result = first_result.get("provider_result") or {}
        lineage = provider_result.get("v2_lineage") or {}
        artifact = first_result.get("artifact") or {}
        if (
            provider_result.get("status") != "PASS"
            or provider_result.get("request_id") != request_id
            or lineage.get("contract_id") != runner.VOICE_CONTRACT_ID
            or lineage.get("language") != "zh"
            or len(lineage.get("chunk_ids", [])) != 1
            or len(lineage.get("generation_ids", [])) != 1
            or not lineage.get("production_id")
            or not lineage.get("merge_id")
            or not lineage.get("artifact_ref")
            or not artifact.get("verified")
            or artifact.get("artifact_sha256") != provider_result.get("artifact_sha256")
        ):
            raise RuntimeError("CANARY_V2_LINEAGE_OR_ARTIFACT_IDENTITY_INVALID")

        cache_path = runner.PRODUCTION_ROOT / "artifact-cache" / artifact["cache_name"]
        if not cache_path.is_file() or sha256_file(cache_path) != artifact["artifact_sha256"]:
            raise RuntimeError("CANARY_S4_LOCAL_CACHE_SHA_MISMATCH")

        replay = runner.execute_job(
            runner.PRODUCTION_ROOT,
            job_id,
            provider,
            project_root=project_root,
        )
        replay_job_sha = sha256_file(job_path)
        counts_after_replay = production_counts()
        if (
            replay != first_result
            or replay_job_sha != first_job_sha
            or counts_after_replay != counts_after_first
        ):
            raise RuntimeError("CANARY_TERMINAL_REPLAY_CHANGED_IDENTITY_OR_REGENERATED")

    expected_deltas = {
        "productions": 1,
        "production_revisions": 1,
        "manifests": 1,
        "chunks": 1,
        "chunk_active_state": 1,
        "generations": 1,
        "artifacts": 2,
        "merges": 1,
        "jobs": 3,
        "idempotency_records": 3,
        "worker_lease_attempts": 1,
    }
    actual_deltas = {
        key: counts_after_first.get(key, 0) - before_counts.get(key, 0)
        for key in expected_deltas
    }
    if actual_deltas != expected_deltas:
        raise RuntimeError(f"CANARY_PRODUCTION_COUNT_DELTAS_INVALID:{actual_deltas}")
    if (
        receipts_after_first["lines"] != before_receipts["lines"] + 2
        or assets_after_first["count"] != before_assets["count"] + 2
        or counts_after_first["__active_jobs__"] != 0
    ):
        raise RuntimeError("CANARY_RECEIPT_OR_ASSET_DELTA_INVALID")

    receipt = {
        "schema": "WEBSITE_S4_V2_PRODUCTION_CANARY_V1",
        "status": "PASS",
        "http_contract_id": "VOICE_AI_LOCAL_HTTP_V2",
        "consumer_contract_id": runner.VOICE_CONTRACT_ID,
        "language": "zh",
        "render_sha256": render_sha,
        "render_bytes": len(render_bytes),
        "request_id": request_id,
        "s4_job_id": job_id,
        "s4_job_status": first_result["status"],
        "execution_count": execution_count,
        "same_identity_reconcile_count": reconcile_count,
        "replay_count": 1,
        "replay_status": replay["status"],
        "replay_same_job_sha256": replay_job_sha == first_job_sha,
        "production_id": lineage["production_id"],
        "production_job_ref": lineage["production_job_ref"],
        "manifest_revision": lineage["manifest_revision"],
        "chunk_ids": lineage["chunk_ids"],
        "generation_ids": lineage["generation_ids"],
        "chunk_job_refs": lineage["chunk_job_refs"],
        "merge_id": lineage["merge_id"],
        "merge_job_ref": lineage["merge_job_ref"],
        "child_request_ids": lineage["child_request_ids"],
        "artifact_ref": lineage["artifact_ref"],
        "artifact_sha256": lineage["artifact_sha256"],
        "artifact_cache_name": artifact["cache_name"],
        "artifact_cache_bytes": cache_path.stat().st_size,
        "artifact_cache_sha256": sha256_file(cache_path),
        "production_count_deltas": actual_deltas,
        "receipt_line_delta": receipts_after_first["lines"] - before_receipts["lines"],
        "asset_file_delta": assets_after_first["count"] - before_assets["count"],
        "counts_unchanged_on_replay": counts_after_replay == counts_after_first,
        "v1_production_route_used": False,
        "publication_or_external_distribution": False,
        "created_unix": time.time(),
    }
    RESULT_PATH.write_text(json.dumps(receipt, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
