"""Actual pinned-Torch counterpart of the fixed normal99 cat/stack lifecycle.

Only actual Tensor operations and observations are recorded. Public wire
queries, Owner audits and native release statuses are not invented for Torch.
The caller supplies the unchanged original complete tensor() observer and
before-import/whole-wheel custody.
"""
import struct
import warnings

SOURCE = dict(bytes=11274792, sha256="28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718")


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def role(word):
    need(type(word) is str and word.startswith("$" + "{") and word.endswith("}"), "whole symbolic public role")
    return word[2:-1]


def trajectory(torch, item, tensor):
    recipe, full = item["recipe"], item["complete_public_plan"]
    need(recipe["source"] == full["source"] == SOURCE and len(full["events"]) == 99,
         "the one complete normal99 current3434 fixture")
    tensors, observations, numerical, native_only = {}, [], [], []
    held_initial, query_roles = {}, {}
    acquired, released = [], []

    def capture(value, label, expected):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            observed = tensor(torch, value)
        need(observed["dtype"] == "torch.float32" and observed["device"] == "cpu"
             and observed["shape"] == expected["shape"]
             and observed["requires_grad"] == bool(expected["requires_grad"])
             and observed["logical_bytes_hex"] == expected["logical_hex"],
             "complete independent F32 shape/role/logical bits also equal actual pinned Torch: " + label)
        observations.append(dict(label=label, tensor=observed,
                                 warnings=[dict(type=type(w.message).__name__, message=str(w.message)) for w in caught]))
        return observed

    for event in full["events"]:
        words, label = event["words"], event["label"]
        opcode = int(words[0])
        if opcode == 1:
            expected = event["expected_tensor"]
            shape, logical = expected["shape"], bytes.fromhex(event["payload"]["hex"])
            need(event["payload"]["kind"] == "literal-f32" and logical.hex() == expected["logical_hex"],
                 "entire original literal constructor bytes")
            backing = torch.frombuffer(bytearray(logical), dtype=torch.float32).clone()
            strides, stride = [], 1
            for size in reversed(shape):
                strides.insert(0, stride)
                stride *= size
            value = backing.as_strided(shape, strides, 0).detach()
            value.requires_grad_(bool(expected["requires_grad"]))
            tensors[event["bind_result"]] = value
            acquired.append(event["bind_result"])
            numerical.append(dict(label=label, operation="owning-contiguous-literal-F32",
                                  actual_shape=list(value.shape), actual_requires_grad=value.requires_grad))
            del value, backing
        elif opcode in (34, 35):
            parents = event["payload"]["roles"]
            need(parents == ["a", "b", "a"] and event["payload"]["count"] == 3 and words[1] == "0",
                 "all three original ordered parent occurrences and axis")
            if opcode == 34:
                tensors[event["bind_result"]] = torch.cat([tensors[name] for name in parents], dim=0)
                name = "cat"
            else:
                tensors[event["bind_result"]] = torch.stack([tensors[name] for name in parents], dim=0)
                name = "stack"
            value = tensors[event["bind_result"]]
            need(value.requires_grad and not value.is_leaf and value.retains_grad is False,
                 "actual owning nonleaf join and default disabled nonleaf retention")
            acquired.append(event["bind_result"])
            numerical.append(dict(label=label, operation=name, actual_parent_roles=parents, axis=0,
                                  actual_nonleaf_retains_grad=value.retains_grad))
            del value
        elif opcode == 57:
            root, seed = role(words[1]), role(words[2])
            need(words[3] == "0" and event.get("ordinary_original57") is True,
                 "ordinary separate-root backward with original retain=false")
            need(all(tensors[name].grad is None for name in ("a", "b")),
                 "no hidden first binding or uncleared previous leaf gradient")
            tensors[root].backward(tensors[seed], retain_graph=False)
            need(all(tensors[name].grad is not None for name in ("a", "b")),
                 "both actual required leaf gradients exist after pinned Torch backward")
            numerical.append(dict(label=label, operation="backward", root=root, seed=seed,
                                  retain_graph=False, both_actual_leaf_gradients_present=True))
        elif opcode == 91:
            parent = role(words[1])
            need(parent == event["private_binding_owner"] and tensors[parent].grad is not None,
                 "get the actual already-bound leaf gradient")
            tensors[event["bind_result"]] = tensors[parent].grad
            acquired.append(event["bind_result"])
            numerical.append(dict(label=label, operation="hold-actual-leaf-grad", owner=parent,
                                  held_role=event["bind_result"]))
        elif opcode == 92:
            parent = role(words[1])
            need(tensors[parent].grad is not None and event["gradient_binding_after"] == "absent",
                 "clear only the actual existing leaf binding")
            tensors[parent].grad = None
            need(tensors[parent].grad is None, "actual leaf binding cleared while held references remain")
            numerical.append(dict(label=label, operation="clear-leaf-grad-binding", owner=parent))
        elif opcode in (147, 202) and words[2] in ("2", "3"):
            name = role(words[3])
            key = label.rsplit(":", 1)[0]
            need(name in tensors, "the queried original role has an actual live reference Tensor")
            if words[2] == "2":
                need(key not in query_roles, "one original query before each paired observation")
                query_roles[key] = (event["index"], name)
                native_only.append(dict(label=label, operation="native-public-query",
                                        no_Torch_wire_status_synthesized=True))
            else:
                need(query_roles.pop(key) == (event["index"] - 1, name), "all ordered original query/read observation pairs")
                observed = capture(tensors[name], key, event["expected_tensor"])
                if name.startswith(("cat_grad_", "stack_grad_")):
                    if name in held_initial:
                        need(observed == held_initial[name],
                             "all actual held Tensor/storage/Version bytes and identities unchanged after clear/other backward/release")
                    else:
                        held_initial[name] = observed
                native_only.append(dict(label=label, operation="complete-actual-Tensor-observation",
                                        no_Torch_wire_status_synthesized=True))
        elif event.get("released_role"):
            name = event["released_role"]
            need(name in tensors and name not in released and
                 ((opcode == 147 and words[2] == "5") or (opcode == 202 and words[2] == "4")),
                 "all ten original public releases select the exact original action")
            del tensors[name]
            released.append(name)
            native_only.append(dict(label=label, operation="drop-held-Python-reference",
                                    no_Torch_wire_status_synthesized=True, no_Torch_memory_reclamation_inferred=True))
        elif opcode == 53:
            native_only.append(dict(label=label, operation="native-complete-Owner-audit",
                                    no_Torch_Owner_or_status_synthesized=True))
        else:
            raise AssertionError("undeclared ordinary99 reference event: " + label)
    need(not tensors and not query_roles and len(acquired) == len(set(acquired)) == len(released) == 10
         and set(acquired) == set(released), "every held reference acquired and released exactly once")
    need([row["label"] for row in observations] == item["plan"]["complete_tensor_observation_labels"]
         and len(observations) == 32
         and len(numerical) == 16 and len(native_only) == 83,
         "all99 event roles and all32 whole actual tensor observations")
    return dict(schema="heptatorch.legacy202-catstack99.actual-reference-trajectory.v1",
                name=recipe["name"], recipe=recipe, observations=observations, negative_events=[],
                complete_actual_numerical_events=numerical, complete_native_only_semantic_events=native_only,
                all_acquired_reference_roles=acquired, all_released_reference_roles=released,
                actual_Torch_tensor_operations_executed=True,
                HIA_executed=False, native_executed=False, public_qualification="HOLD",
                no_Torch_error_codes_fabricated=True, no_Torch_Owner_liveness_inferred=True,
                source_model_or_reference_bits_not_substituted_for_actual_Torch=True)


def compare_trajectory(actual_native, actual_reference, item, original_tensor_equal):
    """The original14-field comparator, full physical bytes, graph presence and CPU device are unchanged."""
    need(actual_native["name"] == actual_reference["name"] == item["recipe"]["name"]
         and actual_native["recipe"] == actual_reference["recipe"] == item["recipe"]
         and actual_native["source"] == SOURCE, "the same whole literal99 recipe and actual3434 native core")
    left, right = actual_native["observations"], actual_reference["observations"]
    labels = item["plan"]["complete_tensor_observation_labels"]
    need([row["label"] for row in left] == [row["label"] for row in right] == labels
         and len(left) == 32, "every original complete Tensor observation with no field or row filtering")
    for native_row, reference_row in zip(left, right):
        original_tensor_equal(native_row["comparison"], reference_row["tensor"])
    events = item["complete_public_plan"]["events"]
    need(len(actual_native["complete_frames"]) == len(events) == 99
         and actual_native["public_frames"] == actual_native["owner_observations"] == 100
         and actual_native["rollback_frames"] == 0 and actual_reference["negative_events"] == [],
         "all normal native events and actual reference without translated or fabricated failure statuses")
    for wanted, actual in zip(events, actual_native["complete_frames"]):
        need(actual["label"] == wanted["label"] and actual["event_index"] == wanted["index"]
             and actual["opcode"] == int(wanted["words"][0]) and actual["expected_status"] == 0,
             "every whole original event in its declared position")
        if wanted.get("whole_owner_unchanged"):
            need(actual["complete_Owner_unchanged"] is True, "complete native query/read/audit Owner equality")
    need(len(actual_native["complete_boundary_observations"]) == 9
         and actual_native["complete_final_empty_Owner"]["live_nodes"] == [],
         "all nine actual whole Owner boundaries and original final empty-owner predicate")
    return dict(name=item["recipe"]["name"], compared_complete_tensors=32,
                original14_fields_and_history_and_device=True, complete_original_negative_events=0,
                native_Owner_atomicity_preserved=True, all99_original_events_preserved=True,
                current_native_full_PyTorch_qualification=False)
