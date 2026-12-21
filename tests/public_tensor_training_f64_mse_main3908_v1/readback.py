"""Exact finite comparison after complete parent custody/admission checks."""
import json

NATIVE_ORDINALS = tuple(range(5,19)) + (20,)


def _need(value, message):
    if not value:
        raise ValueError(message)


def _projection(value):
    if isinstance(value, list):
        return [_projection(x) for x in value]
    if isinstance(value, dict):
        omitted={"complete_native_metadata","complete_native_wire","native_source_stability","native_default_before","native_default_after"}
        return {k:_projection(v) for k,v in value.items() if k not in omitted}
    return value


def compare_mse_observations(reference, cold_a, cold_b, exact_binding):
    _need(reference["schema"]=="heptatorch.f64-mse.profiled-reference.v1"
          and reference["complete"] is True and reference["defaults_restored"] is True,
          "complete serial reference and restored defaults")
    profile=reference["profile"]
    _need(profile["profile_id"]=="x86-avx2-f64-sum-ilp4-serial-v1"
          and profile["effective_sum_lanes"]==4 and profile["num_threads"]==1
          and profile["scalar_step_default"]=="torch.float32",
          "exact fixed mean and optimizer scalar profile")
    original=reference["complete_observations"]
    _need(original["complete"] is True
          and original["torch_git_version"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
          and len(original["complete_observations"])==21
          and [x["ordinal"] for x in original["complete_observations"]]==list(range(21)),
          "all21 unchanged actual reference observations")
    population=original["complete_population"]
    _need(original["schema"]=="heptatorch.f64-mean-mse.fixed-torch-observations.v1"
          and original["status"]=="COMPLETE_FIXED_TORCH_OBSERVATIONS_ONLY"
          and original["fatal_error"] is None
          and population==exact_binding["complete_population"]
          and population["case_count"]==21 and len(population["cases"])==21
          and [c["ordinal"] for c in population["cases"]]==list(range(21))
          and len({c["id"] for c in population["cases"]})==21,
          "exact source-owned complete fixed21 population and terminal reference")
    cases={c["ordinal"]:c for c in population["cases"]}
    observed={x["ordinal"]:x for x in original["complete_observations"]}
    checks=[]
    for side,native in (("a",cold_a),("b",cold_b)):
        _need(native["schema"]=="heptatorch.f64-mse.native-observations.v1"
              and native["complete"] is True and native["fatal_error"] is None
              and native["native_source"]==exact_binding["source"]
              and native["native_image"]==exact_binding["native"]
              and native["complete_population"]==population
              and native["status"]=="COMPLETE_NATIVE_OBSERVATIONS_ONLY",
              "complete same-image native source/population "+side)
        rows=native["complete_observations"]
        _need(tuple(x["ordinal"] for x in rows)==NATIVE_ORDINALS
              and tuple(x["ordinal"] for x in native["cleanup"])==NATIVE_ORDINALS
              and all(not x["secondary"] for x in native["cleanup"]),
              "exact fifteen native rows and complete clean teardown "+side)
        for row in rows:
            ordinal=row["ordinal"];expected=observed[ordinal];case=cases[ordinal]
            _need(row["id"]==expected["id"]==case["id"],"original identity and ordering")
            statuses={"observe_forward_no_backward":"OBSERVED_FORWARD_ONLY",
                      "observe_forward_and_backward":"OBSERVED_FORWARD_AND_BACKWARD",
                      "observe_saved_version_error":"OBSERVED_SAVED_VERSION_ERROR",
                      "observe_two_complete_steps":"OBSERVED_TWO_COMPLETE_TRAINING_STEPS"}
            _need(row["status"]==expected["status"]==statuses[case["expected_outcome"]],
                  "each original case reaches its exact expected terminal")
            _need(row["native_default_before"]==row["native_default_after"]==
                  dict(opcode=60081,dtype_code=0,payload_hex=""),
                  "unchanged native F32 scalar default")
            if case["expected_outcome"]=="observe_saved_version_error":
                _need(row["status"]==expected["status"]=="OBSERVED_SAVED_VERSION_ERROR"
                      and row["backward_error"]["native_status"]==6
                      and "modified by an inplace operation" in expected["backward_error"]["message"]
                      and row["input_gradient"] is None and row["target_gradient"] is None
                      and expected["input_gradient"] is None and expected["target_gradient"] is None,
                      "both actual Saved refusals precede all leaf gradients")
                left={k:v for k,v in row.items() if k!="backward_error"}
                right={k:v for k,v in expected.items() if k!="backward_error"}
            else:
                left,right=row,expected
            actual_projection,expected_projection=_projection(left),_projection(right)
            passed=actual_projection==expected_projection
            checks.append(dict(side=side,ordinal=ordinal,id=case["id"],passed=passed,
                               complete_actual=actual_projection,
                               complete_expected=expected_projection))
    passed=all(x["passed"] for x in checks)
    return dict(schema="heptatorch.f64-mse.exact-observation-comparison.v1",
                status="PASS_EXACT_FINITE_MSE_COMPARISON" if passed else "FAIL_EXACT_FINITE_MSE_COMPARISON",
                complete=True,passed=passed,counts=dict(reference=21,native_per_cold=15,comparisons=30),
                complete_checks=checks,source=exact_binding["source"],native=exact_binding["native"],
                reference_only_ordinals=[0,1,2,3,4,19],
                error_class_mapping="only explicit original Saved status6 versus fixed Torch Saved RuntimeError",
                numeric_tolerance_added=False,image_qualified=False,
                original_135_or_126_populations_replaced=False)
