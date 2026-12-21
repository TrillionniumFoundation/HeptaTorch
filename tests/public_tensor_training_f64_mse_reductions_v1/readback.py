"""Strict saved-byte comparison and original Owner-frame binding for fixed19.

No Tensor, Torch, native process, parser substitute or numerical model is run.
The parent must preserve the original135/126 gates and supervise three fresh
processes before invoking these readers on complete saved outputs.
"""
from pathlib import Path

SAVED = (11, 12, 18)
TRAINING = (15, 16)
TRANSPORT_KEYS = {
    "complete_native_metadata", "complete_native_wire",
    "complete_native_mse_result_identity", "complete_native_mse_window",
    "complete_native_mutation_window", "complete_native_backward_window",
    "complete_native_backward_error",
}


def _need(value, message):
    if not value:
        raise ValueError(message)


def _projection(value):
    if type(value) is dict:
        return {key: _projection(item) for key, item in value.items() if key not in TRANSPORT_KEYS}
    if type(value) is list:
        return [_projection(item) for item in value]
    return value


def _interval(C, owners, window):
    C.need(type(window) is dict and set(window) == {"owner_root", "first_frame", "last_frame"}
           and window["owner_root"] in owners, "exact original Owner operation window")
    rows = owners[window["owner_root"]]["rows"]
    first, last = window["first_frame"], window["last_frame"]
    C.need(type(first) is int and type(last) is int and 1 <= first <= last <= len(rows),
           "bounded complete frame interval")
    return rows[first-1:last]


def _bind_mse(C, row, reduction, owners):
    window = row["complete_native_mse_window"]
    frames = _interval(C, owners, window)
    C.need(all(frame["status"] == 0 for frame in frames), "MSE forward window is entirely successful")
    left = row["complete_before"]["input"]["complete_native_wire"]
    right = row["complete_before"]["target"]["complete_native_wire"]
    output = row["forward"]["complete_native_wire"]
    C.need(left["owner_root"] == right["owner_root"] == output["owner_root"] == window["owner_root"]
           and max(left["query_last_frame"], right["query_last_frame"]) < window["first_frame"]
           and output["query_first_frame"] > window["last_frame"],
           "both prior operands and later whole output bind this actual forward")
    selected = [(frame, command, response)
                for frame in frames for command, response in zip(frame["commands"], frame["records"])
                if command[0] == 60121]
    C.need(len(selected) == 1, "exactly one actual MSE reductions operation")
    frame, command, response = selected[0]
    wanted = (60121, 1, 1, int(left["tensor_identity"]), int(right["tensor_identity"]),
              {"none": 0, "sum": 2}[reduction], 0, 0)
    C.need(tuple(command) == wanted and not response["payload"]
           and response["value"] == int(output["tensor_identity"])
           and row["complete_native_mse_result_identity"] == output["tensor_identity"],
           "full60121 version/format/mode, both original capabilities and published output")
    return dict(window=window, complete_command=list(wanted), request=frame["request"],
                response=frame["response"])


def _bind_backward(C, original, row, owners, saved):
    window = row["complete_native_backward_window"]
    frames = _interval(C, owners, window)
    root = row["backward_root"]["complete_native_wire"]
    seed_value = row["seed"]
    seed = None if seed_value is None else seed_value["complete_native_wire"]
    anchor = root if seed is None else seed
    C.need(root["owner_root"] == window["owner_root"]
           and anchor["owner_root"] == window["owner_root"]
           and anchor["query_last_frame"] + 1 == window["first_frame"]
           and root["query_last_frame"] < window["first_frame"],
           "root and exact seed snapshot immediately precede backward")
    wanted = (57, int(root["tensor_identity"]),
              0 if seed is None else int(seed["tensor_identity"]), 0, 0, 0, 0, 0)
    C.need(all(frame["status"] == 0 for frame in frames[:-1])
           and frames[-1]["commands"] == [wanted],
           "all original backward words, retain_graph false, and complete prior frame outcomes")
    if saved:
        error = row["backward_error"]
        C.need(error["native_status"] == 6 and error["native_opcodes"] == [57]
               and error["complete_native_failure_window"] == window
               and frames[-1]["status"] == 6 and not frames[-1]["records"],
               "exact actual Saved status6, no returned trial records")
        proof = original.bind_expected_native_error(C, error, owners, (6,))
    else:
        C.need(frames[-1]["status"] == 0 and len(frames[-1]["records"]) == 1
               and frames[-1]["records"][0]["value"] == 1
               and not frames[-1]["records"][0]["payload"],
               "complete original57 success acknowledgement")
        proof = None
    return dict(window=window, complete_command=list(wanted),
                request=frames[-1]["request"], response=frames[-1]["response"],
                complete_original_saved_error_binding=proof)


def _bind_mutation(C, row, owners):
    mutation = row["mutation"]
    window = mutation["complete_native_mutation_window"]
    frames = _interval(C, owners, window)
    C.need(all(frame["status"] == 0 for frame in frames), "actual no-grad copy succeeds")
    target = mutation["complete_before"]["target"]["complete_native_wire"]
    replacement = mutation["complete_replacement"]["complete_native_wire"]
    C.need(target["owner_root"] == replacement["owner_root"] == window["owner_root"],
           "mutation names actual same-Owner operands")
    matches = [(frame, command, response)
               for frame in frames for command, response in zip(frame["commands"], frame["records"])
               if command[0] == 60200]
    C.need(len(matches) == 1, "one explicit complete native state copy")
    frame, command, response = matches[0]
    wanted = (60200, 1, 1, int(target["tensor_identity"]), int(replacement["tensor_identity"]), 1, 0, 0)
    C.need(tuple(command) == wanted and response["value"] == int(target["tensor_identity"])
           and not response["payload"], "copy uses existing destination and exact no-grad wire")
    return dict(window=window, complete_command=list(wanted),
                request=frame["request"], response=frame["response"])


def _rows_for_operations(complete):
    for row in complete["complete_observations"]:
        if row["ordinal"] in TRAINING:
            for step in row["complete_steps"]:
                yield row, step
        else:
            yield row, row


def _terminal(complete, population, backend, scenario):
    scenario.check_population(population)
    _need(complete["schema"] == "heptatorch.f64-mse.reductions."+backend+"-observations.v1"
          and complete["status"] == "COMPLETE_REDUCTIONS_OBSERVATIONS_ONLY"
          and complete["complete"] is True and complete["backend"] == backend
          and complete["complete_population"] == population and complete["fatal_error"] is None
          and complete["numeric_qualified_by_observer"] is False
          and complete["image_admitted_by_observer"] is False
          and complete["original_21_135_126_and_shared_mean_changed"] is False,
          "complete separate population and honest finite qualification boundary")
    rows = complete["complete_observations"]
    _need(len(rows) == 19 and [row["ordinal"] for row in rows] == list(range(19))
          and [row["id"] for row in rows] == scenario.CASE_IDS
          and [row["public_entry"] for row in rows] == list(scenario.PUBLIC_ENTRIES),
          "every exact case and public entry appears once in order")
    _need([row["ordinal"] for row in complete["cleanup"]] == list(range(19))
          and all(row == {"ordinal": i, "secondary": []}
                  for i, row in enumerate(complete["cleanup"])), "complete clean case cleanup")
    for case, row in zip(population["cases"], rows):
        _need(row["reduction"] == case["reduction"]
              and row["status"] == scenario.SUCCESS[case["expected_outcome"]]
              and row["default_before"] == row["default_after"] == "torch.float32",
              "exact reduction, case terminal and independent F32 scalar-step default")
        if case["ordinal"] in TRAINING:
            _need(row["current_step"] is None and len(row["complete_steps"]) == 2
                  and [x["ordinal"] for x in row["complete_steps"]] == [0, 1],
                  "two complete, separately retained shared-Parameter steps")
            for step in row["complete_steps"]:
                _need(step["same_weight_object_both_branches"] is True
                      and step["same_bias_object_both_branches"] is True,
                      "both actual functional Linear calls use identical Parameter objects")
                for parameter in ("weight", "bias"):
                    state = step["optimizer_state_after"][parameter]
                    _need(set(state) == {"step", "exp_avg", "exp_avg_sq"}
                          and state["step"]["dtype"] == "torch.float32"
                          and state["step"]["shape"] == [], "complete AdamW state with original F32 step")
        else:
            alias = case.get("target_alias")
            _need(row["input_is_target"] is (alias == "same_tensor")
                  and row["same_storage_observed"] is (alias is not None),
                  "actual declared identical-object or shared-storage relation")
            if case["ordinal"] in SAVED:
                _need(row["input_gradient"] is None and row["target_gradient"] is None
                      and row["retained_output_gradient"] is None, "no partial leaf or retained gradient")
                before, after = row["mutation"]["complete_before"], row["mutation"]["complete_after"]
                _need(int(after["target"]["version_decimal"]) ==
                      int(before["target"]["version_decimal"])+1
                      and int(after["input"]["version_decimal"]) ==
                      int(before["input"]["version_decimal"])+(1 if alias is not None else 0),
                      "actual mutation increments, including empty target and shared Version")
    return rows


def read_native(C, inputs, original, wire, J, W, owner_root, complete, exact_binding, scenario):
    """Reconstruct the full original Owner; caller retains its report and subprocess custody."""
    population = exact_binding["complete_population"]
    rows = _terminal(complete, population, "native", scenario)
    C.need(exact_binding["source"] is not None and exact_binding["native"] is not None
           and complete["native_source"] == exact_binding["source"]
           and complete["native_image"] == exact_binding["native"]
           and complete["complete_reductions_profile"] == exact_binding["runtime_profile"],
           "strict same newly admitted source/image/profile; null pending bindings refuse")
    owner_root = Path(owner_root).resolve(strict=True)
    owner = original.read_owner(C, inputs, J, W, owner_root,
                                exact_binding["native"], exact_binding["source"])
    owners = {owner["root"]: owner}
    snapshots = []
    wire._walk(C, original, complete, owners, (), snapshots)
    C.need(snapshots, "all complete native tensor bytes are bound to original13/96/98 responses")
    mse_bindings, backward_bindings, mutation_bindings = [], [], []
    for parent, row in _rows_for_operations(complete):
        mse_bindings.append(_bind_mse(C, row, parent["reduction"], owners))
        for role in ("input", "target"):
            C.need(scenario.source_snapshot_without_frame(row["complete_before"][role]) ==
                   scenario.source_snapshot_without_frame(row["complete_after"][role]),
                   "source stability includes full bytes and metadata, only frame positions differ")
        if parent["ordinal"] not in TRAINING:
            a = row["complete_before"]["input"]["complete_native_metadata"]
            b = row["complete_before"]["target"]["complete_native_metadata"]
            C.need(row["same_storage_observed"] == (a["storage"] == b["storage"])
                   and (a["version_handle"] == b["version_handle"]) ==
                       (population["cases"][parent["ordinal"]].get("target_alias") is not None),
                   "actual native Storage and Version identities support the declared alias")
        if parent["ordinal"] != 17:
            backward_bindings.append(_bind_backward(
                C, original, row, owners, parent["ordinal"] in SAVED))
        if parent["ordinal"] in SAVED:
            mutation_bindings.append(_bind_mutation(C, row, owners))
    C.need(len(mse_bindings) == 21 and len(backward_bindings) == 20
           and len(mutation_bindings) == 3, "exact separate operation counts; no sampled cases")
    default_frames = []
    for ordinal, frame in enumerate(owner["rows"], 1):
        for command, response in zip(frame["commands"], frame["records"]):
            if command[0] in (60080, 60081):
                C.need(frame["status"] == 0 and not response["payload"]
                       and (command[0] == 60081 and response["value"] == 0
                            or command[0] == 60080 and command[1] == 0 and response["value"] == 1),
                       "every scalar-default native operation retains original F32")
                if command[0] == 60081:
                    default_frames.append(dict(frame=ordinal, request=frame["request"], response=frame["response"]))
    C.need(len(default_frames) >= 38, "two actual default readbacks per original nineteen cases")
    return dict(schema="heptatorch.f64-mse.reductions.complete-wire-readback.v1",
        complete=True, source=exact_binding["source"], native=exact_binding["native"],
        complete_observation=complete, complete_snapshot_bindings=snapshots,
        complete_mse_bindings=mse_bindings, complete_backward_bindings=backward_bindings,
        complete_mutation_bindings=mutation_bindings, complete_default_bindings=default_frames,
        complete_original_Owner=wire.portable(owner),
        native_executed_by_reader=False, Torch_executed_by_reader=False, image_qualified=False)


def compare_reductions(reference, cold_a, cold_b, exact_binding, scenario, retained):
    _need(type(retained) is dict and not retained, "fresh full comparison retention")
    retained.update(status="ENTERED", complete_checks=[], primary_present=False)
    try:
        _need(reference["schema"] == "heptatorch.f64-mse.reductions.profiled-reference.v1"
              and reference["complete"] is True and reference["defaults_restored"] is True,
              "complete actual fixed-wheel observer and verified default restoration")
        profile = reference["profile"]
        _need(profile["profile_id"] == "x86-avx2-f64-sum-ilp4-serial-v1"
              and profile["reported_CPU_capability"] == "AVX2"
              and profile["effective_sum_lanes"] == 4 and profile["num_threads"] == 1
              and profile["scalar_step_default"] == "torch.float32"
              and profile["original_custody_ATEN_CPU_CAPABILITY"] == "avx2"
              and profile["complete_original_provenance_requirements"] == 11
              and profile["fixed_source_git"] == scenario.FIXED_GIT,
              "unchanged fixed-wheel CPU dispatch/default profile")
        original = reference["complete_observations"]
        population = exact_binding["complete_population"]
        reference_rows = _terminal(original, population, "reference", scenario)
        _need(original["torch_git_version"] == scenario.FIXED_GIT
              and original["torch_version"] == "2.15.0+cpu"
              and original["CPU_capability"] == "AVX2" and original["num_threads"] == 1,
              "actual reference values came from the exact fixed wheel")
        provenance = original["complete_parent_environment_provenance"]
        _need(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
              and all(type(x) is bool and x for x in provenance["checks"].values()),
              "all original wheel/environment provenance checks")
        owner_roots = []
        for side, bound in (("a", cold_a), ("b", cold_b)):
            _need(bound["schema"] == "heptatorch.f64-mse.reductions.complete-wire-readback.v1"
                  and bound["complete"] is True and bound["source"] == exact_binding["source"]
                  and bound["native"] == exact_binding["native"]
                  and bound["native_executed_by_reader"] is False
                  and bound["Torch_executed_by_reader"] is False,
                  "complete independently reconstructed same-image Owner for "+side)
            owner_roots.append(bound["complete_original_Owner"]["root"])
            rows = _terminal(bound["complete_observation"], population, "native", scenario)
            _need(len(bound["complete_mse_bindings"]) == 21
                  and len(bound["complete_backward_bindings"]) == 20
                  and len(bound["complete_mutation_bindings"]) == 3,
                  "complete original operation bindings precede comparison")
            for case, actual, expected in zip(population["cases"], rows, reference_rows):
                if case["ordinal"] in SAVED:
                    _need(actual["backward_error"]["native_status"] == 6
                          and actual["backward_error"]["native_opcodes"] == [57]
                          and expected["backward_error"]["type_name"] == "RuntimeError"
                          and "modified by an inplace operation" in expected["backward_error"]["message"],
                          "only the exact original Saved rejection maps across runtimes")
                    left = {k: v for k, v in actual.items() if k != "backward_error"}
                    right = {k: v for k, v in expected.items() if k != "backward_error"}
                else:
                    left, right = actual, expected
                a, e = _projection(left), _projection(right)
                retained["complete_checks"].append(dict(side=side, ordinal=case["ordinal"],
                    id=case["id"], passed=a == e, complete_actual=a, complete_expected=e))
        _need(len(owner_roots) == 2 and owner_roots[0] != owner_roots[1],
              "two distinct complete cold-process Owner roots")
        passed = all(row["passed"] for row in retained["complete_checks"])
        result = dict(schema="heptatorch.f64-mse.reductions.exact-comparison.v1",
            status="PASS_EXACT_REDUCTIONS19" if passed else "FAIL_EXACT_REDUCTIONS19",
            complete=True, passed=passed, counts=dict(reference_cases=19, native_per_cold=19,
                comparisons=38, MSE_calls_per_cold=21, backward_calls_per_cold=20,
                Saved_refusals_per_cold=3, shared_training_steps_per_cold=4),
            complete_checks=retained["complete_checks"], source=exact_binding["source"],
            native=exact_binding["native"], numeric_tolerance_added=False,
            original_21_135_126_and_shared_mean_changed=False, image_qualified=False)
        retained.update(status="COMPLETE", complete_return=result)
        return result
    except BaseException as error:
        retained.update(status="FAILED", primary_present=True, complete_primary=scenario.error_record(error))
        raise
