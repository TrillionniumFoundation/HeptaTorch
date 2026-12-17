#!/usr/bin/env python3
"""Bounded public and lifetime integration of direct-leaf rank-N matmul AD.

The exact 3128-function parent is retained, including every old dispatch
fallback. The only selected extension is F32/F64 direct-leaf matmul where
at least one input has rank greater than four. No general public_node,
gradient-parent traversal, graph edge census, Storage or Version primitive
is relaxed.
"""
import hashlib

PREFIX = "ranknmmad3128_"


def pin(text):
    raw = text.encode() if isinstance(text, str) else text
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def emit_integration(B, originals, additions):
    B.PREFIX = PREFIX
    F, args, result, error = B.Function, B.args, B.result, B.error
    new, replacements, inverses = {}, {}, []

    def add(f):
        if f.name in originals or f.name in additions or f.name in new:
            raise ValueError("duplicate integration function " + f.name)
        new[f.name] = f.done()

    def allof(f, *conditions):
        value = conditions[0]
        for condition in conditions[1:]:
            value = f.op("bool.and", value, condition)
        return value

    def clone(name, suffix, calls=None, changes=()):
        old = originals[name]
        target = PREFIX + suffix
        edits = [("fn " + name + "(", "fn " + target + "(")]
        edits += [('"function":"' + a + '"', '"function":"' + b + '"')
                  for a, b in (calls or {}).items()]
        edits += list(changes)
        current, log = old, []
        for before, after in edits:
            count = current.count(before)
            if not count or before == after or after in current:
                raise ValueError(("unambiguous whole-body specialization", name, before))
            current = current.replace(before, after)
            log.append({"before": before, "after": after, "occurrences": count})
        restored = current
        for edit in reversed(log):
            if restored.count(edit["after"]) != edit["occurrences"]:
                raise ValueError("whole inverse occurrence " + name)
            restored = restored.replace(edit["after"], edit["before"])
        if restored != old or target in originals or target in additions or target in new:
            raise ValueError("whole inverse " + name)
        new[target] = current
        inverses.append({"kind": "whole_specialization", "original_name": name,
            "new_name": target, "original": pin(old), "new": pin(current),
            "edits": log, "complete_original": old, "whole_inverse": True})
        return target

    def wrap(name, f):
        previous = clone(name, "previous_" + name)
        body = f.done().replace("fn " + f.name + "(", "fn " + name + "(", 1)
        if name in replacements or previous not in body:
            raise ValueError("wrapper must retain original fallback " + name)
        replacements[name] = body
        inverses.append({"kind": "whole_dispatch_wrapper", "original_name": name,
            "original": pin(originals[name]), "new": pin(body),
            "complete_original": originals[name], "previous_name": previous,
            "whole_inverse": True})

    def change(name, edits, source):
        old, body, log = source[name], source[name], []
        for before, after in edits:
            count = body.count(before)
            if count != 1 or after in body:
                raise ValueError(("one exact integration callsite", name, before, count))
            body = body.replace(before, after)
            log.append({"before": before, "after": after, "occurrences": count})
        restored = body
        for edit in reversed(log):
            restored = restored.replace(edit["after"], edit["before"])
        if restored != old:
            raise ValueError("complete integration edit inverse " + name)
        replacements[name] = body
        inverses.append({"kind": "whole_callsite_edit", "original_name": name,
            "original": pin(old), "new": pin(body), "edits": log,
            "complete_original": old, "whole_inverse": True})

    # Gradient identity checks retain the original generation, live tensor
    # slot and incoming-reference checks, then add the complete typed rank-N
    # geometry predicate. These functions are private to this graph family.
    f = F("private_gradient", args("s", "node", "generation"))
    s, node, generation = f.start
    p = f.call("rankn_previous_private_tensor", s, node, generation)
    f.branch(f.op("compare.ne", p, f.const(0)), "geometry", [s, node, p], "zero", [])
    s, node, p = f.block("geometry", args("s", "node", "p"))
    valid = f.own("gradient", s, node, f.const(0))
    f.branch(f.op("compare.eq", valid, f.const(1)), "done", [p], "zero", [])
    p, = f.block("done", args("p")); f.ret(p)
    result(f, "zero", 0); add(f)

    clone("ua2019_gradient_reference_retain", "gradient_retain", {
        "private_tensor": PREFIX + "private_gradient"})
    clone("ua2019_gradient_reference_release", "gradient_release", {
        "private_tensor": PREFIX + "private_gradient"})
    clone("ua2019_gradient_binding", "binding_node", {
        "private_tensor": PREFIX + "private_gradient"})
    clone("gradient_unbind", "unbind", {
        "gradient_binding": PREFIX + "binding_node",
        "gradient_reference_release": PREFIX + "gradient_release"})
    clone("typed_autograd217_grad_clear", "grad_clear", {
        "u1542_rankn_adview_base_valid": PREFIX + "leaf",
        "gradient_unbind": PREFIX + "unbind"})
    clone("rankn_previous_retained_row_release_original", "raw_row_release", {
        "gradient_unbind": PREFIX + "unbind"})
    clone("retained_row_release_original", "row_release", {
        "u1542_rankn_adview_or_original_descriptor_valid": PREFIX + "any",
        "rankn_previous_retained_row_release_original": PREFIX + "raw_row_release"})
    change(PREFIX + "accumulate", [( '"function":"gradient_reference_retain"',
        '"function":"' + PREFIX + 'gradient_retain"')], additions)

    # Existing matmul already selects valid floating high-rank operands.
    # Its no-autograd branch remains the exact previous implementation.
    f = F("matmul_dispatch", args("s", "a", "b")); s, a, b = f.start
    ap, bp = f.call("dptr", s, a), f.call("dptr", s, b)
    required = f.op("bit.or", f.load(s, ap, 32), f.load(s, bp, 32))
    f.branch(f.op("compare.eq", required, f.const(1)), "ad", [s, a, b], "previous", [s, a, b])
    s, a, b = f.block("ad", args("s", "a", "b")); f.ret(f.own("make", s, a, b))
    s, a, b = f.block("previous", args("s", "a", "b"))
    f.ret(f.call("ranknmm_restore_v1_tensor", s, a, b)); add(f)
    change("matmul", [('"function":"ranknmm_restore_v1_tensor"',
        '"function":"' + PREFIX + 'matmul_dispatch"')], originals)

    f = F("matmul_publish", args("s", "node", "opcode")); s, node, opcode = f.start
    selected = f.own("selected", s, node)
    f.branch(f.op("compare.eq", selected, f.const(1)), "ad", [s, node], "previous", [s, node, opcode])
    s, node = f.block("ad", args("s", "node")); f.ret(f.own("publish", s, node))
    s, node, opcode = f.block("previous", args("s", "node", "opcode"))
    f.ret(f.call("ranknmm_restore_v1_publish", s, node, opcode)); add(f)
    change("int64mm2962_publish", [('"function":"ranknmm_restore_v1_publish"',
        '"function":"' + PREFIX + 'matmul_publish"')], originals)

    f = F("command_argument", args("s", "opcode", "position", "handle"))
    s, opcode, position, handle = f.start
    bounded = allof(f, f.op("compare.eq", opcode, f.const(32)),
        f.op("compare.ge", position, f.const(1)), f.op("compare.le", position, f.const(2)))
    f.branch(bounded, "lookup", [s, opcode, position, handle], "previous", [s, opcode, position, handle])
    s, opcode, position, handle = f.block("lookup", args("s", "opcode", "position", "handle"))
    node = f.call("rankn_previous_public_node", s, handle)
    f.branch(f.op("compare.ne", node, f.const(0)), "rank", [s, opcode, position, handle, node], "zero", [])
    s, opcode, position, handle, node = f.block("rank", args("s", "opcode", "position", "handle", "node"))
    high = f.op("compare.gt", f.load(s, f.call("dptr", s, node)), f.const(4))
    f.branch(high, "input", [s, opcode, position, handle, node], "previous", [s, opcode, position, handle])
    s, opcode, position, handle, node = f.block("input", args("s", "opcode", "position", "handle", "node"))
    valid = f.own("input", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "done", [node], "previous", [s, opcode, position, handle])
    node, = f.block("done", args("node")); f.ret(node)
    s, opcode, position, handle = f.block("previous", args("s", "opcode", "position", "handle"))
    f.ret(f.own("previous_command_argument", s, opcode, position, handle))
    result(f, "zero", 0); wrap("command_argument", f)

    # Backward has its own handle resolution; the ordinary public_node
    # rank limit remains unchanged. The original command handles all other
    # graphs, including low-rank matmul and all older view families.
    f = F("backward_command", args("s", "handle", "seedhandle", "retain"))
    s, handle, seedhandle, retain = f.start
    f.branch(f.op("compare.le", retain, f.const(1)), "lookup", [s, handle, seedhandle, retain], "bad", [s])
    s, handle, seedhandle, retain = f.block("lookup", args("s", "handle", "seedhandle", "retain"))
    node = f.call("rankn_previous_public_node", s, handle)
    f.branch(f.op("compare.ne", node, f.const(0)), "select", [s, handle, seedhandle, retain, node], "zero", [])
    s, handle, seedhandle, retain, node = f.block("select", args("s", "handle", "seedhandle", "retain", "node"))
    selected = f.own("selected", s, node)
    f.branch(f.op("compare.eq", selected, f.const(1)), "seed_gate", [s, node, seedhandle, retain],
        "previous", [s, handle, seedhandle, retain])
    s, node, seedhandle, retain = f.block("seed_gate", args("s", "node", "seedhandle", "retain"))
    f.branch(f.op("compare.eq", seedhandle, f.const(0)), "execute", [s, node, f.const(0), retain],
        "seed_lookup", [s, node, seedhandle, retain])
    s, node, seedhandle, retain = f.block("seed_lookup", args("s", "node", "seedhandle", "retain"))
    seed = f.call("rankn_previous_public_node", s, seedhandle)
    f.branch(f.op("compare.ne", seed, f.const(0)), "execute", [s, node, seed, retain], "zero", [])
    s, node, seed, retain = f.block("execute", args("s", "node", "seed", "retain"))
    f.ret(f.own("backward", s, node, seed, retain))
    s, handle, seedhandle, retain = f.block("previous", args("s", "handle", "seedhandle", "retain"))
    f.ret(f.own("previous_backward_command", s, handle, seedhandle, retain))
    result(f, "zero", 0); error(f, "bad", 7); wrap("backward_command", f)

    # Only gradient-object opcode92 uses this public resolver. A nonzero
    # assignment remains unsupported by this bounded direct-leaf feature.
    f = F("gradient_public", args("s", "handle")); s, handle = f.start
    node = f.call("rankn_previous_public_node", s, handle)
    f.branch(f.op("compare.ne", node, f.const(0)), "rank", [s, handle, node], "zero", [])
    s, handle, node = f.block("rank", args("s", "handle", "node"))
    high = f.op("compare.gt", f.load(s, f.call("dptr", s, node)), f.const(4))
    f.branch(high, "leaf", [s, handle, node], "previous", [s, handle])
    s, handle, node = f.block("leaf", args("s", "handle", "node"))
    valid = f.own("leaf", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "done", [node], "previous", [s, handle])
    node, = f.block("done", args("node")); f.ret(node)
    s, handle = f.block("previous", args("s", "handle")); f.ret(f.call("public_node", s, handle))
    result(f, "zero", 0); add(f)
    change("gradient_object_command", [('"function":"public_node"',
        '"function":"' + PREFIX + 'gradient_public"')], originals)

    f = F("gradient_get_public", args("s", "handle")); s, handle = f.start
    node = f.call("rankn_previous_public_node", s, handle)
    f.branch(f.op("compare.ne", node, f.const(0)), "rank", [s, handle, node], "zero", [])
    s, handle, node = f.block("rank", args("s", "handle", "node"))
    high = f.op("compare.gt", f.load(s, f.call("dptr", s, node)), f.const(4))
    f.branch(high, "leaf", [s, handle, node], "previous", [s, handle])
    s, handle, node = f.block("leaf", args("s", "handle", "node"))
    valid = f.own("leaf", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "get", [s, node], "previous", [s, handle])
    s, node = f.block("get", args("s", "node")); f.ret(f.own("grad_get", s, node))
    s, handle = f.block("previous", args("s", "handle")); f.ret(f.own("previous_gradient_get_public", s, handle))
    result(f, "zero", 0); wrap("gradient_get_public", f)

    f = F("gradient_assign", args("s", "node", "gradient")); s, node, gradient = f.start
    high = f.op("compare.gt", f.load(s, f.call("dptr", s, node)), f.const(4))
    f.branch(high, "leaf", [s, node, gradient], "previous", [s, node, gradient])
    s, node, gradient = f.block("leaf", args("s", "node", "gradient"))
    valid = f.own("leaf", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "clear_gate", [s, node, gradient], "previous", [s, node, gradient])
    s, node, gradient = f.block("clear_gate", args("s", "node", "gradient"))
    f.branch(f.op("compare.eq", gradient, f.const(0)), "clear", [s, node], "bad", [s])
    s, node = f.block("clear", args("s", "node")); f.ret(f.own("grad_clear", s, node))
    s, node, gradient = f.block("previous", args("s", "node", "gradient"))
    f.ret(f.own("previous_gradient_assign", s, node, gradient))
    error(f, "bad", 7); wrap("gradient_assign", f)

    f = F("query_lookup", args("s", "handle")); s, handle = f.start
    node = f.call("rankn_previous_public_node", s, handle)
    f.branch(f.op("compare.ne", node, f.const(0)), "validate", [s, handle, node], "zero", [])
    s, handle, node = f.block("validate", args("s", "handle", "node"))
    valid = f.own("any", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "done", [node], "previous", [s, handle])
    node, = f.block("done", args("node")); f.ret(node)
    s, handle = f.block("previous", args("s", "handle"))
    f.ret(f.call("u1524_rankn_leaf_lookup", s, handle))
    result(f, "zero", 0); add(f)
    clone("u1524_rankn_leaf_drop_tensor", "drop_tensor", {
        "u1524_rankn_leaf_lookup": PREFIX + "query_lookup"})
    # Exact callsites keep opcode202 actions1/5, including alias validation,
    # byte-for-byte identical. Only query/read/drop actions2/3/4 are extended.
    change("u1524_rankn_leaf_command", [
        ('  lnode:u64 = call(ls,lhandle) {"function":"u1524_rankn_leaf_lookup"}',
         '  lnode:u64 = call(ls,lhandle) {"function":"' + PREFIX + 'query_lookup"}'),
        ('  released:u64 = call(rs,rhandle) {"function":"u1524_rankn_leaf_drop_tensor"}',
         '  released:u64 = call(rs,rhandle) {"function":"' + PREFIX + 'drop_tensor"}')], originals)

    # The graph selector includes rank-four outputs of rank-five vector
    # matmul. Other selected rows are fully validated rank>4 direct leaves
    # and their plain gradients; computed clones/views retain old fallbacks.
    f = F("gc_selected", args("s", "node")); s, node = f.start
    selected = f.own("selected", s, node)
    f.branch(f.op("compare.eq", selected, f.const(1)), "yes", [], "rank", [s, node])
    s, node = f.block("rank", args("s", "node"))
    high = f.op("compare.gt", f.load(s, f.call("dptr", s, node)), f.const(4))
    f.branch(high, "geometry", [s, node], "no", [])
    s, node = f.block("geometry", args("s", "node")); f.ret(f.own("any", s, node))
    result(f, "yes", 1); result(f, "no", 0); add(f)

    f = F("tensor_row_release", args("s", "node")); s, node = f.start
    selected = f.own("gc_selected", s, node)
    f.branch(f.op("compare.eq", selected, f.const(1)), "validate", [s, node], "previous", [s, node])
    s, node = f.block("validate", args("s", "node"))
    valid = f.own("any", s, node)
    f.branch(f.op("compare.eq", valid, f.const(1)), "references", [s, node], "bad", [s])
    s, node = f.block("references", args("s", "node")); p = f.call("dptr", s, node)
    unowned = f.op("compare.eq", f.load(s, p, 200), f.const(0))
    f.branch(unowned, "incoming", [s, node, p], "bad", [s])
    s, node, p = f.block("incoming", args("s", "node", "p"))
    f.branch(f.op("compare.gt", f.load(s, p, 208), f.const(0)), "held", [s, node, p], "release", [s, node])
    s, node, p = f.block("held", args("s", "node", "p"))
    plain = f.own("plain", s, node)
    census = f.call("stridedchain2414_incoming_valid", s, node)
    valid = allof(f, f.op("compare.eq", plain, f.const(1)),
        f.op("compare.eq", f.load(s, p, 400), f.const(0)),
        f.op("compare.eq", census, f.const(1)))
    f.branch(valid, "yes", [], "bad", [s])
    s, node = f.block("release", args("s", "node")); f.ret(f.own("row_release", s, node))
    s, node = f.block("previous", args("s", "node")); f.ret(f.own("previous_tensor_row_release", s, node))
    result(f, "yes", 1); error(f, "bad", 9); wrap("tensor_row_release", f)

    f = F("dtype_original_graph_node_release", args("s", "node")); s, node = f.start
    selected = f.own("gc_selected", s, node)
    f.branch(f.op("compare.eq", selected, f.const(1)), "validate", [s, node], "previous", [s, node])
    s, node = f.block("validate", args("s", "node")); p = f.call("dptr", s, node)
    references = f.op("bit.or", f.load(s, p, 200), f.load(s, p, 208))
    valid = allof(f, f.op("compare.eq", references, f.const(0)),
        f.op("compare.eq", f.own("any", s, node), f.const(1)))
    f.branch(valid, "ordered", [s, node], "bad", [s])
    s, node = f.block("ordered", args("s", "node"))
    f.ret(f.call("tb221_graph_node_release_ordered", s, node))
    s, node = f.block("previous", args("s", "node"))
    f.ret(f.own("previous_dtype_original_graph_node_release", s, node))
    error(f, "bad", 9); wrap("dtype_original_graph_node_release", f)
    return new, replacements, inverses
