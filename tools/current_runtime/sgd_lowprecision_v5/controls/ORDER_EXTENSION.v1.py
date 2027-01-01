"""Explicit mode5 extension of the root's independently observed 611304 rule.

The complete version2 generator remains the prefix of the assembled generator.
ROOT_ZERO_STRIDE_HELPER is inserted as its exact complete original HIA body.
"""
_generate_numeric_v2 = generate


def _lowp_write_guard(text, scale_only=False):
    head, rest = text.split("\n", 1)
    m = re.fullmatch(r"fn (\w+)\((.*)\) -> \((.*)\) effects\((.*)\) entry\((\w+)\)", head)
    assert m and m[3] == "u64"
    formal = [x.split(":") for x in m[2].split(",")]
    p = ["lp_write_start_a" + str(i) for i in range(len(formal))]
    typed = lambda names: ",".join(n + ":" + t for n, (_, t) in zip(names, formal))
    prefix = "fn " + m[1] + "(" + typed(p) + ") -> (" + m[3] + ") effects(" + m[4] + ") entry(lp_write_start)\n"
    prefix += "block lp_write_start(" + typed(p) + ")\n"
    if scale_only:
        prefix += '  lp_write_one:u64 = const() {"value":1}\n'
        prefix += "  lp_write_scale:bool = compare.eq(" + p[-1] + ",lp_write_one)\n"
        prefix += "  branch lp_write_scale lp_write_check(" + ",".join(p) + ") " + m[5] + "(" + ",".join(p) + ")\n"
    else:
        prefix += "  jump lp_write_check(" + ",".join(p) + ")\n"
    q = ["lp_write_check_a" + str(i) for i in range(len(formal))]
    prefix += "block lp_write_check(" + typed(q) + ")\n"
    prefix += "  lp_write_overlap:u64 = call(" + q[0] + "," + q[1] + ') {"function":"r67_sgd_zero_stride_overlap_v4"}\n'
    prefix += '  lp_write_zero:u64 = const() {"value":0}\n'
    prefix += "  lp_write_clear:bool = compare.eq(lp_write_overlap,lp_write_zero)\n"
    prefix += "  branch lp_write_clear " + m[5] + "(" + ",".join(q) + ") lp_write_error(" + q[0] + ")\n"
    prefix += "block lp_write_error(lp_write_error_s:mutbuf)\n"
    prefix += '  lp_write_error_code:u64 = const() {"value":611304}\n'
    prefix += '  lp_write_error_result:u64 = call(lp_write_error_s,lp_write_error_code) {"function":"terror"}\n'
    prefix += "  ret(lp_write_error_result)\n"
    return prefix + rest


def generate(original):
    changed, added = _generate_numeric_v2(original)
    name = "r67_sgd_zero_stride_overlap_v4"
    assert name not in original and name not in added
    added[name] = ROOT_ZERO_STRIDE_HELPER
    # Lowp admission already uses the full rank-N metadata path at every rank.
    # Defer only the same nonempty size>1/stride0 class as the root repair.
    before = "  branch layout_ok yes() argument(ys)\n"
    after = """  branch layout_ok yes() lp_deferred_layout(ys,yn)
block lp_deferred_layout(lp_defer_s:mutbuf,lp_defer_node:u64)
  lp_defer_overlap:u64 = call(lp_defer_s,lp_defer_node) {"function":"r67_sgd_zero_stride_overlap_v4"}
  lp_defer_one:u64 = const() {"value":1}
  lp_defer_selected:bool = compare.eq(lp_defer_overlap,lp_defer_one)
  branch lp_defer_selected yes() argument(lp_defer_s)
"""
    added["r57_sgd_lowp_node_valid_v5"] = replace_once(added["r57_sgd_lowp_node_valid_v5"], before, after, "deferred lowp write-layout refusal")
    # Add: reject internal zero-stride before the existing pair-overlap guard.
    added["r57_sgd_lowp_add_v5"] = _lowp_write_guard(added["r57_sgd_lowp_add_v5"])
    # Scale: only op1 writes an existing buffer here; op0/op3 allocate fresh.
    added["r57_sgd_lowp_loop_v5"] = _lowp_write_guard(added["r57_sgd_lowp_loop_v5"], scale_only=True)
    before = "  semantic_failure_v4:bool = bool.or(semantic_failure_v1,semantic_failure_v3)\n"
    after = """  lp_order_previous:bool = bool.or(semantic_failure_v1,semantic_failure_v3)
  lp_order_internal_code:u64 = const() {"value":611304}
  lp_order_internal_error:bool = compare.eq(semantic_failure_p4,lp_order_internal_code)
  lp_order_version:u64 = const() {"value":5}
  lp_order_selected:bool = compare.eq(semantic_failure_mode,lp_order_version)
  lp_order_commit:bool = bool.and(lp_order_internal_error,lp_order_selected)
  semantic_failure_v4:bool = bool.or(lp_order_previous,lp_order_commit)
"""
    changed["r56_sgd_shared_command_v1"] = replace_once(changed["r56_sgd_shared_command_v1"], before, after, "only version5 commits the exact new semantic error")
    return changed, added
