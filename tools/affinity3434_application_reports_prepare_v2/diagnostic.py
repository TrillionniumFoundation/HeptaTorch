"""Read-only diagnostics over complete, already pinned original application reports.

This module neither imports nor invokes a qualifier, Torch, HIA, or a process.
The caller must bind all four entire JSON files to the fixed artifact inventory
and the original qualification captured_inputs before passing parsed objects.
Returned diagnoses never replace the original qualification or its failure.
"""
import json

TENSOR_FIELDS = (
    "dtype", "element_size", "shape", "strides", "numel", "storage_bytes",
    "storage_offset_elements", "version", "requires_grad", "is_leaf", "is_view",
    "logical_bytes", "logical_bytes_hex", "storage_bytes_hex",
)
CURRENT_SOURCE = {
    "bytes": 11274792,
    "sha256": "28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718",
}
PROFILES = {
    "native22": {
        "stem": "heptatorch.rankn-f32-dag22-affinity3434",
        "cases": 22, "native_processes": 44,
        "native_status": "PASS_ALL_TWENTYTWO_CURRENT3434_DOUBLE_COLD_NATIVE_TRAJECTORIES",
        "reference_status": "PASS_ALL_TWENTYTWO_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORIES",
        "frames": 4230, "owners": 5370, "refusals": 570, "tensor_pairs": 898,
        "reference_trajectory_schema": "heptatorch.rankn-f32-dag22.actual-reference-trajectory.v1",
        "eof_field": "original_finish_EOF_for_all_44",
    },
    "retained": {
        "stem": "heptatorch.rankn-explicit-retain-affinity3434",
        "cases": 1, "native_processes": 2,
        "native_status": "PASS_EXPLICIT_RETAIN_CURRENT3434_DOUBLE_COLD_NATIVE_TRAJECTORIES",
        "reference_status": "PASS_EXPLICIT_RETAIN_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORY",
        "frames": 700, "owners": 812, "refusals": 56, "tensor_pairs": 314,
        "reference_trajectory_schema": "heptatorch3424.explicit-retain-actual-reference-trajectory.v1",
        "eof_field": "original_finish_EOF_for_all_2",
    },
}


class InputShapeError(ValueError):
    def __init__(self, path, reason):
        super().__init__(reason)
        self.path = list(path)
        self.reason = reason


def _need(value, path, reason):
    if not value:
        raise InputShapeError(path, reason)


def _get(value, key, path):
    _need(type(value) is dict, path, "expected an entire original JSON object")
    _need(key in value, path + [key], "required original field is missing")
    return value[key]


def _array(value, path, count=None):
    _need(type(value) is list, path, "expected an entire original JSON array")
    if count is not None:
        _need(len(value) == count, path, "unexpected original complete population")
    return value


def _integer(value, path):
    _need(type(value) is int and value >= 0, path, "expected a nonnegative JSON integer")
    return value


def _text(value, path):
    _need(type(value) is str, path, "expected a JSON string")
    return value


def _boolean(value, path):
    _need(type(value) is bool, path, "expected a JSON boolean")
    return value


def _pointer(path):
    return "/" + "/".join(str(item).replace("~", "~0").replace("/", "~1") for item in path)


def _field_difference(path_before, path_after, before, after, kind):
    return {
        "kind": kind,
        "before_path": list(path_before), "before_json_pointer": _pointer(path_before),
        "after_path": list(path_after), "after_json_pointer": _pointer(path_after),
        "complete_before_value": before, "complete_after_value": after,
    }


def _all_value_differences(before, after, before_path, after_path):
    """Complete recursive differences; missing is represented by presence flags."""
    if type(before) is dict and type(after) is dict:
        output = []
        keys = list(before) + [key for key in after if key not in before]
        for key in keys:
            bp, ap = before_path + [key], after_path + [key]
            if key not in before or key not in after:
                row = {
                    "kind": "object_member_presence_difference",
                    "before_path": bp, "before_json_pointer": _pointer(bp),
                    "after_path": ap, "after_json_pointer": _pointer(ap),
                    "before_present": key in before, "after_present": key in after,
                }
                if key in before:
                    row["complete_before_value"] = before[key]
                if key in after:
                    row["complete_after_value"] = after[key]
                output.append(row)
            else:
                output.extend(_all_value_differences(before[key], after[key], bp, ap))
        return output
    if type(before) is list and type(after) is list:
        if len(before) != len(after):
            return [_field_difference(before_path, after_path, before, after,
                                      "complete_array_population_difference")]
        output = []
        for ordinal, (a, b) in enumerate(zip(before, after)):
            output.extend(_all_value_differences(a, b, before_path + [ordinal], after_path + [ordinal]))
        return output
    # Original predicates use Python value equality. A representation-only type
    # difference is retained separately, without reclassifying the predicate.
    if before != after:
        return [_field_difference(before_path, after_path, before, after, "value_difference")]
    if type(before) is not type(after):
        row = _field_difference(before_path, after_path, before, after, "representation_type_difference")
        row["original_python_value_equality"] = True
        return [row]
    return []


def _tensor_fields(value, path, retained=False, reference=False):
    _need(type(value) is dict, path, "entire original Tensor projection required")
    required = TENSOR_FIELDS + ("grad_fn",) + (("device",) if reference else ())
    for key in required:
        _get(value, key, path)
    if retained:
        for key in ("retains_grad", "tensor_identity", "storage_identity"):
            _get(value, key, path)


def _summary(report, path):
    return {
        "schema": _text(_get(report, "schema", path), path + ["schema"]),
        "status": _text(_get(report, "status", path), path + ["status"]),
    }


def _complete_case(native, pure, reference, count, index):
    return {
        "case_index": index,
        "native_a_record": native["cases"][index],
        "native_b_record": native["cases"][count + index],
        "pure_a_complete_row": pure["trajectories"][index],
        "pure_b_complete_row": pure["trajectories"][count + index],
        "reference_complete_trajectory": reference["trajectories"][index],
        "all_original_case_observations_retained": True,
    }


def _admit_reports(profile, qualification, native, pure, reference, output):
    _need(profile in PROFILES, ["profile"], "only native22 and retained are defined")
    spec = PROFILES[profile]
    reports = {
        "qualification": qualification, "native": native,
        "pure": pure, "reference": reference,
    }
    summaries = {role: _summary(report, [role]) for role, report in reports.items()}
    output["original_report_summaries"] = summaries
    for role, suffix in (("qualification", ".qualification.v1"), ("native", ".native.v1"),
                         ("pure", ".native-pure.v1"), ("reference", ".reference.v1")):
        _need(summaries[role]["schema"] == spec["stem"] + suffix,
              [role, "schema"], "wrong fixed original profile schema")
    _need(qualification["status"] == "FAIL_BOUNDED_ACTUAL_QUALIFICATION",
          ["qualification", "status"], "diagnostic expects the preserved original failed join")
    _need(_get(qualification, "qualification", ["qualification"]) == "HOLD",
          ["qualification", "qualification"], "original failed qualification must remain HOLD")
    failure = _get(qualification, "failure", ["qualification"])
    _text(_get(failure, "type", ["qualification", "failure"]), ["qualification", "failure", "type"])
    _text(_get(failure, "message", ["qualification", "failure"]), ["qualification", "failure", "message"])
    output["complete_original_qualification_failure"] = failure
    custody = _get(qualification, "captured_inputs", ["qualification"])
    _need(type(custody) is dict and bool(custody), ["qualification", "captured_inputs"],
          "the complete original failed qualification input custody is required")
    output["qualification_captured_input_population"] = len(custody)
    _need(native["status"] == spec["native_status"], ["native", "status"],
          "complete successful native report required to diagnose the later qualifier")
    _need(pure["status"] == "PASS_ALL_ORIGINAL_NATIVE_BYTES_AND_EOF", ["pure", "status"],
          "complete original pure transport result required")
    _need(reference["status"] == spec["reference_status"], ["reference", "status"],
          "complete original actual Torch trajectory report required")
    _need(_get(native, "native_executed", ["native"]) is True
          and _get(native, "Torch_executed", ["native"]) is False,
          ["native"], "actual native provenance flags differ")
    _need(_get(native, spec["eof_field"], ["native"]) is True,
          ["native", spec["eof_field"]], "all original process EOF results required")
    _need(_get(reference, "Torch_executed", ["reference"]) is True
          and _get(reference, "native_executed", ["reference"]) is False,
          ["reference"], "actual Torch provenance flags differ")
    _need(_get(reference, "actual_version", ["reference"]) == "2.15.0+cpu"
          and _get(reference, "actual_git_version", ["reference"]) ==
          "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
          ["reference"], "fixed original Torch version/source required")
    _array(_get(native, "cases", ["native"]), ["native", "cases"], spec["native_processes"])
    _array(_get(pure, "trajectories", ["pure"]), ["pure", "trajectories"], spec["native_processes"])
    _array(_get(reference, "trajectories", ["reference"]),
           ["reference", "trajectories"], spec["cases"])
    for name, want in (("public_frames", spec["frames"]),
                       ("complete_owner_observations", spec["owners"]),
                       ("original_refusals", spec["refusals"])):
        got = _get(pure, name, ["pure"])
        _integer(got, ["pure", name])
        _need(got == want, ["pure", name], "original full pure population differs")
    for name, want in (("public_frames", spec["frames"]),
                       ("complete_owner_observations", spec["owners"]),
                       ("original_protocol_refusals", spec["refusals"])):
        got = _get(native, name, ["native"])
        _integer(got, ["native", name])
        _need(got == want, ["native", name], "original full native population differs")
    return spec


def _scan_tensors(profile, native, pure, reference, spec, output):
    count = spec["cases"]
    first = None
    first_history_or_device = None
    pair_count = 0
    cases_compared = []
    cold_unequal_cases = []
    for index in range(count):
        ref = reference["trajectories"][index]
        rp = ["reference", "trajectories", index]
        _need(_get(ref, "schema", rp) == spec["reference_trajectory_schema"],
              rp + ["schema"], "wrong original actual-reference trajectory schema")
        recipe = _get(ref, "recipe", rp)
        name = _text(_get(recipe, "name", rp + ["recipe"]), rp + ["recipe", "name"])
        _need(_get(ref, "name", rp) == name, rp + ["name"], "reference whole recipe/name mismatch")
        ref_obs = _array(_get(ref, "observations", rp), rp + ["observations"])
        if profile == "retained":
            _need(len(ref_obs) == 157, rp + ["observations"], "all retained observations are required")
        left = pure["trajectories"][index]
        right = pure["trajectories"][count + index]
        same_cold = _get(left, "trajectory", ["pure", "trajectories", index]) == \
                    _get(right, "trajectory", ["pure", "trajectories", count + index])
        if not same_cold:
            cold_unequal_cases.append(index)
        for side_ordinal, side in enumerate(("a", "b")):
            row_index = side_ordinal * count + index
            row, record = pure["trajectories"][row_index], native["cases"][row_index]
            pp = ["pure", "trajectories", row_index]
            np = ["native", "cases", row_index]
            for obj, path in ((row, pp), (record, np)):
                _need(_get(obj, "variant", path) == side and _get(obj, "index", path) == index,
                      path, "complete original variant-major case order differs")
            _need(_get(record, "name", np) == name
                  and _get(record, "status", np) == "PASS_NATIVE_TRAJECTORY",
                  np, "native original case completion/name differs")
            actual = _get(row, "trajectory", pp)
            ap = pp + ["trajectory"]
            _need(_get(actual, "name", ap) == name and _get(actual, "recipe", ap) == recipe,
                  ap, "entire actual native/reference recipe differs")
            _need(_get(actual, "source", ap) == CURRENT_SOURCE,
                  ap + ["source"], "actual native source identity differs")
            obs = _array(_get(actual, "observations", ap), ap + ["observations"], len(ref_obs))
            for ordinal, (native_row, ref_row) in enumerate(zip(obs, ref_obs)):
                op, tp = ap + ["observations", ordinal], rp + ["observations", ordinal]
                label_key = "template_label" if profile == "retained" else "label"
                label = _text(_get(native_row, label_key, op), op + [label_key])
                _need(label == _get(ref_row, "label", tp), op + [label_key],
                      "whole observation label order differs")
                if profile == "retained":
                    _need(_get(native_row, "source_observation_kind", op) ==
                          _get(ref_row, "source_observation_kind", tp), op,
                          "retained original observation kind differs")
                a = _get(native_row, "comparison", op)
                b = _get(ref_row, "tensor", tp)
                _tensor_fields(a, op + ["comparison"])
                _tensor_fields(b, tp + ["tensor"], reference=True)
                differences = []
                for field_ordinal, field in enumerate(TENSOR_FIELDS):
                    if a[field] != b[field]:
                        diff = _field_difference(
                            op + ["comparison", field], tp + ["tensor", field],
                            a[field], b[field], "original_tensor_field_difference")
                        diff.update(field=field, original_field_ordinal=field_ordinal)
                        differences.append(diff)
                if differences and first is None:
                    first = {
                        "case_index": index, "case_name": name, "variant": side,
                        "pure_trajectory_index": row_index, "observation_ordinal": ordinal,
                        "observation_label": label, "first_differing_field": differences[0],
                        "all_different_original14_fields_in_this_observation": differences,
                        "complete_native_observation": native_row,
                        "complete_reference_observation": ref_row,
                        "prior_original_cross_cold_equality_gate_satisfied": same_cold,
                        "is_a_new_qualification_decision": False,
                    }
                if first_history_or_device is None:
                    reason = None
                    if (a["grad_fn"] is not None) != (b["grad_fn"] is not None):
                        reason = {
                            "kind": "original_history_presence_difference",
                            "native_path": op + ["comparison", "grad_fn"],
                            "reference_path": tp + ["tensor", "grad_fn"],
                            "complete_native_value": a["grad_fn"], "complete_reference_value": b["grad_fn"],
                        }
                    elif b["device"] != "cpu":
                        reason = {
                            "kind": "original_reference_device_difference",
                            "reference_path": tp + ["tensor", "device"],
                            "complete_reference_value": b["device"], "expected": "cpu",
                        }
                    if reason is not None:
                        first_history_or_device = dict(case_index=index, case_name=name,
                            variant=side, observation_ordinal=ordinal, observation_label=label, difference=reason)
                pair_count += 1
        cases_compared.append({
            "index": index, "name": name, "observations_per_variant": len(ref_obs),
            "whole_a_b_trajectory_value_equal": same_cold,
        })
    _need(pair_count == spec["tensor_pairs"], ["complete_tensor_pair_population"],
          "complete original tensor population differs")
    output.update(
        complete_tensor_pair_population=pair_count,
        complete_case_population=cases_compared,
        first_original14_tensor_difference=first,
        first_original_history_or_device_difference=first_history_or_device,
        original_cross_cold_trajectory_unequal_cases=cold_unequal_cases,
        original14_tensor_difference_status="OBSERVED" if first is not None else "NOT_OBSERVED_IN_COMPLETE_POPULATION",
    )
    if first is not None:
        output["complete_case_for_first_tensor_difference"] = _complete_case(
            native, pure, reference, count, first["case_index"])


def _retained_negatives(native, pure, reference, output):
    ref = reference["trajectories"][0]
    rp = ["reference", "trajectories", 0]
    recipe = ref["recipe"]
    inputs = _get(recipe, "inputs", rp + ["recipe"])
    _need(type(inputs) is dict, rp + ["recipe", "inputs"], "whole literal inputs required")
    leaves = []
    for name, row in inputs.items():
        flag = _get(row, "requires", rp + ["recipe", "inputs", name])
        _need(type(flag) in (int, bool) and flag in (0, 1),
              rp + ["recipe", "inputs", name, "requires"], "literal requires flag differs")
        if flag:
            leaves.append(name)
    nonleaves = _array(_get(recipe, "retain_nonleaf_names", rp + ["recipe"]),
                       rp + ["recipe", "retain_nonleaf_names"], 3)
    _need(len(leaves) == 3 and all(type(name) is str for name in nonleaves),
          rp + ["recipe"], "exact three leaf and three retained nonleaf targets required")
    targets = leaves + nonleaves
    _need(len(set(targets)) == 6, rp + ["recipe"], "six distinct original gradient-binding targets required")
    events = _array(_get(ref, "negative_events", rp), rp + ["negative_events"], 2)
    expected = (("wrong-seed-atomic-refusal", 2), ("after-freed-ordinary57", 7))
    events_out = []
    for event_index, (event, (label, status)) in enumerate(zip(events, expected)):
        ep = rp + ["negative_events", event_index]
        _need(_get(event, "label", ep) == label and _get(event, "expected_native_status", ep) == status,
              ep, "original negative event order/status differs")
        exception = _get(event, "actual_exception", ep)
        _need(_get(exception, "type", ep + ["actual_exception"]) == "RuntimeError",
              ep + ["actual_exception"], "actual Torch RuntimeError record required")
        _text(_get(exception, "message", ep + ["actual_exception"]), ep + ["actual_exception", "message"])
        _need(_get(event, "native_status_not_invented_for_Torch", ep) is True,
              ep, "original semantic exception scope differs")
        before = _get(event, "actual_all_target_gradients_before", ep)
        after = _get(event, "actual_all_target_gradients_after", ep)
        _need(type(before) is dict and type(after) is dict
              and set(before) == set(after) == set(targets), ep,
              "all six before/after binding objects required without omitted or additional targets")
        recorded = _boolean(_get(event, "actual_all_target_bindings_unchanged", ep),
                            ep + ["actual_all_target_bindings_unchanged"])
        recomputed = before == after
        _need(recorded == recomputed, ep + ["actual_all_target_bindings_unchanged"],
              "recorded original binding equality contradicts complete before/after values")
        none_after = _boolean(_get(event, "actual_all_target_gradients_none", ep),
                              ep + ["actual_all_target_gradients_none"])
        _need(none_after == all(value is None for value in after.values()),
              ep + ["actual_all_target_gradients_none"], "recorded all-none result contradicts actual bindings")
        bindings = []
        for name in targets:
            bp = ep + ["actual_all_target_gradients_before", name]
            ap = ep + ["actual_all_target_gradients_after", name]
            if before[name] is not None:
                _tensor_fields(before[name], bp, retained=True, reference=True)
            if after[name] is not None:
                _tensor_fields(after[name], ap, retained=True, reference=True)
            bindings.append({
                "target": name, "target_role": "leaf" if name in leaves else "retained_nonleaf",
                "before_path": bp, "after_path": ap,
                "complete_before_binding": before[name], "complete_after_binding": after[name],
                "original_python_value_equality": before[name] == after[name],
                "complete_field_differences": _all_value_differences(before[name], after[name], bp, ap),
            })
        native_frames = []
        for index, side in enumerate(("a", "b")):
            actual = pure["trajectories"][index]["trajectory"]
            fp = ["pure", "trajectories", index, "trajectory", "complete_frames"]
            frames = _array(_get(actual, "complete_frames", fp[:-1]), fp)
            matches = [(ordinal, frame) for ordinal, frame in enumerate(frames)
                       if _get(frame, "label", fp + [ordinal]) == label]
            _need(len(matches) == 1, fp, "exactly one original corresponding native negative frame required")
            ordinal, frame = matches[0]
            _need(_get(frame, "expected_status", fp + [ordinal]) == status,
                  fp + [ordinal], "actual native frame declared status differs")
            unchanged = _boolean(_get(frame, "complete_Owner_unchanged", fp + [ordinal]),
                                 fp + [ordinal, "complete_Owner_unchanged"])
            native_frames.append({
                "variant": side, "original_frame_ordinal": ordinal,
                "original_frame_path": fp + [ordinal], "complete_original_frame": frame,
                "recorded_complete_Owner_unchanged": unchanged,
                "complete_Owner_bytes_revalidated_by_this_module": False,
            })
        events_out.append({
            "original_event_ordinal": event_index, "original_event_path": ep,
            "complete_original_reference_event": event, "all_six_target_bindings": bindings,
            "complete_corresponding_native_frames": native_frames,
            "recomputed_all_target_bindings_unchanged": recomputed,
            "original_predicate_observed_to_be_false": "actual_all_target_bindings_unchanged" if not recomputed else None,
        })
    output["retained_complete_six_binding_diagnosis"] = {
        "target_order_from_complete_original_recipe": targets,
        "complete_original_events": events_out,
        "complete_corresponding_case_and_all_observations": _complete_case(native, pure, reference, 1, 0),
        "Torch_binding_changes_cleared_or_repaired": False,
        "native_atomicity_contract_changed": False,
    }


def diagnose(profile, qualification, native, pure, reference):
    """Return diagnostics only; missing/malformed input produces explicit UNKNOWN."""
    output = {
        "schema": "heptatorch.affinity3434.original-application-diagnostic.v1",
        "status": "FAIL_DIAGNOSTIC_INPUT_SCHEMA",
        "diagnostic_scope": "UNKNOWN",
        "profile": profile,
        "qualification": "HOLD",
        "original_qualification_reclassified": False,
        "original_qualifier_executed": False,
        "Torch_executed": False, "native_executed": False, "HIA_VM_executed": False,
        "input_objects_mutated": False,
        "whole_file_identity_and_manifest_binding": "required external caller responsibility; not inferred from parsed objects",
        "original_complete_raw_reports_must_be_saved_separately": True,
        "comparison_order": "case index; variant a then b; observation ordinal; exact original14 field order",
        "original_tensor_field_order": list(TENSOR_FIELDS),
        "independent_fixture_or_owner_cas_validation_executed": False,
    }
    try:
        spec = _admit_reports(profile, qualification, native, pure, reference, output)
        _scan_tensors(profile, native, pure, reference, spec, output)
        if profile == "retained":
            _retained_negatives(native, pure, reference, output)
        output["status"] = "COMPLETE_READ_ONLY_ORIGINAL_REPORT_DIAGNOSIS"
        output["diagnostic_scope"] = "COMPLETE_FIXED_REPORT_FIELDS_ONLY"
        output["original_qualification_first_failure_reexecuted"] = False
    except InputShapeError as error:
        output["failure"] = {
            "type": type(error).__name__, "path": error.path,
            "json_pointer": _pointer(error.path), "message": error.reason,
        }
    except (KeyError, TypeError, ValueError, IndexError) as error:
        output["failure"] = {
            "type": type(error).__name__, "path": None,
            "json_pointer": None, "message": str(error),
        }
    return output


def parse_complete_json(raw):
    """Optional caller helper: strict UTF-8 JSON, duplicate/nonfinite rejection."""
    if not isinstance(raw, (bytes, str)):
        raise TypeError("complete bytes or text required")
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8", "strict")

    def pairs(rows):
        result = {}
        for key, value in rows:
            if key in result:
                raise ValueError("duplicate JSON key: " + key)
            result[key] = value
        return result

    def constant(value):
        raise ValueError("nonfinite JSON value: " + value)

    def finite_float(value):
        result = float(value)
        if result != result or result in (float("inf"), float("-inf")):
            raise ValueError("nonfinite JSON number: " + value)
        return result

    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant, parse_float=finite_float)
