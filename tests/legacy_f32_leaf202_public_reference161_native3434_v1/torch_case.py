"""Pinned-Torch trajectory for original122 plus39 canonical91/owned141 operations.

The caller owns original before-import/reference custody, fixed Torch2.15
CPU/AVX2 wheel, all original11 checks and whole input snapshots. The tensor
callback is the unchanged original13 observer, verified by source/CodeType.
No runtime or error status is synthesized.
"""
import warnings

CURRENT_PUBLICATION_LIFECYCLE = None


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def trajectory(torch, item, tensor):
    global CURRENT_PUBLICATION_LIFECYCLE
    publication_lifecycle = dict(status="NOT_ENTERED_ACTUAL_REFERENCE_EXTENSION", steps=[], qualification="HOLD")
    CURRENT_PUBLICATION_LIFECYCLE = publication_lifecycle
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
            public_reference_trajectory(torch, item, tensors, held, capture, make, tensor, publication_lifecycle)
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
    return dict(schema="heptatorch.legacy202-public-reference161.actual-reference-trajectory.v1",
                name=recipe["name"], recipe=recipe, observations=observations,
                negative_events=negative_events, forward_completed=completed,
                actual_nonleaf_retention_default=retention_default,
                publication_lifecycle=publication_lifecycle,
                actual_Torch_tensor_operations_executed=True,
                HIA_executed=False, native_executed=False, public_qualification="HOLD",
                no_Torch_error_codes_fabricated=True,
                source_model_or_reference_bits_not_substituted_for_actual_Torch=True)


def public_reference_trajectory(torch, item, tensors, held, capture, make, tensor, report):
    """Actual fixed-Torch operations; HIA ownership counters stay native-only."""
    plan = item["publication_plan"]
    need(len(plan["events"]) == 39 and tensors["b"].grad is held["b"],
         "the normally computed original b.grad is the existing Python canonical object")
    gradient = held["b"]
    roles = dict(leaf=tensors["b"], gradient=gradient, original=gradient)
    owned, requests, wire_only = {}, [], []
    report.update(status="EXECUTING_ACTUAL_PINNED_TORCH_EXTENSION", steps=[], actual_engine_requests=requests,
                  native_wire_only_events=wire_only, Python_reference_count_interpreted_as_HIA_raw200=False)

    def read(value):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            fields = tensor(torch, value)
        return dict(complete_tensor=fields,
                    warnings=[dict(type=type(row.message).__name__, message=str(row.message)) for row in caught])

    first = read(gradient)
    exact_fields = ("dtype", "device", "element_size", "shape", "strides", "numel", "storage_bytes",
                    "storage_offset_elements", "version", "requires_grad", "is_leaf", "is_view",
                    "logical_bytes", "logical_bytes_hex", "storage_bytes_hex", "grad_fn",
                    "tensor_identity", "storage_identity", "base_tensor_identity")
    need(first["complete_tensor"]["logical_bytes_hex"] == plan["expected_gradient"]["logical_hex"]
         and first["complete_tensor"]["shape"] == [3, 2]
         and first["complete_tensor"]["requires_grad"] is False, "entire actual original gradient reference")

    def same_gradient():
        need(tensors["b"].grad is gradient, "all extension operations preserve the original actual leaf binding")
        now = read(gradient)
        need(all(now["complete_tensor"][key] == first["complete_tensor"][key] for key in exact_fields),
             "all original Tensor metadata, TensorImpl, Storage, Version and physical gradient bytes unchanged")
        return now

    def saved():
        edge = roles["edge"]
        need(edge.grad_fn is not None and type(edge.grad_fn).__name__ == "SoftmaxBackward0",
             "the actual pinned canonical Softmax autograd edge")
        value = edge.grad_fn._saved_result
        result = read(value)
        need(result["complete_tensor"]["logical_bytes_hex"] == plan["expected_softmax"]["logical_hex"]
             and result["complete_tensor"]["shape"] == [3, 2], "all actual Saved result bytes and geometry")
        return result

    saved_before = None
    canonical_open = True
    for event in plan["events"]:
        need(event["ordinal"] == len(report["steps"]), "complete39 declared protocol events in the same order")
        before = same_gradient()
        kind, evidence = event["kind"], {}
        if kind == "canonical_duplicate":
            value = tensors["b"].grad
            need(value is gradient, "actual repeated grad getter returns the same preserved Python object")
            roles[event["bind_result"]] = value
            evidence = dict(actual_repeated_getter_same_Python_object=True, actual_tensor=read(value),
                            HIA_public_reference_count_not_inferred=True)
        elif kind == "drop_bound":
            if "consume_owned_reference" in event:
                name = event["consume_owned_reference"]
                need(name in owned and owned[name] is roles[name], "one actual returned Tensor occurrence")
                del owned[name]
            else:
                need(canonical_open, "declared native canonical root closes once before republication")
                canonical_open = False
            evidence = dict(native_public_drop_has_no_Torch_wire_token_operation=True,
                            leaf_private_binding_preserved=True,
                            Python_host_roles_are_not_HIA_reference_counts=True)
        elif kind == "closed_refusal":
            row = dict(label=event["label"], native_expected_status=1,
                       native_wire_protocol_refusal_not_translated_to_Torch=True,
                       Torch_exception_not_synthesized=True)
            wire_only.append(row)
            evidence = row
        elif kind == "republish":
            need(not canonical_open and tensors["b"].grad is gradient,
                 "the real gradient survives native-only canonical closure")
            roles["gradient"] = tensors["b"].grad
            canonical_open = True
            evidence = dict(actual_getter_same_TensorImpl=read(roles["gradient"])["complete_tensor"]["tensor_identity"]
                            == first["complete_tensor"]["tensor_identity"],
                            native_generation_change_has_no_Torch_token_counter=True)
        elif kind == "constructor":
            roles[event["bind_result"]] = make(plan["constructor"])
            captured = capture(roles[event["bind_result"]], event["label"],
                               dict(shape=[3, 2], logical_hex="00000000" * 6))
            evidence = dict(actual_tensor=captured)
        elif kind == "enable":
            roles["edge_input"].requires_grad_(True)
            captured = capture(roles["edge_input"], event["label"],
                               dict(shape=[3, 2], logical_hex="00000000" * 6))
            need(captured["requires_grad"] is True and captured["is_leaf"] is True,
                 "actual normal constructor input is explicitly enabled")
            evidence = dict(actual_tensor=captured)
        elif kind == "softmax":
            roles[event["bind_result"]] = torch.softmax(roles["edge_input"], dim=1)
            captured = capture(roles[event["bind_result"]], event["label"], plan["expected_softmax"])
            need(captured["requires_grad"] is True and captured["is_leaf"] is False,
                 "actual forward Softmax has its own canonical autograd edge")
            saved_before = saved()
            evidence = dict(actual_tensor=captured, complete_actual_Saved_result=saved_before)
        elif kind in ("query", "read"):
            value = roles[event["tensor_role"]]
            expected = plan["expected_gradient"] if event["capture_kind"] == "gradient" else plan["expected_softmax"]
            captured = capture(value, event["label"], expected)
            if event["capture_kind"] == "gradient":
                need(all(captured[key] == first["complete_tensor"][key] for key in exact_fields),
                     "every acquired/canonical alias retains the entire actual original gradient")
            evidence = dict(actual_tensor=captured, native_query_and_read_are_observer_operations=True)
        elif kind == "owned_acquire":
            edge = roles["edge"]
            actual_before = saved()
            need(saved_before is not None, "actual Saved witness precedes the Engine request")
            outputs = torch.autograd.grad(edge, (edge,), grad_outputs=gradient,
                                          retain_graph=False, create_graph=False, allow_unused=False)
            need(type(outputs) is tuple and len(outputs) == 1, "one actual same-edge Engine result")
            value = outputs[0]
            current = read(value)
            need(all(current["complete_tensor"][key] == first["complete_tensor"][key] for key in exact_fields),
                 "actual same-edge gradient is the unchanged seed TensorImpl and complete Storage")
            actual_after = saved()
            saved_fields = tuple(key for key in exact_fields if key not in ("tensor_identity", "base_tensor_identity"))
            need(all(actual_before["complete_tensor"][key] == actual_after["complete_tensor"][key]
                     == saved_before["complete_tensor"][key] for key in saved_fields),
                 "same-edge Engine capture leaves the full actual Saved result accessible and unchanged")
            need(event["bind_result"] not in owned, "one new actual returned Tensor occurrence")
            roles[event["bind_result"]] = value
            owned[event["bind_result"]] = value
            evidence = dict(label=event["label"], actual_api="torch.autograd.grad",
                            retain_graph=False, create_graph=False, allow_unused=False,
                            actual_outputs=1, actual_same_Python_object=value is gradient,
                            complete_actual_result=current,
                            complete_actual_Saved_result_before=actual_before,
                            complete_actual_Saved_result_after=actual_after,
                            native_payload_reference_count_not_inferred_from_Python=True)
            requests.append(evidence)
        elif kind == "cleanup_extra":
            role = event["tensor_role"]
            need(role in roles, "one actual extra Tensor host role to release")
            del roles[role]
            evidence = dict(actual_python_role_deleted=role,
                            native_Owner_reclamation_checked_only_from_complete_native_evidence=True)
        elif kind == "audit":
            evidence = dict(native_complete_Owner_audit_not_simulated_in_Torch=True)
        else:
            raise AssertionError("unknown ordinary publication event")
        after = same_gradient()
        report["steps"].append(dict(ordinal=event["ordinal"], label=event["label"], kind=kind,
                                    complete_gradient_before=before, complete_gradient_after=after, evidence=evidence))
    need(len(report["steps"]) == 39 and len(requests) == 2 and len(wire_only) == 5
         and not owned and canonical_open and tensors["b"].grad is held["b"],
         "all39 events, two real Engine requests and five explicitly native-only closed-token boundaries")
    report.update(status="PASS_ACTUAL_PINNED_TORCH_CANONICAL91_OWNED141_EXTENSION",
                  declared_protocol_getter_events=4, actual_same_edge_autograd_grad_calls=2,
                  actual_native_count_or_slot_changes_synthesized=False, final_original_Torch_lifecycle_still_required=True)
    return report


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
    native_lifecycle, reference_lifecycle = actual_native["publication_lifecycle"], actual_reference["publication_lifecycle"]
    extension = item["publication_plan"]
    need(native_lifecycle["status"] == "PASS_COMPLETE_NORMAL_CANONICAL91_OWNED141_NATIVE_EXTENSION"
         and reference_lifecycle["status"] == "PASS_ACTUAL_PINNED_TORCH_CANONICAL91_OWNED141_EXTENSION"
         and native_lifecycle["owned_payload_references_acquired"] == native_lifecycle["owned_payload_references_released"] == 2
         and len(native_lifecycle["republications"]) == 2 and len(native_lifecycle["captures"]) == 21,
         "all actual canonical/owned reference transitions and complete captures")
    expected_extra_labels = [event["label"] for event in extension["events"]]
    need([row["label"] for row in native_lifecycle["steps"]] == expected_extra_labels
         == [row["label"] for row in reference_lifecycle["steps"]],
         "all39 complete native and actual reference protocol declarations in order")
    closed = [event["label"] for event in extension["events"] if event["kind"] == "closed_refusal"]
    need(len(closed) == 5 and [row["label"] for row in reference_lifecycle["native_wire_only_events"]] == closed
         and all(phases[label]["expected_status"] == 1 and phases[label]["complete_Owner_unchanged"] for label in closed),
         "all five actual closed202 refusals preserve complete native Owner and are not fabricated Torch exceptions")
    acquired = [event["label"] for event in extension["events"] if event["kind"] == "owned_acquire"]
    need(len(acquired) == 2
         and [row["label"] for row in reference_lifecycle["actual_engine_requests"]] == acquired
         and all(row["actual_api"] == "torch.autograd.grad" and row["actual_outputs"] == 1
                 and row["retain_graph"] is False and row["create_graph"] is False
                 and row["allow_unused"] is False for row in reference_lifecycle["actual_engine_requests"]),
         "two complete real pinned Engine requests for the same canonical edge")
    need(reference_lifecycle["Python_reference_count_interpreted_as_HIA_raw200"] is False
         and reference_lifecycle["actual_native_count_or_slot_changes_synthesized"] is False,
         "Python identity and native owned-reference counters remain independent evidence")
    need(actual_native["complete_final_empty_Owner"]["live_nodes"] == [],
         "original final full Owner lifecycle closure")
    return dict(name=item["recipe"]["name"], compared_complete_tensors=len(left),
                original14_fields_and_history_and_device=True,
                complete_original_negative_events=len(actual_reference["negative_events"]),
                native_Owner_atomicity_preserved=True, current_native_full_PyTorch_qualification=False)
