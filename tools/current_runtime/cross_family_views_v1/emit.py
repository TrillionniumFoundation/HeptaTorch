#!/usr/bin/env python3
"""Author the bounded mixed-provenance view contract as native HIA SSA.

No Python function here executes the tensor calculation.  It emits native
functions and exact whole-body adaptations from the fixed 2191 source.
"""
import json
import re

PREFIX = "cross217220_"
MODE = 223
OPCODE = 2300
MAGIC_220 = 0x4849414348323231
MAGIC_217 = 0x4849414358323137


class F:
    def __init__(self, name, types):
        self.name = name
        self.i = 0
        self.types = {}
        self.rows = []
        self.targets = set()
        self.defined = set()
        self.args = self.block("start", types, first=True)

    def fresh(self, dtype):
        value = "cx" + str(self.i)
        self.i += 1
        self.types[value] = dtype
        return value

    def block(self, name, types=(), first=False):
        if name in self.defined:
            raise ValueError("duplicate block " + name)
        self.defined.add(name)
        values = [self.fresh(t) for t in types]
        args = ",".join(v + ":" + self.types[v] for v in values)
        if first:
            self.rows.append("fn " + self.name + "(" + args + ") -> (u64) effects(read,write,trap) entry(start)")
        self.rows.append("block " + name + "(" + args + ")")
        return values

    def val(self, dtype, op, *args, attrs=None):
        value = self.fresh(dtype)
        text = "  " + value + ":" + dtype + " = " + op + "(" + ",".join(args) + ")"
        if attrs is not None:
            text += " " + json.dumps(attrs, separators=(",", ":"))
        self.rows.append(text)
        return value

    def c(self, value):
        return self.val("u64", "const", attrs={"value": value})

    def call(self, name, *args):
        return self.val("u64", "call", *args, attrs={"function": name})

    def op(self, name, left, right):
        return self.val("u64", name, left, right)

    def cmp(self, name, left, right):
        return self.val("bool", "compare." + name, left, right)

    def both(self, *values):
        result = values[0]
        for value in values[1:]:
            result = self.val("bool", "bool.and", result, value)
        return result

    def either(self, left, right):
        return self.val("bool", "bool.or", left, right)

    def at(self, pointer, offset):
        return self.op("int.add.wrap", pointer, self.c(offset))

    def get(self, state, pointer, offset=0):
        return self.call("getw", state, self.at(pointer, offset)) if offset else self.call("getw", state, pointer)

    def put(self, state, pointer, offset, value):
        return self.call("putw", state, self.at(pointer, offset), value)

    def br(self, condition, yes, yes_args, no, no_args):
        self.targets.update((yes, no))
        self.rows.append("  branch " + condition + " " + yes + "(" + ",".join(yes_args) + ") " + no + "(" + ",".join(no_args) + ")")

    def jump(self, name, args=()):
        self.targets.add(name)
        self.rows.append("  jump " + name + "(" + ",".join(args) + ")")

    def req(self, condition, carry, bad="zero", bad_args=()):
        name = "ok" + str(self.i)
        self.br(condition, name, carry, bad, bad_args)
        return self.block(name, [self.types[value] for value in carry])

    def ret(self, value):
        self.rows.append("  ret(" + value + ")")

    def finish(self):
        for name in sorted(self.targets - self.defined):
            if name in ("zero", "yes"):
                self.block(name)
                self.ret(self.c(int(name == "yes")))
            elif name.startswith("error"):
                state, = self.block(name, ["mutbuf"])
                self.ret(self.call("terror", state, self.c(int(name[5:]))))
            else:
                raise ValueError(("undefined block", self.name, name))
        return "\n".join(self.rows) + "\nend\n"


def renamed(body, old, new):
    start = "fn " + old + "("
    if not body.startswith(start):
        raise ValueError("exact function header " + old)
    return "fn " + new + "(" + body[len(start):]


def change(body, old, new, count=1):
    if body.count(old) != count:
        raise ValueError(("exact complete adaptation", old, count, body.count(old)))
    return body.replace(old, new)


def mode_wrapper(name, types, common):
    f = F(name, types)
    args = f.args
    state = next(v for v in args if f.types[v] == "mutbuf")
    family = f.call("ua_family", state)
    f.br(f.cmp("eq", family, f.c(MODE)), "common", args, "previous", args)
    common_args = f.block("common", types)
    f.ret(f.call(common, *common_args))
    prior_args = f.block("previous", types)
    f.ret(f.call(PREFIX + "previous_" + name, *prior_args))
    return f.finish()


def emitted_helpers():
    out = []
    f = F(PREFIX + "metadata", ["mutbuf", "u64"])
    s, node = f.args
    s, node = f.req(f.both(f.cmp("gt", node, f.c(0)), f.cmp("lt", node, f.get(s, f.c(8)))), [s, node])
    p = f.call("dptr", s, node)
    s, node, p = f.req(f.both(f.cmp("eq", f.get(s, p, 304), f.c(1)),
        f.cmp("gt", f.get(s, p), f.c(4)), f.cmp("le", f.get(s, p), f.c(64)),
        f.cmp("eq", f.get(s, p, 40), f.c(44))), [s, node, p])
    metadata = f.call("private_hold", s, f.get(s, p, 272), f.c(64))
    s, node, p, metadata = f.req(f.cmp("ne", metadata, f.c(0)), [s, node, p, metadata])
    magic = f.get(s, metadata)
    valid = f.both(f.either(f.cmp("eq", magic, f.c(MAGIC_217)), f.cmp("eq", magic, f.c(MAGIC_220))),
        f.cmp("eq", f.get(s, metadata, 8), f.c(1)),
        f.cmp("eq", f.get(s, metadata, 16), node),
        f.cmp("eq", f.get(s, metadata, 24), f.get(s, p, 320)),
        f.cmp("eq", f.get(s, metadata, 32), f.get(s, p, 48)),
        f.cmp("eq", f.get(s, metadata, 56), f.get(s, p, 640)))
    f.ret(f.val("u64", "select", valid, metadata, f.c(0)))
    out.append(f.finish())

    f = F(PREFIX + "view_meta", ["mutbuf", "u64"])
    s, node = f.args
    metadata = f.call(PREFIX + "previous_tb221_view_meta", s, node)
    s, node, metadata = f.req(f.cmp("ne", metadata, f.c(0)), [s, node, metadata])
    good = f.both(f.cmp("eq", f.call(PREFIX + "canonical", s, node), f.c(1)),
        f.cmp("le", f.get(s, metadata, 48), f.c(8)))
    f.ret(f.val("u64", "select", good, metadata, f.c(0)))
    out.append(f.finish())

    f = F(PREFIX + "leaf_valid", ["mutbuf", "u64"])
    s, node = f.args
    old = f.call(PREFIX + "previous_tb221_leaf_valid", s, node)
    s, node = f.req(f.cmp("eq", old, f.c(1)), [s, node])
    f.ret(f.call(PREFIX + "exact_storage", s, node))
    out.append(f.finish())

    f = F(PREFIX + "chain_current", ["mutbuf", "u64"])
    s, node = f.args
    leaf = f.call("tb221_source_leaf", s, node, f.c(1))
    s, leaf = f.req(f.cmp("ne", leaf, f.c(0)), [s, leaf])
    f.ret(f.call(PREFIX + "leaf_contract", s, leaf))
    out.append(f.finish())

    f = F(PREFIX + "attach217", ["mutbuf", "u64", "u64"])
    s, node, parent = f.args
    leaf = f.call("tb221_source_leaf", s, parent, f.c(1))
    s, node, parent, leaf = f.req(f.cmp("ne", leaf, f.c(0)), [s, node, parent, leaf], "error7", [s])
    p = f.call("dptr", s, node)
    good = f.both(f.cmp("eq", f.call(PREFIX + "canonical", s, node), f.c(1)),
        f.cmp("eq", f.call("tb221_contains", s, parent, node), f.c(1)),
        f.cmp("eq", f.get(s, p, 272), f.c(0)))
    s, node, parent, leaf, p = f.req(good, [s, node, parent, leaf, p], "error7", [s])
    f.br(f.cmp("eq", parent, leaf), "first", [s, node, parent, leaf, p], "deeper", [s, node, parent, leaf, p])
    s, node, parent, leaf, p = f.block("first", ["mutbuf"] + ["u64"] * 4)
    f.jump("allocate", [s, node, parent, leaf, p, f.c(1)])
    s, node, parent, leaf, p = f.block("deeper", ["mutbuf"] + ["u64"] * 4)
    prior = f.call("tb221_metadata", s, parent)
    s, node, parent, leaf, p, prior = f.req(f.cmp("ne", prior, f.c(0)), [s, node, parent, leaf, p, prior], "error9", [s])
    depth = f.get(s, prior, 48)
    s, node, parent, leaf, p, depth = f.req(f.cmp("lt", depth, f.c(8)), [s, node, parent, leaf, p, depth], "error7", [s])
    f.jump("allocate", [s, node, parent, leaf, p, f.op("int.add.wrap", depth, f.c(1))])
    s, node, parent, leaf, p, depth = f.block("allocate", ["mutbuf"] + ["u64"] * 5)
    metadata = f.call("alloc", s, f.c(64))
    hold = f.get(s, f.c(80))
    good = f.both(f.cmp("ne", metadata, f.c(0)), f.cmp("eq", f.get(s, f.c(0)), f.c(0)))
    s, node, parent, leaf, p, depth, metadata, hold = f.req(good, [s, node, parent, leaf, p, depth, metadata, hold])
    pp = f.call("dptr", s, parent)
    for offset, value in ((0, f.c(MAGIC_217)), (8, f.c(1)), (16, node), (24, f.get(s, p, 320)),
                          (32, parent), (40, f.get(s, pp, 320)), (48, depth), (56, leaf)):
        f.put(s, metadata, offset, value)
    f.put(s, p, 272, hold)
    valid_leaf = f.call("tb221_chain_leaf", s, node, f.c(1))
    s, = f.req(f.cmp("eq", valid_leaf, leaf), [s], "error9", [s])
    f.ret(f.c(1))
    out.append(f.finish())

    f = F(PREFIX + "backward", ["mutbuf", "u64", "u64"])
    s, node, seed = f.args
    leaf = f.call("tb221_chain_leaf", s, node, f.c(1))
    s, node, seed, leaf = f.req(f.cmp("ne", leaf, f.c(0)), [s, node, seed, leaf], "error7", [s])
    stable = f.call(PREFIX + "leaf_contract", s, leaf)
    s, node, seed, leaf = f.req(f.cmp("eq", stable, f.c(1)), [s, node, seed, leaf], "error7", [s])
    result = f.call("tb221_backward", s, node, seed)
    s, leaf = f.req(f.cmp("eq", result, f.c(1)), [s, leaf])
    stable = f.call(PREFIX + "leaf_contract", s, leaf)
    s, = f.req(f.cmp("eq", stable, f.c(1)), [s], "error9", [s])
    f.ret(f.c(1))
    out.append(f.finish())

    f = F(PREFIX + "leaf_lookup", ["mutbuf", "u64"])
    s, handle = f.args
    node = f.call("tb221_leaf_lookup", s, handle)
    s, node = f.req(f.cmp("ne", node, f.c(0)), [s, node])
    valid = f.call(PREFIX + "leaf_contract", s, node)
    s, node = f.req(f.cmp("eq", valid, f.c(1)), [s, node], "error7", [s])
    f.ret(node)
    out.append(f.finish())

    f = F(PREFIX + "gradient_lookup", ["mutbuf", "u64"])
    s, handle = f.args
    node = f.call("tb220_gradient_lookup", s, handle)
    s, node = f.req(f.cmp("ne", node, f.c(0)), [s, node])
    valid = f.call(PREFIX + "gradient_contract", s, node)
    s, node = f.req(f.cmp("eq", valid, f.c(1)), [s, node], "error7", [s])
    f.ret(node)
    out.append(f.finish())

    f = F(PREFIX + "create220", ["readbuf", "mutbuf", "u64", "u64", "u64"])
    r, s, offset, length, parent = f.args
    leaf = f.call("tb221_source_leaf", s, parent, f.c(1))
    r, s, offset, length, parent, leaf = f.req(f.cmp("ne", leaf, f.c(0)), [r, s, offset, length, parent, leaf], "error7", [s])
    valid = f.call(PREFIX + "leaf_contract", s, leaf)
    r, s, offset, length, parent = f.req(f.cmp("eq", valid, f.c(1)), [r, s, offset, length, parent], "error7", [s])
    f.ret(f.call("tb221_create", r, s, offset, length, parent))
    out.append(f.finish())
    return out


def adapt_create217(body):
    result = renamed(body, "tad218_create_view", PREFIX + "create217")
    result = change(result, '"function":"tad218_chain_current"', '"function":"cross217220_chain_current"', 2)
    result = change(result, '"function":"u1542_rankn_adview_alias_from_wire"', '"function":"tb221_alias_from_wire"')
    result = change(result, "branch av37 ok3(av25,av26) bad(av25)", "branch av37 ok3(av25,av26,av27) bad(av25)")
    result = change(result, "block ok3(av38:mutbuf,av39:u64)\n  av40:u64 = call(av38,av39) {\"function\":\"cross217220_chain_current\"}",
        "block ok3(av38:mutbuf,av39:u64,cx_parent:u64)\n  av40:u64 = call(av38,av39,cx_parent) {\"function\":\"cross217220_attach217\"}")
    return result


def adapt_command(body):
    result = renamed(body, "tb221_command", PREFIX + "command")
    for old, new in (("tb221_emit_response", PREFIX + "emit_response"),
                     ("tb221_backward", PREFIX + "backward"),
                     ("tb221_leaf_lookup", PREFIX + "leaf_lookup"),
                     ("tb220_gradient_lookup", PREFIX + "gradient_lookup"),
                     ("tb221_create", PREFIX + "create220")):
        result = result.replace('"function":"' + old + '"', '"function":"' + new + '"')
    result = change(result, '  b44:u64 = const() {"value":10}', '  b44:u64 = const() {"value":11}')
    result = change(result,
        "  branch b59 create(b49,b50,b51,b52,b53,b55,b56,b57) classify(b50,b51,b52,b54,b55,b56,b57)\n",
        "  branch b59 create(b49,b50,b51,b52,b53,b55,b56,b57) choose217(b49,b50,b51,b52,b53,b54,b55,b56,b57)\n"
        "block choose217(k0:readbuf,k1:mutbuf,k2:mutbuf,k3:u64,k4:u64,k5:u64,k6:u64,k7:u64,k8:u64)\n"
        "  k9:u64 = const() {\"value\":11}\n"
        "  k10:bool = compare.eq(k5,k9)\n"
        "  branch k10 c217create(k0,k1,k2,k3,k4,k6,k7,k8) classify(k1,k2,k3,k5,k6,k7,k8)\n")
    start = result.index("block create(")
    stop = result.index("block classify(")
    extra = result[start:stop]
    for old, new in (("create", "c217create"), ("ok71", "c217ok71"), ("ok81", "c217ok81")):
        extra = re.sub(r"\b" + old + r"\b", new, extra)
    extra = re.sub(r"\bb([0-9]+)\b", r"c217b\1", extra)
    extra = change(extra, '"function":"cross217220_create220"', '"function":"cross217220_create217"')
    result = result[:stop] + extra + result[stop:]
    return result


def adapt_header(body):
    return change(body,
        "  v21:bool = bool.or(v15,v20)\n",
        "  cross_mode:u64 = const() {\"value\":223}\n"
        "  cross_allowed:bool = compare.eq(v13,cross_mode)\n"
        "  cross_prior:bool = bool.or(v15,v20)\n"
        "  v21:bool = bool.or(cross_prior,cross_allowed)\n")


def adapt_frame(body):
    result = change(body, "  v11:bool = bool.or(v5,v10)\n",
        "  cross_mode:u64 = const() {\"value\":223}\n"
        "  cross_allowed:bool = compare.eq(v3,cross_mode)\n"
        "  cross_prior:bool = bool.or(v5,v10)\n"
        "  v11:bool = bool.or(cross_prior,cross_allowed)\n")
    return change(result, "  v51:u64 = select(v41,v47,v50)\n",
        "  cross_opcode:u64 = const() {\"value\":2300}\n"
        "  cross_selected:bool = compare.eq(v33,cross_opcode)\n"
        "  cross_family:u64 = const() {\"value\":223}\n"
        "  cross_legacy:u64 = select(v41,v47,v50)\n"
        "  v51:u64 = select(cross_selected,cross_family,cross_legacy)\n")


def command_gateway():
    types = ["readbuf", "mutbuf", "mutbuf", "u64", "u64", "u64"]
    f = F("command", types)
    r, response, state, at, to, length = f.args
    mode = f.call("ua_family", state)
    f.br(f.cmp("eq", mode, f.c(MODE)), "common", f.args, "previous", f.args)
    r, response, state, at, to, length = f.block("previous", types)
    f.ret(f.call(PREFIX + "previous_command", r, response, state, at, to, length))
    r, response, state, at, to, length = f.block("common", types)
    opcode = f.call("getr", r, at)
    f.br(f.cmp("eq", opcode, f.c(OPCODE)), "cross", [r, response, state, at, to, length], "base", [r, response, state, at, to, length])
    r, response, state, at, to, length = f.block("base", types)
    f.ret(f.call("ua2019_command", r, response, state, at, to, length))
    r, response, state, at, to, length = f.block("cross", types)
    result = f.call(PREFIX + "command", r, response, state, at, to, length)
    status = f.get(state, f.c(0))
    f.br(f.cmp("eq", status, f.c(0)), "claim", [state, result], "return", [result])
    state, result = f.block("claim", ["mutbuf", "u64"])
    control = f.get(state, f.c(4088))
    claimed = f.op("bit.or", control, f.c(512))
    f.put(state, f.c(0), 4088, claimed)
    f.jump("return", [result])
    result, = f.block("return", ["u64"])
    f.ret(result)
    return f.finish()


COMMON_GATEWAYS = {
    "dtype_original_gradient_audit": ([], "ua2071_dtype_original_gradient_audit"),
    "dtype_original_graph_node_release": (["u64"], "ua2071_dtype_original_graph_node_release"),
    "gradient_binding": (["u64"], "ua2071_gradient_binding"),
    "gradient_reference_release": (["u64", "u64"], "ua2071_gradient_reference_release"),
    "gradient_reference_retain": (["u64", "u64"], "ua2071_gradient_reference_retain"),
    "gradient_shape_matches": (["u64", "u64"], "ua2019_gradient_shape_matches"),
    "private_tensor": (["u64", "u64"], "ua2019_private_tensor"),
    "rankn_descriptor_valid": (["u64"], "ua2019_rankn_descriptor_valid"),
    "scalar_previous_dtype_audit": ([], "ua2019_scalar_previous_dtype_audit"),
    "tensor_row_release": (["u64"], "ua2071_tensor_row_release"),
    "u1542_rankn_adview_base_valid": (["u64"], "ua2071_u1542_rankn_adview_base_valid"),
    "u1542_rankn_adview_descriptor_valid": (["u64"], "ua2019_u1542_rankn_adview_descriptor_valid"),
    "u1542_rankn_adview_or_original_descriptor_valid": (["u64"], "ua2071_u1542_rankn_adview_or_original_descriptor_valid"),
    "u1542_rankn_adview_public_state_valid": (["u64"], "ua2019_u1542_rankn_adview_public_state_valid"),
    "tb221_metadata": (["u64"], PREFIX + "metadata"),
    "tb221_view_meta": (["u64"], PREFIX + "view_meta"),
    "tb221_leaf_valid": (["u64"], PREFIX + "leaf_valid"),
}


def generate(parent):
    additions = emitted_helpers()
    replacements = {}
    for name, (tail, common) in COMMON_GATEWAYS.items():
        additions.append(renamed(parent[name], name, PREFIX + "previous_" + name))
        replacements[name] = mode_wrapper(name, ["mutbuf"] + tail, common)
    additions.append(renamed(parent["command"], "command", PREFIX + "previous_command"))
    replacements["command"] = command_gateway()
    additions.append(renamed(parent["state_header"], "state_header", PREFIX + "previous_state_header"))
    additions.append(renamed(parent["ua_frame_family"], "ua_frame_family", PREFIX + "previous_ua_frame_family"))
    replacements["state_header"] = adapt_header(parent["state_header"])
    replacements["ua_frame_family"] = adapt_frame(parent["ua_frame_family"])
    additions.append(adapt_create217(parent["tad218_create_view"]))
    additions.append(adapt_command(parent["tb221_command"]))
    response = renamed(parent["tb221_emit_response"], "tb221_emit_response", PREFIX + "emit_response")
    response = change(response, '{"value":221}', '{"value":2300}')
    additions.append(response)
    return replacements, additions
