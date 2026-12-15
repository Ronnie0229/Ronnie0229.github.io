from pathlib import Path
import re

target = Path(__file__).with_name("verify_v2_asgi_integration.py")
source = target.read_text(encoding="utf-8")
source, count = re.subn(
    r'^VOICE_AI_ROOT = Path\(.*\)$',
    'VOICE_AI_ROOT = Path(os.environ["VOICE_AI_WORKSPACE_ROOT"]).resolve(strict=True)',
    source,
    count=1,
    flags=re.MULTILINE,
)
if count != 1:
    raise RuntimeError("VOICE_AI_ROOT_ASSIGNMENT_NOT_UNIQUE")
target.write_text(source, encoding="utf-8")
print("integration_root=ENVIRONMENT_ONLY")
