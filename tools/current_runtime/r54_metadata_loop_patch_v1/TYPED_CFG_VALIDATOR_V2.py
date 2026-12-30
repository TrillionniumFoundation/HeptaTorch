"""Small typed HIA interpreter for explicitly bounded source-cut checks.

The interpreter executes HIA instructions, including byte loads/stores.  Its
caller lists every external model boundary; it never claims native execution.
"""
import json
import re
from functools import lru_cache

MASK = (1 << 64) - 1
HEAD = re.compile(r"fn ([A-Za-z0-9_]+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([A-Za-z0-9_]+)\)")
BLOCK = re.compile(r"block ([A-Za-z0-9_]+)\(([^\n]*)\)")
ASSIGN = re.compile(r"  ([A-Za-z0-9_]+):([A-Za-z0-9_]+) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?")
STORE = re.compile(r"  _ = buffer.store\(([^)]*)\)")
EDGE = re.compile(r"([A-Za-z0-9_]+)\(([^)]*)\)")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def arguments(raw):
    return [] if raw == "" else raw.split(",")


def params(raw):
    result = [tuple(item.split(":")) for item in arguments(raw)]
    need(all(len(item) == 2 for item in result), "typed parameters")
    return result


def signature(raw):
    m = HEAD.match(raw.splitlines()[0])
    need(m is not None, "function header")
    return {"name": m[1], "params": params(m[2]), "returns": arguments(m[3]),
            "effects": arguments(m[4]), "entry": m[5]}


@lru_cache(maxsize=256)
def parse(raw):
    header = signature(raw)
    lines = raw.splitlines()
    need(lines[-1] == "end", "whole function terminator")
    blocks = {}
    current = None
    for line in lines[1:-1]:
        bm = BLOCK.fullmatch(line)
        if bm:
            need(bm[1] not in blocks, "duplicate block")
            current = {"params": params(bm[2]), "instructions": []}
            blocks[bm[1]] = current
            continue
        need(current is not None, "instruction before block")
        am = ASSIGN.fullmatch(line)
        if am:
            current["instructions"].append(("assign", am[1], am[2], am[3], arguments(am[4]), json.loads(am[5]) if am[5] else {}))
        elif STORE.fullmatch(line):
            current["instructions"].append(("store", arguments(STORE.fullmatch(line)[1])))
        elif line.startswith("  jump "):
            m = EDGE.fullmatch(line[7:])
            need(m is not None, "jump syntax")
            current["instructions"].append(("jump", m[1], arguments(m[2])))
        elif line.startswith("  branch "):
            condition, yes, no = line[9:].split(" ")
            a, b = EDGE.fullmatch(yes), EDGE.fullmatch(no)
            need(a is not None and b is not None, "branch syntax")
            current["instructions"].append(("branch", condition, a[1], arguments(a[2]), b[1], arguments(b[2])))
        elif line.startswith("  ret(") and line.endswith(")"):
            current["instructions"].append(("ret", arguments(line[6:-1])))
        else:
            raise ValueError("unparsed instruction: " + line)
    need(header["entry"] in blocks, "entry block")
    header["blocks"] = blocks
    return header


def validate(function, all_signatures):
    blocks = function["blocks"]
    need(len(blocks) <= 2048, "block limit")
    need(blocks[function["entry"]]["params"] == function["params"], "entry parameters")
    definitions = set()
    assignments = 0
    edges = 0
    def edge(target, names, scope):
        nonlocal edges
        need(target in blocks, "missing target")
        need([scope[x] for x in names] == [t for _, t in blocks[target]["params"]], "edge parameter types")
        edges += 1
    for label, block in blocks.items():
        need(len(block["params"]) <= 16, "block parameter limit")
        scope = {}
        for name, dtype in block["params"]:
            need(name not in scope and name not in definitions, "duplicate SSA block parameter")
            scope[name] = dtype
            definitions.add(name)
        instructions = block["instructions"]
        need(instructions and instructions[-1][0] in ("jump", "branch", "ret"), "missing terminator")
        for index, inst in enumerate(instructions):
            kind = inst[0]
            need(index == len(instructions) - 1 or kind not in ("jump", "branch", "ret"), "early terminator")
            if kind == "assign":
                _, name, dtype, op, names, attrs = inst
                need(name not in definitions, "duplicate SSA assignment")
                types = [scope[n] for n in names]
                if op == "const":
                    need(not names and set(attrs) == {"value"}, "constant structure")
                    value = attrs["value"]
                    need((dtype == "bool" and type(value) is bool) or (type(value) is int and dtype.startswith("u") and 0 <= value < (1 << (64 if dtype == "usize" else int(dtype[1:])))), "constant range")
                elif op == "call":
                    need(set(attrs) == {"function"} and attrs["function"] in all_signatures, "declared callee")
                    callee = all_signatures[attrs["function"]]
                    need(types == [t for _, t in callee["params"]] and callee["returns"] == [dtype], "callee ABI")
                elif op.startswith("compare."):
                    need(op in ("compare.eq", "compare.ne", "compare.lt", "compare.le", "compare.gt", "compare.ge"), "comparison opcode")
                    need(len(types) == 2 and types[0] == types[1] and dtype == "bool" and not attrs, "comparison type")
                elif op == "bool.not":
                    need(types == ["bool"] and dtype == "bool" and not attrs, "boolean negation type")
                elif op in ("bool.and", "bool.or"):
                    need(types == ["bool", "bool"] and dtype == "bool" and not attrs, "boolean types")
                elif op in ("bit.and", "bit.or", "bit.xor", "int.add.wrap", "int.sub.wrap", "int.mul.wrap", "int.shl.checked", "int.shr.checked", "int.div.checked", "int.rem.checked", "int.add.checked", "int.sub.checked", "int.mul.checked"):
                    need(types == [dtype, dtype] and dtype.startswith("u") and not attrs, "integer types")
                elif op == "select":
                    need(types == ["bool", dtype, dtype] and not attrs, "select types")
                elif op == "int.cast":
                    need(len(types) == 1 and types[0].startswith("u") and dtype.startswith("u") and attrs == {"mode": "wrap"}, "cast")
                elif op == "buffer.load":
                    need(types in (["mutbuf", "usize"], ["readbuf", "usize"]) and dtype == "u8" and not attrs, "byte load")
                elif op == "buffer.len":
                    need(types in (["mutbuf"], ["readbuf"]) and dtype == "usize" and not attrs, "buffer length")
                else:
                    raise ValueError("unsupported validator opcode " + op)
                definitions.add(name); scope[name] = dtype; assignments += 1
            elif kind == "store":
                need([scope[n] for n in inst[1]] == ["mutbuf", "usize", "u8"], "byte store types")
            elif kind == "jump":
                edge(inst[1], inst[2], scope)
            elif kind == "branch":
                need(scope[inst[1]] == "bool", "branch bool")
                edge(inst[2], inst[3], scope); edge(inst[4], inst[5], scope)
            elif kind == "ret":
                need([scope[n] for n in inst[1]] == function["returns"], "return types")
    return {"blocks": len(blocks), "assignments": assignments, "typed_edges": edges,
            "ssa_definitions": len(definitions), "max_block_parameters": max(len(b["params"]) for b in blocks.values())}


class Trap(Exception):
    pass


class Cut(Exception):
    def __init__(self, function, block, args):
        self.function, self.block, self.args_at_cut = function, block, args


class VM:
    def __init__(self, texts, externals=None, cuts=(), maximum_steps=1000000):
        self.functions = {n: parse(text) for n, text in texts.items()}
        self.externals = externals or {}
        self.cuts = set(cuts)
        self.maximum_steps = maximum_steps
        self.steps = 0
        self.calls = []
        self.loads = []
        self.stores = []

    @staticmethod
    def show(value):
        return "buffer" if isinstance(value, (bytearray, bytes, memoryview)) else value

    def run(self, name, args):
        self.calls.append({"function": name, "args": [self.show(a) for a in args]})
        if name in self.externals:
            return self.externals[name](*args)
        function = self.functions[name]
        label = function["entry"]
        while True:
            block = function["blocks"][label]
            need(len(args) == len(block["params"]), "runtime block arity")
            if (name, label) in self.cuts:
                raise Cut(name, label, args)
            values = {n: v for (n, _), v in zip(block["params"], args)}
            next_edge = None
            for inst in block["instructions"]:
                self.steps += 1
                if self.steps > self.maximum_steps:
                    raise Trap("model instruction budget")
                kind = inst[0]
                if kind == "assign":
                    _, result_name, dtype, op, names, attrs = inst
                    a = [values[n] for n in names]
                    if op == "const": result = attrs["value"]
                    elif op == "call": result = self.run(attrs["function"], a)
                    elif op == "compare.eq": result = a[0] == a[1]
                    elif op == "compare.ne": result = a[0] != a[1]
                    elif op == "compare.lt": result = a[0] < a[1]
                    elif op == "compare.le": result = a[0] <= a[1]
                    elif op == "compare.gt": result = a[0] > a[1]
                    elif op == "compare.ge": result = a[0] >= a[1]
                    elif op == "bool.and": result = a[0] and a[1]
                    elif op == "bool.or": result = a[0] or a[1]
                    elif op == "bool.not": result = not a[0]
                    elif op == "bit.and": result = a[0] & a[1]
                    elif op == "bit.or": result = a[0] | a[1]
                    elif op == "bit.xor": result = a[0] ^ a[1]
                    elif op == "int.add.wrap": result = (a[0] + a[1]) & MASK
                    elif op == "int.sub.wrap": result = (a[0] - a[1]) & MASK
                    elif op == "int.mul.wrap": result = (a[0] * a[1]) & MASK
                    elif op in ("int.div.checked", "int.rem.checked"):
                        if a[1] == 0: raise Trap("division by zero")
                        result = a[0] // a[1] if op == "int.div.checked" else a[0] % a[1]
                    elif op in ("int.shl.checked", "int.shr.checked"):
                        if not 0 <= a[1] < 64: raise Trap("shift count")
                        result = ((a[0] << a[1]) & MASK) if op == "int.shl.checked" else a[0] >> a[1]
                    elif op == "select": result = a[1] if a[0] else a[2]
                    elif op == "int.cast": result = a[0] & ((1 << (64 if dtype == "usize" else int(dtype[1:]))) - 1)
                    elif op == "buffer.load":
                        if not 0 <= a[1] < len(a[0]): raise Trap("byte load bounds")
                        result = a[0][a[1]]; self.loads.append({"address": a[1], "value": result})
                    elif op == "buffer.len": result = len(a[0])
                    else: raise ValueError("unsupported interpreter opcode " + op)
                    if dtype == "bool": need(type(result) is bool, "runtime bool")
                    elif dtype.startswith("u") and isinstance(result, int):
                        need(type(result) is int and 0 <= result < (1 << (64 if dtype == "usize" else int(dtype[1:]))), "runtime unsigned range")
                    values[result_name] = result
                elif kind == "store":
                    a = [values[n] for n in inst[1]]
                    if not 0 <= a[1] < len(a[0]): raise Trap("byte store bounds")
                    a[0][a[1]] = a[2]; self.stores.append({"address": a[1], "value": a[2]})
                elif kind == "jump":
                    next_edge = (inst[1], [values[n] for n in inst[2]]); break
                elif kind == "branch":
                    choice = (inst[2], inst[3]) if values[inst[1]] else (inst[4], inst[5])
                    next_edge = (choice[0], [values[n] for n in choice[1]]); break
                elif kind == "ret":
                    result = [values[n] for n in inst[1]]
                    need(len(result) == 1, "single modeled return")
                    return result[0]
            need(next_edge is not None, "missing runtime edge")
            label, args = next_edge
