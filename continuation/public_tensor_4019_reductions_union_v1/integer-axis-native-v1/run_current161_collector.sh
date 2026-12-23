#!/usr/bin/env bash
# One complete bounded current161 call on two shared cold images.
set -euo pipefail
test "$#" -eq 0
test "$PWD" = "$GITHUB_WORKSPACE/.frontend"
test -d "$UNION_SCOPE/native/build"
run_current161() {
set -euo pipefail
sha256sum --check <<'PINS'
b89e7608ea0e8e016722776a72fb33bde0515e1703e5ae570a38b058930b423a  continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/run_current161.py
ba1e51e527871cb97c3688424b4b643c252b3996c5f26b1f16c09de69074edea  continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
e0adcc5de8876dab91f6e6de2cec57c62dfec65cfedd0f972ad81b188f0d072b  continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/collector-supervision-input.json
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/collector-supervision-input.json --input-sha256 e0adcc5de8876dab91f6e6de2cec57c62dfec65cfedd0f972ad81b188f0d072b \
  --output "$UNION_SCOPE/current161-source/integer161/collector-supervision" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/integer-axis-native-v1/run_current161.py collect \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 ba1e51e527871cb97c3688424b4b643c252b3996c5f26b1f16c09de69074edea \
  --python "$RUNNER_TEMP/hia-dtype-properties-runtime/private-reference/bin/python3.12" \
  --dtype-package "$GITHUB_WORKSPACE" \
  --dtype-installation "$RUNNER_TEMP/hia-public-dtype-frontend/installation/installation.json" \
  --dtype-qualification "$RUNNER_TEMP/hia-public-dtype-frontend/qualification.json" \
  --native-repository "$GITHUB_WORKSPACE/.native-active" \
  --build "$UNION_SCOPE/native" \
  --source "$UNION_SCOPE/candidate-source" \
  --base-source "$MSE4005_SCOPE/prepared-source" \
  --original-native "$UNION_SCOPE/original-native-contract.json" \
  --active-native-sha256 "$MSE4005_ACTIVE_SHA256" \
  --source-report "$UNION_SCOPE/current161-source/integer161/source-preflight/source-report.json" \
  --output "$UNION_SCOPE/current161-source/integer161/qualification"
}

run_current161
