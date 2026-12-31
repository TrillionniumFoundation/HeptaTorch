set -euo pipefail
test -d "$HT_REFERENCE_STREAMS"
python3 -I -S -B - <<'PY' > "$HT_REFERENCE_STREAMS/native975-regression.stdout" 2> "$HT_REFERENCE_STREAMS/native975-regression.stderr"
import os, shutil, subprocess, sys
from pathlib import Path
source = Path(os.environ["GITHUB_WORKSPACE"]) / "tools/current_runtime/current110_native975"
work = Path(os.environ["RUNNER_TEMP"]) / ("heptatorch-native975-regression-" + os.environ["GITHUB_RUN_ID"] + "-" + os.environ["GITHUB_RUN_ATTEMPT"])
shutil.copytree(source, work, ignore=shutil.ignore_patterns("LOCAL_NATIVE975_CHECKS*.json", "__pycache__", "*.pyc"))
report = work / "LOCAL_NATIVE975_CHECKS.actual.json"
subprocess.run([sys.executable, "-I", "-S", "-B", str(work / "CHECK_CI_NATIVE975.py"), "--output", str(report)], check=True, timeout=40)
shutil.copyfile(report, Path(os.environ["HT_REFERENCE_STREAMS"]) / "native975-regression-report.json")
PY
