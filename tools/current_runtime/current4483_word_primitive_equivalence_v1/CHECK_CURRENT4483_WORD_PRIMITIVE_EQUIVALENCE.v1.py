#!/usr/bin/env python3
"""Source-owned equality of two fixed HIA word readers, including ordered traps."""
from __future__ import annotations
import argparse
import copy
import dataclasses
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import time

class Reject(ValueError):
    pass

def require(ok, message):
    if not ok:
        raise Reject(message)

def unique(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, "duplicate JSON member: " + key)
        out[key] = value
    return out

def loads(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(Reject("nonfinite JSON")))

def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "git_blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}

def fields(st):
    return {"dev": st.st_dev, "ino": st.st_ino, "mode": st.st_mode,
            "uid": st.st_uid, "gid": st.st_gid, "size": st.st_size,
            "mtime_ns": st.st_mtime_ns, "ctime_ns": st.st_ctime_ns,
            "nlink": st.st_nlink}

def whole(path, expected=None):
    path = Path(path)
    before = path.lstat()
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular unique file required")
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    try:
        require(fields(before) == fields(os.fstat(fd)), "open entity changed")
        chunks = []
        while True:
            part = os.read(fd, 1048576)
            if not part:
                break
            chunks.append(part)
        raw = b"".join(chunks)
        require(fields(before) == fields(os.fstat(fd)) == fields(path.lstat()), "read entity changed")
    finally:
        os.close(fd)
    got = pin(raw)
    require(len(raw) == before.st_size, "short file")
    if expected is not None:
        for key in ("bytes", "sha256", "git_blob_sha"):
            if key in expected:
                require(got[key] == expected[key], "file pin: " + key)
    return raw, {"path": str(path), **got, "nine_fields": fields(before)}

WIDTH = {"u8": 8, "u64": 64, "usize": 64}
IDENT = r"[A-Za-z_][A-Za-z_0-9]*"

def names(raw):
    if not raw:
        return []
    out = raw.split(",")
    require(all(re.fullmatch(IDENT, x) for x in out), "invalid SSA argument")
    return out

def formals(raw):
    if not raw:
        return []
    result = []
    for item in raw.split(","):
        match = re.fullmatch("(" + IDENT + r"):(mutbuf|u8|u64|usize|bool)", item)
        require(match is not None, "invalid formal")
        result.append(tuple(match.groups()))
    require(len({name for name, _ in result}) == len(result), "duplicate formal")
    return result

def parse(source):
    require(isinstance(source, str) and source.endswith("\n") and "\r" not in source and "\0" not in source,
            "canonical full source required")
    lines = source.splitlines()
    header = re.fullmatch(r"fn (" + IDENT + r")\(([^()]*)\) -> \(u64\) effects\(read,write,trap\) entry\(("
                          + IDENT + r")\)", lines[0])
    require(header is not None and lines[-1] == "end", "whole function envelope")
    name, raw_params, entry = header.groups()
    params = formals(raw_params)
    require(params and [typ for _, typ in params] == ["mutbuf", "u64"], "word reader signature")
    blocks = {}
    current = None
    definitions = set()
    for number, line in enumerate(lines[1:-1], 2):
        block = re.fullmatch(r"block (" + IDENT + r")\(([^()]*)\)", line)
        if block:
            require(current is None or current["terminal"] is not None, "missing block terminator")
            label, args = block.groups()
            require(label not in blocks, "duplicate block")
            fs = formals(args)
            for variable, _ in fs:
                require(variable not in definitions, "duplicate SSA definition")
                definitions.add(variable)
            current = {"params": fs, "instructions": [], "terminal": None}
            blocks[label] = current
            continue
        require(current is not None and current["terminal"] is None, "instruction outside live block")
        instruction = re.fullmatch(r"  (" + IDENT + r"):(mutbuf|u8|u64|usize|bool) = ([a-z.]+)\(([^()]*)\)(?: (\{.*\}))?", line)
        if instruction:
            variable, typ, opcode, operands, attributes = instruction.groups()
            require(variable not in definitions, "duplicate SSA definition")
            definitions.add(variable)
            attrs = loads(attributes) if attributes else {}
            require(isinstance(attrs, dict), "instruction attributes")
            current["instructions"].append({"dst": variable, "type": typ, "op": opcode,
                                             "args": names(operands), "attrs": attrs, "line": number})
            continue
        jump = re.fullmatch(r"  jump (" + IDENT + r")\(([^()]*)\)", line)
        branch = re.fullmatch(r"  branch (" + IDENT + r") (" + IDENT + r")\(([^()]*)\) (" + IDENT + r")\(([^()]*)\)", line)
        ret = re.fullmatch(r"  ret\(([^()]*)\)", line)
        if jump:
            current["terminal"] = {"op": "jump", "targets": [(jump[1], names(jump[2]))]}
        elif branch:
            current["terminal"] = {"op": "branch", "condition": branch[1],
                                   "targets": [(branch[2], names(branch[3])), (branch[4], names(branch[5]))]}
        elif ret:
            current["terminal"] = {"op": "ret", "args": names(ret[1])}
        else:
            raise Reject("unparsed full function line " + str(number))
    require(current is not None and current["terminal"] is not None and entry in blocks, "complete CFG")
    require(blocks[entry]["params"] == params, "entry formals")
    for label, block in blocks.items():
        env = dict(block["params"])
        for instruction in block["instructions"]:
            require(all(arg in env for arg in instruction["args"]), "unbound instruction input")
            env[instruction["dst"]] = instruction["type"]
        terminal = block["terminal"]
        if terminal["op"] == "ret":
            require(len(terminal["args"]) == 1 and env.get(terminal["args"][0]) == "u64", "return signature")
        else:
            if terminal["op"] == "branch":
                require(env.get(terminal["condition"]) == "bool", "branch type")
            for target, arguments in terminal["targets"]:
                require(target in blocks and len(arguments) == len(blocks[target]["params"]), "CFG edge")
                require(all(env.get(arg) == typ for arg, (_, typ) in zip(arguments, blocks[target]["params"])),
                        "CFG edge types")
    return {"name": name, "params": params, "entry": entry, "blocks": blocks, "source": source}

@dataclasses.dataclass(frozen=True)
class Affine:
    width: int
    constant: int
    terms: tuple

def affine(width, constant=0, terms=()):
    modulus = 1 << width
    combined = {}
    for symbol, coefficient in terms:
        require(isinstance(symbol, str) and type(coefficient) is int, "affine term")
        combined[symbol] = (combined.get(symbol, 0) + coefficient) % modulus
    return Affine(width, constant % modulus, tuple(sorted((s, c) for s, c in combined.items() if c)))

@dataclasses.dataclass(frozen=True)
class Bits:
    width: int
    values: tuple

@dataclasses.dataclass(frozen=True)
class Value:
    typ: str
    value: object

def constant(value):
    require(isinstance(value, Affine) and not value.terms, "symbolic value used as concrete control")
    return value.constant

def bits(value):
    if isinstance(value, Bits):
        return value
    require(isinstance(value, Affine) and not value.terms, "address mixed into arbitrary data bits")
    return Bits(value.width, tuple(frozenset(("ONE",)) if value.constant >> i & 1 else frozenset()
                                   for i in range(value.width)))

def normalized(value):
    if isinstance(value, Affine):
        return {"kind": "affine_mod_2w", "width": value.width, "constant": value.constant,
                "terms": [[symbol, coefficient] for symbol, coefficient in value.terms]}
    if isinstance(value, Bits):
        return {"kind": "bitwise_OR", "width": value.width,
                "bits_low_to_high": [sorted(x) for x in value.values]}
    if isinstance(value, Value):
        return {"type": value.typ, "value": normalized(value.value)}
    if isinstance(value, tuple):
        return list(value)
    require(type(value) in (bool, str, int), "unknown symbolic representation")
    return value

def combine(a, b, sign):
    require(isinstance(a, Affine) and isinstance(b, Affine) and a.width == b.width, "affine arithmetic")
    return affine(a.width, a.constant + sign * b.constant,
                  a.terms + tuple((symbol, sign * coefficient) for symbol, coefficient in b.terms))

def product(a, b):
    require(isinstance(a, Affine) and isinstance(b, Affine) and a.width == b.width, "affine multiply")
    require(not a.terms or not b.terms, "nonlinear symbolic multiply")
    if a.terms:
        a, b = b, a
    factor = constant(a)
    return affine(b.width, factor * b.constant, tuple((s, factor * c) for s, c in b.terms))

def cast(value, width):
    if isinstance(value, Affine):
        require(width <= value.width or not value.terms, "unsupported affine widening")
        return affine(width, value.constant, value.terms)
    require(isinstance(value, Bits), "cast symbolic class")
    return Bits(width, value.values[:width] + (frozenset(),) * max(0, width - value.width))


class Machine:
    def __init__(self, functions):
        self.functions = functions
        self.trace = []
        self.instructions = []
        self.edges = []
        self.visited = set()
        self.calls = []
        self.reads = 0
        self.opaque_calls = 0
        self.steps = 0

    def tick(self):
        self.steps += 1
        require(self.steps <= 4096, "symbolic execution step bound exceeded")

    def execute(self, name, arguments, depth=0):
        require(depth <= 2 and name in self.functions, "unknown or recursive function")
        function = self.functions[name]
        require(len(arguments) == len(function["params"]), "call arity")
        require(all(value.typ == typ for value, (_, typ) in zip(arguments, function["params"])), "call type")
        self.calls.append({"function": name, "depth": depth, "arguments": [normalized(x) for x in arguments]})
        label = function["entry"]
        transferred = list(arguments)
        while True:
            self.tick()
            block = function["blocks"][label]
            require(len(transferred) == len(block["params"]), "block arity")
            env = {var: value for (var, typ), value in zip(block["params"], transferred)}
            require(all(env[var].typ == typ for var, typ in block["params"]), "block runtime type")
            self.visited.add((name, label))
            for ins in block["instructions"]:
                self.tick()
                arguments = [env[arg] for arg in ins["args"]]
                value = self.instruction(name, ins, arguments, depth)
                require(value.typ == ins["type"], "destination type")
                env[ins["dst"]] = value
                self.instructions.append({"function": name, "block": label, "line": ins["line"],
                                          "destination": ins["dst"], "opcode": ins["op"],
                                          "result": normalized(value)})
            terminal = block["terminal"]
            if terminal["op"] == "ret":
                result = env[terminal["args"][0]]
                require(result.typ == "u64", "return type")
                return result
            if terminal["op"] == "branch":
                condition = env[terminal["condition"]]
                require(condition.typ == "bool" and type(condition.value) is bool, "nonconcrete branch")
                index = 0 if condition.value else 1
                outcome = condition.value
            else:
                index = 0
                outcome = None
            target, variables = terminal["targets"][index]
            self.edges.append({"function": name, "from": label, "to": target, "branch": outcome})
            transferred = [env[var] for var in variables]
            label = target

    def instruction(self, function, ins, args, depth):
        opcode, typ, attrs = ins["op"], ins["type"], ins["attrs"]
        if opcode == "const":
            require(typ in WIDTH and not args and set(attrs) == {"value"}, "constant form")
            require(type(attrs["value"]) is int and 0 <= attrs["value"] < 1 << WIDTH[typ], "constant range")
            return Value(typ, affine(WIDTH[typ], attrs["value"]))
        if opcode in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap"):
            require(not attrs and len(args) == 2 and typ in WIDTH and all(x.typ == typ for x in args),
                    "arithmetic signature")
            a, b = (x.value for x in args)
            value = product(a, b) if opcode == "int.mul.wrap" else combine(a, b, 1 if opcode == "int.add.wrap" else -1)
            return Value(typ, value)
        if opcode == "int.cast":
            require(len(args) == 1 and attrs == {"mode": "wrap"} and typ in WIDTH and args[0].typ in WIDTH,
                    "cast signature or mode")
            return Value(typ, cast(args[0].value, WIDTH[typ]))
        if opcode == "compare.lt":
            require(not attrs and typ == "bool" and len(args) == 2 and args[0].typ == args[1].typ
                    and args[0].typ in WIDTH, "comparison signature")
            return Value("bool", constant(args[0].value) < constant(args[1].value))
        if opcode == "int.shl.checked":
            require(not attrs and typ in WIDTH and len(args) == 2 and all(x.typ == typ for x in args),
                    "shift signature")
            shift = constant(args[1].value)
            width = WIDTH[typ]
            require(0 <= shift < width, "checked shift can trap")
            a = bits(args[0].value)
            return Value(typ, Bits(width, (frozenset(),) * shift + a.values[:width - shift]))
        if opcode == "bit.or":
            require(not attrs and typ in WIDTH and len(args) == 2 and all(x.typ == typ for x in args),
                    "OR signature")
            a, b = (bits(x.value) for x in args)
            require(a.width == b.width == WIDTH[typ], "OR widths")
            result = tuple(frozenset(("ONE",)) if "ONE" in x or "ONE" in y else x | y
                           for x, y in zip(a.values, b.values))
            return Value(typ, Bits(WIDTH[typ], result))
        if opcode == "buffer.load":
            require(not attrs and typ == "u8" and len(args) == 2
                    and args[0].typ == "mutbuf" and args[1].typ == "usize", "u8 load signature")
            address = args[1].value
            require(isinstance(address, Affine) and address.width == 64, "load address")
            require(args[0].value == ("buffer0",), "buffer identity")
            index = self.reads
            self.trace.append({"event": "buffer.load.u8", "buffer": "buffer0",
                               "address": normalized(address)})
            self.reads += 1
            return Value("u8", Bits(8, tuple(frozenset(("read" + str(index) + ".bit" + str(k),))
                                                for k in range(8))))
        if opcode == "call":
            require(typ == "u64" and set(attrs) == {"function"}
                    and len(args) == 2 and [x.typ for x in args] == ["mutbuf", "u64"], "call signature")
            target = attrs["function"]
            if target == "object_address":
                require(function == "getw" and depth == 0 and args[0].value == ("buffer0",)
                        and isinstance(args[1].value, Affine), "opaque call context")
                index = self.opaque_calls
                self.trace.append({"event": "opaque.object_address", "buffer": "buffer0",
                                   "logical_offset": normalized(args[1].value),
                                   "may_mutate_buffer_and_trap": True})
                self.opaque_calls += 1
                return Value("u64", affine(64, 0, (("opaque_object_address_" + str(index), 1),)))
            require(target == "so_uget" and function == "getw" and depth == 0,
                    "unknown, effectful, or recursive call")
            return self.execute(target, args, depth + 1)
        raise Reject("unsupported instruction: " + opcode)

    def result(self, name):
        value = self.execute(name, [Value("mutbuf", ("buffer0",)),
                                    Value("u64", affine(64, 0, (("input_offset", 1),)))])
        require(value.typ == "u64", "word result")
        covered = sorted(self.visited)
        called = {row["function"] for row in self.calls}
        expected = sorted((fn, block) for fn in called for block in self.functions[fn]["blocks"])
        require(covered == expected, "unvisited source block")
        return {"trace": self.trace, "result": normalized(Value("u64", bits(value.value))),
                "all_executed_instructions": self.instructions, "all_executed_edges": self.edges,
                "complete_called_block_inventory": [list(x) for x in expected],
                "complete_visited_blocks": [list(x) for x in covered],
                "calls": self.calls, "source_instruction_steps": self.steps,
                "opaque_calls": self.opaque_calls, "u8_reads": self.reads}

def paired(sources, name):
    require(set(sources) == {"old_getw", "new_getw", "old_so_uget", "new_so_uget"}, "complete source roles")
    old = {fn: parse(sources["old_" + fn]) for fn in ("getw", "so_uget")}
    new = {fn: parse(sources["new_" + fn]) for fn in ("getw", "so_uget")}
    require(all(table[fn]["name"] == fn for table in (old, new) for fn in table), "source role name")
    left = Machine(old).result(name)
    right = Machine(new).result(name)
    require(left["trace"] == right["trace"], "ordered observable trace differs")
    require(left["result"] == right["result"], "all 64 result bits differ")
    expected_word = normalized(Value("u64", Bits(64, tuple(
        frozenset(("read" + str(bit // 8) + ".bit" + str(bit % 8),)) for bit in range(64)))))
    require(left["result"] == expected_word, "not exactly eight little-endian bytes")
    require(left["u8_reads"] == right["u8_reads"] == 8, "eight byte loads")
    opaque = int(name == "getw")
    require(left["opaque_calls"] == right["opaque_calls"] == opaque, "opaque call count")
    require(len(left["trace"]) == 8 + opaque, "complete visible event count")
    if opaque:
        require(left["trace"][0] == {
            "event": "opaque.object_address", "buffer": "buffer0",
            "logical_offset": normalized(affine(64, 0, (("input_offset", 1),))),
            "may_mutate_buffer_and_trap": True}, "first opaque call")
        base = affine(64, 0, (("opaque_object_address_0", 1),))
    else:
        base = affine(64, 139264, (("input_offset", 1),))
    for i, row in enumerate(left["trace"][opaque:]):
        require(row == {"event": "buffer.load.u8", "buffer": "buffer0",
                        "address": normalized(combine(base, affine(64, i), 1))},
                "ordered wrapping u8 address " + str(i))
    prefixes = []
    for index in range(len(left["trace"]) + 1):
        require(left["trace"][:index] == right["trace"][:index], "prefix mismatch")
        prefixes.append({"completed_visible_events": index, "prefix": left["trace"][:index],
                         "next_event": left["trace"][index] if index < len(left["trace"]) else None,
                         "same_first_trap_for_any_next_event_failure": index < len(left["trace"]),
                         "both_return_same_word_if_all_events_succeed": index == len(left["trace"])})
    return {"name": name, "old": left, "new": right, "all_stop_prefixes": prefixes,
            "all_address_inputs": "all u64 values, affine arithmetic modulo 2^64",
            "all_data_inputs": "64 independent u8-load bits; no sample enumeration",
            "first_trap_scope": "same object_address call and effects, then identical ordered u8 loads; no other reachable trapping opcode",
            "usize_bits": 64, "equal_internal_instruction_counts_claimed": False,
            "VM_word_cut_counts_changed": False}


PINS = {
    "old_getw": (795, "2f6a7b7f74b8c36a49e439d4760e03c9bdae8cd0e150471bb8a2bea945a4c317", "e418c97e369770b83e8493f04bdf02135e0d3441"),
    "new_getw": (329, "44699aacdd82ddd977cefd5bdacb75207f4f8335e3dfc3d1c140ae5246d2b3c4", "08975f7722cea8f93750395c0077b79f4e32395d"),
    "old_so_uget": (813, "a8edf70b7ac20e2aff3d29f13c7a39859df14a2a640863ee302afc8feda1e1c4", "a782368de2d39d26c399a0b66bdc798c42616c3b"),
    "new_so_uget": (2330, "b38e907260d386a13c1f5aa8314066fbde7dae04a58c7ee4ecbba1323491d9df", "bc783c8377762c19e6ffe0deb31a631c2b33d7b7"),
}
INPUT_PIN = {"bytes": 6191, "sha256": "d1e7c26f52bbab8665904c1df06fc75ed634def01d0f122c2aa6e59ef9560a13"}
SOURCE_PINS = {
    "runtime": {"bytes": 15674964, "sha256": "917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"},
    "semantic33": {"bytes": 15691187, "sha256": "22b43010349208b9e71804cce5bf8fbc207c75b5b0c88eaa2d47259de780eca1"},
}

def verify_pins(value):
    require(value["schema"] == "heptatorch_current4483_word_primitive_equivalence_inputs_v1", "input schema")
    roles = value["source_roles"]
    require(set(roles) == set(PINS), "fixed role population")
    result = {}
    for role, (length, digest, git) in PINS.items():
        row = roles[role]
        raw = row["utf8"].encode()
        require(pin(raw) == {"bytes": length, "sha256": digest, "git_blob_sha": git}, "complete primitive pin")
        require((row["bytes"], row["sha256"], row["git"]) == (length, digest, git), "role metadata")
        require(row["name"] == role.split("_", 1)[1], "role name")
        result[role] = row["utf8"]
    for role, expected in SOURCE_PINS.items():
        require(value[role] == expected, "source population pin")
    return result

def extract(text, name):
    pattern = re.compile(r"^fn " + re.escape(name) + r"\([^\n]*\n.*?^end\n", re.M | re.S)
    hits = list(pattern.finditer(text))
    require(len(hits) == 1, "unique complete function: " + name)
    return hits[0].group()

def mutation_checks(sources):
    cases = [
        ("getw-relative-add", "new_getw", "int.sub.wrap(physical,storage_base)", "int.add.wrap(physical,storage_base)"),
        ("getw-wrong-storage-base", "new_getw", '{"value":139264}', '{"value":139265}'),
        ("getw-other-opaque-call", "new_getw", '{"function":"object_address"}', '{"function":"dptr"}'),
        ("getw-extra-opaque-call", "new_getw",
         '  storage_base:u64 = const() {"value":139264}\n',
         '  duplicate:u64 = call(v0,v1) {"function":"object_address"}\n  storage_base:u64 = const() {"value":139264}\n'),
        ("so-stride-two", "new_so_uget", 'increment:usize = const() {"value":1}', 'increment:usize = const() {"value":2}'),
        ("so-high-byte-shift55", "new_so_uget", 'shift_7:u64 = const() {"value":56}', 'shift_7:u64 = const() {"value":55}'),
        ("so-repeat-byte-six", "new_so_uget", "buffer.load(v0,index_7)", "buffer.load(v0,index_6)"),
        ("so-return-seven-bytes", "new_so_uget", "ret(accumulator_8)", "ret(accumulator_7)"),
        ("so-checked-shift64", "new_so_uget", 'shift_7:u64 = const() {"value":56}', 'shift_7:u64 = const() {"value":64}'),
        ("so-unsupported-cast-mode", "new_so_uget", '{"mode":"wrap"}', '{"mode":"checked"}'),
        ("so-buffer-write", "new_so_uget", "buffer.load(v0,index_0)", "buffer.store(v0,index_0)"),
        ("old-so-seven-iterations", "old_so_uget", 'v7:u64 = const() {"value":8}', 'v7:u64 = const() {"value":7}'),
        ("old-getw-reversed-loop-test", "old_getw", "compare.lt(v7,v8)", "compare.lt(v8,v7)"),
        ("old-getw-nonterminating-counter", "old_getw", 'v26:u64 = const() {"value":1}', 'v26:u64 = const() {"value":0}'),
    ]
    results = []
    for label, role, old, new in cases:
        require(old != new and old in sources[role], "real mutant edit")
        mutated = sources[role].replace(old, new, 1)
        changed = dict(sources)
        changed[role] = mutated
        accepted = False
        stage = "getw"
        try:
            paired(changed, "getw")
            stage = "so_uget"
            paired(changed, "so_uget")
            accepted = True
        except Reject as error:
            reason = str(error)
        require(not accepted, "semantic mutant accepted: " + label)
        results.append({"name": label, "role": role, "before_fragment": old, "after_fragment": new,
                        "complete_mutated_source_utf8": mutated, "mutated_pin": pin(mutated.encode()),
                        "semantic_checker_rejected_before_source_pin_gate": True,
                        "stage": stage, "reason": reason})
    equivalent = dict(sources)
    text = equivalent["new_getw"].replace('{"value":139264}', '{"value":139265}', 1)
    before = '  result:u64 = call(v0,relative) {"function":"so_uget"}\n'
    after = ('  correction:u64 = const() {"value":1}\n'
             '  adjusted:u64 = int.add.wrap(relative,correction)\n'
             '  result:u64 = call(v0,adjusted) {"function":"so_uget"}\n')
    require(before in text, "equivalent-control edit")
    equivalent["new_getw"] = text.replace(before, after, 1)
    accepted = paired(equivalent, "getw")
    require(equivalent["new_getw"] != sources["new_getw"], "independent semantic control")
    return results, {"complete_changed_getw_utf8": equivalent["new_getw"],
                     "pin": pin(equivalent["new_getw"].encode()),
                     "semantic_equality_passed_without_fixed_source_pin_gate": True,
                     "fixed_production_pin_qualification": False,
                     "full_proof": accepted}

def build_proof(sources):
    positive = {name: paired(sources, name) for name in ("getw", "so_uget")}
    mutants, equivalent = mutation_checks(sources)
    require(len(mutants) == 14, "all semantic refusals")
    return {
        "schema": "heptatorch_complete_current4483_word_primitive_symbolic_proof_v1",
        "complete_four_source_bodies": {role: {"utf8": source, **pin(source.encode())}
                                       for role, source in sources.items()},
        "equivalences": positive,
        "semantic_mutants": mutants,
        "nonpinned_semantically_equal_control": equivalent,
        "model": {
            "usize_bits": 64,
            "arithmetic": "unsigned fixed width wrap modulo 2^64; no host integer truncation",
            "addresses": "normalized affine polynomials over Z/(2^64)",
            "data": "each u8 read supplies eight independent symbolic bits; OR is exact per-bit union",
            "control": "only concrete branches accepted; every block of every called body is visited",
            "checked_shifts": "all actual shift distances proved concrete and smaller than 64",
            "opaque_object_address": "same single first invocation, same buffer and logical argument; any return, trap, or buffer effects are coupled",
            "buffer_faults": "every prefix has the same next u8-load address and buffer, so any first bounds/access failure is identical",
            "memory_assumption": "sequential HIA observations, same external buffer state and opaque operation",
            "resource_and_stack_exhaustion_equivalence_claimed": False,
            "allocation_failure_equivalence_claimed": False,
            "internal_instruction_or_call_count_equivalence_claimed": False,
        },
        "original_VM_or_fixture_rewritten": False,
        "original_Owner_model_executed": False,
        "Core_models_started": False,
        "native_executed": False,
        "Torch_executed": False,
        "SOURCE_qualification": None,
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--runtime", required=True)
    parser.add_argument("--semantic33", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    started = time.monotonic()
    cpu_started = time.process_time()
    input_raw, input_record = whole(args.input, INPUT_PIN)
    sources = verify_pins(loads(input_raw))
    records = {}
    source_map = {"runtime": args.runtime, "semantic33": args.semantic33}
    for role, path in source_map.items():
        raw, record = whole(path, SOURCE_PINS[role])
        text = raw.decode("utf-8")
        for name in ("getw", "so_uget"):
            require(extract(text, name) == sources["new_" + name], "actual current body role: " + role + "/" + name)
        records[role] = record
        del raw, text
    proof = build_proof(sources)
    for role, path in source_map.items():
        raw, observed = whole(path, SOURCE_PINS[role])
        require(observed == records[role], "actual source entity changed")
        del raw
    again, after_input = whole(args.input, INPUT_PIN)
    require(again == input_raw and after_input == input_record, "fixed input changed")
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=False)
    proof_raw = canonical(proof)
    proof_path = output / "COMPLETE_SYMBOLIC_PROOF.json"
    with proof_path.open("xb") as handle:
        handle.write(proof_raw)
    recovered, proof_record = whole(proof_path, pin(proof_raw))
    require(recovered == proof_raw, "proof complete readback")
    report = {
        "schema": "heptatorch_current4483_word_primitive_symbolic_execution_v1",
        "status": "PASS_COMPLETE_FIXED_SOURCE_ADDRESS_WORD_AND_FIRST_TRAP_EQUALITY",
        "input": input_record, "actual_sources": records, "proof": proof_record,
        "all_fixed_source_bodies": 4, "production_equivalences": 2,
        "semantic_mutants_rejected": 14, "unpinned_positive_semantic_control": 1,
        "actual_elapsed_seconds": time.monotonic() - started,
        "actual_process_cpu_seconds": time.process_time() - cpu_started,
        "original_VM_or_fixture_rewritten": False, "original_Owner_model_executed": False,
        "Core_models_started": False, "native_executed": False, "Torch_executed": False,
        "SOURCE_qualification": None,
    }
    report_path = output / "REPORT.json"
    report_raw = canonical(report)
    with report_path.open("xb") as handle:
        handle.write(report_raw)
    actual, report_record = whole(report_path, pin(report_raw))
    require(actual == report_raw, "report complete readback")
    print(json.dumps({"status": report["status"], "report": report_record, "proof": proof_record},
                     sort_keys=True, separators=(",", ":")))

if __name__ == "__main__":
    main()
