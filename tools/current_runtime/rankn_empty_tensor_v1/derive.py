"""Exact HIA source transformation for signed-size empty tensor construction.

This program authors HIA source. It is never linked into a runtime or used to
calculate tensor results. Both generated helpers execute as native HIA code.
"""

CHANGED = ("rankn_wire_geometry_count", "rankn_geometry_count")


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError("expected one exact geometry source fragment: " + old[:100])
    return source.replace(old, new, 1)


def derive(raw):
    source = raw.decode("ascii")
    name = source.split("(", 1)[0].removeprefix("fn ")
    if name not in CHANGED:
        raise ValueError("only the two declared geometry-count functions")
    kind = "readbuf" if name == CHANGED[0] else "mutbuf"
    source = replace_once(source,
        '  v18:u64 = const() {"value":262144}\n',
        '  v18:u64 = const() {"value":9223372036854775807}\n')
    source = replace_once(source,
        "  jump scan(buf_g8,rank_g8,shape_g8,stride_g8,storage_g8,offset_g8,v9,v9)\n",
        '  prefix_one:u64 = const() {"value":1}\n'
        "  jump scan(buf_g8,rank_g8,shape_g8,stride_g8,storage_g8,offset_g8,v9,v9,prefix_one)\n")
    for label in ("scan", "scan_axis"):
        old = f"axis_{label}:u64,empty_{label}:u64)\n"
        source = replace_once(source, old,
                              f"axis_{label}:u64,empty_{label}:u64,prefix_{label}:u64)\n")
    source = replace_once(source,
        "scan_axis(buf_scan,rank_scan,shape_scan,stride_scan,storage_scan,offset_scan,axis_scan,empty_scan)",
        "scan_axis(buf_scan,rank_scan,shape_scan,stride_scan,storage_scan,offset_scan,axis_scan,empty_scan,prefix_scan)")
    source = replace_once(source,
        "g23(buf_scan_axis,rank_scan_axis,shape_scan_axis,stride_scan_axis,storage_scan_axis,offset_scan_axis,axis_scan_axis,empty_scan_axis,v14,v17)",
        "prefix(buf_scan_axis,rank_scan_axis,shape_scan_axis,stride_scan_axis,storage_scan_axis,offset_scan_axis,axis_scan_axis,empty_scan_axis,v14,v17,prefix_scan_axis)")
    source = replace_once(source,
        "empty_g23:u64,size_g23:u64,step_g23:u64)\n",
        "empty_g23:u64,size_g23:u64,step_g23:u64,prefix_g23:u64)\n")
    source = replace_once(source,
        "  jump scan(buf_g23,rank_g23,shape_g23,stride_g23,storage_g23,offset_g23,v28,v27)\n",
        "  jump scan(buf_g23,rank_g23,shape_g23,stride_g23,storage_g23,offset_g23,v28,v27,prefix_g23)\n")
    fields = ("buf", "rank", "shape", "stride", "storage", "offset", "axis", "empty", "size", "step", "prefix")
    def signature(label):
        return ",".join(f"{field}_{label}:{kind if field == 'buf' else 'u64'}" for field in fields)
    def arguments(label, prefix=None):
        return ",".join(prefix if field == "prefix" and prefix else f"{field}_{label}" for field in fields)
    blocks = (
        f"block prefix({signature('prefix')})\n"
        '  prefix_zero:u64 = const() {"value":0}\n'
        "  prefix_is_zero:bool = compare.eq(prefix_prefix,prefix_zero)\n"
        f"  branch prefix_is_zero g23({arguments('prefix', 'prefix_zero')}) prefix_check({arguments('prefix')})\n"
        f"block prefix_check({signature('prefix_check')})\n"
        '  prefix_limit:u64 = const() {"value":18446744073709551615}\n'
        "  prefix_quotient:u64 = int.div.checked(prefix_limit,prefix_prefix_check)\n"
        "  prefix_fits:bool = compare.le(size_prefix_check,prefix_quotient)\n"
        f"  branch prefix_fits prefix_product({arguments('prefix_check')}) bad()\n"
        f"block prefix_product({signature('prefix_product')})\n"
        "  prefix_next:u64 = int.mul.wrap(prefix_prefix_product,size_prefix_product)\n"
        f"  jump g23({arguments('prefix_product', 'prefix_next')})\n"
    )
    source = replace_once(source, "block g23(", blocks + "block g23(")
    source = replace_once(source,
        "  v45:bool = compare.le(v42,v44)\n",
        '  nonempty_dimension_limit:u64 = const() {"value":262144}\n'
        "  nonempty_dimension_fits:bool = compare.le(v42,nonempty_dimension_limit)\n"
        "  nonempty_product_fits:bool = compare.le(v42,v44)\n"
        "  v45:bool = bool.and(nonempty_dimension_fits,nonempty_product_fits)\n")
    return source.encode("ascii")
