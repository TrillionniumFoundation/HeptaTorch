python3.12 -I -S -B - <<'PY'
import json,os
from pathlib import Path
assert Path.cwd()==Path(os.environ["GITHUB_WORKSPACE"])
assert os.environ["GITHUB_SHA"]=="daaa726d6ebabe9bb8b6b948cf80ce1784df8519"
assert os.environ["PYTHONDONTWRITEBYTECODE"]=="1"
print(json.dumps(dict(status="PASS_CAPTURE_WORKSPACE_AND_COMMIT_FORWARDING",cwd=str(Path.cwd()),sha=os.environ["GITHUB_SHA"],independent_ci_runtime_qualified=False)))
PY
