#!/usr/bin/env bash
# Seven complete bounded original calls; two shared cold images; independent raw outputs.
set -euo pipefail
test "$#" -eq 0
test "$PWD" = "$GITHUB_WORKSPACE/.frontend"
test -d "$UNION_SCOPE/native/build"

run_core_mean() {
set -euo pipefail
sha256sum --check <<'PINS'
fdf70b2ad204f13770c96c03962f8a2935a9cd671f144bad7392193ee064b133  continuation/f64_mean_avx2_order_union_v1/export-closure-v1/run_mean_suite.py
0ab83c51b69401024ab8b46c4fcebdd3b5f324317e82eccbe40619157a10b02e  continuation/f64_mean_avx2_order_union_v1/export-closure-v1/mean-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
eaa71a55116fa5de8551dc80c5f13a66e1267a1262b19b4e92709c988b517151  continuation/f64_mean_avx2_order_union_v1/export-closure-v1/collector-supervision-input.json
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/f64_mean_avx2_order_union_v1/export-closure-v1/collector-supervision-input.json --input-sha256 eaa71a55116fa5de8551dc80c5f13a66e1267a1262b19b4e92709c988b517151 \
  --output "$UNION_SCOPE/mean/collector-supervision" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/f64_mean_avx2_order_union_v1/export-closure-v1/run_mean_suite.py collect \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 0ab83c51b69401024ab8b46c4fcebdd3b5f324317e82eccbe40619157a10b02e \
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
b2ffec39f66ec01faf49b7733c2d5d2b334557b9806a7369014fffc3789d40e4  continuation/f64_mean_avx2_order_union_v1/export-closure-v1/run_typed_suite.py
fe95ccaa4089158dce8bb2f5afc41ab2af944692439b21a0ac82996744c2a6a4  continuation/f64_mean_avx2_order_union_v1/export-closure-v1/typed-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
eaa71a55116fa5de8551dc80c5f13a66e1267a1262b19b4e92709c988b517151  continuation/f64_mean_avx2_order_union_v1/export-closure-v1/collector-supervision-input.json
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/f64_mean_avx2_order_union_v1/export-closure-v1/collector-supervision-input.json --input-sha256 eaa71a55116fa5de8551dc80c5f13a66e1267a1262b19b4e92709c988b517151 \
  --output "$UNION_SCOPE/typed/collector-supervision" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/f64_mean_avx2_order_union_v1/export-closure-v1/run_typed_suite.py collect \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 fe95ccaa4089158dce8bb2f5afc41ab2af944692439b21a0ac82996744c2a6a4 \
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
b7cd13f90be1d16257f24f17936bc9bcd7af6f93c9bcedb01832d9dfa74983be  continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/driver.py
b2f388b59d79657db3c432193629f587b4d08af16d84bc3d5ebd1c3b7e90f507  continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/mean-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
53310904ae7965d39fcd316d3136169f52f93db51b9e27e624d4799922d9b8d1  continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/public-collector-supervision-input.json
5acfdbd493a10410c98178f7e77cf26b82c6b13362ef17b0d1ba3f69c9880cca  continuation/f64_mean_ad_v1/public-qualification-v1/join_public_results.py
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/public-collector-supervision-input.json --input-sha256 53310904ae7965d39fcd316d3136169f52f93db51b9e27e624d4799922d9b8d1 \
  --output "$UNION_SCOPE/public-collectors-source/mean/supervision-tensor" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/driver.py collect --call-form tensor \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 b2f388b59d79657db3c432193629f587b4d08af16d84bc3d5ebd1c3b7e90f507 \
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
  --fixture "$GITHUB_WORKSPACE/.frontend/continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/mean-fixture-input.json" \
  --fixture-sha256 b2f388b59d79657db3c432193629f587b4d08af16d84bc3d5ebd1c3b7e90f507 \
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
b7cd13f90be1d16257f24f17936bc9bcd7af6f93c9bcedb01832d9dfa74983be  continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/driver.py
b2f388b59d79657db3c432193629f587b4d08af16d84bc3d5ebd1c3b7e90f507  continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/mean-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
53310904ae7965d39fcd316d3136169f52f93db51b9e27e624d4799922d9b8d1  continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/public-collector-supervision-input.json
5acfdbd493a10410c98178f7e77cf26b82c6b13362ef17b0d1ba3f69c9880cca  continuation/f64_mean_ad_v1/public-qualification-v1/join_public_results.py
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/public-collector-supervision-input.json --input-sha256 53310904ae7965d39fcd316d3136169f52f93db51b9e27e624d4799922d9b8d1 \
  --output "$UNION_SCOPE/public-collectors-source/mean/supervision-functional" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/driver.py collect --call-form functional \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 b2f388b59d79657db3c432193629f587b4d08af16d84bc3d5ebd1c3b7e90f507 \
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
  --fixture "$GITHUB_WORKSPACE/.frontend/continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/mean-fixture-input.json" \
  --fixture-sha256 b2f388b59d79657db3c432193629f587b4d08af16d84bc3d5ebd1c3b7e90f507 \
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
01254cd8b587c0960c8a950248efd7a07c15271ea313e2ad3291a618988baa90  continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/run_interfaces.py
647193d7d86ec827539e67b37c1fa45881d1abb53893f19ab3ca10814ed3b21c  continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/interfaces-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
53310904ae7965d39fcd316d3136169f52f93db51b9e27e624d4799922d9b8d1  continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/public-collector-supervision-input.json
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/public-collector-supervision-input.json --input-sha256 53310904ae7965d39fcd316d3136169f52f93db51b9e27e624d4799922d9b8d1 \
  --output "$UNION_SCOPE/public-collectors-source/interfaces/collector-supervision" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/run_interfaces.py collect \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 647193d7d86ec827539e67b37c1fa45881d1abb53893f19ab3ca10814ed3b21c \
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
715299ad5b1ac86dbaf816b6381223d4e9481898a8ed1d73d51c4ea66573a462  continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/run_f32_mean100.py
5021311d349b283142a79463e292b5e98c8bdbc68003e8784068f9ce2536e0a5  continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/f32-mean-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
c8296dc0c76207beb01fc365ea84075b2e8a52e89224453b096e6f9c71b3f1a3  continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/reductions-collector-supervision-input.json
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/reductions-collector-supervision-input.json --input-sha256 c8296dc0c76207beb01fc365ea84075b2e8a52e89224453b096e6f9c71b3f1a3 \
  --output "$UNION_SCOPE/reduction-collectors-source/f32/collector-supervision" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/run_f32_mean100.py collect \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 5021311d349b283142a79463e292b5e98c8bdbc68003e8784068f9ce2536e0a5 \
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
d066daddaa6b0218483a46cad84e5a30169c03a7bf72bedd579ce1f905d0f0c4  continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/run_arg164_scalar29.py
d7eb77a6e0d00c86701ef411bcc676e88809f10f644dd6ced9f3f44224516f14  continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/arg-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
c8296dc0c76207beb01fc365ea84075b2e8a52e89224453b096e6f9c71b3f1a3  continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/reductions-collector-supervision-input.json
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/unified-native-v2/reductions-collector-supervision-input.json --input-sha256 c8296dc0c76207beb01fc365ea84075b2e8a52e89224453b096e6f9c71b3f1a3 \
  --output "$UNION_SCOPE/reduction-collectors-source/arg/collector-supervision" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/run_arg164_scalar29.py collect \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 d7eb77a6e0d00c86701ef411bcc676e88809f10f644dd6ced9f3f44224516f14 \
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
mkdir "$launch"
declare -a collector_keys=()
declare -a collector_pids=()
collector_keys+=("core_mean")
run_core_mean >"$launch/core_mean.stdout" 2>"$launch/core_mean.stderr" &
collector_pids+=("$!")
collector_keys+=("core_typed")
run_core_typed >"$launch/core_typed.stdout" 2>"$launch/core_typed.stderr" &
collector_pids+=("$!")
collector_keys+=("public_mean_tensor")
run_public_mean_tensor >"$launch/public_mean_tensor.stdout" 2>"$launch/public_mean_tensor.stderr" &
collector_pids+=("$!")
collector_keys+=("public_mean_functional")
run_public_mean_functional >"$launch/public_mean_functional.stdout" 2>"$launch/public_mean_functional.stderr" &
collector_pids+=("$!")
collector_keys+=("public_interfaces")
run_public_interfaces >"$launch/public_interfaces.stdout" 2>"$launch/public_interfaces.stderr" &
collector_pids+=("$!")
collector_keys+=("f32_mean100")
run_f32_mean100 >"$launch/f32_mean100.stdout" 2>"$launch/f32_mean100.stderr" &
collector_pids+=("$!")
collector_keys+=("arg164_scalar29")
run_arg164_scalar29 >"$launch/arg164_scalar29.stdout" 2>"$launch/arg164_scalar29.stderr" &
collector_pids+=("$!")
failure=0
for index in "${!collector_pids[@]}"; do
  code=0
  wait "${collector_pids[$index]}" || code=$?
  key="${collector_keys[$index]}"
  status=RETURNED_NONZERO
  if [ "$code" -eq 0 ]; then
    status=RETURNED_ZERO
  else
    failure=1
  fi
  printf '{"schema":"heptatorch.public4019-unified-native.collector-launch.v1","key":"%s","status":"%s","exit_code":%s,"original_outer_seconds":3600,"original_cleanup_seconds":30,"original_seal_seconds":60,"original_child_seconds":600,"postvalidation_deadline_seconds_where_present":300,"raw_original_streams_preserved":true,"historical_pass_transferred":false,"full_PyTorch_qualification":false}\n' \
    "$key" "$status" "$code" >"$launch/$key.exit.json"
done
printf '{"schema":"heptatorch.public4019-unified-native.seven-calls.v1","all_returned_zero":%s,"collector_invocations":7,"finite_suite_families":7,"planned_native_children":14,"planned_reference_children":7,"build_directory":"%s","cold_builds":2,"historical_pass_transferred":false,"full_PyTorch_qualification":false}\n' \
  "$([ "$failure" -eq 0 ] && printf true || printf false)" "$UNION_SCOPE/native" >"$launch/complete-launch-status.json"
exit "$failure"
