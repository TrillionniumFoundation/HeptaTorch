"""Fresh actual Torch observations for the complete forty literal rank-N fill cases."""


def need(value, message):
    if not value:
        raise ValueError(message)


def strides(shape):
    value = 1
    result = []
    for dimension in reversed(shape):
        result.append(value)
        value *= max(dimension, 1)
    return result[::-1]


def tensor(torch, spec):
    storage = torch.tensor(spec["values"], dtype=torch.float64, device="cpu")
    result = storage.as_strided(spec["shape"], spec.get("strides", strides(spec["shape"])),
                                spec.get("offset", 0)).detach()
    result.requires_grad_(bool(spec["requires"]))
    return result


def snapshot(torch, value):
    if value is None:
        return None
    raw = bytes(value.detach().reshape(-1).clone(memory_format=torch.contiguous_format).view(torch.uint8).tolist())
    return dict(dtype=4, element_size=value.element_size(), shape=list(value.shape), strides=list(value.stride()),
                numel=value.numel(), storage_offset=value.storage_offset(), storage_bytes=value.untyped_storage().nbytes(),
                version=value._version, requires_grad=bool(value.requires_grad), is_leaf=bool(value.is_leaf),
                is_view=bool(value._is_view()), retains_grad=bool(value.retains_grad),
                logical_hex=raw.hex(), storage_hex=bytes(value.untyped_storage()).hex())


def reference_case(torch, spec):
    a = tensor(torch, spec["a"])
    nodes = dict(a=a)
    result = dict(name=spec["name"], spec=spec, snapshots=dict(input_a=snapshot(torch, a)), fills=[], gradient_cycles=[],
                  backward_attempts=0, successful_backward_operations=0, saved_version_exceptions=0, freed_graph_exceptions=0)
    held = {}

    def gradients(stage):
        group = {}
        for name in ("a", "b"):
            if not spec[name]["requires"]:
                need(nodes[name].grad is None, "no gradient binding for a no-grad input")
                group[name] = None
                continue
            value = nodes[name].grad
            need(value is not None, "actual required leaf gradient exists")
            if name in held:
                need(value is held[name], "same held leaf gradient survives actual accumulation")
            held[name] = value
            group[name] = snapshot(torch, value)
        result["gradient_cycles"].append(dict(stage=stage, tensors=group))

    if spec["kind"] == "graph":
        b = tensor(torch, spec["b"])
        seed = tensor(torch, spec["seed"])
        nodes["b"] = b
        result["snapshots"]["input_b"] = snapshot(torch, b)
        result["snapshots"]["seed"] = snapshot(torch, seed)
        y = torch.matmul(a, b)
        nodes["y"] = y
        result["snapshots"]["output"] = snapshot(torch, y)
        need(list(y.shape) == spec["output_shape"] and y.requires_grad and not y.is_leaf,
             "exact literal high-rank output geometry and graph flags")
        if spec["first_backward"] != "none":
            result["backward_attempts"] += 1
            y.backward(seed, retain_graph=spec["first_backward"] == "retain")
            result["successful_backward_operations"] += 1
            gradients("before_fill")
        target = nodes[spec["target"]]
    else:
        need(spec["kind"] == "leaf", "complete literal population kinds")
        target = a
    before = snapshot(torch, target)
    result["snapshots"]["target_before"] = before
    for value in spec["fill_values"]:
        with torch.no_grad():
            target.fill_(value)
        after = snapshot(torch, target)
        need(after["version"] == before["version"] + 1, "one actual Version increment including zero numel")
        need(all(after[key] == before[key] for key in set(before) - {"version", "logical_hex", "storage_hex"}),
             "actual fill preserves every other public field")
        result["fills"].append(dict(value=value, status=0, snapshot=after))
        before = after
    if spec["kind"] == "graph":
        result["backward_attempts"] += 1
        expected = spec["expected_backward_status"]
        if expected == 0:
            y.backward(seed, retain_graph=False)
            result["successful_backward_operations"] += 1
            gradients("after_fill")
        else:
            message = "backward through the graph a second time" if expected == 7 else "modified by an inplace operation"
            try:
                y.backward(seed, retain_graph=False)
            except RuntimeError as error:
                need(message in str(error), "exact actual saved-state exception category")
                result["backward_exception"] = dict(type=type(error).__name__, message=str(error))
            else:
                raise ValueError("actual Torch unexpectedly accepted the declared saved-state boundary")
            result["freed_graph_exceptions" if expected == 7 else "saved_version_exceptions"] += 1
            if held:
                previous = result["gradient_cycles"][-1]["tensors"]
                gradients("after_refused_backward")
                need(result["gradient_cycles"][-1]["tensors"] == previous,
                     "every held gradient byte and field unchanged after the actual exception")
            else:
                need(a.grad is None and b.grad is None, "failed backward publishes no partial gradients")
        result["backward_status"] = expected
        result["snapshots"]["target_after_backward"] = snapshot(torch, target)
        need(result["snapshots"]["target_after_backward"] == before,
             "actual backward preserves target public geometry, flags, data and Version")
    result["status"] = "OBSERVED_COMPLETE_RANKN_FILL40_CASE"
    return result
