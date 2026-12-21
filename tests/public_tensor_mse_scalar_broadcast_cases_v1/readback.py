"""Complete scalar-broadcast words bound to unchanged original Owner readers.

This reader runs no process, numerical oracle, or parser substitute.
"""
from pathlib import Path

TRANSPORT_KEYS = {
    "complete_native_metadata", "complete_native_wire",
    "complete_native_mse_result_identity", "complete_native_mse_window",
    "complete_native_mutation_window", "complete_native_backward_window",
    "complete_native_backward_error",
}


def _need(value, message):
    if not value:
        raise ValueError(message)


def _projection(value, scenario):
    if type(value) is dict:
        return {key: (scenario.warning_projection(item)
                      if key == "complete_forward_warnings" else _projection(item, scenario))
                for key, item in value.items() if key not in TRANSPORT_KEYS}
    if type(value) is list:
        return [_projection(item, scenario) for item in value]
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
    C.need(all(frame["status"] == 0 for frame in frames), "entire successful forward window")
    left = row["complete_before"]["input"]["complete_native_wire"]
    right = row["complete_before"]["target"]["complete_native_wire"]
    output = row["forward"]["complete_native_wire"]
    C.need(left["owner_root"] == right["owner_root"] == output["owner_root"] == window["owner_root"]
           and max(left["query_last_frame"], right["query_last_frame"]) < window["first_frame"]
           and output["query_first_frame"] > window["last_frame"],
           "both complete preceding operands and following output bind the actual call")
    selected = [(frame, command, response)
        for frame in frames for command, response in zip(frame["commands"], frame["records"])
        if command[0] in (16, 60121)]
    C.need(len(selected) == 1, "exactly one actual MSE operation in the declared window")
    frame, command, response = selected[0]
    a, b = int(left["tensor_identity"]), int(right["tensor_identity"])
    wanted = ((16, a, b, 0, 0, 0, 0, 0) if reduction == "mean"
              else (60121, 1, 1, a, b, {"none": 0, "sum": 2}[reduction], 0, 0))
    C.need(tuple(command) == wanted and not response["payload"]
           and response["value"] == int(output["tensor_identity"])
           and row["complete_native_mse_result_identity"] == output["tensor_identity"],
           "all mean16 or versioned60121 words and original capabilities")
    return dict(window=window, complete_command=list(wanted),
                request=frame["request"], response=frame["response"])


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
    role = mutation["role"]
    C.need(role in ("input", "target"), "declared actual Saved operand")
    window = mutation["complete_native_mutation_window"]
    frames = _interval(C, owners, window)
    C.need(all(frame["status"] == 0 for frame in frames), "successful no-grad copy")
    target = mutation["complete_before"][role]["complete_native_wire"]
    replacement = mutation["complete_replacement"]["complete_native_wire"]
    C.need(target["owner_root"] == replacement["owner_root"] == window["owner_root"],
           "copy names the actual same-Owner operands")
    matches = [(frame, command, response)
        for frame in frames for command, response in zip(frame["commands"], frame["records"])
        if command[0] == 60200]
    C.need(len(matches) == 1, "one complete actual state-copy mutation")
    frame, command, response = matches[0]
    wanted = (60200, 1, 1, int(target["tensor_identity"]),
              int(replacement["tensor_identity"]), 1, 0, 0)
    C.need(tuple(command) == wanted and response["value"] == int(target["tensor_identity"])
           and not response["payload"], "unchanged original no-grad state-copy protocol")
    return dict(window=window, complete_command=list(wanted),
                request=frame["request"], response=frame["response"])


def _terminal(complete, population, backend, scenario):
    cases = scenario.check_population(population)
    n = scenario.COUNTS["cases"]
    _need(complete["schema"] == "heptatorch.f64-mse.scalar-broadcast."+backend+"-observations.v1"
          and complete["status"] == "COMPLETE_SCALAR_BROADCAST_OBSERVATIONS_ONLY"
          and complete["complete"] is True and complete["backend"] == backend
          and complete["complete_population"] == population and complete["fatal_error"] is None
          and complete["numeric_qualified_by_observer"] is False
          and complete["image_admitted_by_observer"] is False
          and complete["original_population_19_135_126_21_and_shared_changed"] is False,
          "entire separate population and honest observation-only boundary")
    rows = complete["complete_observations"]
    _need(len(rows) == n and [r["ordinal"] for r in rows] == list(range(n))
          and [r["id"] for r in rows] == scenario.CASE_IDS
          and complete["cleanup"] == [{"ordinal": i, "secondary": []} for i in range(n)],
          "all ordered cases and complete clean teardown")
    for case, row in zip(cases, rows):
        _need(row["reduction"] == case["reduction"]
              and row["public_entry"] == case["public_entry"]
              and row["status"] == scenario.SUCCESS[case["expected_outcome"]]
              and row["default_before"] == row["default_after"] == "torch.float32",
              "exact entry, reduction, terminal and original scalar default")
        graph = case.get("parent_graph")
        _need(row["input_is_target"] is (graph == "same_tensor")
              and row["same_storage_observed"] is (graph in ("same_tensor", "scalar_view_alias")),
              "declared actual object and Storage aliases")
        rounds = row["complete_rounds"]
        wanted = 2 if case["ordinal"] in scenario.ACCUMULATION_ORDINALS else 1
        _need(len(rounds) == wanted and [r["round"] for r in rounds] == list(range(wanted)),
              "all independent graphs and complete accumulated gradients")
        for current in rounds:
            _need(current["status"] == row["status"]
                  and scenario.warning_projection(current["complete_forward_warnings"]) ==
                      scenario.expected_size_warning(case["input"]["shape"], case["target"]["shape"]),
                  "complete expected terminal and exact locally captured size warning")
            if case["ordinal"] in scenario.SAVED_ORDINALS:
                _need(current["input_gradient"] is None and current["target_gradient"] is None
                      and current["retained_output_gradient"] is None
                      and all(v is None for v in current["complete_parent_leaf_gradients"].values()),
                      "Saved refusal has no visible partial gradient")
                mutation = current["mutation"]
                role = case["mutation"]["role"]
                for operand in ("input", "target"):
                    _need(int(mutation["complete_after"][operand]["version_decimal"]) ==
                          int(mutation["complete_before"][operand]["version_decimal"]) +
                          (1 if operand == role else 0),
                          "actual one-operand mutation and complete Version preservation")
    return rows


def read_native(C, inputs, original, wire, J, W, owner_root, complete, exact_binding, scenario):
    population = exact_binding["complete_population"]
    rows = _terminal(complete, population, "native", scenario)
    C.need(exact_binding["source"] is not None and exact_binding["native"] is not None
           and complete["native_source"] == exact_binding["source"]
           and complete["native_image"] == exact_binding["native"]
           and complete["complete_scalar_broadcast_profile"] == exact_binding["runtime_profile"],
           "the exact independently admitted new source/image/profile")
    owner_root = Path(owner_root).resolve(strict=True)
    owner = original.read_owner(C, inputs, J, W, owner_root,
                                exact_binding["native"], exact_binding["source"])
    owners = {owner["root"]: owner}
    snapshots = []
    wire._walk(C, original, complete, owners, (), snapshots)
    C.need(snapshots, "every complete native snapshot binds original13/96/98 frames")
    mse, backward, mutations = [], [], []
    for case, parent in zip(population["cases"], rows):
        first = parent["complete_rounds"][0]
        a = first["complete_before"]["input"]["complete_native_metadata"]
        b = first["complete_before"]["target"]["complete_native_metadata"]
        alias = case.get("parent_graph") in ("same_tensor", "scalar_view_alias")
        C.need(parent["same_storage_observed"] == (a["storage"] == b["storage"])
               and (a["version_handle"] == b["version_handle"]) is alias,
               "complete actual Storage and Version identities support the declared alias")
        for row in parent["complete_rounds"]:
            mse.append(_bind_mse(C, row, case["reduction"], owners))
            for role in ("input", "target"):
                C.need(scenario.source_snapshot_without_frame(row["complete_before"][role]) ==
                       scenario.source_snapshot_without_frame(row["complete_after"][role]),
                       "whole source values and metadata stay fixed across forward")
            if case["expected_outcome"] != "observe_forward_no_backward":
                backward.append(_bind_backward(C, original, row, owners,
                    case["ordinal"] in scenario.SAVED_ORDINALS))
            if case["ordinal"] in scenario.SAVED_ORDINALS:
                mutations.append(_bind_mutation(C, row, owners))
    C.need(len(mse) == scenario.COUNTS["MSE_calls_per_cold"]
           and len(backward) == scenario.COUNTS["backward_calls_per_cold"]
           and len(mutations) == scenario.COUNTS["mutation_calls_per_cold"],
           "complete native operation population; no sampling")
    defaults = []
    for ordinal, frame in enumerate(owner["rows"], 1):
        for command, response in zip(frame["commands"], frame["records"]):
            if command[0] in (60080, 60081):
                C.need(frame["status"] == 0 and not response["payload"]
                       and (command[0] == 60081 and response["value"] == 0
                            or command[0] == 60080 and command[1] == 0 and response["value"] == 1),
                       "every native scalar default operation preserves original F32")
                if command[0] == 60081:
                    defaults.append(dict(frame=ordinal, request=frame["request"], response=frame["response"]))
    C.need(len(defaults) >= 2*scenario.COUNTS["cases"], "two complete default reads per case")
    return dict(schema="heptatorch.f64-mse.scalar-broadcast.complete-wire-readback.v1",
        complete=True, source=exact_binding["source"], native=exact_binding["native"],
        complete_observation=complete, complete_snapshot_bindings=snapshots,
        complete_mse_bindings=mse, complete_backward_bindings=backward,
        complete_mutation_bindings=mutations, complete_default_bindings=defaults,
        complete_original_Owner=wire.portable(owner),
        native_executed_by_reader=False, Torch_executed_by_reader=False, image_qualified=False)


def compare_scalar(reference, cold_a, cold_b, exact_binding, scenario, retained):
    _need(type(retained) is dict and not retained, "fresh complete comparison retention")
    retained.update(status="ENTERED", complete_checks=[], primary_present=False)
    try:
        _need(reference["schema"] == "heptatorch.f64-mse.scalar-broadcast.profiled-reference.v1"
              and reference["complete"] is True and reference["defaults_restored"] is True,
              "complete fixed-wheel observations and verified defaults restoration")
        profile = reference["profile"]
        _need(profile["profile_id"] == "x86-avx2-f64-sum-ilp4-serial-v1"
              and profile["reported_CPU_capability"] == "AVX2"
              and profile["effective_sum_lanes"] == 4 and profile["num_threads"] == 1
              and profile["scalar_step_default"] == "torch.float32"
              and profile["original_custody_ATEN_CPU_CAPABILITY"] == "avx2"
              and profile["complete_original_provenance_requirements"] == 11
              and profile["fixed_source_git"] == scenario.FIXED_GIT,
              "unchanged admitted AVX2, serial, F32-default reference profile")
        original = reference["complete_observations"]
        population = exact_binding["complete_population"]
        expected_rows = _terminal(original, population, "reference", scenario)
        _need(original["torch_git_version"] == scenario.FIXED_GIT
              and original["torch_version"] == "2.15.0+cpu"
              and original["CPU_capability"] == "AVX2" and original["num_threads"] == 1,
              "actual observations from the original exact wheel")
        provenance = original["complete_parent_environment_provenance"]
        _need(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
              and all(type(v) is bool and v for v in provenance["checks"].values()),
              "all original eleven provenance requirements")
        roots = []
        for side, bound in (("a", cold_a), ("b", cold_b)):
            _need(bound["schema"] == "heptatorch.f64-mse.scalar-broadcast.complete-wire-readback.v1"
                  and bound["complete"] is True and bound["source"] == exact_binding["source"]
                  and bound["native"] == exact_binding["native"]
                  and bound["native_executed_by_reader"] is False
                  and bound["Torch_executed_by_reader"] is False,
                  "complete independently parsed same-image cold Owner")
            roots.append(bound["complete_original_Owner"]["root"])
            actual_rows = _terminal(bound["complete_observation"], population, "native", scenario)
            _need(len(bound["complete_mse_bindings"]) == scenario.COUNTS["MSE_calls_per_cold"]
                  and len(bound["complete_backward_bindings"]) == scenario.COUNTS["backward_calls_per_cold"]
                  and len(bound["complete_mutation_bindings"]) == scenario.COUNTS["mutation_calls_per_cold"],
                  "all exact Owner operation bindings precede comparison")
            for case, actual, expected in zip(population["cases"], actual_rows, expected_rows):
                a, e = _projection(actual, scenario), _projection(expected, scenario)
                if case["ordinal"] in scenario.SAVED_ORDINALS:
                    for ar, er in zip(a["complete_rounds"], e["complete_rounds"]):
                        _need(ar["backward_error"]["native_status"] == 6
                              and ar["backward_error"]["native_opcodes"] == [57]
                              and er["backward_error"]["type_name"] == "RuntimeError"
                              and "modified by an inplace operation" in er["backward_error"]["message"],
                              "only the exact original Saved refusal maps between backends")
                        del ar["backward_error"]
                        del er["backward_error"]
                retained["complete_checks"].append(dict(side=side, ordinal=case["ordinal"],
                    id=case["id"], passed=a == e, complete_actual=a, complete_expected=e))
        _need(len(roots) == 2 and roots[0] != roots[1], "two distinct complete cold-process Owners")
        passed = all(check["passed"] for check in retained["complete_checks"])
        _need(len(retained["complete_checks"]) == scenario.COUNTS["comparisons"],
              "every scalar case in both cold comparisons")
        result = dict(schema="heptatorch.f64-mse.scalar-broadcast.exact-comparison.v1",
            status="PASS_EXACT_SCALAR61" if passed else "FAIL_EXACT_SCALAR61",
            complete=True, passed=passed, counts=dict(scenario.COUNTS),
            complete_checks=retained["complete_checks"], source=exact_binding["source"],
            native=exact_binding["native"], numeric_tolerance_added=False,
            original_population_19_135_126_21_and_shared_changed=False, image_qualified=False)
        retained.update(status="COMPLETE", complete_return=result)
        return result
    except BaseException as error:
        retained.update(status="FAILED", primary_present=True, complete_primary=scenario.error_record(error))
        raise
