set -euo pipefail
python3 -I -S -B "tools/current_runtime/current110_native975/READ_NATIVE975_REPORTS.py" \
  --root "$CURRENT110_CI_ROOT" --evidence "$CURRENT110_NATIVE_EVIDENCE" \
  --head "$GITHUB_SHA" --run-id "$GITHUB_RUN_ID" --attempt "$GITHUB_RUN_ATTEMPT"
