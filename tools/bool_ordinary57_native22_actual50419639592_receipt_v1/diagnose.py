"""Read full original combined22 JSON values. No archived qualifier, Torch or process runs."""
import hashlib

TENSOR_FIELDS = ("dtype", "element_size", "shape", "strides", "numel", "storage_bytes",
                 "storage_offset_elements", "version", "requires_grad", "is_leaf", "is_view",
                 "logical_bytes", "logical_bytes_hex", "storage_bytes_hex")
SOURCE = dict(bytes=11275912, sha256="598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a")
PREFIX = "heptatorch.rankn-f32-dag22-bool-ordinary57-affinity3435."
NEGATIVE_MESSAGE = "actual Torch negative leaves the same unbound gradients as the native atomicity contract"


class IncompleteOriginalData(ValueError):
    pass


def require(value, path):
    if not value:
        raise IncompleteOriginalData(path)


def member(value, key, path):
    require(type(value) is dict and key in value, path + "/" + str(key))
    return value[key]


def differences(before, after, path="$"):
    result = []
    if type(before) is dict and type(after) is dict:
        for key in sorted(set(before) | set(after)):
            next_path = path + "/" + str(key).replace("~", "~0").replace("/", "~1")
            if key not in before or key not in after:
                result.append(dict(path=next_path, before_present=key in before,
                    after_present=key in after,
                    **({"before": before[key]} if key in before else {}),
                    **({"after": after[key]} if key in after else {})))
            else:
                result.extend(differences(before[key], after[key], next_path))
    elif type(before) is list and type(after) is list:
        for index in range(max(len(before), len(after))):
            if index >= len(before) or index >= len(after):
                result.append(dict(path=path + "/" + str(index), before_present=index < len(before),
                    after_present=index < len(after),
                    **({"before": before[index]} if index < len(before) else {}),
                    **({"after": after[index]} if index < len(after) else {})))
            else:
                result.extend(differences(before[index], after[index], path + "/" + str(index)))
    elif type(before) is not type(after) or before != after:
        result.append(dict(path=path, before_present=True, after_present=True, before=before, after=after))
    return result


def expected_negative_labels(recipe):
    if "forward_refusal" in recipe:
        return ["forward:" + recipe["forward_refusal"]["name"]]
    labels = ["wrong-seed-atomic-refusal"] if "wrong_seed" in recipe else []
    labels.append("backward-first-retained" if recipe.get("backward_expected_error", 0)
                  else "after-freed-ordinary57")
    return labels


def frame_map(trajectory, path):
    rows = member(trajectory, "complete_frames", path)
    require(type(rows) is list, path + "/complete_frames")
    result = {}
    for ordinal, row in enumerate(rows):
        label = member(row, "label", path + "/complete_frames/" + str(ordinal))
        require(type(label) is str and label not in result, path + "/unique-frame-labels")
        result[label] = dict(ordinal=ordinal, complete_original_frame=row)
    return result


def diagnose(application, qualification, native, pure, reference, fixture, origins):
    result = dict(schema="heptatorch.combined22.original-archives.negative-diagnostic.v1",
        status="UNKNOWN_MISSING_OR_INCONSISTENT_ORIGINAL_DATA",
        original_report_origins=origins, original_application_status=application.get("status"),
        original_qualification_status=qualification.get("status"),
        complete_original_qualification_failure=qualification.get("failure"),
        original_native_status=native.get("status"), original_pure_status=pure.get("status"),
        original_reference_status=reference.get("status"),
        original_failure_reclassified=False, original_qualifier_reexecuted=False,
        native_executed_by_diagnostic=False, Torch_executed_by_diagnostic=False,
        original_report_fields_omitted=False, original_reports_retained_separately=True,
        all_original_fourteen_fields_in_order=list(TENSOR_FIELDS),
        actual_case_count=None, actual_semantic_negative_count=None,
        first_source_order_comparison_failure=None, first_nonempty_after_gradient=None,
        complete_source_order_comparison_failures=[], complete_negative_events=[],
        complete_offending_cases=[], complete_case_census=[],
        every_negative_leaf_complete_before_after_retained=False,
        entire_original_Owner_bytes_reexecuted_or_recompared=False,
        source_projection_scope="Original tensor/history/device/default/negative/final-live predicates only; no original qualifier execution",
        native_or_Torch_qualification_inferred=False, qualification="HOLD")
    try:
        for value, schema, status, label in (
            (application, PREFIX + "application.v1", "FAIL_BOUNDED_ACTUAL_APPLICATION", "application"),
            (qualification, PREFIX + "qualification.v1", "FAIL_BOUNDED_ACTUAL_QUALIFICATION", "qualification"),
            (native, PREFIX + "native.v1", "PASS_ALL_TWENTYTWO_BOOL_ORDINARY57_3435_DOUBLE_COLD_NATIVE_TRAJECTORIES", "native"),
            (pure, PREFIX + "native-pure.v1", "PASS_ALL_ORIGINAL_NATIVE_BYTES_AND_EOF", "pure"),
            (reference, PREFIX + "reference.v1", "PASS_ALL_TWENTYTWO_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORIES", "reference")):
            require(value.get("schema") == schema and value.get("status") == status, label + "/fixed-original-schema-status")
        require(application["native_executed"] is True and application["Torch_executed"] is True,
                "application/original-both-executed")
        require(native["native_executed"] is True and native["Torch_executed"] is False
                and native["original_finish_EOF_for_all_44"] is True
                and reference["Torch_executed"] is True and reference["native_executed"] is False,
                "original-process-evidence")
        require(reference["actual_version"] == "2.15.0+cpu"
                and reference["actual_git_version"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
                and reference["cpu_capability"] == reference["c10_cpu_capability"] == "AVX2"
                and reference["actual_threads"] == 1, "fixed-reference-build-and-dispatch")
        recipes = member(fixture, "cases", "fixture")
        native_rows = member(pure, "trajectories", "pure")
        targets = member(reference, "trajectories", "reference")
        require(type(recipes) is list and len(recipes) == 22
                and type(native_rows) is list and len(native_rows) == 44
                and type(targets) is list and len(targets) == 22
                and len(native["cases"]) == 44, "complete-original-22-and-44-populations")
        require(pure["public_frames"] == 4230 and pure["complete_owner_observations"] == 5370
                and pure["original_refusals"] == 570, "complete-original-pure-counts")
        ordinal = 0
        offending = set()
        negative_count = 0
        observations = 0

        def compare_condition(ok, case, side, rule, path, actual, expected):
            nonlocal ordinal
            ordinal += 1
            if ok:
                return
            row = dict(projection_ordinal=ordinal, case=case, cold_side=side,
                       source_rule=rule, original_value_path=path,
                       actual=actual, expected=expected)
            result["complete_source_order_comparison_failures"].append(row)
            if result["first_source_order_comparison_failure"] is None:
                result["first_source_order_comparison_failure"] = row
            offending.add(case)

        for index, item in enumerate(recipes):
            recipe = member(item, "recipe", "fixture/" + str(index))
            plan = member(item, "plan", "fixture/" + str(index))
            target = targets[index]
            sides = [native_rows[index], native_rows[22 + index]]
            require(sides[0]["variant"] == "a" and sides[1]["variant"] == "b"
                    and sides[0]["index"] == sides[1]["index"] == index,
                    "pure/fixed-side-and-index/" + str(index))
            a, b = sides[0]["trajectory"], sides[1]["trajectory"]
            compare_condition(a == b, index, "a/b", "complete paired trajectories",
                              "pure/trajectories", a if a != b else None, b if a != b else None)
            labels = plan["complete_tensor_observation_labels"]
            require(type(labels) is list and len(labels) == plan["tensors"],
                    "fixture/complete-observation-labels/" + str(index))
            required = [name for name, row in recipe["inputs"].items() if row["requires"]]
            negative_labels = expected_negative_labels(recipe)
            events = member(target, "negative_events", "reference/trajectories/" + str(index))
            require(type(events) is list and [event.get("label") for event in events] == negative_labels,
                    "reference/complete-negative-labels/" + str(index))
            frames = {side: frame_map(value, "pure/" + side + "/" + str(index))
                      for side, value in (("a", a), ("b", b))}
            complete_events = []
            for event_index, event in enumerate(events):
                label = event["label"]
                require(label in frames["a"] and label in frames["b"], "negative/exact-native-frame/" + label)
                require("wire_protocol_refusal_not_translated_to_Torch" not in event,
                        "fixed-positive22-has-no-wire-only-reference-event")
                require(event["actual_exception"]["type"] == "RuntimeError"
                        and event["native_status_not_invented_for_Torch"] is True,
                        "negative/actual-Torch-exception/" + label)
                before, after = event["actual_leaf_gradients_before"], event["actual_leaf_gradients_after"]
                require(type(before) is dict and type(after) is dict
                        and set(before) == set(after) == set(required),
                        "negative/all-and-only-required-original-leaves/" + label)
                for name in required:
                    for moment, values in (("before", before), ("after", after)):
                        value = values[name]
                        require(value is None or (type(value) is dict and all(key in value for key in TENSOR_FIELDS)),
                                "negative/complete-tensor-or-null/" + moment + "/" + name)
                actual_all_none = all(value is None for value in after.values())
                require(type(event["actual_all_leaf_gradients_none"]) is bool
                        and event["actual_all_leaf_gradients_none"] == actual_all_none,
                        "negative/reported-boolean-equals-complete-original-values/" + label)
                leaf_rows = [dict(name=name, complete_before=before[name], complete_after=after[name],
                    every_recursive_difference=differences(before[name], after[name]),
                    all_original_fourteen_fields_present_when_bound=True) for name in required]
                row = dict(case_index=index, case_name=recipe["name"], event_ordinal=event_index, label=label,
                    original_reference_path="reference/trajectories/" + str(index) + "/negative_events/" + str(event_index),
                    complete_original_event=event, complete_original_required_leaf_order=required,
                    complete_before_after_leaf_rows=leaf_rows,
                    complete_actual_native_frames={side: frames[side][label] for side in ("a", "b")},
                    recomputed_all_after_gradients_none=actual_all_none)
                result["complete_negative_events"].append(row)
                complete_events.append(row)
                negative_count += 1
                if not actual_all_none:
                    offending.add(index)
                    if result["first_nonempty_after_gradient"] is None:
                        result["first_nonempty_after_gradient"] = row
            for side, current in (("a", a), ("b", b)):
                path = "pure/trajectories/" + str(index if side == "a" else 22 + index) + "/trajectory"
                compare_condition(current.get("name") == target.get("name") == recipe["name"]
                                  and current.get("recipe") == target.get("recipe") == recipe,
                                  index, side, "same complete literal recipe", path,
                                  dict(native_name=current.get("name"), reference_name=target.get("name"),
                                       native_recipe=current.get("recipe"), reference_recipe=target.get("recipe")),
                                  dict(name=recipe["name"], recipe=recipe))
                compare_condition(current.get("source") == SOURCE, index, side, "exact original source",
                                  path + "/source", current.get("source"), SOURCE)
                left, right = current["observations"], target["observations"]
                require([row["label"] for row in left] == [row["label"] for row in right] == labels,
                        "complete-original-observation-population/" + str(index))
                for position, (native_row, reference_row) in enumerate(zip(left, right)):
                    actual, expected = native_row["comparison"], reference_row["tensor"]
                    for field in TENSOR_FIELDS:
                        require(field in actual and field in expected, "all14-fields/" + field)
                        compare_condition(actual[field] == expected[field], index, side,
                            "tensor_equal." + field, path + "/observations/" + str(position) + "/" + native_row["label"] + "/" + field,
                            actual[field], expected[field])
                    require("grad_fn" in actual and "grad_fn" in expected and "device" in expected,
                            "history-and-device-fields")
                    compare_condition((actual["grad_fn"] is not None) == (expected["grad_fn"] is not None),
                        index, side, "graph-history presence", path + "/observations/" + str(position),
                        actual["grad_fn"], expected["grad_fn"])
                    compare_condition(expected["device"] == "cpu", index, side, "reference CPU",
                        path + "/observations/" + str(position) + "/device", expected["device"], "cpu")
                completed = "forward_refusal" not in recipe
                compare_condition(current["forward_completed"] == target["forward_completed"] == completed,
                    index, side, "entire forward completion", path + "/forward_completed",
                    [current["forward_completed"], target["forward_completed"]], [completed, completed])
                if completed:
                    expected_native = dict(status="0", value="0", whole_Owner_unchanged=True, enabled=False, setter93_called=False)
                    expected_reference = dict(actual_retains_grad=False, setter_called=False)
                    compare_condition(current["nonleaf_retention_default_query"] == expected_native
                                      and target["actual_nonleaf_retention_default"] == expected_reference,
                        index, side, "unchanged disabled nonleaf retention", path + "/nonleaf_retention_default_query",
                        [current["nonleaf_retention_default_query"], target["actual_nonleaf_retention_default"]],
                        [expected_native, expected_reference])
                for event_index, event in enumerate(events):
                    label = event["label"]
                    frame = frames[side][label]["complete_original_frame"]
                    compare_condition(frame["expected_status"] == event["expected_native_status"]
                                      and frame["complete_Owner_unchanged"] is True,
                        index, side, "native whole Owner refusal atomicity", path + "/complete_frames/" + label,
                        [frame["expected_status"], frame["complete_Owner_unchanged"]], [event["expected_native_status"], True])
                    compare_condition(event["actual_exception"]["type"] == "RuntimeError"
                                      and event["native_status_not_invented_for_Torch"] is True,
                        index, side, "actual Torch semantic exception", "reference/negative/" + label,
                        [event["actual_exception"]["type"], event["native_status_not_invented_for_Torch"]], ["RuntimeError", True])
                    compare_condition(event["actual_all_leaf_gradients_none"] is True,
                        index, side, NEGATIVE_MESSAGE, "reference/trajectories/" + str(index) + "/negative_events/" + str(event_index),
                        event["actual_all_leaf_gradients_none"], True)
                compare_condition(current["complete_final_empty_Owner"]["live_nodes"] == [],
                    index, side, "original final Owner lifecycle", path + "/complete_final_empty_Owner/live_nodes",
                    current["complete_final_empty_Owner"]["live_nodes"], [])
            observations += len(target["observations"])
            result["complete_case_census"].append(dict(index=index, name=recipe["name"],
                actual_reference_observations=len(target["observations"]), actual_negative_events=len(events),
                paired_native_trajectories_equal=a == b, complete_negative_event_labels=negative_labels))
        require(negative_count == 29 and observations == 449, "all29-negative-and449-observation-population")
        for index in sorted(offending):
            result["complete_offending_cases"].append(dict(index=index, complete_original_fixture=recipes[index],
                complete_original_reference_case=targets[index],
                complete_original_native_a=native_rows[index],
                complete_original_native_b=native_rows[22 + index],
                complete_original_native_execution_records=[native["cases"][index], native["cases"][22 + index]]))
        first = result["first_source_order_comparison_failure"]
        failure = qualification.get("failure")
        require(type(failure) is dict and type(failure.get("message")) is str,
                "complete-original-qualification-failure")
        result["source_projection_first_message_matches_original_failure"] = (
            first is not None and first["source_rule"] == failure["message"])
        result.update(status="PASS_COMPLETE_ORIGINAL_NEGATIVE_VALUES_READ_ONLY",
            actual_case_count=22, actual_semantic_negative_count=negative_count,
            actual_reference_observation_count=observations,
            projected_predicate_count=ordinal,
            every_negative_leaf_complete_before_after_retained=True,
            all_required_leaf_maps_present=True,
            actual_offending_case_count=len(offending),
            original_all_none_predicate_preserved=True)
    except (IncompleteOriginalData, KeyError, TypeError, IndexError) as error:
        result["unknown"] = dict(type=type(error).__name__, message=str(error),
                                no_missing_value_invented=True, original_complete_reports_retained=True)
    return result
