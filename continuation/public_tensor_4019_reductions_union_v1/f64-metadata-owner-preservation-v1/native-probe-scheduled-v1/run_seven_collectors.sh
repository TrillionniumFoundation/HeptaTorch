#!/usr/bin/env bash
# Seven complete bounded original calls; two shared cold images; independent raw outputs.
set -euo pipefail
test "$#" -eq 0
test "$PWD" = "$GITHUB_WORKSPACE/.frontend"
test -d "$UNION_SCOPE/native/build"

run_core_mean() {
set -euo pipefail
sha256sum --check <<'PINS'
104138ea26770e03de1eec81ea8bea4fea726f59c5e49ab9f3c66794f4f0fa87  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/core/run_mean_suite.py
c8641f1d808bcffde67966285905d9998cdf45cbe5c2fea5a8e9f1209d1abea1  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/core/mean-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
34f0ccfae95889b5f3425b7a6502e997c3da54d8fcd3d3f4ece9dad37d3d6c9e  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/core-collector-supervision-input.json
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/core-collector-supervision-input.json --input-sha256 34f0ccfae95889b5f3425b7a6502e997c3da54d8fcd3d3f4ece9dad37d3d6c9e \
  --output "$UNION_SCOPE/mean/collector-supervision" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/core/run_mean_suite.py collect \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 c8641f1d808bcffde67966285905d9998cdf45cbe5c2fea5a8e9f1209d1abea1 \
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
  --source-report "$UNION_SCOPE/mean/source-preflight/source-report.json" \
  --output "$UNION_SCOPE/mean/qualification"
set +e
timeout --signal=TERM --kill-after=30s 300s python3.12 -I -S -B - \
  >"$UNION_SCOPE/mean/collector-supervision/post-validation.stdout" \
  2>"$UNION_SCOPE/mean/collector-supervision/post-validation.stderr" <<'PY'
import json, os
from pathlib import Path
root=Path(os.environ["UNION_SCOPE"])/"mean"
report=json.loads((root/"qualification/collection-report.json").read_bytes())
assert report["schema"]=="heptatorch.f64.mean-ad.actual-collection.v1"
assert report["status"]=="PASS_ISOLATED_F64_MEAN_AD_COMPLETE71X2_STRICT_COMPARISON"
assert len(report["complete_comparisons"])==142 and len(report["complete_comparison_reports"])==2
assert [row["side"] for row in report["complete_comparison_reports"]]==["a","b"]
for row in report["complete_comparison_reports"]:
    compared=row["value"]
    assert compared["schema"]=="heptatorch.f64.mean-ad.strict-paired-comparison.v1"
    assert compared["status"]=="PASS_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES"
    assert len(compared["complete_comparisons"])==71
    assert all(pair["equal"] is True for pair in compared["complete_comparisons"])
    assert compared["finite_infinity_signed_zero_original_bits_compared"] is True
    assert compared["NaN_class_only_in_comparison_original_payloads_retained_in_reports"] is True
    assert compared["tolerance_used"] is False and compared["source_predictions_used_as_oracle"] is False
    assert compared["full_F64_mean_equivalence_claimed"] is False
assert len(report["complete_processes"])==3
assert report["actual_Torch_reference_processes"]==1 and report["actual_native_Runtime_processes"]==2
assert report["actual_native_paired_cases"]==142 and report["actual_native_only_controls"]==28
assert report["complete_original_empty_Owner_proofs"]==2
assert report["actual_cold_paired_observations_equal"] is True
assert all(row["equal"] is True for row in report["complete_comparisons"])
assert report["complete_retention_errors"]==[] and report["primary_present"] is False
assert report["actual_CPython"] is True and report["actual_Torch_in_collector"] is False
assert report["canonical_installation_modified"] is False and report["candidate_installation_admitted"] is False
assert report["Runtime_loading_layer_derived"] is True and report["Tensor_operations_unchanged"] is True
assert report["complete_package_before_and_after_rechecked"] is True
assert report["original_private_eleven_checks_unchanged"] is True
assert report["old_image_qualification_transferred"] is False and report["mean_application_qualified"] is False
assert report["full_PyTorch_qualification"] is False and report["Tensor_methods_simulated"] is False
print(json.dumps(dict(status=report["status"],actual_finite_comparisons=142,
    actual_native_only_controls=28,complete_original_empty_Owner_proofs=2,
    actual_native_Runtime_processes=2,actual_Torch_reference_processes=1,
    production_admission_granted=False),sort_keys=True),flush=True)
PY
collector_post_exit=$?
set -e
collector_post_timeout=false
collector_post_status=POST_VALIDATION_FAILED
if [ "$collector_post_exit" -eq 0 ]; then
  collector_post_status=POST_VALIDATION_RETURNED_SUCCESS
elif [ "$collector_post_exit" -eq 124 ]; then
  collector_post_timeout=true
  collector_post_status=POST_VALIDATION_TIMEOUT
fi
printf '{"schema":"heptatorch.collector-bounds.post-validation.v1","status":"%s","exit_code":%s,"timeout_exit_124":%s,"deadline_seconds":300,"kill_after_seconds":30,"signal_137_is_not_classified_as_timeout":true,"original_validation_body_unchanged":true}\n' \
  "$collector_post_status" "$collector_post_exit" "$collector_post_timeout" \
  >"$UNION_SCOPE/mean/collector-supervision/post-validation-status.json"
printf 'Original collector post-validation status: %s (exit %s)\n' "$collector_post_status" "$collector_post_exit"
exit "$collector_post_exit"
}

run_core_typed() {
set -euo pipefail
sha256sum --check <<'PINS'
9511290c03a78d9b97bbd14b2640bcbaa29de831f0cc4a22f33643424181e85a  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/core/run_typed_suite.py
2def94c72c1bb4796d2854f1b1bfa5d9f711196177fc7e5856785d17fbdd1a49  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/core/typed-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
34f0ccfae95889b5f3425b7a6502e997c3da54d8fcd3d3f4ece9dad37d3d6c9e  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/core-collector-supervision-input.json
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/core-collector-supervision-input.json --input-sha256 34f0ccfae95889b5f3425b7a6502e997c3da54d8fcd3d3f4ece9dad37d3d6c9e \
  --output "$UNION_SCOPE/typed/collector-supervision" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/core/run_typed_suite.py collect \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 2def94c72c1bb4796d2854f1b1bfa5d9f711196177fc7e5856785d17fbdd1a49 \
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
  --source-report "$UNION_SCOPE/typed/source-preflight/source-report.json" \
  --output "$UNION_SCOPE/typed/qualification"
set +e
timeout --signal=TERM --kill-after=30s 300s python3.12 -I -S -B - \
  >"$UNION_SCOPE/typed/collector-supervision/post-validation.stdout" \
  2>"$UNION_SCOPE/typed/collector-supervision/post-validation.stderr" <<'PY'
import json, os
from pathlib import Path
root=Path(os.environ["UNION_SCOPE"])/"typed"
report=json.loads((root/"qualification/collection-report.json").read_bytes())
assert report["status"]=="PASS_ISOLATED_TYPED_PERMUTE_NOAD_NATIVE_AND_FIXED_TORCH_70X2"
assert len(report["complete_comparisons"])==140
assert report["actual_Torch_reference_processes"]==1 and report["actual_native_Runtime_processes"]==2
assert report["native_only_controls_passed"]==30 and report["complete_original_empty_Owner_proofs"]==32
assert report["complete_retention_errors"]==[] and report["primary_present"] is False
assert report["canonical_installation_modified"] is False and report["candidate_installation_admitted"] is False
assert report["Runtime_loading_layer_derived"] is True and report["Tensor_operations_unchanged"] is True
assert report["old_image_qualification_transferred"] is False
assert report["full_PyTorch_qualification"] is False and report["Tensor_methods_simulated"] is False
print(json.dumps(dict(status=report["status"],actual_finite_comparisons=140,
    actual_native_Runtime_processes=2,actual_Torch_reference_processes=1,
    production_admission_granted=False),sort_keys=True),flush=True)
PY
collector_post_exit=$?
set -e
collector_post_timeout=false
collector_post_status=POST_VALIDATION_FAILED
if [ "$collector_post_exit" -eq 0 ]; then
  collector_post_status=POST_VALIDATION_RETURNED_SUCCESS
elif [ "$collector_post_exit" -eq 124 ]; then
  collector_post_timeout=true
  collector_post_status=POST_VALIDATION_TIMEOUT
fi
printf '{"schema":"heptatorch.collector-bounds.post-validation.v1","status":"%s","exit_code":%s,"timeout_exit_124":%s,"deadline_seconds":300,"kill_after_seconds":30,"signal_137_is_not_classified_as_timeout":true,"original_validation_body_unchanged":true}\n' \
  "$collector_post_status" "$collector_post_exit" "$collector_post_timeout" \
  >"$UNION_SCOPE/typed/collector-supervision/post-validation-status.json"
printf 'Original collector post-validation status: %s (exit %s)\n' "$collector_post_status" "$collector_post_exit"
exit "$collector_post_exit"
}

run_public_mean_tensor() {
set -euo pipefail
sha256sum --check <<'PINS'
855a76aac41a8c32a6b17aabf3e14dfc364d1a9d7f8a8dce8456b79ea31ff72f  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_public_mean.py
3ad053bbd2219c61463095da8498c8b7c6515181a271e2fec7cb02ef447116b3  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/mean-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
cce29b62cf51e409c0f22d0eaaf611b1f3c46b94ee5b68b9aa492a67149bcba1  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/public-collector-supervision-input.json
5acfdbd493a10410c98178f7e77cf26b82c6b13362ef17b0d1ba3f69c9880cca  continuation/f64_mean_ad_v1/public-qualification-v1/join_public_results.py
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/public-collector-supervision-input.json --input-sha256 cce29b62cf51e409c0f22d0eaaf611b1f3c46b94ee5b68b9aa492a67149bcba1 \
  --output "$UNION_SCOPE/public-collectors-source/mean/supervision-tensor" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_public_mean.py collect --call-form tensor \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 3ad053bbd2219c61463095da8498c8b7c6515181a271e2fec7cb02ef447116b3 \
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
  --source-report "$UNION_SCOPE/public-collectors-source/mean/source-preflight/source-report.json" \
  --output "$UNION_SCOPE/public-collectors-source/mean/qualification-tensor"
set +e
timeout --signal=TERM --kill-after=30s 300s python3.12 -I -S -B continuation/f64_mean_ad_v1/public-qualification-v1/join_public_results.py validate \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --fixture "$GITHUB_WORKSPACE/.frontend/continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/mean-fixture-input.json" \
  --fixture-sha256 3ad053bbd2219c61463095da8498c8b7c6515181a271e2fec7cb02ef447116b3 \
  --scope "$UNION_SCOPE/public-collectors-source/mean" --call-form tensor \
  --output "$UNION_SCOPE/public-collectors-source/mean/supervision-tensor/complete-public-post-validation.json" \
  >"$UNION_SCOPE/public-collectors-source/mean/supervision-tensor/post-validation.stdout" \
  2>"$UNION_SCOPE/public-collectors-source/mean/supervision-tensor/post-validation.stderr"
collector_post_exit=$?
set -e
collector_post_timeout=false
collector_post_status=POST_VALIDATION_FAILED
if [ "$collector_post_exit" -eq 0 ]; then
  collector_post_status=POST_VALIDATION_RETURNED_SUCCESS
elif [ "$collector_post_exit" -eq 124 ]; then
  collector_post_timeout=true
  collector_post_status=POST_VALIDATION_TIMEOUT
fi
printf '{"schema":"heptatorch.collector-bounds.post-validation.v1","status":"%s","exit_code":%s,"timeout_exit_124":%s,"deadline_seconds":300,"kill_after_seconds":30,"signal_137_is_not_classified_as_timeout":true,"original71_comparator_unchanged":true,"public_actual_population":75}\n' \
  "$collector_post_status" "$collector_post_exit" "$collector_post_timeout" \
  >"$UNION_SCOPE/public-collectors-source/mean/supervision-tensor/post-validation-status.json"
printf 'Original collector post-validation status: %s (exit %s)\n' "$collector_post_status" "$collector_post_exit"
exit "$collector_post_exit"
}

run_public_mean_functional() {
set -euo pipefail
sha256sum --check <<'PINS'
855a76aac41a8c32a6b17aabf3e14dfc364d1a9d7f8a8dce8456b79ea31ff72f  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_public_mean.py
3ad053bbd2219c61463095da8498c8b7c6515181a271e2fec7cb02ef447116b3  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/mean-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
cce29b62cf51e409c0f22d0eaaf611b1f3c46b94ee5b68b9aa492a67149bcba1  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/public-collector-supervision-input.json
5acfdbd493a10410c98178f7e77cf26b82c6b13362ef17b0d1ba3f69c9880cca  continuation/f64_mean_ad_v1/public-qualification-v1/join_public_results.py
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/public-collector-supervision-input.json --input-sha256 cce29b62cf51e409c0f22d0eaaf611b1f3c46b94ee5b68b9aa492a67149bcba1 \
  --output "$UNION_SCOPE/public-collectors-source/mean/supervision-functional" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_public_mean.py collect --call-form functional \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 3ad053bbd2219c61463095da8498c8b7c6515181a271e2fec7cb02ef447116b3 \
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
  --source-report "$UNION_SCOPE/public-collectors-source/mean/source-preflight/source-report.json" \
  --output "$UNION_SCOPE/public-collectors-source/mean/qualification-functional"
set +e
timeout --signal=TERM --kill-after=30s 300s python3.12 -I -S -B continuation/f64_mean_ad_v1/public-qualification-v1/join_public_results.py validate \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --fixture "$GITHUB_WORKSPACE/.frontend/continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/mean-fixture-input.json" \
  --fixture-sha256 3ad053bbd2219c61463095da8498c8b7c6515181a271e2fec7cb02ef447116b3 \
  --scope "$UNION_SCOPE/public-collectors-source/mean" --call-form functional \
  --output "$UNION_SCOPE/public-collectors-source/mean/supervision-functional/complete-public-post-validation.json" \
  >"$UNION_SCOPE/public-collectors-source/mean/supervision-functional/post-validation.stdout" \
  2>"$UNION_SCOPE/public-collectors-source/mean/supervision-functional/post-validation.stderr"
collector_post_exit=$?
set -e
collector_post_timeout=false
collector_post_status=POST_VALIDATION_FAILED
if [ "$collector_post_exit" -eq 0 ]; then
  collector_post_status=POST_VALIDATION_RETURNED_SUCCESS
elif [ "$collector_post_exit" -eq 124 ]; then
  collector_post_timeout=true
  collector_post_status=POST_VALIDATION_TIMEOUT
fi
printf '{"schema":"heptatorch.collector-bounds.post-validation.v1","status":"%s","exit_code":%s,"timeout_exit_124":%s,"deadline_seconds":300,"kill_after_seconds":30,"signal_137_is_not_classified_as_timeout":true,"original71_comparator_unchanged":true,"public_actual_population":75}\n' \
  "$collector_post_status" "$collector_post_exit" "$collector_post_timeout" \
  >"$UNION_SCOPE/public-collectors-source/mean/supervision-functional/post-validation-status.json"
printf 'Original collector post-validation status: %s (exit %s)\n' "$collector_post_status" "$collector_post_exit"
exit "$collector_post_exit"
}

run_public_interfaces() {
set -euo pipefail
sha256sum --check <<'PINS'
b71ffa84461120bb08bffd0f37da72150f9d637b0d27806a32e4dfdaecf9cb7a  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_public_interfaces.py
627744c80e89a1de842b034302ca33a4735931548b3d3d4c9f0050ef66d9fe68  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/interfaces-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
cce29b62cf51e409c0f22d0eaaf611b1f3c46b94ee5b68b9aa492a67149bcba1  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/public-collector-supervision-input.json
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/public-collector-supervision-input.json --input-sha256 cce29b62cf51e409c0f22d0eaaf611b1f3c46b94ee5b68b9aa492a67149bcba1 \
  --output "$UNION_SCOPE/public-collectors-source/interfaces/collector-supervision" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_public_interfaces.py collect \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 627744c80e89a1de842b034302ca33a4735931548b3d3d4c9f0050ef66d9fe68 \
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
  --source-report "$UNION_SCOPE/public-collectors-source/interfaces/source-preflight/source-report.json" \
  --output "$UNION_SCOPE/public-collectors-source/interfaces/qualification"
}

run_f32_mean100() {
set -euo pipefail
sha256sum --check <<'PINS'
243d01375d0a0562dabc7ed5b8bb3888bbf579e5622b69e18826146c800af617  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_f32_mean100.py
aa8e46fffb5b4cadcdfe435d7276b136c1676ecf9763c65bcfd8c02c4a21e5b8  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/f32-mean-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
9e5f3b24423712cf7c0e4a4e3ea6e1ac1d010745ec1861b30030ec4f9e0e32b2  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/reductions-collector-supervision-input.json
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/reductions-collector-supervision-input.json --input-sha256 9e5f3b24423712cf7c0e4a4e3ea6e1ac1d010745ec1861b30030ec4f9e0e32b2 \
  --output "$UNION_SCOPE/reduction-collectors-source/f32/collector-supervision" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_f32_mean100.py collect \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 aa8e46fffb5b4cadcdfe435d7276b136c1676ecf9763c65bcfd8c02c4a21e5b8 \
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
  --source-report "$UNION_SCOPE/reduction-collectors-source/f32/source-preflight/source-report.json" \
  --output "$UNION_SCOPE/reduction-collectors-source/f32/qualification"
}

run_arg164_scalar29() {
set -euo pipefail
sha256sum --check <<'PINS'
b52ee9ae67314d9bb11d22099d03cedac599d4a93445f78379949d16ef60dc1a  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_arg164_scalar29.py
4dd670a67f3428cbe432fb7478a30a989cf0a8e2904437851f488bade4c15230  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/arg-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
9e5f3b24423712cf7c0e4a4e3ea6e1ac1d010745ec1861b30030ec4f9e0e32b2  continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/reductions-collector-supervision-input.json
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/reductions-collector-supervision-input.json --input-sha256 9e5f3b24423712cf7c0e4a4e3ea6e1ac1d010745ec1861b30030ec4f9e0e32b2 \
  --output "$UNION_SCOPE/reduction-collectors-source/arg/collector-supervision" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/run_arg164_scalar29.py collect \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 4dd670a67f3428cbe432fb7478a30a989cf0a8e2904437851f488bade4c15230 \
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
  --source-report "$UNION_SCOPE/reduction-collectors-source/arg/source-preflight/source-report.json" \
  --output "$UNION_SCOPE/reduction-collectors-source/arg/qualification"
}

launch="$UNION_SCOPE/collector-launch"
schedule="$UNION_SCOPE/collector-schedule"
mkdir "$launch" "$schedule"
declare -a collector_keys=("core_mean" "core_typed" "public_mean_tensor" "public_mean_functional" "public_interfaces" "f32_mean100" "arg164_scalar29")
declare -a collector_pids=()
declare -a active_keys=()
readonly max_parallel_collectors=2
failure=0
total_launched=0
total_reaped=0
printf '{"schema":"heptatorch.public4019-unified-native.bounded-schedule.v1","max_parallel_collectors":2,"collector_invocations":7,"finite_suite_families":7,"planned_native_children":14,"planned_reference_children":7,"cold_builds":2,"original_outer_seconds":3600,"original_cleanup_seconds":30,"original_seal_seconds":60,"original_child_seconds":600,"postvalidation_deadline_seconds_where_present":300,"original_step_minutes":75,"all_original_calls_preserved":true,"resource_contention_cause_proven":false,"full_PyTorch_qualification":false}\n' >"$schedule/plan.json"
: >"$schedule/events.tsv"
for ((batch_start=0; batch_start<${#collector_keys[@]}; batch_start+=max_parallel_collectors)); do
  collector_pids=()
  active_keys=()
  for ((index=batch_start; index<batch_start+max_parallel_collectors && index<${#collector_keys[@]}; index++)); do
    key="${collector_keys[$index]}"
    "run_$key" >"$launch/$key.stdout" 2>"$launch/$key.stderr" &
    pid=$!
    collector_pids+=("$pid")
    active_keys+=("$key")
    total_launched=$((total_launched+1))
    printf 'launched\t%s\t%s\t%s\t-\n' "$key" "$pid" "$EPOCHREALTIME" >>"$schedule/events.tsv"
  done
  for index in "${!collector_pids[@]}"; do
    code=0
    wait "${collector_pids[$index]}" || code=$?
    key="${active_keys[$index]}"
    total_reaped=$((total_reaped+1))
    printf 'reaped\t%s\t%s\t%s\t%s\n' "$key" "${collector_pids[$index]}" "$EPOCHREALTIME" "$code" >>"$schedule/events.tsv"
    status=RETURNED_NONZERO
    if [ "$code" -eq 0 ]; then
      status=RETURNED_ZERO
    else
      failure=1
    fi
    printf '{"schema":"heptatorch.public4019-unified-native.collector-launch.v1","key":"%s","status":"%s","exit_code":%s,"original_outer_seconds":3600,"original_cleanup_seconds":30,"original_seal_seconds":60,"original_child_seconds":600,"postvalidation_deadline_seconds_where_present":300,"raw_original_streams_preserved":true,"historical_pass_transferred":false,"full_PyTorch_qualification":false}\n' \
      "$key" "$status" "$code" >"$launch/$key.exit.json"
  done
done
test "$total_launched" -eq 7
test "$total_reaped" -eq 7
printf '{"schema":"heptatorch.public4019-unified-native.bounded-schedule-complete.v1","max_parallel_collectors":2,"launched":%s,"reaped":%s,"all_seven_returned":true,"historical_pass_transferred":false,"full_PyTorch_qualification":false}\n' \
  "$total_launched" "$total_reaped" >"$schedule/complete.json"
printf '{"schema":"heptatorch.public4019-unified-native.seven-calls.v1","all_returned_zero":%s,"collector_invocations":7,"finite_suite_families":7,"planned_native_children":14,"planned_reference_children":7,"build_directory":"%s","cold_builds":2,"historical_pass_transferred":false,"full_PyTorch_qualification":false}\n' \
  "$([ "$failure" -eq 0 ] && printf true || printf false)" "$UNION_SCOPE/native" >"$launch/complete-launch-status.json"
exit "$failure"
