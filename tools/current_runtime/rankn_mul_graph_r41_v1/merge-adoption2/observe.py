"""Independent shared multiplication graph observations.

This observer records actual metadata, full logical and storage bytes, and
gradient binding relations. No expected gradient version or layout is supplied.
"""
import struct
import traceback


def need(value, message):
    if not value:
        raise AssertionError(message)


def full_error(error):
    return {"type": type(error).__module__ + "." + type(error).__qualname__,
            "message": str(error), "repr": repr(error),
            "traceback": traceback.format_exception(type(error), error,
                                                     error.__traceback__)}


def physical_values(raw):
    data = bytes.fromhex(raw)
    need(len(data) == 48, "six complete physical binary64 inputs")
    return list(struct.unpack("<6d", data))


def observe_case(backend, case):
    b = backend
    keep, tensors, nodes = [], {}, {}

    def hold(value):
        keep.append(value)
        return value

    for spec in case["nodes"]:
        name = spec["name"]
        need(name not in nodes, "unique explicit graph node")
        if spec["kind"] == "leaf":
            tensor = b.tensor(physical_values(spec["physical_hex"]),
                              spec["shape"], True)
        else:
            need(spec["kind"] == "view" and spec["parent"] in nodes,
                 "ordered existing parent for every view")
            tensor = b.as_strided(nodes[spec["parent"]], spec["shape"],
                                  spec["strides"], spec["offset"])
        nodes[name] = hold(tensor)
        tensors[name] = tensor
        if spec["retain_before"]:
            b.retain_grad(tensor)
    left, right = nodes[case["left"]], nodes[case["right"]]
    output = hold(b.multiply(left, right))
    b.retain_grad(output)
    tensors["output"] = output
    sources = dict(nodes)
    sources["output"] = output
    seeds = []
    for i, spec in enumerate(case["seeds"]):
        parent = hold(b.tensor(physical_values(spec["physical_hex"]),
                              spec["root_shape"], False))
        seed = parent if spec["identity"] else hold(b.as_strided(
            parent, spec["shape"], spec["strides"], spec["offset"]))
        seeds.append(seed)
        tensors["seed" + str(i)] = seed
        tensors["seed" + str(i) + "_root"] = parent
    need(len(seeds) == 2, "two independently specified seeds")
    forward = {n: b.describe(t) for n, t in tensors.items()}
    details = {"forward": {n: b.snapshot(t) for n, t in tensors.items()},
               "backwards": [], "errors": []}
    observation = {"topology": case["topology"],
                   "input_relations": {
                       "same_object": left is right,
                       "same_storage": b.storage_key(left) == b.storage_key(right)},
                   "forward": forward, "initial_gradients": {
                       n: b.describe(b.grad(t)) for n, t in sources.items()},
                   "backwards": [], "errors": []}
    need(all(x is None for x in observation["initial_gradients"].values()),
         "fresh graph has no gradients")
    held, previous = [], {}

    def capture(label, static_before):
        nonlocal previous
        current = {n: hold(b.grad(t)) for n, t in sources.items()}
        snapshots = {n: b.snapshot(t) for n, t in current.items()}
        value = {
            "gradients": {n: b.describe(t) for n, t in current.items()},
            "binding_relations": {
                n: {"present": t is not None,
                    "previous_present": previous.get(n) is not None,
                    "same_object_as_previous": t is not None and t is previous.get(n),
                    "same_storage_as_previous": t is not None and previous.get(n) is not None
                       and b.storage_key(t) == b.storage_key(previous[n]),
                    "repeat_getter_same_object": b.grad(sources[n]) is t}
                for n, t in current.items()},
            "gradient_relations": [
                {"left": a, "right": c,
                 "same_object": current[a] is not None and current[a] is current[c],
                 "same_storage": current[a] is not None and current[c] is not None
                    and b.storage_key(current[a]) == b.storage_key(current[c])}
                for i, a in enumerate(current) for c in list(current)[i + 1:]],
            "held_gradients": [
                {"origin": origin, "unchanged": b.snapshot(t) == old,
                 "current": b.describe(t)}
                for origin, t, old in held],
            "non_gradient_tensors_unchanged": {
                n: b.describe(t) == static_before[n] for n, t in tensors.items()}}
        raw = {"current_gradients": snapshots,
               "held_gradients": [{"origin": origin, "snapshot": b.snapshot(t)}
                                  for origin, t, _ in held]}
        for n, t in current.items():
            if t is not None:
                held.append((label + ":" + n, t, snapshots[n]))
        previous = current
        return value, raw

    scenario = case["scenario"]
    successful = 1 if scenario == "saved_version_warm" else (
        0 if scenario == "saved_version_cold" else 2)
    for i in range(successful):
        retain = i == 0
        b.backward(output, seeds[i], retain)
        row, raw = capture("backward" + str(i + 1), forward)
        row.update(ordinal=i + 1, retain_graph=retain, seed=b.describe(seeds[i]))
        observation["backwards"].append(row)
        details["backwards"].append(raw)
    if scenario.startswith("saved_version_"):
        target = nodes[case["mutation_target"]]
        details["before_mutation"] = {n: b.snapshot(t) for n, t in tensors.items()}
        b.no_grad_fill(target, float.fromhex(case["mutation_hex"]))
        observation["after_mutation"] = {n: b.describe(t) for n, t in tensors.items()}
        details["after_mutation"] = {n: b.snapshot(t) for n, t in tensors.items()}
    if scenario == "freed_graph_reset_grad_none":
        details["before_grad_clear"] = b.snapshot(b.grad(output))
        b.clear_grad(output)
        observation["after_grad_clear"] = {
            n: b.describe(b.grad(t)) for n, t in sources.items()}
    if scenario != "success":
        static = {n: b.describe(t) for n, t in tensors.items()}
        for attempt in range(2):
            error = None
            try:
                b.backward(output, seeds[attempt], True)
            except BaseException as caught:
                error = full_error(caught)
            row, raw = capture("error" + str(attempt + 1), static)
            row.update(attempt=attempt + 1, raised=error is not None,
                       retain_graph=True, seed=b.describe(seeds[attempt]))
            observation["errors"].append(row)
            details["errors"].append({"error": error, **raw})
            need(error is not None, "both original requested error attempts raise")
    need(len(observation["backwards"]) == successful
         and len(observation["errors"]) == (0 if scenario == "success" else 2),
         "complete requested success and repeated error observations")
    return observation, details
