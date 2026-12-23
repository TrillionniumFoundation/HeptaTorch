#!/usr/bin/env bash
# Seven complete bounded original calls; two shared cold images; independent raw outputs.
set -euo pipefail
test "$#" -eq 0
test "$PWD" = "$GITHUB_WORKSPACE/.frontend"
test -d "$UNION_SCOPE/native/build"

run_core_mean() {
set -euo pipefail
sha256sum --check <<'PINS'
e562a43e9ef6f170b2b6a8b6f98ef13819643b86c3a30edc07e87a46135db634  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/run_mean_suite.py
d09892f843cd548812c290aab34e0aba66872562b9b5a53ebdf71778db8733c3  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/mean-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
411091f64299bf02d0caad1dcda64e09236264a66feb39d791f5c56fb89f67d1  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/core-collector-supervision-input.json
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/core-collector-supervision-input.json --input-sha256 411091f64299bf02d0caad1dcda64e09236264a66feb39d791f5c56fb89f67d1 \
  --output "$UNION_SCOPE/mean/collector-supervision" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/run_mean_suite.py collect \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 d09892f843cd548812c290aab34e0aba66872562b9b5a53ebdf71778db8733c3 \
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
aaa241b03a8ae6e7b679e5d03ab0583dffeb766aa9696b2bda4c11efd1b35dd0  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/run_typed_suite.py
9702c8b1f6ac1fb35087728e13790a1bd8e50ec79887528678b9edcb924025c9  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/typed-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
411091f64299bf02d0caad1dcda64e09236264a66feb39d791f5c56fb89f67d1  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/core-collector-supervision-input.json
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/core-collector-supervision-input.json --input-sha256 411091f64299bf02d0caad1dcda64e09236264a66feb39d791f5c56fb89f67d1 \
  --output "$UNION_SCOPE/typed/collector-supervision" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/core/run_typed_suite.py collect \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 9702c8b1f6ac1fb35087728e13790a1bd8e50ec79887528678b9edcb924025c9 \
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
eab678f0428ecb13d562fea6bd8f48b2003e6d9003ac23ca3f3abcb4e75c2893  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_public_mean.py
0011486db7965e4d7268d757315f18421afe257630346bbd0167ab6bb0480e5b  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/mean-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
8e20e68868f90596fd9bd923d4827ad37dd7d377602fddcdcd29215ee611bc0b  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/public-collector-supervision-input.json
5acfdbd493a10410c98178f7e77cf26b82c6b13362ef17b0d1ba3f69c9880cca  continuation/f64_mean_ad_v1/public-qualification-v1/join_public_results.py
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/public-collector-supervision-input.json --input-sha256 8e20e68868f90596fd9bd923d4827ad37dd7d377602fddcdcd29215ee611bc0b \
  --output "$UNION_SCOPE/public-collectors-source/mean/supervision-tensor" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_public_mean.py collect --call-form tensor \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 0011486db7965e4d7268d757315f18421afe257630346bbd0167ab6bb0480e5b \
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
  --fixture "$GITHUB_WORKSPACE/.frontend/continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/mean-fixture-input.json" \
  --fixture-sha256 0011486db7965e4d7268d757315f18421afe257630346bbd0167ab6bb0480e5b \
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
eab678f0428ecb13d562fea6bd8f48b2003e6d9003ac23ca3f3abcb4e75c2893  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_public_mean.py
0011486db7965e4d7268d757315f18421afe257630346bbd0167ab6bb0480e5b  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/mean-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
8e20e68868f90596fd9bd923d4827ad37dd7d377602fddcdcd29215ee611bc0b  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/public-collector-supervision-input.json
5acfdbd493a10410c98178f7e77cf26b82c6b13362ef17b0d1ba3f69c9880cca  continuation/f64_mean_ad_v1/public-qualification-v1/join_public_results.py
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/public-collector-supervision-input.json --input-sha256 8e20e68868f90596fd9bd923d4827ad37dd7d377602fddcdcd29215ee611bc0b \
  --output "$UNION_SCOPE/public-collectors-source/mean/supervision-functional" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_public_mean.py collect --call-form functional \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 0011486db7965e4d7268d757315f18421afe257630346bbd0167ab6bb0480e5b \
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
  --fixture "$GITHUB_WORKSPACE/.frontend/continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/mean-fixture-input.json" \
  --fixture-sha256 0011486db7965e4d7268d757315f18421afe257630346bbd0167ab6bb0480e5b \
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
945e387ec1bd82e8ca908ed39bad07d00a6e1eea40bddeda5ece2d59bf61d14f  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_public_interfaces.py
84d5be453bd6716f901566ec9b68d8a523953edc63db72a91dc33cb5cea1f25f  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/interfaces-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
8e20e68868f90596fd9bd923d4827ad37dd7d377602fddcdcd29215ee611bc0b  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/public-collector-supervision-input.json
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/public-collector-supervision-input.json --input-sha256 8e20e68868f90596fd9bd923d4827ad37dd7d377602fddcdcd29215ee611bc0b \
  --output "$UNION_SCOPE/public-collectors-source/interfaces/collector-supervision" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_public_interfaces.py collect \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 84d5be453bd6716f901566ec9b68d8a523953edc63db72a91dc33cb5cea1f25f \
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
537e43db273f3cf2249f858132324638bbad8d563cfca4bbf3b5b8b75c606418  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_f32_mean100.py
716ffadaeef11d771c2ce094360a6224a8c73e7e7c4049839d1050f10f412dfc  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/f32-mean-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
bc5d525d56643b21c4244b85e322b181d3ba8330289707e0ed335414b831791e  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/reductions-collector-supervision-input.json
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/reductions-collector-supervision-input.json --input-sha256 bc5d525d56643b21c4244b85e322b181d3ba8330289707e0ed335414b831791e \
  --output "$UNION_SCOPE/reduction-collectors-source/f32/collector-supervision" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_f32_mean100.py collect \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 716ffadaeef11d771c2ce094360a6224a8c73e7e7c4049839d1050f10f412dfc \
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
f8d6230d321253c16ab5827cd8a22f25d5f20ba3c2c39415d241638c3b47c61e  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_arg164_scalar29.py
a1c8a05396f4cf44ff2b6f72cb633a8353d35178f80db9b333a456584694f36d  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/arg-fixture-input.json
2e364fd0c4bdd03afcd0e41a18f7d619fff21c7d63bd6a83c09b0b77a93d3f9d  continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py
bc5d525d56643b21c4244b85e322b181d3ba8330289707e0ed335414b831791e  continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/reductions-collector-supervision-input.json
PINS
python3.12 -I -S -B continuation/collector_execution_bounds_v1/outer-supervision-v1/run_bounded_collector.py \
  --repository "$GITHUB_WORKSPACE/.frontend" \
  --input continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/native/reductions-collector-supervision-input.json --input-sha256 bc5d525d56643b21c4244b85e322b181d3ba8330289707e0ed335414b831791e \
  --output "$UNION_SCOPE/reduction-collectors-source/arg/collector-supervision" \
  --cwd "$GITHUB_WORKSPACE/.frontend" \
  -- python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/run_arg164_scalar29.py collect \
  --repository "$GITHUB_WORKSPACE/.frontend" --fixture-sha256 a1c8a05396f4cf44ff2b6f72cb633a8353d35178f80db9b333a456584694f36d \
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
