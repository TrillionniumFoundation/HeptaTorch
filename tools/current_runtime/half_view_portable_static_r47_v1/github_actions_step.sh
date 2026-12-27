#!/usr/bin/env bash
set -euo pipefail
: "${GITHUB_WORKSPACE:?A checked-out repository is required}"
: "${RUNNER_TEMP:?A separate runner temporary directory is required}"
: "${GITHUB_RUN_ID:?}"
: "${GITHUB_RUN_ATTEMPT:?}"
case "${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}" in *[!0-9-]*) exit 2;; esac
task_output="${RUNNER_TEMP}/half-view-source-static-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"
test ! -e "${task_output}"
exec /usr/bin/python3 -I -S -B \
  "${GITHUB_WORKSPACE}/tools/ci/half_view_source_static_r47_v1/RUN_CI.py" \
  --repository "${GITHUB_WORKSPACE}" \
  --output "${task_output}"
