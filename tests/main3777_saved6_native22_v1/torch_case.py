"""Pinned-Torch trajectory adapter for all twenty-two original matmul fixtures.

The caller owns original before-import/reference custody, fixed Torch2.15
CPU/AVX2 wheel, all original11 checks and whole input snapshots. The tensor
callback is the unchanged original13 observer, verified by source/CodeType.
No runtime or error status is synthesized.
"""
import warnings
import hashlib
import importlib.util
from pathlib import Path

_prefix_path = Path(__file__).resolve().with_name("prefix-policy.py")
_prefix_raw = _prefix_path.read_bytes()
assert hashlib.sha256(_prefix_raw).hexdigest() == "15edf918a2b1c462303c647d397b8989ca7f4b52c6ab877b6de539643949154f"
_prefix_spec = importlib.util.spec_from_file_location("saved6_fixed_prefix_policy", _prefix_path)
P = importlib.util.module_from_spec(_prefix_spec)
_prefix_spec.loader.exec_module(P)
assert _prefix_path.read_bytes() == _prefix_raw


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def trajectory(torch, item, tensor):
    recipe, reference, plan = item["recipe"], item["reference"], item["plan"]
    prefix_policy = P.selected(item)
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
            event = negative("backward-first-retained",
                             lambda: root.backward(seed, retain_graph=True), expected_error)
            if prefix_policy is not None:
                need(expected_error == 6
                     and list(event["actual_leaf_gradients_before"]) ==
                     list(event["actual_leaf_gradients_after"]) == ["a", "b", "c"]
                     and all(value is None for value in event["actual_leaf_gradients_before"].values())
                     and event["actual_leaf_gradients_after"]["a"] is None
                     and event["actual_leaf_gradients_after"]["b"] is None
                     and event["actual_leaf_gradients_after"]["c"] is not None,
                     "actual original Torch Version6 preserves both null ancestors and commits c")
                P.gradient(event["actual_leaf_gradients_after"]["c"], prefix_policy)
                held_prefix = tensors["c"].grad
                need(held_prefix is not None, "keep the actual committed Torch gradient object")
                expected_c = dict(shape=prefix_policy["expected_tensor"]["shape"],
                                  logical_hex=prefix_policy["independent_math"]["logical_hex"])
                capture(held_prefix, "saved6-prefix-gradient:c", expected_c)
                # This is declared post-error lifecycle cleanup. The full actual
                # before/after event above remains unchanged in the report.
                tensors["c"].grad = None
                need(all(tensors[name].grad is None for name in required),
                     "declared Torch cleanup clears all three bindings after recording the error")
                capture(held_prefix, "saved6-held-after-clear:c", expected_c)
        else:
            root.backward(seed, retain_graph=True)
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
    return dict(schema="heptatorch.rankn-f32-dag22-saved6.actual-reference-trajectory.v1",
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
         "same entire declared22 literal recipe")
    need(actual_native["source"] == {"bytes": 11342766, "sha256": "79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932"},
         "actual exact Bool+ordinary57 3435 native source binding")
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
    prefix_policy = P.selected(item)
    need(len(actual_native["complete_saved6_negative_events"]) == (1 if prefix_policy is not None else 0),
         "every selected native prefix event and no hidden policy for other cases")
    phases = {row["label"]: row for row in actual_native["complete_frames"]}
    for event in actual_reference["negative_events"]:
        label = event["label"]
        need(label in phases and phases[label]["expected_status"] == event["expected_native_status"],
             "same actual original negative event and native status")
        selected_error = prefix_policy is not None and label == prefix_policy["event_label"]
        if selected_error:
            matched = [row for row in actual_native["complete_saved6_negative_events"] if row["label"] == label]
            need(len(matched) == 1 and phases[label]["complete_Owner_unchanged"] is False
                 and phases[label]["error_prefix_policy"] == prefix_policy["policy"],
                 "the actual error6 committed prefix is explicitly separate from atomic refusal")
            native_event = matched[0]
            need(list(event["actual_leaf_gradients_before"]) ==
                 list(event["actual_leaf_gradients_after"]) ==
                 list(native_event["actual_leaf_gradients_before"]) ==
                 list(native_event["actual_leaf_gradients_after"]) == ["a", "b", "c"],
                 "every required leaf before and after the actual semantic error")
            for phase in ("before", "after"):
                key = "actual_leaf_gradients_" + phase
                for name in ("a", "b", "c"):
                    native_value, reference_value = native_event[key][name], event[key][name]
                    if reference_value is None:
                        need(native_value is None, "same actual null binding " + phase + ":" + name)
                    else:
                        need(native_value is not None, "same actual nonnull binding " + phase + ":" + name)
                        original_tensor_equal(native_value, reference_value)
            need(event["actual_exception"]["type"] == "RuntimeError"
                 and event["native_status_not_invented_for_Torch"] is True
                 and event["actual_all_leaf_gradients_none"] ==
                     all(value is None for value in event["actual_leaf_gradients_after"].values())
                 and event["actual_all_leaf_gradients_none"] is False
                 and native_event["actual_all_leaf_gradients_none"] is False,
                 "original actual partial Torch side effect remains visible, never reset for comparison")
            P.gradient(event["actual_leaf_gradients_after"]["c"], prefix_policy)
            P.gradient(native_event["actual_leaf_gradients_after"]["c"], prefix_policy)
            need(native_event["transition"]["all_original_Saved_retained"] is True
                 and native_event["transition"]["one_new_live_gradient_only"] is True
                 and native_event["transition"]["work_Holds_released"] is True
                 and native_event["complete_clear_proof"]["all_required_bindings_empty"] is True,
                 "complete native boundary and post-error held-gradient cleanup verified")
            continue
        need(phases[label]["complete_Owner_unchanged"], "every unselected native refusal remains completely atomic")
        if event.get("wire_protocol_refusal_not_translated_to_Torch"):
            need(label == "forward:" + item["recipe"]["forward_refusal"]["name"]
                 and event["Torch_operation_executed_for_native_unsupported_scope"] is False,
                 "third layer remains the original native-only unsupported boundary")
        else:
            need(event["actual_exception"]["type"] == "RuntimeError"
                 and event["native_status_not_invented_for_Torch"] is True,
                 "actual Torch semantic exception, never a fabricated native status")
            need(event["actual_all_leaf_gradients_none"] is True,
                 "all27 original unselected Torch negatives retain the original null-binding assertion")

    need(actual_native["complete_final_empty_Owner"]["live_nodes"] == [],
         "original final full Owner lifecycle closure")
    return dict(name=item["recipe"]["name"], compared_complete_tensors=len(left),
                original14_fields_and_history_and_device=True,
                complete_original_negative_events=len(actual_reference["negative_events"]),
                all_unselected_native_Owner_atomicity_preserved=True,
                selected_Saved6_prefixes_compared=1 if prefix_policy is not None else 0,
                current_native_full_PyTorch_qualification=False)
