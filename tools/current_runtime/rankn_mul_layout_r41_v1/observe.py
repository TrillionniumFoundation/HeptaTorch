"""Shared observations for dense, permuted, and mixed-layout multiplication.

No output or gradient stride is prescribed here.  The actual Torch execution
provides the reference; self multiplication and distinct operands stay separate.
"""
import struct
import traceback


def need(value, message):
    if not value:
        raise AssertionError(message)


def values(hex_bytes):
    raw = bytes.fromhex(hex_bytes)
    need(len(raw) == 48, "six complete binary64 physical values")
    return list(struct.unpack("<6d", raw))


def full_error(error):
    return {"type": type(error).__module__ + "." + type(error).__qualname__,
            "message": str(error), "repr": repr(error),
            "traceback": traceback.format_exception(type(error), error,
                                                     error.__traceback__)}


def observe_case(backend, case):
    b = backend
    keep = []

    def hold(value):
        keep.append(value)
        return value

    def make(specification, tracked):
        root = hold(b.tensor(values(specification["physical_hex"]),
                             specification["root_shape"], tracked))
        tensor = root if specification["identity"] else hold(b.as_strided(
            root, specification["shape"], specification["strides"],
            specification["offset"]))
        return root, tensor

    left_root, left = make(case["left"], True)
    if case["right_source"] == "same_object":
        right_root, right = left_root, left
    elif case["right_source"] == "same_leaf_new_view":
        right_root = left_root
        spec = case["right"]
        need(not spec["identity"], "distinct alias construction is a view")
        right = hold(b.as_strided(right_root, spec["shape"],
                                  spec["strides"], spec["offset"]))
    else:
        need(case["right_source"] == "separate_leaf", "known input relation")
        right_root, right = make(case["right"], True)

    unique_inputs = [left] if left is right else [left, right]
    for tensor in unique_inputs:
        b.retain_grad(tensor)
    output = hold(b.multiply(left, right))
    b.retain_grad(output)
    seeds = [make(spec, False)[1] for spec in case["seeds"]]
    need(len(seeds) == 2, "two separately frozen seed layouts")

    tensors = {"left": left, "right": right, "left_root": left_root,
               "right_root": right_root, "output": output,
               "seed_contiguous": seeds[0], "seed_permuted": seeds[1]}
    forward = {name: b.describe(tensor) for name, tensor in tensors.items()}
    raw_forward = {name: b.snapshot(tensor) for name, tensor in tensors.items()}
    grad_sources = {name: tensors[name] for name in
                    ("left", "right", "left_root", "right_root", "output")}
    need(all(b.grad(tensor) is None for tensor in grad_sources.values()),
         "fresh gradient bindings")
    observation = {
        "input_relation": {
            "left_is_right": left is right,
            "left_root_is_right_root": left_root is right_root,
            "left_storage_is_right_storage": b.storage_key(left) == b.storage_key(right),
            "output_storage_is_left_storage": b.storage_key(output) == b.storage_key(left),
            "output_storage_is_right_storage": b.storage_key(output) == b.storage_key(right)},
        "forward": forward, "backwards": []}
    details = {"forward": raw_forward, "backwards": []}
    previous = {}
    held = []
    for index, seed in enumerate(seeds):
        b.backward(output, seed, index == 0)
        current = {name: hold(b.grad(tensor)) for name, tensor in grad_sources.items()}
        need(all(tensor is not None for tensor in current.values()),
             "successful backward publishes all requested gradient bindings")
        snapshots = {name: b.snapshot(tensor) for name, tensor in current.items()}
        held_after = [{"origin": origin, "unchanged": b.snapshot(tensor) == old,
                       "current": b.describe(tensor)}
                      for origin, tensor, old in held]
        stage = {
            "ordinal": index + 1,
            "seed": b.describe(seed),
            "retain_graph": index == 0,
            "gradients": {name: b.describe(tensor) for name, tensor in current.items()},
            "binding_relations": {
                name: {"had_previous": name in previous,
                       "same_object_as_previous": name in previous and tensor is previous[name],
                       "same_storage_as_previous": name in previous and
                           b.storage_key(tensor) == b.storage_key(previous[name])}
                for name, tensor in current.items()},
            "held_gradients_after": held_after,
            "forward_and_seed_values_and_metadata_unchanged":
                {name: b.describe(tensor) == forward[name] for name, tensor in tensors.items()}}
        observation["backwards"].append(stage)
        details["backwards"].append({"ordinal": index + 1,
                                      "current_gradients": snapshots,
                                      "held_after": [{"origin": origin,
                                                      "snapshot": b.snapshot(tensor)}
                                                     for origin, tensor, _ in held]})
        for name, tensor in current.items():
            held.append((str(index + 1) + ":" + name, tensor, snapshots[name]))
        previous = current
    observation["all_forward_and_seed_observations_unchanged"] = all(
        all(stage["forward_and_seed_values_and_metadata_unchanged"].values())
        for stage in observation["backwards"])
    return observation, details
