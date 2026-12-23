"""Observe real public gradient bindings after backward errors; no gradient formula."""
def observe_case(b, case):
    rank, kind = case["rank"], case["kind"]
    prefix = (1,) * (rank - 2)
    leaf = b.tensor([float.fromhex(x) for x in case["values_hex"]], prefix + (2, 3), True)
    value = leaf if case["input_kind"] == "leaf" else b.as_strided(
        leaf, prefix + (3, 2), (6,) * (rank - 2) + (1, 3), 0)
    output = b.square(value)
    b.retain_grad(output)
    seed = b.tensor([float.fromhex(x) for x in case["seed_hex"]],
                    prefix + ((2, 3) if case["input_kind"] == "leaf" else (3, 2)), False)
    held = []
    def hold(tensor):
        if tensor is not None and not any(tensor is item[0] for item in held):
            held.append((tensor, b.snapshot(tensor), b.describe(tensor)))
    setup = {"warm_backward": kind != "saved_version_cold",
             "grad_reset_none": kind == "freed_graph_reset_grad_none"}
    if setup["warm_backward"]:
        b.backward(output, seed, kind == "saved_version_warm")
    first_retained = b.grad(output)
    hold(first_retained)
    if setup["grad_reset_none"]:
        b.clear_grad(output)
    setup["grad_after_reset_is_none"] = b.grad(output) is None if setup["grad_reset_none"] else None
    if kind.startswith("saved_version"):
        before = b.version(value)
        b.no_grad_fill(value, float.fromhex(case["mutation_hex"]))
        setup["input_version_before_mutation"] = before
        setup["input_version_after_mutation"] = b.version(value)
    else:
        setup["input_version_before_mutation"] = None
        setup["input_version_after_mutation"] = None
    forwards = {"leaf": leaf, "input": value, "output": output, "seed": seed}
    forward_before = {name: b.snapshot(tensor) for name, tensor in forwards.items()}
    leaf_initial = b.grad(leaf)
    leaf_initial_raw = b.snapshot(leaf_initial)
    previous = b.grad(output)
    hold(previous)
    semantic = {"id": case["id"], "rank": rank, "input_kind": case["input_kind"],
                "kind": kind, "setup": setup,
                "initial_leaf_grad_hex": None if leaf_initial is None else b.describe(leaf_initial)["hex"],
                "initial_output_grad": b.describe(previous),
                "held_before_attempts": [item[2] for item in held], "attempts": []}
    details = {"forward_before": forward_before, "leaf_grad_before": leaf_initial_raw,
               "output_grad_before": b.snapshot(previous), "attempts": [], "audits": []}
    def audit(label):
        try:
            details["audits"].append({"label": label, **b.audit()})
        except BaseException as error:
            details["audits"].append({"label": label, "supported": True, "ok": False,
                                      "error": b.error(error)})
    audit("setup")
    for attempt in (1, 2):
        event, detail = {"attempt": attempt}, {"attempt": attempt}
        try:
            b.backward(output, seed, kind.startswith("saved_version"))
        except BaseException as error:
            detail["backward_error"] = b.error(error)
            event["error_category"] = b.error_category(error)
        else:
            detail["backward_error"], event["error_category"] = None, "none"
        try:
            current, leaf_current = b.grad(output), b.grad(leaf)
            current_raw, leaf_raw = b.snapshot(current), b.snapshot(leaf_current)
            held_now = [{"ordinal": index, "before": initial_description,
                         "after": b.describe(tensor),
                         "unchanged": b.snapshot(tensor) == initial_raw}
                        for index, (tensor, initial_raw, initial_description) in enumerate(held)]
            forward_after = {name: b.snapshot(tensor) for name, tensor in forwards.items()}
            event.update(
                current_output_grad=b.describe(current),
                output_object_changed=current is not previous,
                output_storage_changed=b.storage_key(current) != b.storage_key(previous),
                output_same_object_as_initial=current is first_retained,
                output_same_storage_as_initial=b.storage_key(current) == b.storage_key(first_retained),
                current_leaf_grad_hex=None if leaf_current is None else b.describe(leaf_current)["hex"],
                leaf_object_unchanged=leaf_current is leaf_initial,
                leaf_storage_unchanged=b.storage_key(leaf_current) == b.storage_key(leaf_initial),
                leaf_complete_snapshot_unchanged=leaf_raw == leaf_initial_raw,
                held_old_output_grads=held_now,
                forward_objects_unchanged={name: forward_before[name] == after
                                           for name, after in forward_after.items()})
            detail.update(output_grad=current_raw, leaf_grad=leaf_raw,
                          held_old_output_grad_snapshots=[b.snapshot(tensor) for tensor, _, _ in held],
                          forward_after=forward_after)
            hold(current)
            previous = current
        except BaseException as error:
            # Always attempt the second real backward, including after inspection failure.
            detail["inspection_error"] = b.error(error)
            event["inspection_error"] = {"type": type(error).__name__, "message": str(error)}
        semantic["attempts"].append(event)
        details["attempts"].append(detail)
        audit("after_error_" + str(attempt))
    return semantic, details


def full_error(error):
    import traceback
    nodes, seen = [], {}
    def visit(value):
        if value is None: return None
        if id(value) in seen: return seen[id(value)]
        index = len(nodes);seen[id(value)] = index
        row = {"type": type(value).__name__, "module": type(value).__module__,
               "message": str(value), "native_status": getattr(value, "status", None),
               "suppress_context": bool(value.__suppress_context__)}
        nodes.append(row)
        row["cause"] = visit(value.__cause__)
        row["context"] = visit(value.__context__)
        return index
    visit(error)
    return {"root": 0, "chain": nodes,
            "traceback": "".join(traceback.format_exception(type(error), error, error.__traceback__))}
