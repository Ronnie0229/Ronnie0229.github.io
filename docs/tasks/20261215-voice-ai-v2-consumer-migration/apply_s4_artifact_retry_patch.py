from __future__ import annotations

import hashlib
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TARGET = ROOT / "scripts" / "read_aloud_s4_runner.py"


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one source match, got {count}")
    return source.replace(old, new, 1)


source = TARGET.read_text(encoding="utf-8")
source = replace_once(
    source,
    "from read_aloud_s4_v2_provider import HttpVoiceProvider, child_request_id",
    "from read_aloud_s4_v2_provider import (\n"
    "    HttpVoiceProvider, child_request_id, V2ApiError,\n"
    "    V2ArtifactIntegrityError, V2TransportUnknown,\n"
    ")",
    "V2 error imports",
)
source = replace_once(
    source,
    '''    try:
        data = provider.artifact(artifact_ref)
    except RunnerError:
        raise
    except Exception as exc:
        raise RunnerError("ARTIFACT_READBACK_FAILED") from exc
''',
    '''    try:
        data = provider.artifact(artifact_ref)
    except RunnerError:
        raise
    except V2TransportUnknown as exc:
        raise RunnerError("ARTIFACT_READBACK_UNKNOWN") from exc
    except V2ApiError as exc:
        if exc.status_code >= 500 or exc.status_code == 503:
            raise RunnerError("ARTIFACT_READBACK_UNKNOWN") from exc
        raise RunnerError("ARTIFACT_READBACK_FAILED") from exc
    except V2ArtifactIntegrityError as exc:
        raise RunnerError("ARTIFACT_SHA256_MISMATCH") from exc
    except Exception as exc:
        raise RunnerError("ARTIFACT_READBACK_FAILED") from exc
''',
    "artifact error taxonomy",
)
source = replace_once(
    source,
    '''        except RunnerError as exc:
            job["status"] = "TERMINAL_FAIL_CLOSED"
            job["last_error"] = exc.code
            job["provider_result"] = evidence
            job["artifact"] = None
            return _persist_job(path, job)
        job["status"] = "TERMINAL_PASS"
''',
    '''        except RunnerError as exc:
            if exc.code == "ARTIFACT_READBACK_UNKNOWN":
                job["status"] = "CALL_IN_PROGRESS_OR_RESULT_UNKNOWN"
                job["last_error"] = exc.code
                job["provider_result"] = evidence
                job["artifact"] = None
                return _persist_job(path, job)
            job["status"] = "TERMINAL_FAIL_CLOSED"
            job["last_error"] = exc.code
            job["provider_result"] = evidence
            job["artifact"] = None
            return _persist_job(path, job)
        job["status"] = "TERMINAL_PASS"
''',
    "artifact unknown replay state",
)

mode = TARGET.stat().st_mode & 0o777
fd, temp_name = tempfile.mkstemp(prefix=".read_aloud_s4_runner.", suffix=".tmp", dir=TARGET.parent)
try:
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
        handle.write(source)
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

print("patched=scripts/read_aloud_s4_runner.py")
print("sha256=" + hashlib.sha256(TARGET.read_bytes()).hexdigest())
