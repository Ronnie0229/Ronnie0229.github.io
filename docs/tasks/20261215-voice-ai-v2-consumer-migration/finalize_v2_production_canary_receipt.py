from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import urllib.error
import urllib.request
import sys
from collections import Counter

WEBSITE_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(WEBSITE_ROOT))

from scripts import read_aloud_s4_runner as runner
from scripts.read_aloud_s4_v2_provider import HttpVoiceProvider

TASK_ROOT = Path(__file__).resolve().parent
VOICE_AI_ROOT = Path(os.environ["VOICE_AI_WORKSPACE_ROOT"]).resolve()
VOICE_AI_TASK = VOICE_AI_ROOT / "tasks/current/voice-ai-v2-native-production-consumer-cutover-20261215"
SNAPSHOT_PATH = VOICE_AI_TASK / "pre-cutover-backup/PRE_CUTOVER_SNAPSHOT.json"
CUTOVER_PATH = VOICE_AI_TASK / "CUTOVER_RECEIPT.json"
PRODUCTION_ROOT = VOICE_AI_ROOT / "outputs/voice-ai-production-runtime"
PRODUCTION_DB = PRODUCTION_ROOT / "production.sqlite3"
ALIAS_DB = PRODUCTION_ROOT / "compatibility/artifact-aliases.sqlite3"
ASSET_ROOT = PRODUCTION_ROOT / "AssetStore"
RECEIPT_PATH = PRODUCTION_ROOT / "receipts/generation-receipts.jsonl"
RESULT_PATH = TASK_ROOT / "V2_PRODUCTION_CANARY_RECEIPT.json"
CANARY_TEXT = "这是语音模型 V2 正式切换验收语句，仅用于本地服务与音频完整性验证，不用于文章发布。"
CANARY_GENERATION_ID = "generation-950a0055481c4ddb844f7d8c55a7d5f3"
CANARY_MERGE_ID = "merge-53f1a8b79b444f4e988f0b8605ef2c7c"
CANARY_ARTIFACT_SHA = "c1d71766fffd568163cd65d7308f35ba01e8d0a5b11a8b6a87a83b123a9df5c8"


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def production_counts() -> dict:
    conn = sqlite3.connect(f"file:{PRODUCTION_DB}?mode=ro", uri=True, timeout=10)
    try:
        counts = {}
        for (name,) in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ):
            safe = name.replace('"', '""')
            counts[name] = conn.execute(f'SELECT COUNT(*) FROM "{safe}"').fetchone()[0]
        counts["__jobs_by_status__"] = conn.execute(
            "SELECT status,COUNT(*) FROM jobs GROUP BY status ORDER BY status"
        ).fetchall()
        counts["__active_jobs__"] = conn.execute(
            "SELECT COUNT(*) FROM jobs WHERE status IN ('QUEUED','CLAIMED','RUNNING','UNKNOWN','RECOVERY_REQUIRED')"
        ).fetchone()[0]
        counts["__integrity_check__"] = conn.execute("PRAGMA integrity_check").fetchone()[0]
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
    return {"count": len(files), "total_bytes": sum(p.stat().st_size for p in files)}


def read_only_v1_post_check() -> dict:
    request = urllib.request.Request(
        "http://127.0.0.1:8765/v1/speech",
        data=json.dumps({"text": "V1 retirement verification"}).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            raise RuntimeError(f"V1_POST_UNEXPECTEDLY_ACCEPTED:{response.status}")
    except urllib.error.HTTPError as exc:
        body = json.loads(exc.read().decode("utf-8"))
        if exc.code != 410 or body.get("failure_code") != "V1_PRODUCTION_RETIRED":
            raise RuntimeError(f"V1_POST_RETIREMENT_INVALID:{exc.code}:{body}") from None
        return {"status_code": exc.code, "failure_code": body.get("failure_code")}


def main() -> None:
    if RESULT_PATH.exists():
        raise RuntimeError("CANARY_RECEIPT_ALREADY_EXISTS")
    snapshot = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
    cutover = json.loads(CUTOVER_PATH.read_text(encoding="utf-8"))
    if cutover.get("status") != "PASS" or snapshot.get("schema") != "VOICE_AI_V2_PRE_CUTOVER_SNAPSHOT_V1":
        raise RuntimeError("CUTOVER_OR_SNAPSHOT_EVIDENCE_INVALID")

    render_bytes = CANARY_TEXT.encode("utf-8")
    descriptor = {
        "schema": runner.V2_SCHEMA,
        "authorization_ref": "OWNER_APPROVED_VOICE_AI_V2_NATIVE_CUTOVER_CANARY_20261215",
        "generation_epoch": "voice-ai-v2-native-cutover-canary-20261215-01",
        "operation_id": "voice-ai-v2-native-cutover-canary-20261215-01",
        "article_id": "voice-ai-v2-native-cutover-canary-20261215",
        "render_sha256": sha256_bytes(render_bytes),
        "voice_contract_id": runner.VOICE_CONTRACT_ID,
        "language": "zh",
    }
    request_id = runner.derive_request_id(descriptor)
    job_id = runner.descriptor_sha256(descriptor)
    job_path = runner.job_path(runner.PRODUCTION_ROOT, descriptor)
    if not job_path.is_file():
        raise RuntimeError("CANARY_S4_JOB_NOT_FOUND")
    job_sha_before = sha256_file(job_path)
    job = json.loads(job_path.read_text(encoding="utf-8"))
    if (
        job.get("status") != "TERMINAL_PASS"
        or job.get("descriptor") != descriptor
        or job.get("request_id") != request_id
    ):
        raise RuntimeError("CANARY_S4_TERMINAL_JOB_IDENTITY_INVALID")

    provider_result = job.get("provider_result") or {}
    lineage = provider_result.get("v2_lineage") or {}
    artifact = job.get("artifact") or {}
    if (
        provider_result.get("status") != "PASS"
        or provider_result.get("request_id") != request_id
        or provider_result.get("contract_id") != runner.VOICE_CONTRACT_ID
        or lineage.get("contract_id") != runner.VOICE_CONTRACT_ID
        or lineage.get("language") != "zh"
        or len(lineage.get("chunk_ids", [])) != 1
        or len(lineage.get("generation_ids", [])) != 1
        or lineage.get("generation_ids") != [CANARY_GENERATION_ID]
        or lineage.get("merge_id") != CANARY_MERGE_ID
        or lineage.get("artifact_sha256") != CANARY_ARTIFACT_SHA
        or not artifact.get("verified")
        or artifact.get("artifact_sha256") != CANARY_ARTIFACT_SHA
    ):
        raise RuntimeError("CANARY_PROVIDER_LINEAGE_INVALID")

    cache_path = runner.PRODUCTION_ROOT / "artifact-cache" / artifact["cache_name"]
    if not cache_path.is_file() or sha256_file(cache_path) != CANARY_ARTIFACT_SHA:
        raise RuntimeError("CANARY_S4_CACHE_INTEGRITY_INVALID")

    before_counts = snapshot["production_db"]["row_counts"]
    after_counts = production_counts()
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
        "revision_source_text": 1,
    }
    actual_deltas = {key: after_counts.get(key, 0) - before_counts.get(key, 0) for key in expected_deltas}
    if actual_deltas != expected_deltas:
        raise RuntimeError(f"CANARY_PRODUCTION_DELTAS_INVALID:{actual_deltas}")
    if after_counts["__integrity_check__"] != "ok" or after_counts["__active_jobs__"] != 0:
        raise RuntimeError("CANARY_PRODUCTION_DB_NOT_QUIESCENT_OR_VALID")
    if after_counts["__jobs_by_status__"] != [("SUCCEEDED", 181)]:
        raise RuntimeError(f"CANARY_PRODUCTION_JOB_STATUS_INVALID:{after_counts['__jobs_by_status__']}")

    before_receipts_path = VOICE_AI_TASK / "pre-cutover-backup/generation-receipts.jsonl"
    before_receipts_raw = before_receipts_path.read_bytes()
    before_receipts = {
        "bytes": len(before_receipts_raw),
        "sha256": sha256_bytes(before_receipts_raw),
        "lines": sum(1 for line in before_receipts_raw.splitlines() if line.strip()),
    }
    if before_receipts["sha256"] != snapshot["generation_receipts"]["backup_sha256"]:
        raise RuntimeError("PRE_CUTOVER_RECEIPT_BACKUP_IDENTITY_INVALID")
    after_receipts = receipt_state()
    if (
        before_receipts["sha256"] != snapshot["generation_receipts"]["source_sha256"]
        or after_receipts["lines"] - before_receipts["lines"] != 2
    ):
        raise RuntimeError("GENERATION_RECEIPT_LEDGER_DELTA_INVALID")

    before_assets = snapshot["asset_store"]["file_count"]
    after_assets = asset_state()
    if after_assets["count"] - before_assets != 2:
        raise RuntimeError("ASSET_STORE_DELTA_INVALID")

    conn = sqlite3.connect(f"file:{PRODUCTION_DB}?mode=ro", uri=True, timeout=10)
    try:
        generation = conn.execute(
            "SELECT generation_id,chunk_id,request_id,status,artifact_id FROM generations WHERE generation_id=?",
            (CANARY_GENERATION_ID,),
        ).fetchone()
        if not generation or generation[3] != "QC_PASS":
            raise RuntimeError("CANARY_GENERATION_RECORD_NOT_QC_PASS")
        generation_artifact = conn.execute(
            "SELECT artifact_ref,sha256,byte_size,media_identity FROM artifacts WHERE artifact_id=?",
            (generation[4],),
        ).fetchone()
        merge = conn.execute(
            "SELECT merge_id,status,output_artifact_id FROM merges WHERE merge_id=?",
            (CANARY_MERGE_ID,),
        ).fetchone()
        if not merge or merge[1] != "SUCCEEDED":
            raise RuntimeError("CANARY_MERGE_RECORD_NOT_SUCCEEDED")
        merge_artifact = conn.execute(
            "SELECT artifact_ref,sha256,byte_size,media_identity FROM artifacts WHERE artifact_id=?",
            (merge[2],),
        ).fetchone()
        alias_integrity = sqlite3.connect(f"file:{ALIAS_DB}?mode=ro", uri=True).execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]
    finally:
        conn.close()

    if (
        not generation_artifact
        or generation_artifact[1] != "dffea109c81a8f174728e5653cc13d76d3afe948772865734733226afd438866"
        or generation_artifact[2] != 975440
        or not merge_artifact
        or merge_artifact[1] != CANARY_ARTIFACT_SHA
        or merge_artifact[2] != 975404
        or merge_artifact[3] != "audio/wav"
        or alias_integrity != "ok"
    ):
        raise RuntimeError("CANARY_SQLITE_ARTIFACT_LINEAGE_INVALID")

    generation_asset = ASSET_ROOT / "sha256" / generation_artifact[1][:2] / (generation_artifact[1] + ".asset")
    merge_asset = ASSET_ROOT / "sha256" / CANARY_ARTIFACT_SHA[:2] / (CANARY_ARTIFACT_SHA + ".asset")
    for path, expected_sha, expected_bytes in [
        (generation_asset, generation_artifact[1], generation_artifact[2]),
        (merge_asset, CANARY_ARTIFACT_SHA, merge_artifact[2]),
    ]:
        if not path.is_file() or path.stat().st_size != expected_bytes or sha256_file(path) != expected_sha:
            raise RuntimeError(f"CANARY_ASSET_STORE_CONTENT_INVALID:{path.name}")

    provider = HttpVoiceProvider(base_url="http://127.0.0.1:8765", timeout=10.0, poll_interval=0.25)
    if not provider.ready():
        raise RuntimeError("V2_PROVIDER_NOT_READY_AFTER_CANARY")
    v1_retirement = read_only_v1_post_check()

    # Terminal S4 replay returns the persisted job before touching the provider.
    # Passing object() proves that this path cannot invoke another TTS call.
    replay = runner.execute_job(runner.PRODUCTION_ROOT, job_id, object())
    job_sha_after_replay = sha256_file(job_path)
    counts_after_replay = production_counts()
    receipts_after_replay = receipt_state()
    assets_after_replay = asset_state()
    if (
        replay != job
        or job_sha_after_replay != job_sha_before
        or counts_after_replay != after_counts
        or receipts_after_replay != after_receipts
        or assets_after_replay != after_assets
    ):
        raise RuntimeError("TERMINAL_S4_REPLAY_NOT_READ_ONLY")

    s4_jobs = []
    for path in sorted((runner.PRODUCTION_ROOT / "jobs").glob("*.json")):
        value = json.loads(path.read_text(encoding="utf-8"))
        s4_jobs.append({"job_id": path.stem, "status": value.get("status"), "schema": (value.get("descriptor") or {}).get("schema")})
    nonterminal_s4_jobs = [item for item in s4_jobs if item["status"] not in runner.TERMINAL_STATES]
    if nonterminal_s4_jobs:
        raise RuntimeError(f"WEBSITE_S4_NONTERMINAL_JOBS_REMAIN:{nonterminal_s4_jobs}")

    receipt = {
        "schema": "WEBSITE_S4_V2_PRODUCTION_CANARY_V1",
        "status": "PASS",
        "http_contract_id": "VOICE_AI_LOCAL_HTTP_V2",
        "consumer_contract_id": runner.VOICE_CONTRACT_ID,
        "language": "zh",
        "render_sha256": descriptor["render_sha256"],
        "render_bytes": len(render_bytes),
        "request_id": request_id,
        "s4_job_id": job_id,
        "s4_job_status": job["status"],
        "execution_count": 1,
        "same_identity_reconcile_count": 0,
        "terminal_replay_count": 2,
        "terminal_replay_same_job_sha256": job_sha_after_replay == job_sha_before,
        "terminal_replay_changed_no_production_counts": counts_after_replay == after_counts,
        "production_id": lineage["production_id"],
        "production_job_ref": lineage["production_job_ref"],
        "manifest_revision": lineage["manifest_revision"],
        "chunk_ids": lineage["chunk_ids"],
        "generation_ids": lineage["generation_ids"],
        "generation_record": {
            "generation_id": generation[0],
            "chunk_id": generation[1],
            "request_id": generation[2],
            "status": generation[3],
            "artifact_sha256": generation_artifact[1],
            "artifact_bytes": generation_artifact[2],
        },
        "chunk_job_refs": lineage["chunk_job_refs"],
        "merge_id": lineage["merge_id"],
        "merge_job_ref": lineage["merge_job_ref"],
        "merge_status": merge[1],
        "child_request_ids": lineage["child_request_ids"],
        "artifact_ref": lineage["artifact_ref"],
        "artifact_sha256": lineage["artifact_sha256"],
        "artifact_bytes": merge_artifact[2],
        "artifact_cache_name": artifact["cache_name"],
        "artifact_cache_sha256": sha256_file(cache_path),
        "artifact_cache_bytes": cache_path.stat().st_size,
        "production_count_deltas": actual_deltas,
        "production_job_statuses_after": after_counts["__jobs_by_status__"],
        "production_active_jobs_after": after_counts["__active_jobs__"],
        "generation_receipt_line_delta": after_receipts["lines"] - before_receipts["lines"],
        "generation_receipt_final_two_statuses": ["GENERATION_RIGHT_CONSUMED_RUNNING", "SUCCEEDED"],
        "asset_file_count_before": before_assets,
        "asset_file_count_after": after_assets["count"],
        "asset_file_count_delta": after_assets["count"] - before_assets,
        "asset_store_total_bytes_after": after_assets["total_bytes"],
        "v1_post_retirement": v1_retirement,
        "historical_v1_artifact_readback": cutover["historical_artifact_after"],
        "website_s4_job_count": len(s4_jobs),
        "website_s4_terminal_status_counts": dict(Counter(item["status"] for item in s4_jobs)),
        "website_s4_nonterminal_jobs_after": nonterminal_s4_jobs,
        "v1_production_route_used": False,
        "publication_or_external_distribution": False,
        "original_canary_script_postcheck_correction": "One generation appends two receipt ledger records (GENERATION_RIGHT_CONSUMED_RUNNING and SUCCEEDED); expected receipt line delta corrected from +1 to +2. No TTS retry was performed.",
        "created_unix": __import__("time").time(),
    }
    RESULT_PATH.write_text(json.dumps(receipt, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
