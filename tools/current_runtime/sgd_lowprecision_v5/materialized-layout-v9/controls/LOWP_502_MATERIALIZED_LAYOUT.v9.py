#!/usr/bin/env python3
"""One complete 502-parent HIA function change: materialized negation layout for add."""
import hashlib
NAME = "r57_sgd_lowp_loop_v5"
BEFORE_SHA256 = "778dd8b67bc47723dbf352184a82420f3ca8e5d2a2eca86d39d1951a7a9d9a8e"
BEFORE_LINE = "  initialize_inner:u64,initialize_mask:u64 = call(initialize_s,initialize_target,initialize_left,initialize_right,initialize_unary) {\"function\":\"r57_sgd_lowp_inner_v5\"}"
AFTER_LINES = "  initialize_materialized_flags:u64 = const() {\"value\":3}\n  initialize_active_flags:u64 = bit.and(initialize_flags,initialize_materialized_flags)\n  initialize_maximize_decay:bool = compare.eq(initialize_active_flags,initialize_materialized_flags)\n  initialize_fill:bool = compare.eq(initialize_op,initialize_zero)\n  initialize_materialized_left:bool = bool.and(initialize_fill,initialize_maximize_decay)\n  initialize_layout_left:u64 = select(initialize_materialized_left,initialize_target,initialize_left)\n  initialize_inner:u64,initialize_mask:u64 = call(initialize_s,initialize_target,initialize_layout_left,initialize_right,initialize_unary) {\"function\":\"r57_sgd_lowp_inner_v5\"}"
def generate(original):
    before = original[NAME]
    assert hashlib.sha256(before.encode()).hexdigest() == BEFORE_SHA256
    assert before.count(BEFORE_LINE) == 1
    after = before.replace(BEFORE_LINE, AFTER_LINES)
    assert after.count(AFTER_LINES) == 1 and after.replace(AFTER_LINES, BEFORE_LINE) == before
    return {NAME: after}, {}
