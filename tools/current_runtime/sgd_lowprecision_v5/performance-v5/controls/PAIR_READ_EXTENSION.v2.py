"""Reuse only identical successful reads within one lowp element, before any write.

No address is retained across an element store or across an optimizer stage.
Failed address resolutions still take the complete original fallback.
"""
_generate_order_v3 = generate


def lowp_read_pair():
    f = Function("r57_sgd_lowp_read_pair_v6", params("s", "left", "right", "index", "rank"), ("u64", "u64", "u64"))
    s, l, r, i, rank = f.block("start")
    la = f.call("left_address", "r56_sgd_rankn_cached_address_v4", s, l, i, rank)
    zero = f.c("zero", 0)
    valid = f.cmp("valid_left", "ne", la, zero)
    f.branch(valid, "load_left", (s, l, r, i, rank, la), "missing_left", (s, r, i, rank, la))
    s, l, r, i, rank, la = f.block("load_left", params("s", "left", "right", "index", "rank", "left_address"))
    two = f.c("two", 2)
    lw = f.call("left_word", "typed_load", s, la, two)
    same = f.cmp("same_node", "eq", l, r)
    f.branch(same, "same", (lw, la), "read_right", (s, r, i, rank, la, lw))
    lw, la = f.block("same", params("left_word", "left_address"))
    shift = f.c("shift", 16)
    upper = f.op("upper", "u64", "int.shl.checked", (lw, shift))
    packed = f.op("packed", "u64", "bit.or", (lw, upper))
    f.ret(packed, la, la)
    s, r, i, rank, la = f.block("missing_left", params("s", "right", "index", "rank", "left_address"))
    lw = f.c("left_zero", 0)
    f.jump("read_right", s, r, i, rank, la, lw)
    s, r, i, rank, la, lw = f.block("read_right", params("s", "right", "index", "rank", "left_address", "left_word"))
    ra = f.call("right_address", "r56_sgd_rankn_cached_address_v4", s, r, i, rank)
    zero = f.c("zero", 0)
    valid = f.cmp("valid_right", "ne", ra, zero)
    f.branch(valid, "load_right", (s, la, lw, ra), "missing_right", (la, lw, ra))
    s, la, lw, ra = f.block("load_right", params("s", "left_address", "left_word", "right_address"))
    two = f.c("two", 2)
    rw = f.call("right_word", "typed_load", s, ra, two)
    shift = f.c("shift", 16)
    upper = f.op("upper", "u64", "int.shl.checked", (rw, shift))
    packed = f.op("packed", "u64", "bit.or", (lw, upper))
    f.ret(packed, la, ra)
    la, lw, ra = f.block("missing_right", params("left_address", "left_word", "right_address"))
    f.ret(lw, la, ra)
    return f.finish()


def lowp_store_address():
    f = Function("r57_sgd_lowp_store_address_v6", params("s", "target", "left", "right", "index", "rank", "left_address", "right_address"))
    s, y, l, r, i, rank, la, ra = f.block("start")
    zero = f.c("zero", 0)
    lv, rv = f.cmp("left_valid", "ne", la, zero), f.cmp("right_valid", "ne", ra, zero)
    valid = f.op("both_valid", "bool", "bool.and", (lv, rv))
    f.branch(valid, "left", (s, y, l, r, i, rank, la, ra), "fallback", (s, y, i, rank))
    s, y, l, r, i, rank, la, ra = f.block("left")
    equal = f.cmp("same", "eq", y, l)
    f.branch(equal, "known", (la,), "right", (s, y, r, i, rank, ra))
    s, y, r, i, rank, ra = f.block("right", params("s", "target", "right", "index", "rank", "right_address"))
    equal = f.cmp("same", "eq", y, r)
    f.branch(equal, "known", (ra,), "fallback", (s, y, i, rank))
    address, = f.block("known", params("address"))
    f.ret(address)
    s, y, i, rank = f.block("fallback", params("s", "target", "index", "rank"))
    address = f.call("address", "r56_sgd_rankn_cached_address_v4", s, y, i, rank)
    f.ret(address)
    return f.finish()


def generate(original):
    changed, added = _generate_order_v3(original)
    for factory in (lowp_read_pair, lowp_store_address):
        text = factory()
        name = text.split("(", 1)[0][3:]
        assert name not in original and name not in added
        added[name] = text
    body = added["r57_sgd_lowp_loop_v5"]
    old = '  element_left_word:u64 = call(element_s,element_left,element_index,element_rank) {"function":"r57_sgd_lowp_checked_load_v5"}\n  element_right_word:u64 = call(element_s,element_right,element_index,element_rank) {"function":"r57_sgd_lowp_checked_load_v5"}\n'
    new = '  element_packed_words:u64,element_left_address:u64,element_right_address:u64 = call(element_s,element_left,element_right,element_index,element_rank) {"function":"r57_sgd_lowp_read_pair_v6"}\n  element_pair_mask:u64 = const() {"value":65535}\n  element_pair_shift:u64 = const() {"value":16}\n  element_left_word:u64 = bit.and(element_packed_words,element_pair_mask)\n  element_right_word:u64 = int.shr.checked(element_packed_words,element_pair_shift)\n'
    body = replace_once(body, old, new, "same-node successful read reuse before writes")
    old = '  element_target_address:u64 = call(element_s,element_target,element_index,element_rank) {"function":"r56_sgd_rankn_cached_address_v4"}\n'
    new = '  element_target_address:u64 = call(element_s,element_target,element_left,element_right,element_index,element_rank,element_left_address,element_right_address) {"function":"r57_sgd_lowp_store_address_v6"}\n'
    body = replace_once(body, old, new, "reuse only both successful pre-write address resolutions")
    added["r57_sgd_lowp_loop_v5"] = body
    return changed, added
