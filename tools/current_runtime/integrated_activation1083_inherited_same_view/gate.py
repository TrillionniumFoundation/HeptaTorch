#!/usr/bin/env python3
"""Same live view after root mutation: actual observer and replayable complete native predicates."""
import hashlib
import json
import math
import struct

def double_word(value):
    return struct.unpack("<Q", struct.pack("<d", value))[0]

OPERATORS = {
    "silu": dict(wire=65548, graph=69, arguments=(), keywords={}),
    "softplus": dict(wire=65549, graph=70, arguments=(double_word(0.5), double_word(1.0)), keywords=dict(beta=0.5, threshold=1.0)),
    "leaky_relu": dict(wire=65541, graph=62, arguments=(double_word(0.125),), keywords=dict(negative_slope=0.125)),
    "elu": dict(wire=65545, graph=66, arguments=(double_word(0.5),), keywords=dict(alpha=0.5)),
    "hardtanh": dict(wire=65540, graph=61, arguments=(double_word(-1.0), double_word(1.0)), keywords=dict(min_val=-1.0, max_val=1.0)),
    "threshold": dict(wire=65542, graph=63, arguments=(double_word(0.5), double_word(-0.25)), keywords=dict(threshold=0.5, value=-0.25)),
    "hardshrink": dict(wire=65546, graph=67, arguments=(double_word(0.5),), keywords=dict(lambd=0.5)),
    "softshrink": dict(wire=65547, graph=68, arguments=(double_word(0.5),), keywords=dict(lambd=0.5)),
    "hardsigmoid": dict(wire=65543, graph=64, arguments=(), keywords={}),
    "hardswish": dict(wire=65544, graph=65, arguments=(), keywords={}),
}

def need(value, message):
    if not value:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def data(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def cases(operator):
    if operator == "all":
        groups = {name: cases(name) for name in OPERATORS}
        rows = []
        for original_index in range(6):
            for name in OPERATORS:
                row = dict(groups[name][original_index])
                row["index"] = len(rows)
                row["original_geometry_order_index"] = original_index
                rows.append(row)
        return rows
    need(operator in OPERATORS, "one declared actual operator")
    rows = []
    for label, shape, strides, seed_strides, extent in (
        ("overlap", (33, 3), (0, 1), (1, 33), 3),
        ("dense-singleton", (2, 1, 3), (1, 100, 2), (1, 100, 2), 6),
        ("empty", (2, 0), (1, 2), (1, 2), 4),
    ):
        seed_extent = 4 if math.prod(shape) == 0 else 1 + sum((n - 1) * s for n, s in zip(shape, seed_strides))
        for order in ("backward-before-reforward", "immediate-reforward"):
            rows.append(dict(index=len(rows), operator=operator, geometry=label, order=order,
                shape=list(shape), strides=list(strides), seed_strides=list(seed_strides),
                extent=extent, source_hex=(struct.pack("<f", 0.5) * extent).hex(),
                seed_root_hex=(struct.pack("<f", 2.0) * seed_extent).hex()))
    return rows

def observe(torch, state, spec):
    strict = state["strict"]
    root = strict.tensor(torch, bytes.fromhex(spec["source_hex"])).requires_grad_()
    view = torch.as_strided(root, spec["shape"], spec["strides"], 0)
    view.retain_grad()
    seed_root = strict.tensor(torch, bytes.fromhex(spec["seed_root_hex"]))
    seed = torch.as_strided(seed_root, spec["shape"], spec["seed_strides"], 0)
    descriptor = OPERATORS[spec["operator"]]
    operation = lambda value: getattr(torch.nn.functional, spec["operator"])(value, **descriptor["keywords"])
    old_target = operation(view)
    initial = dict(root=strict.snapshot(root), view=strict.snapshot(view),
        seed_root=strict.snapshot(seed_root), seed=strict.snapshot(seed), old_target=strict.snapshot(old_target))
    need(root.grad is None and view.grad is None, "fresh real reference gradient slots")
    first = {}
    rows = []
    def attempt(target, role):
        refused = False
        message = None
        try:
            target.backward(seed, retain_graph=True)
        except RuntimeError as exc:
            message = str(exc)
            need("modified by an inplace operation" in message,
                 "only a real SavedTensor version mismatch may refuse the reference")
            refused = True
        if role == "new":
            need(not refused, "new forward on the same real view must admit backward")
        gradients = {}
        aliases = {}
        for name, tensor in (("root", root), ("view", view)):
            gradient = tensor.grad
            gradients[name] = None if gradient is None else strict.snapshot(gradient)
            if gradient is not None and name not in first:
                first[name] = gradient
            original = first.get(name)
            aliases[name] = None if original is None else dict(snapshot=strict.snapshot(original),
                first_object_is_current=original is gradient,
                shares_storage=gradient is not None and int(original.untyped_storage()._cdata) ==
                               int(gradient.untyped_storage()._cdata))
        row = dict(role=role, refused=refused, saved_version_error=message, gradients=gradients, first_aliases=aliases)
        rows.append(row)
        return row
    with torch.no_grad():
        root.add_(1.0)
    # No read of view metadata between mutation and immediate reforward.
    if spec["order"] == "backward-before-reforward":
        attempt(old_target, "old-before")
    new_target = operation(view)
    recovery_output = strict.snapshot(new_target)
    attempt(old_target, "old-after")
    attempt(new_target, "new")
    attempt(old_target, "old-final")
    return dict(spec=spec, initial=initial, new_target=recovery_output, attempts=rows,
        final_forward=dict(root=strict.snapshot(root), view=strict.snapshot(view),
            seed_root=strict.snapshot(seed_root), seed=strict.snapshot(seed),
            old_target=strict.snapshot(old_target), new_target=strict.snapshot(new_target)),
        same_view_object_reused=True)

def execute(state, native, spec, expected, counters):
    strict, ctx = state["strict"], state["ctx"]
    wire, prod, life, memory, old = (ctx[key] for key in ("wire", "prod", "life", "Memory", "old"))
    check = state["check_result"]
    need(expected["spec"] == spec and expected["same_view_object_reused"] is True,
         "the exact source-bound same-view real reference fixture")
    prefix = "same-view-%s-%02d-%s" % (spec["operator"], spec["index"], spec["order"])
    native.phase = prefix + "-create"
    baseline = life.counts(native.owner(), memory)
    first_frame = native.frames + 1
    root = prod.create(wire, native, 0, (spec["extent"],), bytes.fromhex(spec["source_hex"]), 1)
    view = native.run([old.view_packet(wire, root, spec["shape"], spec["strides"], 0)])[0]["value"]
    need(native.run([(93, view)])[0]["value"] == 1, "retain the actual same input view")
    seed_raw = bytes.fromhex(spec["seed_root_hex"])
    seed_root = prod.create(wire, native, 0, (len(seed_raw) // 4,), seed_raw, 0)
    seed = native.run([old.view_packet(wire, seed_root, spec["shape"], spec["seed_strides"], 0)])[0]["value"]
    opcode = OPERATORS[spec["operator"]]
    old_target = native.run([(3, opcode["wire"], view, *opcode["arguments"])])[0]["value"]
    nodes = dict(root=root, view=view, seed_root=seed_root, seed=seed, old_target=old_target)
    alive = set(nodes.values())
    initial = {}
    for name, handle in nodes.items():
        initial[name] = check(state, native, handle, expected["initial"][name], "same-view-initial-" + name, counters)
    need(initial["old_target"]["graph_operation"] == opcode["graph"], "exact native activation graph selector")
    need(prod.physical(native, memory, root, initial["root"]["metadata"])[0] == bytes.fromhex(spec["source_hex"])
         and prod.physical(native, memory, seed_root, initial["seed_root"]["metadata"])[0] == seed_raw,
         "complete original root and seed physical bytes including gaps")
    need(native.run([(59, root)])[0]["value"] == native.run([(59, view)])[0]["value"] == 0,
         "fresh actual native gradient slots")
    native.phase = prefix + "-mutate-root"
    need(native.run([(95, root, 0x3f800000)])[0]["value"] == root, "actual root alias mutation")
    first = {}
    actual_rows = []
    cursor = 0
    def attempt(target, role):
        nonlocal cursor
        reference = expected["attempts"][cursor]
        need(reference["role"] == role, "exact predeclared backward event order")
        native.phase = prefix + "-backward-" + role
        before = native.owner()
        if reference["refused"]:
            native.error([(29, target, seed)], 6)
            need(native.owner() == before, "entire Owner rollback for the real old SavedTensor refusal")
        else:
            need(native.run([(29, target, seed)])[0]["value"] == 1,
                 "actual allowed same-view graph backward")
        row = dict(role=role, refused=reference["refused"], gradients={}, first_aliases={})
        if reference["refused"]:
            row.update(status=6, before_owner_sha256=sha(before["bytes"]), complete_owner_rollback=True)
        for name, handle in (("root", root), ("view", view)):
            wanted = reference["gradients"][name]
            current = None
            result = None
            if wanted is None:
                need(native.run([(59, handle)])[0]["value"] == 0, "real reference empty gradient slot remains empty: " + name)
            else:
                current = native.run([(91, handle)])[0]["value"]
                need(current != 0 and native.run([(91, handle)])[0]["value"] == current,
                     "current live gradient publication is idempotent")
                alive.add(current)
                result = check(state, native, current, wanted, "same-view-gradient-" + name, counters)
                if name not in first:
                    first[name] = (current, result["metadata"])
                if name == "root":
                    raw = native.run([(11, root)])[0]
                    need(raw["value"] == spec["extent"], "all physical root cotangents")
                    state["compare"](raw["payload"], bytes.fromhex(wanted["logical_hex"]),
                                     "same-view-root-gradient", counters)
            row["gradients"][name] = result
            expected_alias = reference["first_aliases"][name]
            if expected_alias is None:
                need(name not in first, "no hidden fabricated first gradient alias")
                row["first_aliases"][name] = None
                continue
            need(name in first, "the original published first gradient remains available")
            first_handle, first_meta = first[name]
            alias = check(state, native, first_handle, expected_alias["snapshot"],
                          "same-view-first-gradient-alias-" + name, counters)
            need((first_handle == current) == expected_alias["first_object_is_current"],
                 "same or replaced real gradient Tensor identity")
            shares = current is not None and alias["metadata"]["storage_id"] == result["metadata"]["storage_id"]
            need(shares == expected_alias["shares_storage"], "same or distinct actual gradient Storage")
            if first_handle == current:
                need(all(result["metadata"][key] == first_meta[key] for key in ("storage_id", "version_id")),
                     "in-place accumulation preserves original Storage and Version identities")
            row["first_aliases"][name] = alias
        actual_rows.append(row)
        cursor += 1
    if spec["order"] == "backward-before-reforward":
        attempt(old_target, "old-before")
    native.phase = prefix + "-reforward-same-public-view"
    # Intentionally no metadata query of view here: it could conceal an implicit refresh bug.
    new_target = native.run([(3, opcode["wire"], view, *opcode["arguments"])])[0]["value"]
    need(view == nodes["view"], "exact same live public input-view handle")
    nodes["new_target"] = new_target
    alive.add(new_target)
    fresh = check(state, native, new_target, expected["new_target"], "same-view-reforward", counters)
    need(fresh["graph_operation"] == opcode["graph"], "new target has the same native activation graph kind")
    attempt(old_target, "old-after")
    attempt(new_target, "new")
    attempt(old_target, "old-final")
    need(cursor == len(expected["attempts"]), "all actual old/new graph backward observations consumed")
    native.phase = prefix + "-final-forward-state"
    final = {}
    for name, handle in nodes.items():
        final[name] = check(state, native, handle, expected["final_forward"][name],
                            "same-view-final-" + name, counters)
    native.phase = prefix + "-release-all"
    for handle in sorted(alive, reverse=True):
        strict.release(native, handle)
    need(len(alive) > 0, "all real live public tensor publications released once")
    before = native.owner()
    native.error([(41, view)], 1)
    need(native.owner() == before, "stale same-view public release refuses atomically")
    terminal = life.counts(native.owner(), memory)
    life.assert_results(baseline, terminal, 0)
    return dict(index=spec["index"], operator=spec["operator"], order=spec["order"],
        initial=initial, reforward=fresh, attempts=actual_rows, final_forward=final,
        first_frame=first_frame, last_frame=native.frames, terminal_counts=terminal,
        same_live_public_view_reused=True, stale_release_refused=True)
