"""Actual pinned Torch retained-gradient trajectory for the one exact a0eb fixture.

The driver retains original private wheel, AVX2, process and source custody.
"""
import warnings


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def trajectory(torch, item, tensor):
    recipe, reference, plan = item["recipe"], item["reference"], item["plan"]
    cycles_expected = item["expected_gradient_cycles"]
    need(recipe["dtype"] == 0 and recipe["explicit_nonleaf_retain"] is True
         and recipe["expected_backward_retention"] == [1, 1, 0]
         and plan["index"] == 0 and plan["public_commands"] == 349,
         "one exact original retained profile")
    dtype = torch.float32
    values, by_role, observations, negatives = {}, {}, [], []
    leaves = [name for name, row in recipe["inputs"].items() if row["requires"]]
    nonleaves = recipe["retain_nonleaf_names"]
    targets = leaves + nonleaves
    held, live = [], []
    property_warnings = []
    default_flags, enabled_flags, storage_checks, binding_checks, held_checks = [], [], [], [], []

    def snapshot(value):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            observed = tensor(torch, value)
        return observed, [dict(type=type(w.message).__name__, message=str(w.message)) for w in caught]

    def actual_grad(value):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            result = value.grad
        property_warnings.extend(dict(type=type(w.message).__name__, message=str(w.message),
                                      property="Tensor.grad", tensor_identity=str(value._cdata)) for w in caught)
        return result

    def stable(value):
        return {key: value[key] for key in (
            "dtype", "element_size", "shape", "strides", "numel", "storage_bytes",
            "storage_offset_elements", "version", "requires_grad", "is_leaf", "is_view",
            "logical_bytes", "logical_bytes_hex", "storage_bytes_hex", "tensor_identity",
            "storage_identity", "retains_grad")}

    def capture(value, role, label, expected=None):
        index = len(observations)
        need(index < len(plan["complete_tensor_observation_templates"]), "every original observation")
        declared = plan["complete_tensor_observation_templates"][index]
        need(declared["label"] == label and declared["role"] == role
             and by_role[role] is value, "entire original observation sequence and actual Torch object")
        observed, caught = snapshot(value)
        need(observed["retains_grad"] is bool(declared["expected_retained"]),
             "actual retained flag equals the original target flag")
        if expected is not None:
            need(observed["shape"] == expected["shape"]
                 and observed["logical_bytes_hex"] == expected["logical_hex"],
                 "all independent finite gradient/forward bits match actual pinned Torch")
        observations.append(dict(label=label, tensor=observed, warnings=caught,
                                 source_observation_kind=declared["kind"]))
        return observed

    def make(row):
        need(row["dtype"] == 0 and len(row["shape"]) == len(row["strides"]), "whole literal F32 geometry")
        physical = bytes.fromhex(row["physical_hex"])
        backing = torch.frombuffer(bytearray(physical), dtype=dtype).clone() if physical else torch.empty((0,), dtype=dtype, device="cpu")
        value = backing.as_strided(row["shape"], row["strides"], row["offset"]).detach()
        value.requires_grad_(bool(row["requires"]))
        observed, unused_warnings = snapshot(value)
        need(observed["shape"] == row["shape"] and observed["strides"] == row["strides"]
             and observed["storage_offset_elements"] == row["offset"]
             and observed["storage_bytes_hex"] == row["physical_hex"]
             and observed["requires_grad"] is bool(row["requires"])
             and observed["is_leaf"] is True and observed["is_view"] is False,
             "complete literal owning input physical layout and autograd role")
        return value

    def bind_snapshot(name):
        gradient = actual_grad(values[name])
        return None if gradient is None else snapshot(gradient)[0]

    def negative(label, invoke, status):
        before = {name: bind_snapshot(name) for name in targets}
        try:
            invoke()
        except RuntimeError as error:
            after = {name: bind_snapshot(name) for name in targets}
            event = dict(label=label, actual_exception=dict(type=type(error).__name__, message=str(error)),
                expected_native_status=status, native_status_not_invented_for_Torch=True,
                actual_all_target_gradients_before=before, actual_all_target_gradients_after=after,
                actual_all_target_bindings_unchanged=before == after,
                actual_all_target_gradients_none=all(value is None for value in after.values()))
            negatives.append(event)
            return event
        raise AssertionError("actual pinned Torch did not raise original semantic error: " + label)

    original_inputs = {}
    for name, row in recipe["inputs"].items():
        value = make(row)
        values[name] = by_role[name] = value
        live.append(name)
        original_inputs[name] = capture(value, name, "input:" + name)
    seed = make(recipe["seed"])
    values["seed"] = by_role["seed"] = seed
    live.append("seed")
    seed_before = capture(seed, "seed", "seed-before", reference["seed"])
    for operation in recipe["operations"]:
        name = operation["name"]
        value = torch.matmul(values[operation["a"]], values[operation["b"]])
        values[name] = by_role[name] = value
        live.append(name)
        capture(value, name, "forward-result:" + name, reference["forward"][name])
    root = values[recipe["operations"][-1]["name"]]

    def binding(name, gradient, label):
        capture(values[name], name, label + ":target:" + name)
        need(actual_grad(values[name]) is gradient, "entire actual Torch target gradient binding")
        binding_checks.append(dict(name=name, label=label, gradient_is_none=gradient is None,
                                   gradient_identity=None if gradient is None else str(gradient._cdata)))

    def saved_boundary(phase):
        # Native Saved tokens are validated by the full native Owner reader.
        # Torch retention is exercised through its real backward calls.
        for name in nonleaves:
            capture(values[name], name, "Saved-" + phase + ":" + name)

    def publish(cycle):
        for name in targets:
            value = actual_grad(values[name])
            need(value is not None and all(value is not previous["tensor"] for previous in held),
                 "every fresh actually held Torch gradient is a distinct object")
            role = "cycle" + str(cycle) + "-gradient:" + name
            by_role[role] = value
            live.append(role)
            observed = capture(value, role, role, cycles_expected[cycle - 1][name])
            need(observed["requires_grad"] is False and observed["grad_fn"] is None and observed["retains_grad"] is False,
                 "actual published gradients have no autograd history or retained flag")
            for previous in (row for row in held if row["name"] == name):
                need(observed["storage_identity"] != previous["observed"]["storage_identity"],
                     "each held target generation has fresh actual Torch Storage")
                storage_checks.append(dict(name=name, previous_cycle=previous["cycle"], cycle=cycle,
                    previous_storage=previous["observed"]["storage_identity"],
                    current_storage=observed["storage_identity"], both_distinct=True,
                    Version_identity_not_exposed_by_Torch=True))
            held.append(dict(name=name, cycle=cycle, role=role, tensor=value, observed=observed))
            binding(name, value, "cycle" + str(cycle) + "-binding")
            if cycle == 1 and name == recipe["duplicate_public_gradient_target"]:
                duplicate = actual_grad(values[name])
                need(duplicate is value, "actual duplicate getter returns the same Tensor")
                live.append(role)
                after = capture(duplicate, role, "cycle1-duplicate-public-owner:" + name)
                need(stable(after) == stable(observed), "duplicate actual getter preserves entire held Tensor")
                # Track corresponding external lifetime roles without
                # manufacturing a native public-refcount inside Torch.
                del duplicate

    def check_held(label):
        for old in held:
            observed = capture(old["tensor"], old["role"],
                label + ":cycle" + str(old["cycle"]) + ":" + old["name"],
                cycles_expected[old["cycle"] - 1][old["name"]])
            need(stable(observed) == stable(old["observed"]), "all complete actually held Torch values/Storage/Version remain unchanged")
            held_checks.append(dict(label=label, cycle=old["cycle"], name=old["name"], whole_value_projection_equal=True))

    def clear(names, label):
        for name in names:
            values[name].grad = None
            binding(name, None, label)
            if name in nonleaves:
                need(values[name].retains_grad is True, "Torch grad clearing preserves explicit retain_grad")

    for name in nonleaves:
        value = values[name]
        need(value.retains_grad is False and actual_grad(value) is None, "actual default nonleaf retains_grad disabled and no gradient")
        default_flags.append(dict(name=name, actual_retains_grad=False, actual_grad_is_none=True))
        binding(name, None, "retain-before-enable")
        value.retain_grad()
        need(value.retains_grad is True, "actual explicit nonleaf retain_grad enabled")
        after = capture(value, name, "retain-enabled-descriptor:" + name)
        value.retain_grad()
        repeated, unused_warnings = snapshot(value)
        need(stable(after) == stable(repeated), "actual repeated retain_grad leaves all observed tensor fields unchanged")
        enabled_flags.append(dict(name=name, actual_retains_grad=True, setter_called=True, repeated_setter_called=True))
    wrong = make(recipe["wrong_seed"])
    values["wrong-seed"] = by_role["wrong-seed"] = wrong
    live.append("wrong-seed")
    negative("wrong-seed-atomic-refusal", lambda: root.backward(wrong, retain_graph=True), 2)
    for name in targets:
        binding(name, None, "wrong-seed-empty")
    saved_boundary("first.before")
    root.backward(seed, retain_graph=True)
    saved_boundary("first.after")
    publish(1)
    clear(leaves, "after-cycle1-leaves-only")
    check_held("held-after-cycle1-leaf-clear")
    for name in nonleaves:
        binding(name, next(old["tensor"] for old in held if old["cycle"] == 1 and old["name"] == name),
                "after-cycle1-nonleaf-binding-retained")
    root.backward(seed, retain_graph=True)
    saved_boundary("second.after")
    publish(2)
    check_held("held-after-cycle2")
    clear(targets, "after-cycle2-all-bindings")
    check_held("held-after-cycle2-all-clear")
    root.backward(seed, retain_graph=False)
    saved_boundary("third.after")
    publish(3)
    check_held("held-after-cycle3")
    negative("after-freed-ordinary57", lambda: root.backward(seed, retain_graph=False), 7)
    clear(targets, "after-cycle3-final-bindings")
    check_held("held-after-final-clear")
    need(stable(capture(seed, "seed", "seed-after-all-graph-actions", reference["seed"])) == stable(seed_before),
         "complete actual seed values/Storage/Version preserved")
    for name in recipe["inputs"]:
        need(stable(capture(values[name], name, "input-final-before-release:" + name)) == stable(original_inputs[name]),
             "complete actual input values/Storage/Version preserved")
    for role in list(reversed(live)):
        live.pop(len(live) - 1 - live[::-1].index(role))
        remaining = live.count(role)
        if remaining:
            old = next(row for row in held if row["role"] == role)
            label = "remaining-held-public-reference:$" + "{" + role + "}:" + str(remaining)
            observed = capture(old["tensor"], role, label, cycles_expected[old["cycle"] - 1][old["name"]])
            need(stable(observed) == stable(old["observed"]), "remaining duplicate external reference preserves actual values")
    need(not live and len(observations) == plan["tensors"] == 157
         and [row["label"] for row in observations] == plan["complete_tensor_observation_labels"],
         "every original whole observation in exact order")
    return dict(schema="heptatorch3424.explicit-retain-actual-reference-trajectory.v1",
        name=recipe["name"], recipe=recipe, observations=observations, negative_events=negatives,
        forward_completed=True, actual_nonleaf_retention_default=default_flags,
        actual_nonleaf_retention_enabled=enabled_flags, actual_held_storage_checks=storage_checks,
        actual_binding_checks=binding_checks, actual_held_checks=held_checks,
        actual_backward_retain_graph=[True, True, False],
        actual_Torch_tensor_operations_executed=True, HIA_executed=False, native_executed=False,
        public_qualification="HOLD", no_Torch_error_codes_fabricated=True,
        source_model_or_reference_bits_not_substituted_for_actual_Torch=True,
        native_public_refcount_not_fabricated_for_Torch=True,
        actual_negative_binding_changes_retained_for_qualification=True,
        complete_actual_property_warnings=property_warnings)


def compare_trajectory(actual_native, actual_reference, item, original_tensor_equal):
    need(actual_native["name"] == actual_reference["name"] == item["recipe"]["name"]
         and actual_native["recipe"] == actual_reference["recipe"] == item["recipe"]
         and actual_native["source"] == {"bytes": 11231517, "sha256": "a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"},
         "same complete retained literal fixture and exact a0eb native source")
    left, right = actual_native["observations"], actual_reference["observations"]
    expected = item["plan"]["complete_tensor_observation_templates"]
    need(len(left) == len(right) == len(expected) == 157, "all complete actual tensor observations")
    for native_row, reference_row, declared in zip(left, right, expected):
        need(native_row["template_label"] == reference_row["label"] == declared["label"]
             and native_row["source_observation_kind"] == reference_row["source_observation_kind"] == declared["kind"],
             "complete original observation identity including the actual duplicate-handle release")
        original_tensor_equal(native_row["comparison"], reference_row["tensor"])
        need(native_row["actual_retained_enabled"] == declared["expected_retained"]
             and native_row["comparison"]["retains_grad"] is reference_row["tensor"]["retains_grad"]
             and reference_row["tensor"]["retains_grad"] is bool(declared["expected_retained"]),
             "actual retained flag in addition to every original14 comparison field")
    need(actual_native["forward_completed"] is True and actual_reference["forward_completed"] is True
         and [cycle["retain_graph"] for cycle in actual_native["cycles"]] == [1, 1, 0]
         and actual_reference["actual_backward_retain_graph"] == [True, True, False],
         "all actual three forwards and three retained/freeing backward rounds")
    need(len(actual_native["nonleaf_retention_default_queries"]) ==
         len(actual_reference["actual_nonleaf_retention_default"]) == 3
         and all(row["value"] == "0" and row["before"] == row["after"]
                 for row in actual_native["nonleaf_retention_default_queries"])
         and all(row["actual_retains_grad"] is False and row["actual_grad_is_none"] is True
                 for row in actual_reference["actual_nonleaf_retention_default"]),
         "all actual default disabled nonleaf flags")
    need(len(actual_native["nonleaf_retention_enable_records"]) ==
         len(actual_reference["actual_nonleaf_retention_enabled"]) == 3
         and all(row["first_value"] == row["repeated_value"] == "1"
                 and row["repeat_whole_Owner_unchanged"] is True
                 for row in actual_native["nonleaf_retention_enable_records"])
         and all(row["actual_retains_grad"] is True and row["setter_called"] is True
                 and row["repeated_setter_called"] is True
                 for row in actual_reference["actual_nonleaf_retention_enabled"]),
         "all real original93 setters and real Torch retain_grad calls including idempotence")
    phases = {row["label"]: row for row in actual_native["complete_frames"]}
    need([row["label"] for row in actual_reference["negative_events"]] ==
         ["wrong-seed-atomic-refusal", "after-freed-ordinary57"], "both actual semantic negative events")
    for event in actual_reference["negative_events"]:
        label = event["label"]
        need(event["actual_exception"]["type"] == "RuntimeError"
             and event["native_status_not_invented_for_Torch"] is True
             and phases[label]["expected_status"] == event["expected_native_status"]
             and phases[label]["complete_Owner_unchanged"] is True,
             "actual Torch exception and original native complete atomic refusal")
        # Native refusal preserves all six target bindings. Actual Torch
        # changes stay in the full report and fail this join.
        need(event["actual_all_target_bindings_unchanged"] is True,
             "actual Torch refused backward preserves the same six complete gradient bindings")
        if label == "wrong-seed-atomic-refusal":
            need(event["actual_all_target_gradients_none"] is True, "wrong seed publishes no gradient")
    need(actual_native["complete_final_empty_Owner"]["live_nodes"] == []
         and len(actual_native["public_reference_release_records"]) == 27
         and sum(row["stale_public_query_expected"] for row in actual_native["public_reference_release_records"]) == 26
         and actual_native["nonempty_public_frames"] == 349
         and actual_native["owner_observations"] == 406
         and actual_native["rollback_frames"] == 28,
         "all original public references, complete refusals and final Owner lifecycle")
    return dict(name=item["recipe"]["name"], compared_complete_tensors=len(left),
        original14_fields_and_history_and_device=True, actual_explicit_retained_flags=True,
        complete_original_negative_events=len(actual_reference["negative_events"]),
        native_Owner_atomicity_preserved=True, all_retained_gradient_binding_errors_preserved=True,
        current_native_full_PyTorch_qualification=False)
