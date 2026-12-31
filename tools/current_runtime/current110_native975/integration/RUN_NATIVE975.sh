set -euo pipefail
test -d "$HT_REFERENCE_STREAMS"
python3 -I -S -B - <<'PY' > "$HT_REFERENCE_STREAMS/native975.stdout" 2> "$HT_REFERENCE_STREAMS/native975.stderr"
import hashlib, os, subprocess, sys
from pathlib import Path
repo = Path(os.environ["GITHUB_WORKSPACE"])
base = Path(os.environ["CURRENT110_CI_ROOT"])
report = Path(os.environ["HT_REFERENCE_RESULTS"]) / "REPORT.json"
raw = report.read_bytes()
command = [sys.executable, "-I", "-S", "-B", str(repo / "tools/current_runtime/current110_native975/RUN_CI_NATIVE975_PIPELINE.py"),
           "--repo", str(repo), "--head", os.environ["GITHUB_SHA"],
           "--run-id", os.environ["GITHUB_RUN_ID"], "--attempt", os.environ["GITHUB_RUN_ATTEMPT"],
           "--controls", str(repo / "tools/current_runtime/current110_native975"),
           "--reference-report", str(report), "--reference-bytes", str(len(raw)),
           "--reference-sha256", hashlib.sha256(raw).hexdigest(),
           "--native-report", str(base / "native/result/REPORT.json"),
           "--machine-report", str(base / "machine/result/REPORT.json"),
           "--output", str(base / "native975-launch")]
raise SystemExit(subprocess.call(command))
PY
