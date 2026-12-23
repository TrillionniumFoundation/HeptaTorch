"""Observe the exact two formerly refused self-multiply seed requests.

The original negative controller remains immutable. This independent positive
population measures both successful backward requests and the subsequent freed
graph error without computing a numerical or layout expectation.
"""
import struct
import traceback


def need(value, message):
    if not value:
        raise AssertionError(message)


def unpack(text):
    raw = bytes.fromhex(text)
    need(len(raw) % 8 == 0, "complete binary64 source bytes")
    return list(struct.unpack("<" + "d" * (len(raw) // 8), raw))


def full_error(error):
    return {"type": type(error).__module__ + "." + type(error).__qualname__,
            "message": str(error), "repr": repr(error),
            "traceback": traceback.format_exception(type(error), error,
                                                     error.__traceback__)}


def observe_case(b, case):
    base_spec, view_spec = case["base"], case["view"]
    base = b.tensor(unpack(base_spec["physical_hex"]), base_spec["shape"], True)
    view = b.as_strided(base, view_spec["shape"], view_spec["strides"],
                        view_spec["offset"])
    b.retain_grad(view)
    output = b.multiply(view, view)
    b.retain_grad(output)
    parent_spec, seed_spec = case["strided_seed_parent"], case["strided_seed"]
    seed_parent = b.tensor(unpack(parent_spec["physical_hex"]),
                           parent_spec["shape"], False)
    strided_seed = b.as_strided(seed_parent, seed_spec["shape"],
                                seed_spec["strides"], seed_spec["offset"])
    parent_before_release = b.snapshot(seed_parent)
    release_details = b.release_parent(seed_parent)
    del seed_parent
    retry_spec = case["retry_seed"]
    retry_seed = b.tensor(unpack(retry_spec["physical_hex"]),
                          retry_spec["shape"], False)
    tensors = {"base": base, "view": view, "output": output,
               "strided_seed": strided_seed, "retry_seed": retry_seed}
    sources = {name: tensors[name] for name in ("base", "view", "output")}
    forward = {name: b.describe(tensor) for name, tensor in tensors.items()}
    need(all(b.grad(tensor) is None for tensor in sources.values()),
         "fresh gradients before the original strided seed request")
    observation = {
        "original_case_id": case["id"],
        "forward": forward,
        "input_relations": {
            "base_is_view": base is view,
            "base_and_view_share_storage": b.storage_key(base) == b.storage_key(view),
            "output_has_distinct_storage": b.storage_key(output) != b.storage_key(base)},
        "backwards": []}
    details = {"seed_parent_before_release": parent_before_release,
               "seed_parent_release": release_details,
               "forward": {name: b.snapshot(tensor) for name, tensor in tensors.items()},
               "backwards": []}
    previous, held = {}, []
    for ordinal, (seed, retain) in enumerate(((strided_seed, True),
                                               (retry_seed, False)), 1):
        b.backward(output, seed, retain)
        current = {name: b.grad(tensor) for name, tensor in sources.items()}
        need(all(value is not None for value in current.values()),
             "successful backward publishes all original requested gradients")
        snapshots = {name: b.snapshot(tensor) for name, tensor in current.items()}
        observation["backwards"].append({
            "ordinal": ordinal, "retain_graph": retain,
            "seed": b.describe(seed),
            "gradients": {name: b.describe(tensor) for name, tensor in current.items()},
            "binding_relations": {
                name: {"repeat_getter_same_object": b.grad(sources[name]) is tensor,
                       "had_previous": name in previous,
                       "same_object_as_previous": name in previous and tensor is previous[name],
                       "same_storage_as_previous": name in previous and
                           b.storage_key(tensor) == b.storage_key(previous[name])}
                for name, tensor in current.items()},
            "held_gradients_after": [
                {"origin": origin, "unchanged": b.snapshot(tensor) == old,
                 "current": b.describe(tensor)} for origin, tensor, old in held],
            "forward_and_seed_unchanged": {
                name: b.describe(tensor) == forward[name]
                for name, tensor in tensors.items()}})
        details["backwards"].append({"ordinal": ordinal,
                                      "current_gradients": snapshots,
                                      "held": [{"origin": origin, "snapshot": b.snapshot(tensor)}
                                               for origin, tensor, _ in held]})
        for name, tensor in current.items():
            held.append((str(ordinal) + ":" + name, tensor, snapshots[name]))
        previous = current
    terminal_error = None
    try:
        b.backward(output, retry_seed, False)
    except Exception as error:
        terminal_error = full_error(error)
    need(terminal_error is not None, "the original freed graph request still raises")
    current = {name: b.grad(tensor) for name, tensor in sources.items()}
    need(all(value is not None for value in current.values()),
         "error effects leave observable current gradient bindings")
    observation["terminal_freed_graph"] = {
        "error_observed": True,
        "gradients": {name: b.describe(tensor) for name, tensor in current.items()},
        "binding_relations": {
            name: {"same_object_as_before_error": tensor is previous[name],
                   "same_storage_as_before_error":
                       b.storage_key(tensor) == b.storage_key(previous[name])}
            for name, tensor in current.items()},
        "held_gradients_after": [
            {"origin": origin, "unchanged": b.snapshot(tensor) == old,
             "current": b.describe(tensor)} for origin, tensor, old in held],
        "forward_and_seed_unchanged": {
            name: b.describe(tensor) == forward[name]
            for name, tensor in tensors.items()}}
    details["terminal_freed_graph"] = {
        "error": terminal_error,
        "current_gradients": {name: b.snapshot(tensor) for name, tensor in current.items()}}
    observation["all_forward_and_seed_observations_unchanged"] = (
        all(all(stage["forward_and_seed_unchanged"].values())
            for stage in observation["backwards"]) and
        all(observation["terminal_freed_graph"]["forward_and_seed_unchanged"].values()))
    return observation, details
