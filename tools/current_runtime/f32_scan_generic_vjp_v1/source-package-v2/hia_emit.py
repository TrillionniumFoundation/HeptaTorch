from __future__ import annotations

import json


class Function:
    """Small deterministic HIA emitter. It never parses or rewrites upstream bodies."""

    def __init__(self, name, arguments, prefix="n"):
        self.name = name
        self.arguments = list(arguments)
        self.prefix = prefix
        self.serial = 0
        self.lines = [
            f"fn {name}(" + ",".join(f"start_{n}:{t}" for n, t in arguments)
            + ") -> (u64) effects(read,write,trap) entry(start)"
        ]

    def block(self, name, arguments):
        pairs = [(f"{name}_{n}", t) for n, t in arguments]
        self.lines.append(f"block {name}(" + ",".join(f"{n}:{t}" for n, t in pairs) + ")")
        return {n: f"{name}_{n}" for n, _ in arguments}

    def expression(self, operation, arguments=(), attributes=None, kind="u64"):
        name = f"{self.prefix}{self.serial}"
        self.serial += 1
        tail = "" if attributes is None else " " + json.dumps(attributes, separators=(",", ":"))
        self.lines.append(f"  {name}:{kind} = {operation}(" + ",".join(arguments) + ")" + tail)
        return name

    def constant(self, value):
        return self.expression("const", attributes={"value": value})

    def call(self, target, *arguments):
        return self.expression("call", arguments, {"function": target})

    def op(self, operation, *arguments, kind="u64"):
        return self.expression(operation, arguments, kind=kind)

    def compare(self, operation, left, right):
        return self.op("compare." + operation, left, right, kind="bool")

    def both(self, *values):
        assert values
        result = values[0]
        for value in values[1:]:
            result = self.op("bool.and", result, value, kind="bool")
        return result

    def either(self, left, right):
        return self.op("bool.or", left, right, kind="bool")

    def add(self, left, amount):
        return self.op("int.add.wrap", left, self.constant(amount))

    def read(self, state, address, offset=0):
        return self.call("getw", state, self.add(address, offset)) if offset else self.call("getw", state, address)

    def global_read(self, state, offset):
        return self.call("getw", state, self.constant(offset))

    def field(self, state, node, offset):
        return self.call("cumprodad3845_field", state, node, self.constant(offset))

    def jump(self, name, *arguments):
        self.lines.append("  jump " + name + "(" + ",".join(arguments) + ")")

    def branch(self, condition, yes, yes_arguments, no, no_arguments):
        self.lines.append(
            "  branch " + condition + " " + yes + "(" + ",".join(yes_arguments) + ") "
            + no + "(" + ",".join(no_arguments) + ")"
        )

    def ret(self, value):
        self.lines.append(f"  ret({value})")

    def finish(self):
        return "\n".join(self.lines + ["end", ""])

    def error(self, name, code):
        v = self.block(name, [("s", "mutbuf")])
        self.ret(self.call("terror", v["s"], self.constant(code)))

    def zero(self):
        self.block("zero", [])
        self.ret(self.constant(0))


S = ("s", "mutbuf")
N = ("node", "u64")
P = ("parent", "u64")
U = lambda name: (name, "u64")
