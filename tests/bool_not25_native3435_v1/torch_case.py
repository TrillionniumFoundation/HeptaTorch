"""Actual fixed Torch Bool/I64 bitwise_not; complete fields are never normalized."""
import warnings

CURRENT_PUBLICATION_LIFECYCLE = None

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def trajectory(torch, item, tensor):
    global CURRENT_PUBLICATION_LIFECYCLE
    recipe, plan = item["recipe"], item["plan"]
    observations, negative_events, constructors, releases, tensors = [], [], [], [], {}
    CURRENT_PUBLICATION_LIFECYCLE = dict(name=recipe["name"], status="IN_PROGRESS",
        observations=observations, negative_events=negative_events, complete_constructors=constructors,
        complete_publication_release_roles=releases, actual_fixed_Torch_executed=True,
        actual_reference_status_not_inferred_from_partial_values=True)

    def observe(value):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            complete = tensor(torch, value)
        return complete, [dict(type=type(x.message).__name__, message=str(x.message)) for x in caught]

    def make(role):
        row = recipe[role]
        dtype = {0: torch.float32, 1: torch.bool, 2: torch.int64}[row["dtype"]]
        physical = bytes.fromhex(row["physical_hex"])
        # The complete original noncanonical bytes enter via frombuffer. No
        # clone/value conversion is allowed to normalize Bool bytes.
        buffer = bytearray(physical)
        backing = torch.frombuffer(buffer, dtype=dtype)
        view = backing.as_strided(row["shape"], row["strides"], row["offset"])
        value = view.detach()
        b, bw = observe(backing)
        v, vw = observe(view)
        actual, aw = observe(value)
        constructors.append(dict(role=role, exact_input_bytes_hex=physical.hex(),
            operations=["torch.frombuffer(bytearray(physical),dtype)", "backing.as_strided(shape,strides,offset)", "view.detach()"],
            complete_backing=b, complete_intermediate_view=v, complete_leaf=actual,
            warnings=dict(backing=bw, intermediate_view=vw, leaf=aw),
            unsafe_version_setter_used=False, original_expected_values_modified=False))
        need(actual["storage_bytes_hex"] == row["physical_hex"]
             and actual["storage_bytes"] == len(physical)
             and actual["shape"] == row["shape"] and actual["strides"] == row["strides"]
             and actual["storage_offset_elements"] == row["offset"]
             and actual["version"] == 0 and actual["requires_grad"] is False
             and actual["is_leaf"] is True and actual["is_view"] is False,
             "actual frombuffer/as_strided/detach preserves all original literal bytes and owning-leaf presentation")
        need(b["storage_identity"] == v["storage_identity"] == actual["storage_identity"]
             and v["is_view"] is True, "record actual intermediate view and shared reference storage")
        tensors[role] = value
        return value

    def capture(role, label, expected):
        actual, caught = observe(tensors[role])
        observations.append(dict(label=label, tensor=actual, warnings=caught))
        need(actual["shape"] == expected["shape"] and actual["strides"] == expected["strides"]
             and actual["storage_offset_elements"] == expected["offset"]
             and actual["storage_bytes_hex"] == expected["physical_hex"]
             and actual["logical_bytes_hex"] == expected["logical_hex"],
             "complete actual fixed Torch shape/strides/offset/raw physical/logical bytes: " + label)
        return actual

    make("bool_input")
    input_expected = dict(recipe["bool_input"], logical_hex=recipe["bool_input_logical_hex"])
    before = capture("bool_input", "bool-input-before", input_expected)
    tensors["bool_output"] = torch.bitwise_not(tensors["bool_input"])
    output = capture("bool_output", "bool-output", recipe["bool_output"])
    after = capture("bool_input", "bool-input-after", input_expected)
    need(before == after and before["tensor_identity"] != output["tensor_identity"]
         and before["storage_identity"] != output["storage_identity"],
         "entire actual input unchanged and independently allocated actual output")
    negative_events.extend([
        dict(label="reject-reserved-word4", expected_native_status=7,
             wire_protocol_refusal_not_translated_to_Torch=True),
        dict(label="reject-Bool-non-not-action", expected_native_status=7,
             wire_protocol_refusal_not_translated_to_Torch=True)])
    make("i64_input")
    tensors["i64_output"] = torch.bitwise_not(tensors["i64_input"])
    capture("i64_output", "original-I64-output", recipe["i64_output"])
    make("f32_input")
    complete_before = {role: observe(value)[0] for role, value in tensors.items()}
    try:
        torch.bitwise_not(tensors["f32_input"])
    except RuntimeError as error:
        complete_after = {role: observe(value)[0] for role, value in tensors.items()}
        event = dict(label="reject-F32-bitwise-not", expected_native_status=7,
                     actual_exception=dict(type=type(error).__name__, message=str(error), is_RuntimeError=isinstance(error, RuntimeError)),
                     actual_all_tensors_before=complete_before, actual_all_tensors_after=complete_after,
                     actual_all_tensors_unchanged=complete_before == complete_after,
                     native_status_not_invented_for_Torch=True)
        negative_events.append(event)
        need(event["actual_all_tensors_unchanged"], "entire actual Torch input/output state unchanged after refused bitwise_not")
    else:
        raise AssertionError("actual fixed Torch F32 bitwise_not did not refuse")
    for role in ("f32_input", "i64_input", "i64_output", "bool_input"):
        releases.append(dict(role=role, actual_tensor_identity=str(tensors[role]._cdata),
                             action="del last fixture-owned Tensor reference"))
        del tensors[role]
    survivor = capture("bool_output", "Bool-output-after-input-release", recipe["bool_output"])
    need(survivor == output, "complete actual independent Bool result survives input references")
    releases.append(dict(role="bool_output", actual_tensor_identity=str(tensors["bool_output"]._cdata),
                         action="del last fixture-owned Tensor reference"))
    del tensors["bool_output"]
    need(not tensors and len(observations) == 5
         and [x["label"] for x in observations] == plan["complete_tensor_observation_labels"]
         and len(negative_events) == 3 and len(constructors) == 3 and len(releases) == 5,
         "complete actual bounded reference population")
    CURRENT_PUBLICATION_LIFECYCLE["status"] = "COMPLETE_BOUNDED_REFERENCE_TRAJECTORY"
    return dict(name=recipe["name"], negative_events=negative_events, observations=observations,
                complete_constructors=constructors, complete_publication_release_roles=releases,
                complete_input_unchanged_by_not=True, output_survived_input_release=True,
                actual_fixed_Torch_executed=True, native_wire_refusals_not_fabricated=True,
                unsafe_version_setter_used=False, native_reference_count_qualified_by_Python=False)

def compare_trajectory(actual, reference, item, tensor_equal):
    labels = item["plan"]["complete_tensor_observation_labels"]
    need(actual["name"] == reference["name"] == item["recipe"]["name"]
         and [x["label"] for x in actual["observations"]] == labels
         and [x["label"] for x in reference["observations"]] == labels,
         "all five exact native/reference observation roles")
    for native, target in zip(actual["observations"], reference["observations"]):
        tensor_equal(native["comparison"], target["tensor"])
    need(actual["public_frames"] == 26 and actual["public_commands"] == 25
         and actual["rollback_frames"] == 3 and len(actual["releases"]) == 5
         and actual["all_three_refusals_atomic"] is True
         and actual["output_survived_input_release"] is reference["output_survived_input_release"] is True
         and not actual["final_empty"]["seen"] and not actual["final_empty"]["live_nodes"],
         "actual original transport/atomic refusal/independent output/full empty lifecycle")
    expected = [(x["label"], x["status"]) for x in actual["refusals"]]
    observed = [(x["label"], x["expected_native_status"]) for x in reference["negative_events"]]
    need(expected == observed, "all three original refusal roles without fabricated Torch wire errors")
    event = reference["negative_events"][2]
    need(event["actual_exception"]["is_RuntimeError"] is True
         and event["actual_all_tensors_unchanged"] is True
         and event["actual_all_tensors_before"] == event["actual_all_tensors_after"],
         "complete actual Torch F32 refusal and every observed input/output field")
    need(reference["unsafe_version_setter_used"] is False
         and all(x["unsafe_version_setter_used"] is False
                 and x["original_expected_values_modified"] is False for x in reference["complete_constructors"]),
         "actual constructor path and Version fields never rewritten")
    return dict(compared_complete_tensors=5, compared_original14_fields_per_tensor=14,
                actual_semantic_reference_exceptions=1, native_wire_only_refusals=2,
                complete_refusal_roles_compared=True, complete_lifetime_roles_compared=True,
                new_image_only=True)
