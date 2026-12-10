#!/usr/bin/env python3
"""Actual mixed graphs and their replayable native predicates; no runtime math substitute."""
import gc
import math
import struct


def labels(spec):
    return ["root", "input"] + (["weight_root", "weight"] if "weight" in spec else []) + [
        step["name"] for step in spec["graph"]["steps"]]


def native_command(ops, operation, inputs):
    if operation in ("add", "mul"):
        return (2, 1 if operation == "add" else 3, *inputs)
    row = ops[operation]
    return (3, row["wire"], *inputs, *row["arguments"])


def torch_operation(torch, operation, inputs, ops):
    if operation == "add":
        return inputs[0] + inputs[1]
    if operation == "mul":
        return inputs[0] * inputs[1]
    value = inputs[0]
    if operation == "prelu":
        return torch.nn.functional.prelu(value, inputs[1])
    if operation in ("glu_last", "glu_channel"):
        word = ops[operation]["arguments"][0]
        dim = word - (1 << 64) if word & (1 << 63) else word
        return torch.nn.functional.glu(value, dim=dim)
    if operation.startswith("nan_to_num"):
        words = ops[operation]["arguments"]
        parameters = {name: struct.unpack("<d", struct.pack("<Q", words[index]))[0]
                      for index, name in enumerate(("nan", "posinf", "neginf"))
                      if words[3] & (1 << index)}
        return torch.nan_to_num(value, **parameters)
    if operation == "leaky_relu":
        return torch.nn.functional.leaky_relu(value, negative_slope=0.125, inplace=False)
    if operation == "softplus":
        return torch.nn.functional.softplus(value, beta=0.5, threshold=1.0)
    return getattr(torch.nn.functional, operation)(value)


def _release_labels(spec):
    if spec["family"] != "release":
        return []
    mode = spec["release_mode"]
    result = []
    if mode in ("intermediates", "root-and-intermediates", "root-weights-intermediates"):
        result.extend(step["name"] for step in spec["graph"]["steps"]
                      if step["name"] != spec["graph"]["output"])
    if mode in ("root", "root-and-intermediates", "root-weights-intermediates"):
        result.append("root")
    if mode in ("weights", "root-weights-intermediates"):
        if "weight" not in spec:
            raise AssertionError("weight release requires declared differentiable weight")
        result.extend(("weight", "weight_root"))
    identity_group = {"root"}
    if spec["geometry"]["direct_leaf"]:
        identity_group.add("input")
    if spec.get("weight", {}).get("alias_input_root", False):
        identity_group.add("weight_root")
    if identity_group.intersection(result):
        result.extend(name for name in labels(spec) if name in identity_group)
    return list(dict.fromkeys(result))


def _mutation_label(spec, target):
    return {"root": "root", "input": "input", "weight_root": "weight_root", "weight": "weight",
            "middle": spec["graph"]["middle"], "output": spec["graph"]["output"]}[target]


def _torch_aliases(nodes, spec):
    names = ["root", "input"] + (["weight_root", "weight"] if "weight" in spec else [])
    return {left + "|" + right: dict(same_tensor=nodes[left] is nodes[right],
             shared_storage=int(nodes[left].untyped_storage()._cdata) ==
                            int(nodes[right].untyped_storage()._cdata))
            for i, left in enumerate(names) for right in names[i+1:]}


def _native_aliases(state, native, nodes, spec):
    names = ["root", "input"] + (["weight_root", "weight"] if "weight" in spec else [])
    wire, prod = state["ctx"]["wire"], state["ctx"]["prod"]
    metadata = {name: prod.meta(wire, native, nodes[name]) for name in names}
    result = {}
    for i, left in enumerate(names):
        for right in names[i+1:]:
            shared = metadata[left]["storage_id"] == metadata[right]["storage_id"]
            state["project"].need(
                (metadata[left]["version_id"] == metadata[right]["version_id"]) == shared,
                "these exact as_strided/root fixture aliases share both Storage and Version")
            result[left + "|" + right] = dict(same_tensor=nodes[left] == nodes[right],
                                              shared_storage=shared)
    return result


def _torch_build(torch, state, spec):
    strict, geom = state["strict"], spec["geometry"]
    root = strict.tensor(torch, bytes.fromhex(geom["root_hex"])).reshape(geom["root_shape"]).clone()
    root.requires_grad_(True)
    view = root if geom["direct_leaf"] else torch.as_strided(
        root, geom["shape"], geom["input_strides"], geom["input_offset"])
    nodes = dict(root=root, input=view)
    if "weight" in spec:
        weight_spec = spec["weight"]
        if weight_spec["alias_input_root"]:
            weight_root = root
        else:
            weight_root = strict.tensor(torch, bytes.fromhex(weight_spec["root_hex"])).reshape(
                weight_spec["root_shape"]).clone()
            weight_root.requires_grad_(True)
        weight = torch.as_strided(weight_root, weight_spec["shape"],
                                  weight_spec["strides"], weight_spec["offset"])
        nodes.update(weight_root=weight_root, weight=weight)
        state["project"].need(weight_root.is_leaf and weight.requires_grad,
                               "both declared weight parent roles are differentiable")
    seed_root = strict.tensor(torch, bytes.fromhex(geom["seed_root_hex"]))
    seed = torch.as_strided(seed_root, geom["seed_shape"], geom["seed_strides"], geom["seed_offset"])
    nodes.update(seed_root=seed_root, seed=seed)
    for step in spec["graph"]["steps"]:
        nodes[step["name"]] = torch_operation(
            torch, step["operation"], [nodes[name] for name in step["inputs"]],
            state["cases_module"].OPS)
        state["project"].need(list(nodes[step["name"]].shape) == geom["all_node_shapes"][step["name"]],
                               "actual output shape agrees with the complete frozen split graph")
    for name in labels(spec):
        nodes[name].retain_grad()
        state["project"].need(nodes[name].grad is None, "fresh actual reference gradient slot")
    state["project"].need(root.is_leaf and (not geom["direct_leaf"] or root is view),
                          "direct leaves and view roots retain their declared identity")
    state["project"].need(list(nodes[spec["graph"]["output"]].shape) == list(seed.shape),
                           "the actual output and declared noncontiguous seed have equal shape")
    return nodes


def _snapshots(strict, nodes, names):
    return {name: strict.snapshot(nodes[name]) for name in names}


def _observe_primary(torch, state, spec):
    strict, need = state["strict"], state["project"].need
    nodes = _torch_build(torch, state, spec)
    all_labels = labels(spec)
    result = dict(index=spec["index"], family=spec["family"],
        initial=_snapshots(strict, nodes, all_labels + ["seed_root", "seed"]),
        rounds=[], backward_refused=False, initial_aliases=_torch_aliases(nodes, spec))
    output_name = spec["graph"]["output"]
    hidden = None
    if spec["family"] == "mutation":
        target = spec["mutation_target"]
        if target == "hidden-tanh":
            need(spec["graph"]["steps"][0]["operation"] == "tanhshrink",
                 "hidden mutation targets the declared actual tanh result")
            hidden = nodes["n0"].grad_fn.next_functions[1][0]._saved_result
            destination = hidden
            result["hidden_before"] = strict.snapshot(hidden.detach())
        else:
            name = _mutation_label(spec, target)
            destination = nodes[name]
        with torch.no_grad():
            destination.add_(1.0)
        if hidden is not None:
            result["hidden_after"] = strict.snapshot(hidden.detach())
    result["post_action"] = _snapshots(strict, nodes, all_labels + ["seed_root", "seed"])
    dropped = _release_labels(spec)
    result["released_labels"] = dropped
    for name in dropped:
        nodes.pop(name)
    watch = [name for name in all_labels if name not in dropped]
    first_aliases = {}
    number = spec.get("backward_rounds", 1)
    for ordinal in range(number):
        try:
            nodes[output_name].backward(nodes["seed"], retain_graph=True)
        except RuntimeError as exc:
            need(spec["family"] == "mutation" and spec["expected_backward_refusal"],
                 "only a declared saved-version refusal may fail the actual reference")
            need("modified by an inplace operation" in str(exc),
                 "the actual reference error is a saved-version mismatch")
            result.update(backward_refused=True, error=str(exc))
            break
        need(not spec.get("expected_backward_refusal", False),
             "every declared saved-version mismatch refuses in the actual reference")
        gradients = {}
        aliases = {}
        for name in watch:
            gradient = nodes[name].grad
            need(gradient is not None, "every actual retained gradient is materialized: " + name)
            gradients[name] = strict.snapshot(gradient)
            if name not in first_aliases:
                first_aliases[name] = gradient
            first = first_aliases[name]
            aliases[name] = dict(snapshot=strict.snapshot(first),
                first_object_is_current=first is gradient,
                shares_storage=int(first.untyped_storage()._cdata) ==
                               int(gradient.untyped_storage()._cdata))
        result["rounds"].append(dict(round=ordinal + 1, gradients=gradients, first_aliases=aliases))
    if spec["family"] == "mutation":
        need(result["backward_refused"] == spec["expected_backward_refusal"],
             "complete frozen mutation allow/refuse decision")
    result["final_forward"] = _snapshots(strict, nodes, watch + ["seed_root", "seed"])
    for name in watch + ["seed_root", "seed"]:
        need(result["final_forward"][name] == result["post_action"][name],
             "actual reference backward leaves each live forward tensor unchanged")
    return result


def observe(torch, state, spec):
    result = _observe_primary(torch, state, spec)
    if result["backward_refused"]:
        gc.collect()
        recovery = dict(spec, family="recovery", backward_rounds=1)
        recovery.pop("expected_backward_refusal", None)
        result["recovery"] = _observe_primary(torch, state, recovery)
        state["project"].need(not result["recovery"]["backward_refused"],
                               "actual reference admits a fresh graph after refusal")
    return result


def _error(state, native, commands, status, label):
    before = native.owner()
    native.error(commands, status)
    state["project"].need(native.owner() == before, "complete physical Owner rollback: " + label)


def _check(state, native, handle, expected, name, counters, fresh_from=()):
    return state["check_result"](state, native, handle, expected, name, counters, fresh_from)


def _native_build(state, native, spec, expected, counters):
    ctx, strict, need = state["ctx"], state["strict"], state["project"].need
    wire, prod, memory, old = (ctx[key] for key in ("wire", "prod", "Memory", "old"))
    geom = spec["geometry"]
    source = bytes.fromhex(geom["root_hex"])
    root = prod.create(wire, native, 0, geom["root_shape"], source, 1)
    view = root if geom["direct_leaf"] else native.run([old.view_packet(
        wire, root, geom["shape"], geom["input_strides"], geom["input_offset"])])[0]["value"]
    if "weight" in spec:
        weight_spec = spec["weight"]
        weight_source = bytes.fromhex(weight_spec["root_hex"])
        weight_root = root if weight_spec["alias_input_root"] else prod.create(
            wire, native, 0, weight_spec["root_shape"], weight_source, 1)
        weight = native.run([old.view_packet(wire, weight_root, weight_spec["shape"],
                 weight_spec["strides"], weight_spec["offset"])])[0]["value"]
    seed_raw = bytes.fromhex(geom["seed_root_hex"])
    seed_root = prod.create(wire, native, 0, (len(seed_raw)//4,), seed_raw, 0)
    seed = native.run([old.view_packet(wire, seed_root, geom["seed_shape"],
            geom["seed_strides"], geom["seed_offset"])])[0]["value"]
    nodes = dict(root=root, input=view, seed_root=seed_root, seed=seed)
    if "weight" in spec:
        nodes.update(weight_root=weight_root, weight=weight)
    actual = {}
    base_names = ["root", "input"] + (["weight_root", "weight"] if "weight" in spec else [])
    for name in base_names + ["seed_root", "seed"]:
        actual[name] = _check(state, native, nodes[name], expected["initial"][name],
                              "initial-" + name, counters)
    need(prod.physical(native, memory, root, actual["root"]["metadata"])[0] == source
         and prod.physical(native, memory, seed_root, actual["seed_root"]["metadata"])[0] == seed_raw,
         "complete original root/seed storage bits including all gaps")
    if "weight" in spec:
        need(prod.physical(native, memory, nodes["weight_root"],
             actual["weight_root"]["metadata"])[0] == bytes.fromhex(spec["weight"]["root_hex"]),
             "complete differentiable weight root bits including every physical gap")
    for step in spec["graph"]["steps"]:
        inputs = [nodes[name] for name in step["inputs"]]
        handle = native.run([native_command(state["cases_module"].OPS,
                                             step["operation"], inputs)])[0]["value"]
        nodes[step["name"]] = handle
        fresh = tuple(prod.meta(wire, native, value) for value in inputs)
        row = _check(state, native, handle, expected["initial"][step["name"]],
                     "forward-" + step["name"], counters, fresh)
        operation = step["operation"]
        if operation in state["cases_module"].OPS:
            need(row["graph_operation"] == state["cases_module"].OPS[operation]["graph"],
                 "actual mixed activation graph selector: " + operation)
        else:
            need(row["graph_operation"] != 0, "actual differentiable binary merge node")
        actual[step["name"]] = row
    need(_native_aliases(state, native, nodes, spec) == expected["initial_aliases"],
         "every initial input/weight Tensor and Storage alias relation matches actual Torch")
    for name in labels(spec):
        need(native.run([(93, nodes[name])])[0]["value"] == 1, "retain each actual mixed graph node")
        need(native.run([(59, nodes[name])])[0]["value"] == 0, "fresh native retained-gradient slot")
    return nodes, actual


def _packet_rollback(state, native, nodes, spec, label, at_round):
    ctx, strict, need = state["ctx"], state["strict"], state["project"].need
    wire, prod = ctx["wire"], ctx["prod"]
    native.phase = label + "-stale-token-after-round-%d" % at_round
    stale = prod.create(wire, native, 0, (1,), struct.pack("<f", 1.0), 0)
    strict.release(native, stale)
    native.phase = label + "-packet-rollback-after-round-%d" % at_round
    commands = [native_command(state["cases_module"].OPS, step["operation"],
                [nodes[name] for name in step["inputs"]]) for step in spec["graph"]["steps"]]
    mode = spec["rollback_mode"]
    if mode in ("mutation-then-error", "nan-mask-after-mutation"):
        commands.insert(0, (95, nodes["root"], 0x3f800000))
    elif mode == "weight-mutation-then-error":
        need("weight" in nodes, "declared weight mutation has a real live parent")
        commands.insert(0, (95, nodes["weight"], 0x3f800000))
    else:
        need(mode == "allocations-then-error", "one exact frozen rollback mode")
    if mode == "nan-mask-after-mutation":
        commands.append((3, 65557, nodes["input"], 0, 0, 0, 8, 0))
        need(spec["rollback_status"] == 7, "the exact invalid NanToNum present mask refuses")
    else:
        commands.append((13, stale))
        need(spec["rollback_status"] == 1, "the exact released token refuses")
    _error(state, native, commands, spec["rollback_status"], mode)
    return dict(status=spec["rollback_status"], complete_Owner_rollback=True,
                mode=mode, at_backward_round=at_round,
                all_declared_graph_operations_precede_final_error=True)


def _execute_primary(state, native, spec, expected, counters):
    ctx, strict, need = state["ctx"], state["strict"], state["project"].need
    wire, prod, life, memory = (ctx[key] for key in ("wire", "prod", "life", "Memory"))
    label = "mixed-%04d-%s" % (spec["index"], spec["family"])
    native.phase = label + "-create"
    baseline = life.counts(native.owner(), memory)
    first_frame = native.frames + 1
    nodes, initial = _native_build(state, native, spec, expected, counters)
    alive = set(nodes.values())
    gradient_handles = []
    all_labels = labels(spec)
    output_name = spec["graph"]["output"]
    actual = dict(index=spec["index"], family=spec["family"], initial=initial,
                  rounds=[], backward_refused=False,
                  initial_aliases=_native_aliases(state, native, nodes, spec))
    hidden_handle = None
    if spec["family"] == "mutation":
        native.phase = label + "-declared-mutation"
        target = spec["mutation_target"]
        if target == "hidden-tanh":
            meta = prod.meta(wire, native, nodes["n0"])
            _, descriptor = prod.physical(native, memory, nodes["n0"], meta)
            need(descriptor[5] == 73 and descriptor[35] != 0
                 and descriptor[36] == descriptor[37] == 0,
                 "exact hidden tanh SavedTensor role in the mixed graph")
            hidden_handle = native.run([(56, descriptor[35])])[0]["value"]
            alive.add(hidden_handle)
            _check(state, native, hidden_handle, expected["hidden_before"], "hidden-tanh-before", counters)
            hidden_meta = prod.meta(wire, native, hidden_handle)
            for name in ("root", "input", "n0"):
                public = prod.meta(wire, native, nodes[name])
                need(hidden_meta["storage_id"] != public["storage_id"]
                     and hidden_meta["version_id"] != public["version_id"],
                     "hidden tanh retains independent Storage and Version")
            destination = hidden_handle
        else:
            name = _mutation_label(spec, target)
            destination = nodes[name]
        need(native.run([(95, destination, 0x3f800000)])[0]["value"] == destination,
             "declared public in-place mutation")
        if hidden_handle is not None:
            _check(state, native, hidden_handle, expected["hidden_after"], "hidden-tanh-after", counters)
    if spec["family"] == "rollback" and spec["rollback_at_backward_round"] == 0:
        actual["atomic_packet_refusal"] = _packet_rollback(state, native, nodes, spec, label, 0)
    actual["post_action"] = {}
    for name in all_labels + ["seed_root", "seed"]:
        actual["post_action"][name] = _check(
            state, native, nodes[name], expected["post_action"][name], "post-action-" + name, counters)
    dropped = _release_labels(spec)
    need(dropped == expected["released_labels"], "exact frozen public release plan")
    native.phase = label + "-release-before-backward"
    released_handles = {}
    identity_group = {"root"}
    if spec["geometry"]["direct_leaf"]:
        identity_group.add("input")
    if spec.get("weight", {}).get("alias_input_root", False):
        identity_group.add("weight_root")
    for name in dropped:
        handle = nodes[name]
        if handle in released_handles:
            previous = released_handles[handle]
            need(name in identity_group and previous in identity_group and handle not in alive,
                 "only declared same-Tensor aliases share an already released public handle")
            alias = expected["initial_aliases"].get(previous + "|" + name,
                    expected["initial_aliases"].get(name + "|" + previous))
            need(alias == {"same_tensor": True, "shared_storage": True},
                 "the actual reference confirms the duplicate label has one public Tensor identity")
        else:
            need(handle in alive, "a pre-backward release owns one live public handle")
            strict.release(native, handle)
            alive.remove(handle)
            released_handles[handle] = name
        _error(state, native, [(13, handle)], 1, "released-" + name)
    actual["unique_pre_backward_public_releases"] = len(released_handles)
    watch = [name for name in all_labels if name not in dropped]
    first_aliases = {}
    for ordinal in range(spec.get("backward_rounds", 1)):
        native.phase = label + "-backward-%d" % (ordinal + 1)
        if expected["backward_refused"]:
            need(spec["family"] == "mutation" and spec["expected_backward_refusal"],
                 "native refusal only for the actual declared saved mismatch")
            _error(state, native, [(29, nodes[output_name], nodes["seed"])], 6, "saved-version")
            actual["backward_refused"] = True
            break
        need(native.run([(29, nodes[output_name], nodes["seed"])])[0]["value"] == 1,
             "actual mixed seeded backward")
        expected_round = expected["rounds"][ordinal]
        round_result = dict(round=ordinal + 1, gradients={}, first_aliases={})
        for name in watch:
            handle = native.run([(91, nodes[name])])[0]["value"]
            need(handle != 0, "retained mixed gradient exists: " + name)
            need(native.run([(91, nodes[name])])[0]["value"] == handle,
                 "current live public gradient lookup remains idempotent")
            if handle not in alive:
                alive.add(handle)
                gradient_handles.append(handle)
            row = _check(state, native, handle, expected_round["gradients"][name],
                         "gradient-" + name, counters)
            if name not in first_aliases:
                first_aliases[name] = (handle, row["metadata"])
            old_handle, first_meta = first_aliases[name]
            alias_expected = expected_round["first_aliases"][name]
            alias_actual = _check(state, native, old_handle, alias_expected["snapshot"],
                                 "first-gradient-alias-" + name, counters)
            need((old_handle == handle) == alias_expected["first_object_is_current"],
                 "same or replaced public gradient Tensor identity: " + name)
            need((alias_actual["metadata"]["storage_id"] == row["metadata"]["storage_id"])
                 == alias_expected["shares_storage"],
                 "actual first/current gradient Storage alias relation: " + name)
            if alias_expected["first_object_is_current"]:
                need(row["metadata"]["storage_id"] == first_meta["storage_id"]
                     and row["metadata"]["version_id"] == first_meta["version_id"],
                     "in-place gradient accumulation preserves the actual Storage and Version handles")
            round_result["gradients"][name] = row
            round_result["first_aliases"][name] = alias_actual
        for root_name in ["root"] + (["weight_root"] if "weight" in spec else []):
            if root_name not in watch:
                continue
            root_gradient = native.run([(11, nodes[root_name])])[0]
            expected_root = expected_round["gradients"][root_name]
            need(root_gradient["value"] == expected_root["numel"],
                 "all physical root cotangents including gaps: " + root_name)
            state["compare"](root_gradient["payload"], bytes.fromhex(expected_root["logical_hex"]),
                             "mixed-" + root_name + "-gradient", counters)
            round_result[root_name + "_gradient_hex"] = root_gradient["payload"].hex()
        actual["rounds"].append(round_result)
        if spec["family"] == "rollback" and spec["rollback_at_backward_round"] == ordinal + 1:
            actual["atomic_packet_refusal"] = _packet_rollback(
                state, native, nodes, spec, label, ordinal + 1)
    need(actual["backward_refused"] == expected["backward_refused"],
         "actual native allow/refuse decision matches the frozen real reference")
    native.phase = label + "-forward-inputs-unchanged"
    for name in watch + ["seed_root", "seed"]:
        final_forward = _check(state, native, nodes[name], expected["final_forward"][name],
                               "unchanged-forward-" + name, counters)
        need(final_forward == actual["post_action"][name],
             "complete native forward Storage, Version and bits stay unchanged across backward")
    native.phase = label + "-release-all"
    release_order = list(reversed(gradient_handles))
    if hidden_handle is not None:
        release_order.append(hidden_handle)
    release_order.extend(nodes[step["name"]] for step in reversed(spec["graph"]["steps"]))
    release_order += [nodes[name] for name in ("weight", "weight_root") if name in nodes]
    release_order += [nodes["seed"], nodes["seed_root"], nodes["input"], nodes["root"]]
    stale_probe = gradient_handles[0] if gradient_handles else nodes[output_name]
    for handle in release_order:
        if handle in alive:
            strict.release(native, handle)
            alive.remove(handle)
    need(not alive, "all owned public handles released exactly once")
    _error(state, native, [(41, stale_probe)], 1, "duplicate-public-release")
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    actual.update(first_frame=first_frame, last_frame=native.frames, terminal_counts=terminal,
                  duplicate_release_refused=True, released_before_backward=dropped)
    return actual


def execute(state, native, spec, expected, counters):
    actual = _execute_primary(state, native, spec, expected, counters)
    if expected["backward_refused"]:
        recovery = dict(spec, family="recovery", backward_rounds=1)
        recovery.pop("expected_backward_refusal", None)
        native.phase = "mixed-%04d-fresh-graph-after-refusal" % spec["index"]
        actual["recovery"] = _execute_primary(state, native, recovery, expected["recovery"], counters)
        state["project"].need(not actual["recovery"]["backward_refused"],
                               "same native process successfully executes a fresh graph after refusal")
    return actual
