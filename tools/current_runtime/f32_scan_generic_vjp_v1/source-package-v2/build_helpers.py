from __future__ import annotations

import re

from hia_emit import Function, S, N, P, U


PREFIX = "scanpartial_v1_"


def raw_range():
    f = Function(PREFIX + "raw_range", [S, U("base"), U("bytes")], prefix="rr")
    v = f.block("start", [S, U("base"), U("bytes")])
    tagged = f.compare("ge", v["base"], f.constant(9223372036854775808))
    length_usize = f.expression("buffer.len", [v["s"]], kind="usize")
    length = f.expression("int.cast", [length_usize], {"mode": "wrap"})
    header = f.compare("ge", length, f.constant(139288))
    f.branch(f.both(tagged, header), "mapped", [v["s"], v["base"], v["bytes"], length], "zero", [])
    v = f.block("mapped", [S, U("base"), U("bytes"), U("length")])
    data_start = f.call("object_address", v["s"], f.constant(9223372036854775808))
    physical = f.call("object_address", v["s"], v["base"])
    after_data = f.compare("ge", physical, data_start)
    before_end = f.compare("le", physical, v["length"])
    f.branch(f.both(after_data, before_end), "extent", [physical, v["bytes"], v["length"]], "zero", [])
    v = f.block("extent", [U("physical"), U("bytes"), U("length")])
    remaining = f.op("int.sub.wrap", v["length"], v["physical"])
    valid = f.compare("le", v["bytes"], remaining)
    answer = f.expression("select", [valid, f.constant(1), f.constant(0)])
    f.ret(answer)
    f.zero()
    return f.finish()


def raw_access(store=False):
    arguments = [S, U("base"), U("index"), U("width")]
    if store:
        arguments.append(U("word"))
    f = Function(PREFIX + ("raw_store" if store else "raw_load"), arguments, prefix="ra")
    v = f.block("start", arguments)
    valid = f.compare("eq", v["width"], f.constant(4))
    f.branch(valid, "access", list(v.values()), "corrupt", [v["s"]])
    v = f.block("access", arguments)
    offset = f.op("int.mul.wrap", v["index"], f.constant(4))
    address = f.op("int.add.wrap", v["base"], offset)
    if store:
        f.call("put4", v["s"], address, v["word"])
        f.ret(f.constant(1))
    else:
        f.ret(f.call("get4", v["s"], address))
    f.error("corrupt", 9)
    return f.finish()


def lane_dispatch():
    args = [S, U("input"), U("output"), U("seed"), U("target"), U("first"), U("extent"), U("inner"), U("dtype")]
    f = Function(PREFIX + "lane", args, prefix="ld")
    v = f.block("start", args)
    operation = f.field(v["s"], v["output"], 40)
    product = f.compare("eq", operation, f.constant(63320))
    f.branch(product, "product", list(v.values()), "sum", list(v.values()))
    v = f.block("product", args)
    f.ret(f.call(PREFIX + "cumprod_lane", *v.values()))
    v = f.block("sum", args)
    f.ret(f.call(PREFIX + "cumsum_lane", *v.values()))
    return f.finish()


def bridge():
    f = Function(PREFIX + "apply", [S, N], prefix="ap")
    v = f.block("start", [S, N])
    error = f.global_read(v["s"], 0)
    f.branch(f.compare("eq", error, f.constant(0)), "node", list(v.values()), "zero", [])

    v = f.block("node", [S, N])
    next_node = f.global_read(v["s"], 8)
    lower = f.compare("gt", v["node"], f.constant(0))
    upper = f.compare("lt", v["node"], next_node)
    f.branch(f.both(lower, upper), "kind", list(v.values()), "corrupt", [v["s"]])

    v = f.block("kind", [S, N])
    selected = f.call("scanad3845_selected", v["s"], v["node"])
    f.branch(f.compare("eq", selected, f.constant(1)), "scope", list(v.values()), "corrupt", [v["s"]])

    v = f.block("scope", [S, N])
    dtype = f.field(v["s"], v["node"], 576)
    rank = f.field(v["s"], v["node"], 0)
    count = f.field(v["s"], v["node"], 8)
    f32 = f.compare("eq", dtype, f.constant(0))
    generic_rank = f.compare("le", rank, f.constant(4))
    args = [S, N, U("rank"), U("count")]
    f.branch(f.both(f32, generic_rank), "parent", [v["s"], v["node"], rank, count], "unsupported", [v["s"]])

    v = f.block("parent", args)
    parent = f.field(v["s"], v["node"], 48)
    lower = f.compare("gt", parent, f.constant(0))
    upper = f.compare("lt", parent, v["node"])
    unary = f.compare("eq", f.field(v["s"], v["node"], 56), f.constant(0))
    left_enabled = f.compare("eq", f.field(v["s"], v["node"], 72), f.constant(1))
    right_disabled = f.compare("eq", f.field(v["s"], v["node"], 80), f.constant(0))
    requires = f.compare("eq", f.field(v["s"], v["node"], 32), f.constant(1))
    geometry_args = args + [P]
    f.branch(f.both(lower, upper, unary, left_enabled, right_disabled, requires), "geometry", [*v.values(), parent], "corrupt", [v["s"]])

    v = f.block("geometry", geometry_args)
    same_shape = f.call("cumprodad3845_same_shape", v["s"], v["node"], v["parent"])
    same = f.compare("eq", same_shape, f.constant(1))
    axis = f.field(v["s"], v["node"], 176)
    scalar = f.both(f.compare("eq", v["rank"], f.constant(0)), f.compare("eq", axis, f.constant(0)))
    axis_valid = f.either(scalar, f.compare("lt", axis, v["rank"]))
    capacity = f.op("int.div.checked", f.op("int.sub.wrap", f.constant(1073741824), f.constant(72)), f.constant(5))
    bounded = f.compare("le", v["count"], capacity)
    active_args = geometry_args + [U("axis")]
    f.branch(f.both(same, axis_valid, bounded), "active", [*v.values(), axis], "corrupt", [v["s"]])

    v = f.block("active", active_args)
    active_node = f.global_read(v["s"], 112)
    workspace = f.global_read(v["s"], 3992)
    edge_count = f.global_read(v["s"], 4000)
    auxiliary = f.global_read(v["s"], 4008)
    matching = f.compare("eq", active_node, v["node"])
    present = f.compare("ne", workspace, f.constant(0))
    two = f.compare("eq", edge_count, f.constant(2))
    clean_auxiliary = f.compare("eq", auxiliary, f.constant(0))
    rows_args = active_args + [U("workspace")]
    f.branch(f.both(matching, present, two, clean_auxiliary), "row_range", [*v.values(), workspace], "corrupt", [v["s"]])

    v = f.block("row_range", rows_args)
    valid = f.call(PREFIX + "raw_range", v["s"], v["workspace"], f.constant(72))
    f.branch(f.compare("eq", valid, f.constant(1)), "rows", list(v.values()), "corrupt", [v["s"]])

    v = f.block("rows", rows_args)
    header = f.read(v["s"], v["workspace"])
    edge_parent = f.read(v["s"], v["workspace"], 8)
    target = f.read(v["s"], v["workspace"], 16)
    mask = f.read(v["s"], v["workspace"], 24)
    edge_size = f.read(v["s"], v["workspace"], 32)
    unused = [f.read(v["s"], v["workspace"], offset) for offset in (40, 48, 56, 64)]
    expected_target = f.add(v["workspace"], 72)
    words_bytes = f.op("int.mul.wrap", v["count"], f.constant(4))
    expected_mask = f.op("int.add.wrap", target, words_bytes)
    mask_valid = f.either(f.compare("eq", mask, f.constant(0)), f.compare("eq", mask, expected_mask))
    conditions = [
        f.compare("eq", header, f.constant(2)),
        f.compare("eq", edge_parent, v["parent"]),
        f.compare("eq", edge_size, v["count"]),
        f.compare("eq", target, expected_target),
        mask_valid,
    ]
    conditions.extend(f.compare("eq", word, f.constant(0)) for word in unused)
    storage_args = rows_args + [U("target"), U("words_bytes")]
    f.branch(f.both(*conditions), "storage", [*v.values(), target, words_bytes], "corrupt", [v["s"]])

    v = f.block("storage", storage_args)
    workspace_bytes = f.add(f.op("int.mul.wrap", v["count"], f.constant(5)), 72)
    workspace_range = f.call(PREFIX + "raw_range", v["s"], v["workspace"], workspace_bytes)
    seed = f.field(v["s"], v["node"], 160)
    seed_hold = f.field(v["s"], v["node"], 256)
    held_seed = f.call("private_hold", v["s"], seed_hold, v["words_bytes"])
    seed_range = f.call(PREFIX + "raw_range", v["s"], seed, v["words_bytes"])
    matches_hold = f.both(f.compare("ne", held_seed, f.constant(0)), f.compare("eq", held_seed, seed))
    seed_end = f.op("int.add.wrap", seed, v["words_bytes"])
    workspace_end = f.op("int.add.wrap", v["workspace"], workspace_bytes)
    separate = f.either(f.compare("le", seed_end, v["workspace"]), f.compare("le", workspace_end, seed))
    empty = f.compare("eq", v["count"], f.constant(0))
    disjoint = f.either(empty, separate)
    safe = f.both(
        f.compare("eq", workspace_range, f.constant(1)),
        f.compare("eq", seed_range, f.constant(1)),
        matches_hold,
        disjoint,
    )
    execute_args = [S, N, P, U("seed"), U("target"), U("axis")]
    execute_values = [v["s"], v["node"], v["parent"], seed, v["target"], v["axis"]]
    f.branch(safe, "execute", execute_values, "corrupt", [v["s"]])

    v = f.block("execute", execute_args)
    result = f.call(PREFIX + "vjp", v["s"], v["parent"], v["node"], v["seed"], v["target"], v["axis"])
    error = f.global_read(v["s"], 0)
    f.branch(f.compare("eq", error, f.constant(0)), "result", [v["s"], result], "zero", [])

    v = f.block("result", [S, U("result")])
    f.branch(f.compare("eq", v["result"], f.constant(1)), "one", [], "corrupt", [v["s"]])
    f.block("one", [])
    f.ret(f.constant(1))
    f.error("unsupported", 5)
    f.error("corrupt", 9)
    f.zero()
    return f.finish()


def partial_wrapper():
    f = Function("partial_apply_node", [S, N], prefix="pw")
    v = f.block("start", [S, N])
    scan = f.call("scanad3845_selected", v["s"], v["node"])
    f.branch(f.compare("eq", scan, f.constant(1)), "scan", list(v.values()), "previous", list(v.values()))
    v = f.block("scan", [S, N])
    f.ret(f.call(PREFIX + "apply", v["s"], v["node"]))
    v = f.block("previous", [S, N])
    f.ret(f.call(PREFIX + "previous_partial_apply_node", v["s"], v["node"]))
    return f.finish()


def incoming_wrapper():
    args = [S, N, U("target"), U("edge")]
    f = Function("incoming_describe", args, prefix="iw")
    v = f.block("start", args)
    scan = f.call("scanad3845_selected", v["s"], v["node"])
    f.branch(f.compare("eq", scan, f.constant(1)), "scan", list(v.values()), "previous", list(v.values()))
    v = f.block("previous", args)
    f.ret(f.call(PREFIX + "previous_incoming_describe", *v.values()))

    v = f.block("scan", args)
    error = f.global_read(v["s"], 0)
    f.branch(f.compare("eq", error, f.constant(0)), "edge", list(v.values()), "zero", [])

    v = f.block("edge", args)
    parent = f.field(v["s"], v["node"], 48)
    unary = f.compare("eq", f.field(v["s"], v["node"], 56), f.constant(0))
    first = f.compare("eq", v["edge"], f.constant(0))
    matching = f.compare("eq", v["target"], parent)
    present = f.compare("gt", v["target"], f.constant(0))
    earlier = f.compare("lt", v["target"], v["node"])
    f.branch(f.both(first, matching, present, earlier, unary), "scope", list(v.values()), "corrupt", [v["s"]])

    v = f.block("scope", args)
    dtype = f.field(v["s"], v["node"], 576)
    rank = f.field(v["s"], v["node"], 0)
    f32 = f.compare("eq", dtype, f.constant(0))
    generic_rank = f.compare("le", rank, f.constant(4))
    f.branch(f.both(f32, generic_rank), "shape", list(v.values()), "unsupported", [v["s"]])

    v = f.block("shape", args)
    same = f.call("cumprodad3845_same_shape", v["s"], v["node"], v["target"])
    f.branch(f.compare("eq", same, f.constant(1)), "owned", [v["s"], v["target"]], "corrupt", [v["s"]])

    v = f.block("owned", [S, U("target")])
    f.call("memory_fill", v["s"], f.constant(3808), f.constant(88), f.constant(0))
    f.call("putw", v["s"], f.constant(3840), v["target"])
    f.call("putw", v["s"], f.constant(3848), f.constant(2))
    layout = f.call("incoming_contiguous_layout", v["s"], v["target"], f.constant(3856))
    error = f.global_read(v["s"], 0)
    f.branch(f.compare("eq", error, f.constant(0)), "result", [v["s"], layout], "zero", [])

    v = f.block("result", [S, U("result")])
    f.branch(f.compare("eq", v["result"], f.constant(1)), "one", [], "corrupt", [v["s"]])
    f.block("one", [])
    f.ret(f.constant(1))
    f.error("unsupported", 5)
    f.error("corrupt", 9)
    f.zero()
    return f.finish()


def raw_driver_check():
    # The original check block is replaced whole; the original geometry blocks
    # after it are preserved byte-for-byte, with only explicit helper renames.
    f = Function("unused", [], prefix="rd")
    args = [S, U("input"), U("output"), U("seed"), U("grad_output"), U("axis")]
    v = f.block("check", args)
    dtype = f.field(v["s"], v["input"], 576)
    rank = f.field(v["s"], v["input"], 0)
    count = f.field(v["s"], v["input"], 8)
    f32 = f.compare("eq", dtype, f.constant(0))
    same = f.compare("eq", f.call("cumprodad3845_same_shape", v["s"], v["input"], v["output"]), f.constant(1))
    selected = f.compare("eq", f.call("scanad3845_selected", v["s"], v["output"]), f.constant(1))
    scalar = f.both(f.compare("eq", rank, f.constant(0)), f.compare("eq", v["axis"], f.constant(0)))
    axis_valid = f.either(scalar, f.compare("lt", v["axis"], rank))
    generic_rank = f.compare("le", rank, f.constant(4))
    args_out = [*v.values(), rank, count, dtype]
    f.branch(f.both(f32, same, selected, axis_valid, generic_rank), "empty_or_scalar", args_out, "corrupt", [v["s"]])
    return "\n".join(f.lines[1:]) + "\n"


CLONES = {
    "cumsumad3845_lane": PREFIX + "cumsum_lane",
    "cumprodad3845_lane": PREFIX + "cumprod_lane",
    "cumprodad3845_zero_terms": PREFIX + "zero_terms",
    "cumprodad3845_reverse": PREFIX + "reverse",
    "cumprodad3845_sum": PREFIX + "sum",
    "cumprodad3845_sum_lane": PREFIX + "sum_lane",
    "cumprodad3845_cascade": PREFIX + "cascade",
    "cumprodad3845_copy_seed": PREFIX + "copy_seed",
}
ALL_RAW_LOADS = {
    "cumsumad3845_lane", "cumprodad3845_sum", "cumprodad3845_sum_lane",
    "cumprodad3845_cascade", "cumprodad3845_copy_seed",
}


def build(originals):
    helpers = {}
    relations = []

    def edit(text, old, new, count, ledger):
        assert text.count(old) == count, (old, text.count(old), count)
        ledger.append({"old": old, "new": new, "occurrences": count})
        return text.replace(old, new)

    for old_name, new_name in CLONES.items():
        old = originals[old_name]
        current = old
        ledger = []
        current = edit(current, "fn " + old_name + "(", "fn " + new_name + "(", 1, ledger)
        for old_call, new_call in CLONES.items():
            before = '{"function":"' + old_call + '"}'
            count = current.count(before)
            if count:
                current = edit(current, before, '{"function":"' + new_call + '"}', count, ledger)

        load_lines = [line for line in current.splitlines(True) if '{"function":"cumprodad3845_load"}' in line]
        for line in load_lines:
            arguments = re.search(r"call\(([^)]*)\)", line).group(1).split(",")
            use_raw = old_name in ALL_RAW_LOADS or arguments[1].endswith("_seed")
            if use_raw:
                changed = line.replace('{"function":"cumprodad3845_load"}', '{"function":"' + PREFIX + 'raw_load"}')
                current = edit(current, line, changed, 1, ledger)
        stores = current.count('{"function":"cumprodad3845_store"}')
        if stores:
            current = edit(current, '{"function":"cumprodad3845_store"}', '{"function":"' + PREFIX + 'raw_store"}', stores, ledger)
        restored = current
        for row in reversed(ledger):
            assert restored.count(row["new"]) == row["occurrences"]
            restored = restored.replace(row["new"], row["old"])
        assert restored == old
        helpers[new_name] = current
        relations.append({"original": old_name, "derived": new_name, "whole_body_inverse": True, "edits": ledger})

    old_name = "cumsumad3845_vjp"
    new_name = PREFIX + "vjp"
    old = originals[old_name]
    current = old
    ledger = []
    current = edit(current, "fn " + old_name + "(", "fn " + new_name + "(", 1, ledger)
    check = re.search(r"^block check\(.*?(?=^block empty_or_scalar\()", current, re.M | re.S).group(0)
    current = edit(current, check, raw_driver_check(), 1, ledger)
    current = edit(current, '{"function":"cumprodad3845_copy_seed"}', '{"function":"' + PREFIX + 'copy_seed"}', 1, ledger)
    current = edit(current, '{"function":"cumsumad3845_lane"}', '{"function":"' + PREFIX + 'lane"}', 1, ledger)
    restored = current
    for row in reversed(ledger):
        assert restored.count(row["new"]) == row["occurrences"]
        restored = restored.replace(row["new"], row["old"])
    assert restored == old
    helpers[new_name] = current
    relations.append({"original": old_name, "derived": new_name, "whole_body_inverse": True, "edits": ledger})

    for generator in (raw_range, lambda: raw_access(False), lambda: raw_access(True), lane_dispatch, bridge):
        body = generator()
        name = re.match(r"fn ([A-Za-z0-9_]+)\(", body).group(1)
        assert name not in helpers
        helpers[name] = body

    for old_name in ("partial_apply_node", "incoming_describe"):
        new_name = PREFIX + "previous_" + old_name
        old = originals[old_name]
        new = old.replace("fn " + old_name + "(", "fn " + new_name + "(", 1)
        assert new.replace("fn " + new_name + "(", "fn " + old_name + "(", 1) == old
        helpers[new_name] = new
        relations.append({
            "original": old_name, "derived": new_name, "whole_body_inverse": True,
            "edits": [{"old": "fn " + old_name + "(", "new": "fn " + new_name + "(", "occurrences": 1}],
        })

    replacements = {"partial_apply_node": partial_wrapper(), "incoming_describe": incoming_wrapper()}
    assert len(helpers) == 16
    return helpers, replacements, relations
