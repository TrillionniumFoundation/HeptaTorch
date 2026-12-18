"""Pinned-Torch trajectory adapter for the complete original active122 rank2 fixture.

The caller owns original before-import/reference custody, fixed Torch2.15
CPU/AVX2 wheel, all original11 checks and whole input snapshots. The tensor
callback is the unchanged original13 observer, verified by source/CodeType.
No runtime or error status is synthesized.
"""
import warnings


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def trajectory(torch, item, tensor):
    recipe, reference, plan = item["recipe"], item["reference"], item["plan"]
    need(recipe["dtype"] in (0, 4) and recipe["active_nonleaf_retains_grad_without_enable_expected"] == 0,
         "all exact original finite no-retain fixtures")
    dtype = torch.float32 if recipe["dtype"] == 0 else torch.float64
    tensors, observations, negative_events = {}, [], []
    required = [name for name, row in recipe["inputs"].items() if row["requires"]]

    def capture(value, label, expected=None):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            observed = tensor(torch, value)
        if expected is not None:
            need(observed["shape"] == expected["shape"]
                 and observed["logical_bytes_hex"] == expected["logical_hex"],
                 "all independent finite bits also equal actual pinned Torch: " + label)
        observations.append(dict(label=label, tensor=observed,
                                 warnings=[dict(type=type(w.message).__name__, message=str(w.message)) for w in caught]))
        return observed

    def make(row):
        need(row["dtype"] == recipe["dtype"] and len(row["shape"]) == len(row["strides"]), "literal typed geometry")
        physical = bytes.fromhex(row["physical_hex"])
        if physical:
            backing = torch.frombuffer(bytearray(physical), dtype=dtype).clone()
        else:
            backing = torch.empty((0,), dtype=dtype, device="cpu")
        # Detach the literal strided presentation into the original owning-leaf
        # fixture role. Actual Version/view/storage fields remain compared.
        value = backing.as_strided(row["shape"], row["strides"], row["offset"]).detach()
        value.requires_grad_(bool(row["requires"]))
        observed = tensor(torch, value)
        need(observed["shape"] == row["shape"] and observed["strides"] == row["strides"]
             and observed["storage_offset_elements"] == row["offset"]
             and observed["storage_bytes_hex"] == row["physical_hex"]
             and observed["requires_grad"] == bool(row["requires"])
             and observed["is_leaf"] is True and observed["is_view"] is False,
             "actual literal owning input geometry, complete physical bytes and autograd role")
        return value

    def negative(label, invoke, expected_native_status):
        before = {name: None if tensors[name].grad is None else tensor(torch, tensors[name].grad) for name in required}
        try:
            invoke()
        except RuntimeError as error:
            after = {name: None if tensors[name].grad is None else tensor(torch, tensors[name].grad) for name in required}
            event = dict(label=label, actual_exception=dict(type=type(error).__name__, message=str(error)),
                         expected_native_status=expected_native_status, native_status_not_invented_for_Torch=True,
                         actual_leaf_gradients_before=before, actual_leaf_gradients_after=after,
                         actual_all_leaf_gradients_none=all(v is None for v in after.values()))
            negative_events.append(event)
            return event
        raise AssertionError("actual pinned Torch did not raise the original semantic boundary: " + label)

    for name, row in recipe["inputs"].items():
        tensors[name] = make(row)
        capture(tensors[name], "input:" + name)
    seed = make(recipe["seed"])
    capture(seed, "seed-before", reference["seed"])
    completed = True
    for operation in recipe["operations"]:
        if recipe.get("forward_refusal", {}).get("name") == operation["name"]:
            completed = False
            negative_events.append(dict(label="forward:" + operation["name"],
                                        expected_native_status=recipe["forward_refusal"]["error"],
                                        wire_protocol_refusal_not_translated_to_Torch=True,
                                        Torch_operation_executed_for_native_unsupported_scope=False))
            break
        tensors[operation["name"]] = torch.matmul(tensors[operation["a"]], tensors[operation["b"]])
        capture(tensors[operation["name"]], "forward-result:" + operation["name"], reference["forward"][operation["name"]])

    retention_default = None
    if completed:
        root = tensors[recipe["operations"][-1]["name"]]
        need(root.retains_grad is False, "no actual nonleaf retain_grad setter was called")
        retention_default = dict(actual_retains_grad=False, setter_called=False)
        if "wrong_seed" in recipe:
            wrong = make(recipe["wrong_seed"])
            negative("wrong-seed-atomic-refusal",
                     lambda: root.backward(wrong, retain_graph=True), recipe["wrong_seed_expected_error"])
        if "pre_backward_mutation" in recipe:
            mutation = recipe["pre_backward_mutation"]
            target = tensors[mutation["input"]]
            before = capture(target, "before-Saved-Version-mutation")
            need(mutation["no_grad"] == 1, "original explicit no-grad mutation")
            with torch.no_grad():
                target.fill_(mutation["value"])
            after = capture(target, "after-Saved-Version-mutation")
            need(after["version"] == before["version"] + 1, "actual Torch in-place Version increment once")
        expected_error = recipe.get("backward_expected_error", 0)
        if expected_error:
            negative("backward-first-retained",
                     lambda: root.backward(seed, retain_graph=True), expected_error)
        else:
            root.backward(seed, retain_graph=True)
            for name in required:
                need(tensors[name].grad is not None, "actual first active input has its gradient binding")
                capture(tensors[name], "first-active-binding:" + name)
            held = {}
            for name in required:
                need(tensors[name].grad is not None, "actual required first leaf gradient")
                held[name] = tensors[name].grad
                capture(held[name], "first-gradient:" + name, reference["leaf_gradients"][name])
            for name in required:
                tensors[name].grad = None
            for name in required:
                capture(held[name], "held-first-after-clear:" + name, reference["leaf_gradients"][name])
            root.backward(seed, retain_graph=False)
            for name in required:
                need(tensors[name].grad is not None, "actual second active input has its gradient binding")
                capture(tensors[name], "second-active-binding:" + name)
            for name in required:
                second = tensors[name].grad
                need(second is not None and second is not held[name], "held first Tensor object is never recycled")
                capture(second, "second-gradient:" + name, reference["leaf_gradients"][name])
            for name in required:
                capture(held[name], "held-first-after-second:" + name, reference["leaf_gradients"][name])
            for name in required:
                tensors[name].grad = None
            negative("after-freed-ordinary57",
                     lambda: root.backward(seed, retain_graph=False), recipe["freed_backward_expected_error"])
    capture(seed, "seed-after-all-graph-actions", reference["seed"])
    for name in recipe["inputs"]:
        capture(tensors[name], "input-final-before-release:" + name)
    need([row["label"] for row in observations] == plan["complete_tensor_observation_labels"],
         "every original tensor observation label in exact order")
    return dict(schema="heptatorch.legacy202-active122.actual-reference-trajectory.v1",
                name=recipe["name"], recipe=recipe, observations=observations,
                negative_events=negative_events, forward_completed=completed,
                actual_nonleaf_retention_default=retention_default,
                actual_Torch_tensor_operations_executed=True,
                HIA_executed=False, native_executed=False, public_qualification="HOLD",
                no_Torch_error_codes_fabricated=True,
                source_model_or_reference_bits_not_substituted_for_actual_Torch=True)


def compare_trajectory(actual_native, actual_reference, item, original_tensor_equal):
    """The original14-field comparator is source/CodeType bound by the caller."""
    need(actual_native["name"] == actual_reference["name"] == item["recipe"]["name"]
         and actual_native["recipe"] == actual_reference["recipe"] == item["recipe"],
         "same entire original active122 literal recipe")
    need(actual_native["source"] == {"bytes": 11274792, "sha256": "28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"},
         "actual exact3434 native source binding")
    left, right = actual_native["observations"], actual_reference["observations"]
    expected_labels = item["plan"]["complete_tensor_observation_labels"]
    need([r["label"] for r in left] == [r["label"] for r in right] == expected_labels,
         "all entire actual Tensor observations without selected-row filtering")
    for native_row, reference_row in zip(left, right):
        original_tensor_equal(native_row["comparison"], reference_row["tensor"])
    completed = "forward_refusal" not in item["recipe"]
    need(actual_native["forward_completed"] == actual_reference["forward_completed"] == completed,
         "all original forward operations and the exact native-only boundary")
    if completed:
        need(actual_native["nonleaf_retention_default_query"] ==
             dict(status="0", value="0", whole_Owner_unchanged=True, enabled=False, setter93_called=False)
             and actual_reference["actual_nonleaf_retention_default"] ==
             dict(actual_retains_grad=False, setter_called=False),
             "actual public94 and Torch nonleaf retention stay disabled")
    expected_negative_labels = []
    if not completed:
        expected_negative_labels.append("forward:" + item["recipe"]["forward_refusal"]["name"])
    else:
        if "wrong_seed" in item["recipe"]:
            expected_negative_labels.append("wrong-seed-atomic-refusal")
        expected_negative_labels.append("backward-first-retained" if item["recipe"].get("backward_expected_error", 0)
                                        else "after-freed-ordinary57")
    need([event["label"] for event in actual_reference["negative_events"]] == expected_negative_labels,
         "every original semantic exception and native-only refusal exactly once and in order")
    phases = {row["label"]: row for row in actual_native["complete_frames"]}
    for event in actual_reference["negative_events"]:
        label = event["label"]
        need(label in phases and phases[label]["expected_status"] == event["expected_native_status"]
             and phases[label]["complete_Owner_unchanged"], "full actual native refusal and complete Owner atomicity")
        if event.get("wire_protocol_refusal_not_translated_to_Torch"):
            need(label == "forward:" + item["recipe"]["forward_refusal"]["name"]
                 and event["Torch_operation_executed_for_native_unsupported_scope"] is False,
                 "third layer remains the original native-only unsupported boundary")
        else:
            need(event["actual_exception"]["type"] == "RuntimeError"
                 and event["native_status_not_invented_for_Torch"] is True,
                 "actual Torch semantic exception, never a fabricated native status")
            # Any partial Torch gradient accumulation stays visible as a real
            # compatibility failure; never clear it to fit the native result.
            need(event["actual_all_leaf_gradients_none"] is True,
                 "actual Torch negative leaves the same unbound gradients as the native atomicity contract")
    need(actual_native["complete_final_empty_Owner"]["live_nodes"] == [],
         "original final full Owner lifecycle closure")
    return dict(name=item["recipe"]["name"], compared_complete_tensors=len(left),
                original14_fields_and_history_and_device=True,
                complete_original_negative_events=len(actual_reference["negative_events"]),
                native_Owner_atomicity_preserved=True, current_native_full_PyTorch_qualification=False)
