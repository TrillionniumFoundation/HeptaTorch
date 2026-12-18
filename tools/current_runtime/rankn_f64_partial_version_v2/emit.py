#!/usr/bin/env python3
"""Native first-buffer ownership, gradient VersionCounter and leaf-layout commits."""
import hashlib

PREFIX = "ranknf64partialversion_"
MODIFIED = {"ranknf64partial_execute", "ranknf64partial_unary",
            "ranknf64partial_matmul", "ranknf64partial_apply"}

def pin(value):
    raw = value.encode() if isinstance(value, str) else value
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def emit(B, old):
    B.PREFIX = PREFIX
    F, args, result, error = B.Function, B.args, B.result, B.error
    new, replaced, inverses = {}, {}, []
    def allof(f, *items):
        value = items[0]
        for item in items[1:]:
            value = f.op("bool.and", value, item)
        return value
    def add(f):
        if f.name in old or f.name in new:
            raise ValueError("unique native helper")
        new[f.name] = f.done()
    def replacement(name, body):
        if name not in MODIFIED or name in replaced:
            raise ValueError("exact existing replacement")
        replaced[name] = body
        inverses.append(dict(kind="whole_replacement", name=name,
            original=pin(old[name]), emitted=pin(body), complete_original=old[name],
            complete_replacement=body, complete_original_inverse=True))
    def clone(name, suffix, edits=()):
        body = old[name]
        pairs = [("fn " + name + "(", "fn " + PREFIX + suffix + "("), *edits]
        log = []
        for before, after in pairs:
            if body.count(before) != 1 or after in body:
                raise ValueError("unique exact complete clone edit " + name)
            body = body.replace(before, after, 1)
            log.append(dict(before=before, after=after, count=1))
        inverse = body
        for item in reversed(log):
            if inverse.count(item["after"]) != 1:
                raise ValueError("whole clone inverse count")
            inverse = inverse.replace(item["after"], item["before"], 1)
        if inverse != old[name]:
            raise ValueError("every original clone byte")
        new[PREFIX + suffix] = body
        inverses.append(dict(kind="whole_clone", name=name, emitted_name=PREFIX + suffix,
            original=pin(old[name]), emitted=pin(body), edits=log,
            complete_original=old[name], complete_original_inverse=True))

    # This allocator is private to partial58. Existing public suffix admission
    # accepts graph nodes only, and must retain that exact domain. Internal
    # gradients have no leaf binding, no incoming graph edge, and at most the
    # work-buffer hold; their complete plain descriptor is checked first.
    f = F("allocate_admit", args("s", "node"))
    s, node = f.start
    gradient = f.call("ranknmmad3128_gradient", s, node, f.const(0))
    f.branch(f.op("compare.eq", gradient, f.const(1)), "private", [s, node],
        "graph", [s, node])
    s, node = f.block("private", args("s", "node"))
    p = f.call("dptr", s, node)
    valid = allof(f, f.op("compare.eq", f.call("tensor_dtype", s, node), f.const(4)),
        f.op("compare.eq", f.load(s, p, 400), f.const(0)),
        f.op("compare.eq", f.load(s, p, 208), f.const(0)),
        f.op("compare.le", f.load(s, p, 200), f.const(1)))
    f.branch(valid, "one", [], "bad", [s])
    s, node = f.block("graph", args("s", "node"))
    f.ret(f.call("ranknf64suffix_allocate_admit", s, node))
    result(f, "one", 1)
    error(f, "bad", 9)
    add(f)
    clone("ranknf64suffix_step_allocate", "allocate", [
        ('call(s,left) {"function":"ranknf64suffix_allocate_admit"}',
         'call(s,left) {"function":"' + PREFIX + 'allocate_admit"}'),
        ('call(ar_s,ar_right) {"function":"ranknf64suffix_allocate_admit"}',
         'call(ar_s,ar_right) {"function":"' + PREFIX + 'allocate_admit"}')])

    # Raw matmul contributions keep their mathematical incoming layout. The
    # AccumulateGrad leaf-layout contract is applied after private fan-in.
    f = F("raw_layout", args("s", "a", "b", "side", "gradient"))
    s, a, b, side, gradient = f.start
    mode = f.call("ranknmmad3128_incoming_mode", s, a, b, side)
    done = f.call("ranknmmad3128_write_layout", s, gradient, mode)
    f.branch(f.op("compare.eq", done, f.const(1)), "validate", [s, gradient], "zero", [])
    s, gradient = f.block("validate", args("s", "gradient"))
    f.ret(f.call("ranknmmad3128_gradient", s, gradient, f.const(0)))
    result(f, "zero", 0)
    add(f)
    clone("ranknmmad3128_contribution", "raw_contribution", [
        ('"function":"ranknmmad3128_prepare_layout"', '"function":"' + PREFIX + 'raw_layout"')])
    # The private incoming gradient is always nonzero. TensorIterator's first
    # mathematical input is grad_output, followed by the saved unary result.
    clone("ranknf64suffix_step", "unary_step", [
        ('call(start_s,start_node,start_node,v1)', 'call(start_s,start_seed,start_node,v1)'),
        ('"function":"ranknf64suffix_step_allocate"',
         '"function":"' + PREFIX + 'allocate"')])

    f = F("words", args("s", "a", "b", "output", "add"))
    s, a, b, output, add_word = f.start
    valid = allof(f,
        f.op("compare.eq", f.call("ranknmmad3128_shape_equal", s, a, b), f.const(1)),
        f.op("compare.eq", f.call("ranknmmad3128_shape_equal", s, a, output), f.const(1)),
        f.op("compare.eq", f.call("tensor_dtype", s, a), f.const(4)),
        f.op("compare.eq", f.call("tensor_dtype", s, b), f.const(4)),
        f.op("compare.eq", f.call("tensor_dtype", s, output), f.const(4)),
        f.op("compare.le", add_word, f.const(1)))
    f.branch(valid, "begin", [s, a, b, output, add_word], "bad", [s])
    s, a, b, output, add_word = f.block("begin", args("s", "a", "b", "output", "add"))
    count = f.load(s, f.call("dptr", s, a), 8)
    f.jump("loop", [s, a, b, output, add_word, count, f.const(0)])
    s, a, b, output, add_word, count, index = f.block("loop", args("s", "a", "b", "output", "add", "count", "index"))
    f.branch(f.op("compare.lt", index, count), "read", [s, a, b, output, add_word, count, index], "one", [])
    s, a, b, output, add_word, count, index = f.block("read", args("s", "a", "b", "output", "add", "count", "index"))
    aw = f.call("ranknmmad3128_linear_word", s, a, index)
    f.branch(f.op("compare.eq", add_word, f.const(1)), "sum", [s, a, b, output, add_word, count, index, aw],
        "write", [s, a, b, output, add_word, count, index, aw])
    s, a, b, output, add_word, count, index, aw = f.block("sum", args("s", "a", "b", "output", "add", "count", "index", "aw"))
    bw = f.call("ranknmmad3128_linear_word", s, b, index)
    word = f.call("add64", aw, bw)
    f.jump("write", [s, a, b, output, add_word, count, index, word])
    s, a, b, output, add_word, count, index, word = f.block("write", args("s", "a", "b", "output", "add", "count", "index", "word"))
    done = f.call("ranknmm_restore_v1_store", s, output, index, word, f.const(4))
    f.branch(f.op("compare.eq", done, f.const(1)), "loop",
        [s, a, b, output, add_word, count, f.op("int.add.wrap", index, f.const(1))], "zero", [])
    result(f, "one", 1)
    result(f, "zero", 0)
    error(f, "bad", 9)
    add(f)

    f = F("sum", args("s", "a", "b"))
    s, a, b = f.start
    output = f.own("allocate", s, a, b, f.const(0))
    f.branch(f.op("compare.ne", output, f.const(0)), "fill", [s, a, b, output], "zero", [])
    s, a, b, output = f.block("fill", args("s", "a", "b", "output"))
    done = f.own("words", s, a, b, output, f.const(1))
    f.branch(f.op("compare.eq", done, f.const(1)), "validate", [s, output], "zero", [])
    s, output = f.block("validate", args("s", "output"))
    valid = f.call("ranknmmad3128_gradient", s, output, f.const(0))
    f.branch(f.op("compare.eq", valid, f.const(1)), "done", [output], "bad", [s])
    output, = f.block("done", args("output"))
    f.ret(output)
    result(f, "zero", 0)
    error(f, "bad", 9)
    add(f)

    # CPU dense InputBuffer may mutate only an exclusive first result. These
    # branches model the actual d0f2 matmul decomposition: reshapes/transposes
    # retain a storage alias, while same-rank sum_to reductions are fresh.
    f = F("matmul_owned", args("s", "a", "b", "side", "gradient"))
    s, a, b, side, gradient = f.start
    f.branch(f.op("compare.eq", gradient, f.const(0)), "zero", [], "ranks", [s, a, b, side])
    s, a, b, side = f.block("ranks", args("s", "a", "b", "side"))
    ar = f.load(s, f.call("dptr", s, a))
    br = f.load(s, f.call("dptr", s, b))
    route = f.call("ranknmmad3128_fold_route", s, a, b)
    f.branch(f.op("compare.eq", route, f.const(1)), "fold_left", [s, b, br, side],
        "right_route", [s, a, b, ar, br, side, route])
    s, b, br, side = f.block("fold_left", args("s", "b", "br", "side"))
    f.branch(f.op("compare.eq", side, f.const(1)), "small_right", [s, b, br], "zero", [])
    s, b, br = f.block("small_right", args("s", "b", "br"))
    f.branch(f.op("compare.eq", br, f.const(1)), "one", [], "matrix", [s, b])
    s, a, b, ar, br, side, route = f.block("right_route", args("s", "a", "b", "ar", "br", "side", "route"))
    f.branch(f.op("compare.eq", route, f.const(2)), "fold_right", [ar, side],
        "plain_route", [s, a, b, ar, br, side])
    ar, side = f.block("fold_right", args("ar", "side"))
    f.branch(allof(f, f.op("compare.eq", ar, f.const(1)), f.op("compare.eq", side, f.const(0))),
        "one", [], "zero", [])
    s, a, b, ar, br, side = f.block("plain_route", args("s", "a", "b", "ar", "br", "side"))
    low = allof(f, f.op("compare.le", ar, f.const(2)), f.op("compare.le", br, f.const(2)))
    f.branch(low, "low", [s, a, b, ar, br, side], "batch", [s, a, b, ar, br, side])
    s, a, b, ar, br, side = f.block("low", args("s", "a", "b", "ar", "br", "side"))
    f.branch(f.op("compare.eq", br, f.const(1)), "one", [], "matrix_pair", [s, a, b, ar, side])
    s, a, b, ar, side = f.block("matrix_pair", args("s", "a", "b", "ar", "side"))
    vector_left = allof(f, f.op("compare.eq", ar, f.const(1)), f.op("compare.eq", side, f.const(0)))
    target = f.choose(f.op("compare.eq", side, f.const(0)), a, b)
    f.branch(vector_left, "zero", [], "matrix", [s, target])
    s, target = f.block("matrix", args("s", "target"))
    shape = f.call("rankn_shape_base", s, target)
    strides = f.call("rankn_stride_base", s, target)
    column = allof(f, f.op("compare.eq", f.load(s, strides), f.const(1)),
        f.op("compare.eq", f.load(s, strides, 8), f.load(s, shape)))
    f.branch(column, "zero", [], "one", [])
    s, a, b, ar, br, side = f.block("batch", args("s", "a", "b", "ar", "br", "side"))
    left = f.op("compare.eq", side, f.const(0))
    target = f.choose(left, a, b)
    other = f.choose(left, b, a)
    rank = f.choose(left, ar, br)
    other_rank = f.choose(left, br, ar)
    # The rank3 singleton optimization squeezes to a folded route and then
    # unsqueezes its gradient; every such rank3 contribution remains a view.
    eligible = allof(f, f.op("compare.ge", rank, other_rank), f.op("compare.gt", rank, f.const(3)))
    f.branch(eligible, "shapes", [s, target, other, rank, other_rank], "zero", [])
    s, target, other, rank, other_rank = f.block("shapes", args("s", "target", "other", "rank", "other_rank"))
    shape = f.call("rankn_shape_base", s, target)
    other_shape = f.call("rankn_shape_base", s, other)
    leading = f.op("int.sub.wrap", rank, other_rank)
    batches = f.op("int.sub.wrap", rank, f.const(2))
    f.jump("loop", [s, shape, other_shape, leading, batches, f.const(0)])
    s, shape, other_shape, leading, batches, index = f.block("loop", args("s", "shape", "other_shape", "leading", "batches", "index"))
    f.branch(f.op("compare.lt", index, batches), "axis", [s, shape, other_shape, leading, batches, index], "zero", [])
    s, shape, other_shape, leading, batches, index = f.block("axis", args("s", "shape", "other_shape", "leading", "batches", "index"))
    dim = f.call("getw", s, f.op("int.add.wrap", shape, f.op("int.mul.wrap", index, f.const(8))))
    f.branch(allof(f, f.op("compare.eq", dim, f.const(1)), f.op("compare.ge", index, leading)),
        "partner", [s, shape, other_shape, leading, batches, index],
        "next", [s, shape, other_shape, leading, batches, index])
    s, shape, other_shape, leading, batches, index = f.block("partner", args("s", "shape", "other_shape", "leading", "batches", "index"))
    partner = f.call("getw", s, f.op("int.add.wrap", other_shape,
        f.op("int.mul.wrap", f.op("int.sub.wrap", index, leading), f.const(8))))
    f.branch(f.op("compare.ne", partner, f.const(1)), "one", [],
        "next", [s, shape, other_shape, leading, batches, index])
    s, shape, other_shape, leading, batches, index = f.block("next", args("s", "shape", "other_shape", "leading", "batches", "index"))
    f.jump("loop", [s, shape, other_shape, leading, batches, f.op("int.add.wrap", index, f.const(1))])
    result(f, "one", 1)
    result(f, "zero", 0)
    add(f)

    f = F("copy_leaf", args("s", "leaf", "gradient"))
    s, leaf, gradient = f.start
    output = f.call("ranknmmad3128_allocate", s, leaf, leaf, f.const(1))
    f.branch(f.op("compare.ne", output, f.const(0)), "layout", [s, leaf, gradient, output], "zero", [])
    s, leaf, gradient, output = f.block("layout", args("s", "leaf", "gradient", "output"))
    dense = f.call("rankn_i64_default_dense", s, leaf)
    f.branch(f.op("compare.eq", dense, f.const(1)), "dense", [s, leaf, gradient, output],
        "fill", [s, gradient, output])
    s, leaf, gradient, output = f.block("dense", args("s", "leaf", "gradient", "output"))
    rank = f.load(s, f.call("dptr", s, leaf))
    source = f.call("rankn_stride_base", s, leaf)
    target = f.call("rankn_stride_base", s, output)
    done = f.call("rankn_copy_same_buffer_bytes", s, source, target, f.op("int.mul.wrap", rank, f.const(8)))
    f.branch(f.op("compare.eq", done, f.const(1)), "version", [s, gradient, output], "zero", [])
    s, gradient, output = f.block("version", args("s", "gradient", "output"))
    done = f.call("bump_version", s, output)
    f.branch(f.op("compare.eq", done, f.const(1)), "fill", [s, gradient, output], "zero", [])
    s, gradient, output = f.block("fill", args("s", "gradient", "output"))
    done = f.own("words", s, gradient, gradient, output, f.const(0))
    f.branch(f.op("compare.eq", done, f.const(1)), "validate", [s, output], "zero", [])
    s, output = f.block("validate", args("s", "output"))
    valid = f.call("ranknmmad3128_gradient", s, output, f.const(0))
    f.branch(f.op("compare.eq", valid, f.const(1)), "done", [output], "bad", [s])
    output, = f.block("done", args("output"))
    f.ret(output)
    result(f, "zero", 0)
    error(f, "bad", 9)
    add(f)

    f = F("leaf", args("s", "leaf", "gradient"))
    s, leaf, gradient = f.start
    prior = f.load(s, f.call("dptr", s, leaf), 384)
    f.branch(f.op("compare.eq", prior, f.const(0)), "layout", [s, leaf, gradient], "commit", [s, leaf, gradient])
    s, leaf, gradient = f.block("layout", args("s", "leaf", "gradient"))
    obeys = f.call("ranknmmad3128_layout_obeys", s, leaf, gradient)
    f.branch(f.op("compare.eq", obeys, f.const(1)), "commit", [s, leaf, gradient], "copy", [s, leaf, gradient])
    s, leaf, gradient = f.block("copy", args("s", "leaf", "gradient"))
    copied = f.own("copy_leaf", s, leaf, gradient)
    f.branch(f.op("compare.ne", copied, f.const(0)), "commit", [s, leaf, copied], "zero", [])
    s, leaf, gradient = f.block("commit", args("s", "leaf", "gradient"))
    f.ret(f.call("ranknmmad3128_accumulate", s, leaf, gradient))
    result(f, "zero", 0)
    add(f)

    f = F("deposit", args("s", "gradients", "root", "node", "gradient", "owned"))
    s, gradients, root, node, gradient, owned = f.start
    f.branch(f.op("compare.eq", gradient, f.const(0)), "one", [],
        "bounds", [s, gradients, root, node, gradient, owned])
    s, gradients, root, node, gradient, owned = f.block("bounds", args("s", "gradients", "root", "node", "gradient", "owned"))
    valid = allof(f, f.op("compare.gt", node, f.const(0)), f.op("compare.le", node, root),
        f.op("compare.le", owned, f.const(1)))
    f.branch(valid, "gradient", [s, gradients, root, node, gradient, owned], "bad", [s])
    s, gradients, root, node, gradient, owned = f.block("gradient", args("s", "gradients", "root", "node", "gradient", "owned"))
    gp = f.call("dptr", s, gradient)
    valid = allof(f, f.op("compare.eq", f.call("ranknmmad3128_gradient", s, gradient, f.const(0)), f.const(1)),
        f.op("compare.eq", f.call("ranknmmad3128_shape_equal", s, node, gradient), f.const(1)),
        f.op("compare.eq", f.load(s, gp, 400), f.const(0)),
        f.op("compare.le", f.load(s, gp, 200), f.const(1)))
    f.branch(valid, "slot", [s, gradients, root, node, gradient, owned, gp], "bad", [s])
    s, gradients, root, node, gradient, owned, gp = f.block("slot", args("s", "gradients", "root", "node", "gradient", "owned", "gp"))
    offset = f.op("int.mul.wrap", node, f.const(8))
    at = f.op("int.add.wrap", gradients, offset)
    flags = f.op("int.add.wrap", gradients, f.op("int.mul.wrap", f.op("int.add.wrap", root, f.const(1)), f.const(16)))
    flag_at = f.op("int.add.wrap", flags, offset)
    prior = f.call("getw", s, at)
    f.branch(f.op("compare.eq", prior, f.const(0)), "first", [s, at, flag_at, gradient, owned, gp],
        "prior", [s, at, flag_at, prior, gradient, gp])
    s, at, flag_at, gradient, owned, gp = f.block("first", args("s", "at", "flag_at", "gradient", "owned", "gp"))
    f.put(s, gp, 200, f.const(1))
    f.call("putw", s, at, gradient)
    f.call("putw", s, flag_at, owned)
    f.jump("one", [])
    s, at, flag_at, prior, gradient, gp = f.block("prior", args("s", "at", "flag_at", "prior", "gradient", "gp"))
    pp = f.call("dptr", s, prior)
    prior_owned = f.call("getw", s, flag_at)
    valid = allof(f, f.op("compare.ne", prior, gradient),
        f.op("compare.eq", f.call("ranknmmad3128_gradient", s, prior, f.const(0)), f.const(1)),
        f.op("compare.eq", f.load(s, pp, 400), f.const(0)),
        f.op("compare.eq", f.load(s, pp, 200), f.const(1)),
        f.op("compare.le", prior_owned, f.const(1)))
    f.branch(valid, "ownership", [s, at, flag_at, prior, gradient, gp, pp, prior_owned], "bad", [s])
    s, at, flag_at, prior, gradient, gp, pp, prior_owned = f.block("ownership", args("s", "at", "flag_at", "prior", "gradient", "gp", "pp", "prior_owned"))
    f.branch(f.op("compare.eq", prior_owned, f.const(1)), "inplace_gate", [s, prior, gradient, gp],
        "fresh", [s, at, flag_at, prior, gradient, gp, pp])
    s, prior, gradient, gp = f.block("inplace_gate", args("s", "prior", "gradient", "gp"))
    can = f.call("version_can_bump", s, prior, f.const(1))
    f.branch(f.op("compare.eq", can, f.const(1)), "inplace", [s, prior, gradient, gp], "bad", [s])
    s, prior, gradient, gp = f.block("inplace", args("s", "prior", "gradient", "gp"))
    done = f.call("ranknmmad3128_accumulate_fill", s, prior, gradient, prior, f.const(1))
    f.branch(f.op("compare.eq", done, f.const(1)), "bump", [s, prior, gp], "zero", [])
    s, prior, gp = f.block("bump", args("s", "prior", "gp"))
    done = f.call("bump_version", s, prior)
    f.branch(f.op("compare.eq", done, f.const(1)), "clear", [s, gp], "bad", [s])
    s, at, flag_at, prior, gradient, gp, pp = f.block("fresh", args("s", "at", "flag_at", "prior", "gradient", "gp", "pp"))
    summed = f.own("sum", s, prior, gradient)
    f.branch(f.op("compare.ne", summed, f.const(0)), "install", [s, at, flag_at, gp, pp, summed], "zero", [])
    s, at, flag_at, gp, pp, summed = f.block("install", args("s", "at", "flag_at", "gp", "pp", "summed"))
    f.put(s, f.call("dptr", s, summed), 200, f.const(1))
    f.call("putw", s, at, summed)
    f.call("putw", s, flag_at, f.const(1))
    f.put(s, pp, 200, f.const(0))
    f.jump("clear", [s, gp])
    s, gp = f.block("clear", args("s", "gp"))
    f.put(s, gp, 200, f.const(0))
    f.jump("one", [])
    result(f, "one", 1)
    result(f, "zero", 0)
    error(f, "bad", 9)
    add(f)

    # Only four original private partial58 functions change. The public
    # dispatcher, ordinary57, native math kernels and Owner primitives stay exact.
    body = old["ranknf64partial_unary"]
    edits = [
        ('"function":"ranknf64suffix_step"', '"function":"' + PREFIX + 'unary_step"'),
        ('  v8:u64 = call(parent_s,parent_gradients,parent_root,v7,parent_following) {"function":"ranknf64partial_deposit"}',
         '  version_owned:u64 = const() {"value":1}\n  v8:u64 = call(parent_s,parent_gradients,parent_root,v7,parent_following,version_owned) {"function":"' + PREFIX + 'deposit"}')]
    for before, after in edits:
        if body.count(before) != 1 or after in body:
            raise ValueError("exact unary whole-body specialization")
        body = body.replace(before, after, 1)
    replacement("ranknf64partial_unary", body)

    body = old["ranknf64partial_execute"]
    edits = [
        ('{"value":576460752303423487}', '{"value":461168601842738788}'),
        ('  v28:u64 = const() {"value":32}', '  v28:u64 = const() {"value":40}'),
        ('  v55:u64 = call(deposit_s,deposit_gradients,deposit_node,deposit_node,deposit_private) {"function":"ranknf64partial_deposit"}',
         '  version_seed_owned:u64 = const() {"value":0}\n  v55:u64 = call(deposit_s,deposit_gradients,deposit_node,deposit_node,deposit_private,version_seed_owned) {"function":"' + PREFIX + 'deposit"}')]
    for before, after in edits:
        if body.count(before) != 1 or after in body:
            raise ValueError("exact scratch and seed whole-body specialization " + before)
        body = body.replace(before, after, 1)
    replacement("ranknf64partial_execute", body)

    body = old["ranknf64partial_apply"]
    before, after = '"function":"ranknmmad3128_accumulate"', '"function":"' + PREFIX + 'leaf"'
    if body.count(before) != 1 or after in body:
        raise ValueError("exact leaf commit call")
    replacement("ranknf64partial_apply", body.replace(before, after, 1))

    B.PREFIX = "ranknf64partial_"
    f = F("matmul", args("s", "gradients", "root", "node", "gradient"))
    s, gradients, root, node, gradient = f.start
    p = f.call("dptr", s, node)
    a, b = f.load(s, p, 48), f.load(s, p, 56)
    f.branch(f.op("compare.eq", f.load(s, p, 72), f.const(1)), "left", [s, gradients, root, node, gradient, a, b],
        "right_gate", [s, gradients, root, node, gradient, a, b, f.const(0)])
    s, gradients, root, node, gradient, a, b = f.block("left", args("s", "gradients", "root", "node", "gradient", "a", "b"))
    lg = f.call(PREFIX + "raw_contribution", s, a, b, node, gradient, f.const(0))
    f.branch(f.op("compare.ne", lg, f.const(0)), "right_gate", [s, gradients, root, node, gradient, a, b, lg], "zero", [])
    s, gradients, root, node, gradient, a, b, lg = f.block("right_gate", args("s", "gradients", "root", "node", "gradient", "a", "b", "lg"))
    flag = f.load(s, f.call("dptr", s, node), 80)
    f.branch(f.op("compare.eq", flag, f.const(1)), "right", [s, gradients, root, node, gradient, a, b, lg],
        "deposit_left", [s, gradients, root, a, b, lg, f.const(0)])
    s, gradients, root, node, gradient, a, b, lg = f.block("right", args("s", "gradients", "root", "node", "gradient", "a", "b", "lg"))
    rg = f.call(PREFIX + "raw_contribution", s, a, b, node, gradient, f.const(1))
    f.branch(f.op("compare.ne", rg, f.const(0)), "deposit_left", [s, gradients, root, a, b, lg, rg], "zero", [])
    s, gradients, root, a, b, lg, rg = f.block("deposit_left", args("s", "gradients", "root", "a", "b", "lg", "rg"))
    owned = f.call(PREFIX + "matmul_owned", s, a, b, f.const(0), lg)
    done = f.call(PREFIX + "deposit", s, gradients, root, a, lg, owned)
    f.branch(f.op("compare.eq", done, f.const(1)), "deposit_right", [s, gradients, root, a, b, rg], "zero", [])
    s, gradients, root, a, b, rg = f.block("deposit_right", args("s", "gradients", "root", "a", "b", "rg"))
    owned = f.call(PREFIX + "matmul_owned", s, a, b, f.const(1), rg)
    f.ret(f.call(PREFIX + "deposit", s, gradients, root, b, rg, owned))
    result(f, "zero", 0)
    replacement("ranknf64partial_matmul", f.done())
    B.PREFIX = PREFIX
    if len(new) != 11 or set(replaced) != MODIFIED:
        raise ValueError("eleven new helpers and four exact private replacements")
    return new, replaced, inverses
