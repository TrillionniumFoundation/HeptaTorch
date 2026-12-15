#!/usr/bin/env python3
"""Emit native HIA gateways for two isolated autograd session families."""
import json

FAMILY_OFFSET = 4088
PENDING = 256
CLAIM = 512
INVALID = 18446744073709551615
CHANGED2071 = (
    "command", "tensor_row_release", "gradient_binding",
    "gradient_reference_retain", "gradient_reference_release",
    "dtype_original_graph_node_release", "dtype_original_gradient_audit",
    "u1542_rankn_adview_base_valid",
    "u1542_rankn_adview_or_original_descriptor_valid",
)
CHANGED2077 = (
    "command", "tensor_row_release", "private_tensor", "gradient_shape_matches",
    "scalar_previous_dtype_audit", "rankn_descriptor_valid",
    "u1542_rankn_adview_base_valid", "u1542_rankn_adview_descriptor_valid",
    "u1542_rankn_adview_public_state_valid",
)
SIGNATURES = {
    "command": ("readbuf", "mutbuf", "mutbuf", "u64", "u64", "u64"),
    "dtype_original_gradient_audit": ("mutbuf",),
    "dtype_original_graph_node_release": ("mutbuf", "u64"),
    "gradient_binding": ("mutbuf", "u64"),
    "gradient_reference_release": ("mutbuf", "u64", "u64"),
    "gradient_reference_retain": ("mutbuf", "u64", "u64"),
    "gradient_shape_matches": ("mutbuf", "u64", "u64"),
    "private_tensor": ("mutbuf", "u64", "u64"),
    "rankn_descriptor_valid": ("mutbuf", "u64"),
    "scalar_previous_dtype_audit": ("mutbuf",),
    "tensor_row_release": ("mutbuf", "u64"),
    "u1542_rankn_adview_base_valid": ("mutbuf", "u64"),
    "u1542_rankn_adview_descriptor_valid": ("mutbuf", "u64"),
    "u1542_rankn_adview_or_original_descriptor_valid": ("mutbuf", "u64"),
    "u1542_rankn_adview_public_state_valid": ("mutbuf", "u64"),
}


class F:
    def __init__(self, name, types, result="u64"):
        self.name, self.result, self.i = name, result, 0
        self.rows, self.types = [], {}
        self.targets, self.defined = set(), set()
        self.args = self.block("start", types, first=True)

    def fresh(self, typ):
        v = "v" + str(self.i)
        self.i += 1
        self.types[v] = typ
        return v

    def block(self, name, types=(), first=False):
        if name in self.defined:
            raise ValueError("duplicate block " + name)
        self.defined.add(name)
        vs = [self.fresh(t) for t in types]
        params = ",".join(v + ":" + self.types[v] for v in vs)
        if first:
            self.rows.append("fn " + self.name + "(" + params + ") -> (" + self.result
                             + ") effects(read,write,trap) entry(start)")
        self.rows.append("block " + name + "(" + params + ")")
        return vs

    def val(self, typ, op, *args, attrs=None):
        v = self.fresh(typ)
        row = "  " + v + ":" + typ + " = " + op + "(" + ",".join(args) + ")"
        if attrs is not None:
            row += " " + json.dumps(attrs, separators=(",", ":"))
        self.rows.append(row)
        return v

    def c(self, n):
        return self.val("u64", "const", attrs={"value": n})

    def call(self, name, *args, result="u64"):
        return self.val(result, "call", *args, attrs={"function": name})

    def cmp(self, op, a, b):
        return self.val("bool", "compare." + op, a, b)

    def either(self, a, b):
        return self.val("bool", "bool.or", a, b)

    def br(self, cond, yes, ya, no, na):
        self.targets.update((yes, no))
        self.rows.append("  branch " + cond + " " + yes + "(" + ",".join(ya)
                         + ") " + no + "(" + ",".join(na) + ")")

    def jump(self, name, args=()):
        self.targets.add(name)
        self.rows.append("  jump " + name + "(" + ",".join(args) + ")")

    def ret(self, value):
        self.rows.append("  ret(" + value + ")")

    def finish(self):
        if self.targets - self.defined:
            raise ValueError("undefined blocks: " + str(self.targets - self.defined))
        return ("\n".join(self.rows) + "\nend\n").encode()


def build():
    out = {}
    f = F("ua_family", ("mutbuf",))
    s, = f.args
    word = f.call("getw", s, f.c(FAMILY_OFFSET))
    f.ret(f.val("u64", "bit.and", word, f.c(255)))
    out[f.name] = f.finish()

    # Each gateway chooses exactly one complete historical body. No predicate
    # result is combined with another family's result.
    for name, types in SIGNATURES.items():
        f = F(name, types)
        args = f.args
        state = args[2] if name == "command" else args[0]
        mode = f.call("ua_family", state)
        f.br(f.cmp("eq", mode, f.c(220)), "ieee", args, "classify", args + [mode])
        aa = f.block("ieee", types)
        alias = ("ua2071_" if name in CHANGED2071 else "ua2019_") + name
        value = f.call(alias, *aa)
        if name == "command":
            f.jump("complete", aa + [value])
        else:
            f.ret(value)
        bb = f.block("classify", types + ("u64",))
        f.br(f.cmp("eq", bb[-1], f.c(217)), "chain", bb[:-1], "base", bb[:-1])
        cc = f.block("chain", types)
        alias = ("ua2077_" if name in CHANGED2077 else "ua2019_") + name
        value = f.call(alias, *cc)
        if name == "command":
            f.jump("complete", cc + [value])
        else:
            f.ret(value)
        dd = f.block("base", types)
        value = f.call("ua2019_" + name, *dd)
        if name == "command":
            f.jump("complete", dd + [value])
            r, o, s, rec, at, floor, result = f.block("complete", types + ("u64",))
            status = f.call("getw", s, f.c(0))
            f.br(f.cmp("eq", status, f.c(0)), "effect", [r, o, s, rec, at, result],
                 "return", [result])
            r, o, s, rec, at, result = f.block("effect", ("readbuf", "mutbuf", "mutbuf", "u64", "u64", "u64"))
            # Both the input record and the 32-byte successful response are
            # bounded by the unchanged entry/command routines. A missing grad
            # and a no-op clear create no family-specific state. Ordinary
            # metadata/value reads likewise must not change the committed mode.
            opcode = f.call("getr", r, rec)
            action = f.call("getr", r, f.val("u64", "int.add.wrap", rec, f.c(16)))
            value = f.call("getw", o, f.val("u64", "int.add.wrap", at, f.c(16)))
            autograd = f.either(f.cmp("eq", opcode, f.c(217)),
                               f.either(f.cmp("eq", opcode, f.c(220)), f.cmp("eq", opcode, f.c(221))))
            create_or_release = f.either(f.cmp("eq", action, f.c(1)),
                                        f.either(f.cmp("eq", action, f.c(6)),
                                                 f.either(f.cmp("eq", action, f.c(7)), f.cmp("eq", action, f.c(10)))))
            publish = f.val("bool", "bool.and", f.cmp("eq", action, f.c(2)),
                            f.cmp("ne", value, f.c(0)))
            effect = f.val("bool", "bool.and", autograd, f.either(create_or_release, publish))
            effect = f.either(effect, f.either(f.cmp("eq", opcode, f.c(168)), f.cmp("eq", opcode, f.c(218))))
            word = f.call("getw", s, f.c(FAMILY_OFFSET))
            pending = f.cmp("ne", f.val("u64", "bit.and", word, f.c(PENDING)), f.c(0))
            f.br(f.val("bool", "bool.and", effect, pending), "claim", [s, word, result],
                 "return", [result])
            s, word, result = f.block("claim", ("mutbuf", "u64", "u64"))
            f.call("putw", s, f.c(FAMILY_OFFSET), f.val("u64", "bit.or", word, f.c(CLAIM)))
            f.jump("return", [result])
            result, = f.block("return", ("u64",))
            f.ret(result)
        else:
            f.ret(value)
        out[f.name] = f.finish()

    # Called only after the fixed frame_valid predicate. Scan the entire bounded
    # record array without changing any state. 168 belongs to the 2077 parent.
    f = F("ua_frame_family", ("readbuf", "mutbuf"))
    r, s = f.args
    mode = f.call("getw", s, f.c(FAMILY_OFFSET))
    valid = f.either(f.cmp("eq", mode, f.c(0)),
                     f.either(f.cmp("eq", mode, f.c(217)), f.cmp("eq", mode, f.c(220))))
    f.br(valid, "scan", [r, mode], "bad", [])
    r, mode = f.block("scan", ("readbuf", "u64"))
    count = f.call("getr", r, f.c(8))
    f.jump("loop", [r, count, f.c(0), mode, f.c(0)])
    r, count, index, mode, touched = f.block("loop", ("readbuf", "u64", "u64", "u64", "u64"))
    f.br(f.cmp("lt", index, count), "record", [r, count, index, mode, touched],
         "done", [mode, touched])
    r, count, index, mode, touched = f.block("record", ("readbuf", "u64", "u64", "u64", "u64"))
    at = f.val("u64", "int.add.wrap", f.c(32), f.val("u64", "int.mul.wrap", index, f.c(64)))
    opcode = f.call("getr", r, at)
    chain = f.either(f.cmp("eq", opcode, f.c(168)),
                     f.either(f.cmp("eq", opcode, f.c(217)), f.cmp("eq", opcode, f.c(218))))
    ieee = f.either(f.cmp("eq", opcode, f.c(220)), f.cmp("eq", opcode, f.c(221)))
    requested = f.val("u64", "select", chain, f.c(217),
                      f.val("u64", "select", ieee, f.c(220), f.c(0)))
    f.br(f.cmp("eq", requested, f.c(0)), "next", [r, count, index, mode, touched],
         "selected", [r, count, index, mode, requested])
    r, count, index, mode, requested = f.block("selected", ("readbuf", "u64", "u64", "u64", "u64"))
    compatible = f.either(f.cmp("eq", mode, f.c(0)), f.cmp("eq", mode, requested))
    f.br(compatible, "next", [r, count, index, requested, f.c(1)], "bad", [])
    r, count, index, mode, touched = f.block("next", ("readbuf", "u64", "u64", "u64", "u64"))
    f.jump("loop", [r, count, f.val("u64", "int.add.wrap", index, f.c(1)), mode, touched])
    mode, touched = f.block("done", ("u64", "u64"))
    pending = f.val("u64", "bit.or", mode, f.c(PENDING))
    f.ret(f.val("u64", "select", f.cmp("ne", touched, f.c(0)), pending, mode))
    f.block("bad")
    f.ret(f.c(INVALID))
    out[f.name] = f.finish()

    # The external owners module passes a private trial buffer to entry. A
    # pending family becomes committed only after a successful whole frame
    # containing a successful state-introducing/release operation. Read-only
    # and empty-clear frames restore the previously committed selector.
    types = ("readbuf", "mutbuf", "mutbuf", "mutbuf")
    f = F("entry", types, "u32")
    r, o, s, rng = f.args
    outlen = f.val("u64", "int.cast", f.val("usize", "buffer.len", o), attrs={"mode": "wrap"})
    f.br(f.cmp("lt", outlen, f.c(32)), "original", [r, o, s, rng], "frame", [r, o, s, rng])
    r, o, s, rng = f.block("frame", types)
    status = f.call("frame_valid", r)
    f.br(f.cmp("eq", status, f.c(0)), "state", [r, o, s, rng], "original", [r, o, s, rng])
    r, o, s, rng = f.block("state", types)
    size = f.val("u64", "int.cast", f.val("usize", "buffer.len", s), attrs={"mode": "wrap"})
    f.br(f.cmp("ge", size, f.c(4096)), "preflight", [r, o, s, rng], "refuse", [o])
    r, o, s, rng = f.block("preflight", types)
    previous = f.call("getw", s, f.c(FAMILY_OFFSET))
    mode = f.call("ua_frame_family", r, s)
    f.br(f.cmp("ne", mode, f.c(INVALID)), "run", [r, o, s, rng, mode, previous], "refuse", [o])
    r, o, s, rng, mode, previous = f.block("run", types + ("u64", "u64"))
    f.call("putw", s, f.c(FAMILY_OFFSET), mode)
    result = f.call("ua2019_entry", r, o, s, rng, result="u32")
    status = f.call("getw", o, f.c(24))
    f.br(f.cmp("eq", status, f.c(0)), "success", [s, previous, result], "return", [result])
    s, previous, result = f.block("success", ("mutbuf", "u64", "u32"))
    word = f.call("getw", s, f.c(FAMILY_OFFSET))
    family = f.val("u64", "bit.and", word, f.c(255))
    claimed = f.cmp("ne", f.val("u64", "bit.and", word, f.c(CLAIM)), f.c(0))
    committed = f.val("u64", "select", claimed, family, previous)
    f.call("putw", s, f.c(FAMILY_OFFSET), committed)
    f.jump("return", [result])
    result, = f.block("return", ("u32",))
    f.ret(result)
    r, o, s, rng = f.block("original", types)
    f.ret(f.call("ua2019_entry", r, o, s, rng, result="u32"))
    o, = f.block("refuse", ("mutbuf",))
    size = f.call("reply_error", o, f.c(7))
    f.ret(f.val("u32", "int.cast", size, attrs={"mode": "wrap"}))
    out[f.name] = f.finish()

    # Preserve every old state_header check. Pending selectors cannot escape
    # through the older targeted-gradient semantic-error commit path.
    f = F("state_header", ("mutbuf",))
    s, = f.args
    prior = f.call("ua2019_state_header", s)
    f.br(f.cmp("eq", prior, f.c(0)), "size", [s], "previous", [prior])
    prior, = f.block("previous", ("u64",))
    f.ret(prior)
    s, = f.block("size", ("mutbuf",))
    size = f.val("u64", "int.cast", f.val("usize", "buffer.len", s), attrs={"mode": "wrap"})
    f.br(f.cmp("eq", size, f.c(0)), "empty", [], "family", [s])
    f.block("empty")
    f.ret(f.c(0))
    s, = f.block("family", ("mutbuf",))
    mode = f.call("getw", s, f.c(FAMILY_OFFSET))
    valid = f.either(f.cmp("eq", mode, f.c(0)),
                     f.either(f.cmp("eq", mode, f.c(217)), f.cmp("eq", mode, f.c(220))))
    f.ret(f.val("u64", "select", valid, f.c(0), f.c(7)))
    out[f.name] = f.finish()
    return out


if __name__ == "__main__":
    from pathlib import Path
    Path(__file__).with_name("gateways.hepta").write_bytes(b"".join(build().values()))
