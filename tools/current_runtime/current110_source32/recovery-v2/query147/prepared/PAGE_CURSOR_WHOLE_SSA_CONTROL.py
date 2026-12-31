#!/usr/bin/env python3
"""Complete original/candidate HIA function SSA differential model.
Starts no native/compiler process and grants no SOURCE qualification.
"""
import argparse
import base64
from collections import Counter
import hashlib
import json
import lzma
import os
from pathlib import Path
import re
import stat
import sys
import time
import types
import zlib

MASK = (1 << 64) - 1
TAG = 1 << 63
TARGET = "native_f32_graph_external_owner_r46_v1"
NAME = r"[A-Za-z_][A-Za-z_0-9]*"
HEADER = re.compile(r"fn (" + NAME + r")\((.*?)\) -> \((.*?)\) effects\((.*?)\) entry\((" + NAME + r")\)")
BLOCK = re.compile(r"block (" + NAME + r")\((.*?)\)")
INSTRUCTION = re.compile(r"  (.*?) = ([a-z][a-z0-9_.]*)\((.*?)\)(?: (\{.*\}))?")
JUMP = re.compile(r"  jump (" + NAME + r")\((.*?)\)")
BRANCH = re.compile(r"  branch (" + NAME + r") (" + NAME + r")\((.*?)\) (" + NAME + r")\((.*?)\)")
RETURN = re.compile(r"  ret\((.*?)\)")
WORD_READS = {"getw", "r43_local_getw_scan3920v1_27", "f64selection_state_word_v1",
              "f64selection_low_state_word_r43_v1", "selfmul_getw_capacity_pub4_v1"}
PURE_WORD_READS = WORD_READS | {"so_uget"}
MASKS = {"u8": (1 << 8) - 1, "u16": (1 << 16) - 1, "u32": (1 << 32) - 1,
         "u64": MASK, "usize": MASK}
BITS = {"u8": 8, "u16": 16, "u32": 32, "u64": 64, "usize": 64}
SIGNED = {"i8": 8, "i16": 16, "i32": 32, "i64": 64, "isize": 64}


def require(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def parse_json(raw):
    return json.loads(raw, object_pairs_hook=unique_object)


def pin(raw):
    return {"bytes": len(raw), "sha256": sha(raw)}


def read_exact(path, expected):
    path = Path(path)
    require(path.is_absolute(), "absolute input required")
    for parent in [path] + list(path.parents):
        require(not parent.is_symlink(), "symlink input: " + str(path))
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        require(stat.S_ISREG(before.st_mode), "regular input required")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    require((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) ==
            (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
            "input changed while reading: " + str(path))
    require(pin(raw) == {"bytes": expected["bytes"], "sha256": expected["sha256"]},
            "input identity mismatch: " + str(path))
    return raw


def fields(text):
    if not text:
        return []
    result = []
    for item in text.split(","):
        pair = item.split(":")
        require(len(pair) == 2 and re.fullmatch(NAME, pair[0]), "invalid typed value: " + item)
        result.append(tuple(pair))
    return result


def names(text):
    result = text.split(",") if text else []
    require(all(re.fullmatch(NAME, item) for item in result), "invalid operand list")
    return result


class Function:
    def __init__(self, raw):
        self.raw = raw
        lines = raw.decode("ascii").splitlines()
        match = HEADER.fullmatch(lines[0])
        require(match is not None and lines[-1] == "end", "invalid full function")
        self.name, params, returns, _, self.entry = match.groups()
        self.params = fields(params)
        self.returns = returns.split(",") if returns else []
        self.blocks = {}
        block = None
        for line in lines[1:-1]:
            match = BLOCK.fullmatch(line)
            if match:
                label, params = match.groups()
                require(label not in self.blocks, "duplicate block")
                block = {"params": fields(params), "ops": [], "term": None}
                self.blocks[label] = block
                continue
            require(block is not None and block["term"] is None, "instruction outside open block")
            match = INSTRUCTION.fullmatch(line)
            if match:
                outputs, op, operands, attrs = match.groups()
                block["ops"].append(([] if outputs == "_" else fields(outputs), op,
                                     names(operands), parse_json(attrs) if attrs else {}))
                continue
            match = JUMP.fullmatch(line)
            if match:
                block["term"] = ("jump", match[1], names(match[2]))
                continue
            match = BRANCH.fullmatch(line)
            if match:
                block["term"] = ("branch", match[1], match[2], names(match[3]),
                                  match[4], names(match[5]))
                continue
            match = RETURN.fullmatch(line)
            if match:
                block["term"] = ("ret", names(match[1]))
                continue
            raise ValueError("unsupported SSA source line in " + self.name + ": " + line)
        require(self.entry in self.blocks and self.blocks[self.entry]["params"] == self.params,
                "entry formal mismatch")
        for label, block in self.blocks.items():
            require(block["term"] is not None, "unterminated block: " + label)
            term = block["term"]
            arms = [(term[1], term[2])] if term[0] == "jump" else (
                [(term[2], term[3]), (term[4], term[5])] if term[0] == "branch" else [])
            for target, arguments in arms:
                require(target in self.blocks and len(arguments) == len(self.blocks[target]["params"]),
                        "branch arity mismatch")
        self.calls = sorted({attrs["function"] for block in self.blocks.values()
                             for _, op, _, attrs in block["ops"] if op == "call"})


class ModelTrap(Exception):
    def __init__(self, kind, operation, **detail):
        self.record = {"kind": kind, "operation": operation, **detail}
        super().__init__(str(self.record))


class Memory:
    """Actual Owner prefix plus optional explicitly virtual zero extension.
    Virtual controls are arithmetic models, not native Owner observations.
    """
    def __init__(self, raw, logical_length=None, overlay=None, forbidden=(), trace=False):
        self.data = bytearray(raw)
        self.length = len(raw) if logical_length is None else logical_length
        require(len(raw) <= self.length <= MASK, "invalid modeled buffer extent")
        self.overlay = dict(overlay or {})
        require(all(len(raw) <= i < self.length and 0 <= v <= 255
                    for i, v in self.overlay.items()), "invalid sparse byte")
        self.forbidden = frozenset(forbidden)
        self.trace_enabled = trace
        self.events = []
        self.read_count = 0
        self.write_count = 0
        self.page_byte_reads = Counter()

    def clone(self, trace=None):
        return Memory(bytes(self.data), self.length, self.overlay, self.forbidden,
                      self.trace_enabled if trace is None else trace)

    def bounds(self, index, operation):
        if not 0 <= index < self.length:
            raise ModelTrap("bounds", operation, offset=index, length=self.length)

    def load(self, index):
        self.bounds(index, "buffer.load")
        if index in self.forbidden:
            raise ModelTrap("test_forbidden_read", "buffer.load", offset=index, length=self.length)
        value = self.data[index] if index < len(self.data) else self.overlay.get(index, 0)
        self.read_count += 1
        if 4096 <= index < 6152:
            self.page_byte_reads[index] += 1
        if self.trace_enabled:
            self.events.append(["load", index, value])
        return value

    def store(self, index, value):
        self.bounds(index, "buffer.store")
        require(type(value) is int and 0 <= value < 256, "invalid byte store")
        if index < len(self.data):
            self.data[index] = value
        elif value:
            self.overlay[index] = value
        else:
            self.overlay.pop(index, None)
        self.write_count += 1
        if self.trace_enabled:
            self.events.append(["store", index, value])

    def peek(self, index):
        self.bounds(index, "setup.read")
        return self.data[index] if index < len(self.data) else self.overlay.get(index, 0)

    def poke(self, index, value):
        self.bounds(index, "setup.write")
        if index < len(self.data):
            self.data[index] = value
        elif value:
            self.overlay[index] = value
        else:
            self.overlay.pop(index, None)

    def state(self):
        return bytes(self.data), self.length, tuple(sorted(self.overlay.items()))

    def state_record(self):
        return {"kind": "contiguous" if self.length == len(self.data) else "virtual_zero_extension",
                "stored_prefix": pin(bytes(self.data)), "logical_length": self.length,
                "nonzero_extension_bytes": [[i, v] for i, v in sorted(self.overlay.items())]}

    def complete_input(self):
        return {**self.state_record(),
                "stored_prefix_zlib_base64": base64.b64encode(zlib.compress(bytes(self.data), 9)).decode(),
                "forbidden_read_bytes": sorted(self.forbidden)}


def cast_integer(value, kind, checked=False):
    if kind in MASKS:
        maximum = MASKS[kind]
        if checked and not 0 <= value <= maximum:
            raise ModelTrap("overflow", "int.cast", value=value, result_type=kind)
        return value & maximum
    if kind in SIGNED:
        bits = SIGNED[kind]
        if checked and not -(1 << (bits - 1)) <= value < (1 << (bits - 1)):
            raise ModelTrap("overflow", "int.cast", value=value, result_type=kind)
        value &= (1 << bits) - 1
        return value - (1 << bits) if value & (1 << (bits - 1)) else value
    raise ValueError("unsupported integer type: " + kind)


def integer_width(kind):
    if kind in BITS:
        return BITS[kind]
    if kind in SIGNED:
        return SIGNED[kind]
    raise ValueError("noninteger operand type: " + kind)


class VM:
    def __init__(self, definitions, fast_words=False, instruction_limit=200000000):
        self.definitions = definitions
        self.functions = {}
        self.fast_words = fast_words
        self.limit = instruction_limit
        self.instructions = 0
        self.executed_ops = Counter()
        self.executed_functions = Counter()
        self.summary_calls = Counter()
        self.target_blocks = Counter()
        self.descriptors = []
        self.audit_rows = []
        self.checkpoints = {}
        self.depth = 0

    def function(self, name):
        if name not in self.functions:
            require(name in self.definitions, "missing actual source callee: " + name)
            self.functions[name] = Function(self.definitions[name])
        return self.functions[name]

    def exact_word_summary(self, name, args):
        memory, encoded = args
        if name == "so_uget":
            physical_address = (139264 + encoded) & MASK
        else:
            physical_address = self.call("object_address", [memory, encoded])[0]
        value = 0
        for byte in range(8):
            value |= memory.load((physical_address + byte) & MASK) << (8 * byte)
        return [value]

    def call(self, name, args, resume=None):
        self.executed_functions[name] += 1
        if self.fast_words and name in PURE_WORD_READS and resume is None:
            self.summary_calls[name] += 1
            return self.exact_word_summary(name, args)
        self.depth += 1
        require(self.depth <= 512, "model call-depth limit")
        try:
            function = self.function(name)
            label = function.entry if resume is None else resume
            parameters = function.blocks[label]["params"]
            require(len(args) == len(parameters), "model call/continuation arity")
            values = list(args)
            while True:
                block = function.blocks[label]
                env = dict(zip((n for n, _ in block["params"]), values))
                kinds = dict(block["params"])
                if name == TARGET:
                    self.target_blocks[label] += 1
                    if label == "life_owner_loop":
                        index = env["life_owner_loop_l_i"]
                        if index % 256 == 0:
                            self.checkpoints[index] = {
                                "block": label,
                                "parameters": {n: v for n, v in env.items() if not isinstance(v, Memory)}}
                    if label in {"life_owner_total", "life_owner_bad", "life_owner_leaf", "life_owner_nonleaf"}:
                        self.audit_rows.append({"block": label,
                            "values": {n: v for n, v in env.items() if not isinstance(v, Memory)}})
                for outputs, op, operands, attrs in block["ops"]:
                    self.instructions += 1
                    require(self.instructions <= self.limit, "model instruction limit")
                    self.executed_ops[op] += 1
                    arguments = [env[n] for n in operands]
                    argument_types = [kinds[n] for n in operands]
                    result = self.operation(op, arguments, argument_types, outputs, attrs)
                    require(len(result) == len(outputs), "instruction output arity")
                    for (output, kind), value in zip(outputs, result):
                        env[output] = value
                        kinds[output] = kind
                    if name == TARGET and label == "life_owner_scan":
                        if outputs and outputs[0][0] == "life_owner_scan_x46":
                            self.descriptors.append([env["life_owner_scan_l_i"], result[0], None, None])
                        elif outputs and outputs[0][0] == "life_owner_scan_x49":
                            self.descriptors[-1][2] = result[0]
                        elif outputs and outputs[0][0] == "life_owner_scan_x52":
                            self.descriptors[-1][3] = result[0]
                term = block["term"]
                if term[0] == "ret":
                    result = [env[n] for n in term[1]]
                    require(len(result) == len(function.returns), "function return arity")
                    return result
                if term[0] == "jump":
                    next_label, actual = term[1], term[2]
                else:
                    decision = env[term[1]]
                    require(type(decision) is bool, "nonboolean branch")
                    next_label, actual = (term[2], term[3]) if decision else (term[4], term[5])
                values = [env[n] for n in actual]
                label = next_label
        finally:
            self.depth -= 1

    def operation(self, op, a, types_, outputs, attrs):
        kind = outputs[0][1] if outputs else None
        if op == "const":
            value = attrs["value"]
            if kind == "bool":
                require(type(value) is bool, "nonboolean constant")
            elif kind in MASKS or kind in SIGNED:
                require(type(value) is int, "noninteger constant")
                require(cast_integer(value, kind, True) == value, "noncanonical constant")
            else:
                raise ValueError("unsupported executed constant type: " + str(kind))
            return [value]
        if op == "call":
            return self.call(attrs["function"], a)
        if op == "select":
            require(type(a[0]) is bool, "nonboolean select")
            return [a[1] if a[0] else a[2]]
        if op.startswith("compare."):
            compare = op.split(".")[1]
            if compare == "eq": value = a[0] == a[1]
            elif compare == "ne": value = a[0] != a[1]
            elif compare == "lt": value = a[0] < a[1]
            elif compare == "le": value = a[0] <= a[1]
            elif compare == "gt": value = a[0] > a[1]
            elif compare == "ge": value = a[0] >= a[1]
            else: raise ValueError("unsupported comparison")
            return [value]
        if op.startswith("bool."):
            require(all(type(v) is bool for v in a), "nonboolean logical input")
            suffix = op.split(".")[1]
            if suffix == "and": value = a[0] and a[1]
            elif suffix == "or": value = a[0] or a[1]
            elif suffix == "xor": value = a[0] != a[1]
            elif suffix == "not": value = not a[0]
            else: raise ValueError("unsupported bool operation")
            return [value]
        if op.startswith("bit."):
            suffix = op.split(".")[1]
            if suffix == "and": value = a[0] & a[1]
            elif suffix == "or": value = a[0] | a[1]
            elif suffix == "xor": value = a[0] ^ a[1]
            elif suffix == "not": value = ~a[0]
            else: raise ValueError("unsupported bit operation")
            return [cast_integer(value, kind)]
        if op == "int.cast":
            require(attrs.get("mode") in {"wrap", "checked"}, "unsupported cast mode")
            return [cast_integer(a[0], kind, attrs["mode"] == "checked")]
        if op.startswith("int."):
            _, operation, mode = op.split(".")
            require(mode in {"checked", "wrap"}, "unsupported integer mode")
            width = integer_width(types_[0])
            if operation == "add": value = a[0] + a[1]
            elif operation == "sub": value = a[0] - a[1]
            elif operation == "mul": value = a[0] * a[1]
            elif operation in {"shl", "shr"}:
                if not 0 <= a[1] < width:
                    raise ModelTrap("overflow", op, shift=a[1], width=width)
                value = a[0] << a[1] if operation == "shl" else a[0] >> a[1]
            elif operation in {"div", "rem"}:
                if a[1] == 0:
                    raise ModelTrap("division_by_zero", op)
                quotient = abs(a[0]) // abs(a[1])
                if (a[0] < 0) != (a[1] < 0):
                    quotient = -quotient
                value = quotient if operation == "div" else a[0] - quotient * a[1]
            else:
                raise ValueError("unsupported executed integer operation: " + op)
            checked = mode == "checked" and operation not in {"shr"}
            try:
                return [cast_integer(value, kind, checked)]
            except ModelTrap:
                raise ModelTrap("overflow", op, operands=a, result_type=kind)
        if op == "buffer.load":
            return [a[0].load(a[1])]
        if op == "buffer.store":
            a[0].store(a[1], a[2])
            return []
        if op == "buffer.len":
            return [a[0].length]
        raise ValueError("unsupported executed SSA operation: " + op)


def raw_word(memory, at):
    return sum(memory.peek((at + b) & MASK) << (8 * b) for b in range(8))


def physical(memory, encoded):
    if encoded < TAG:
        return encoded
    slots = raw_word(memory, 139264 + 16)
    return (139264 + ((552 * slots + 144) & MASK) + (encoded & (TAG - 1))) & MASK


def get_word(memory, encoded):
    return raw_word(memory, physical(memory, encoded))


def set_raw_word(memory, at, value):
    require(0 <= value <= MASK, "setup word out of range")
    for byte in range(8):
        memory.poke((at + byte) & MASK, (value >> (8 * byte)) & 255)


def set_word(memory, encoded, value):
    set_raw_word(memory, physical(memory, encoded), value)


def descriptor(memory, node):
    page = get_word(memory, (4096 + 8 * (node >> 8)) & MASK)
    return (page + 672 * (node & 255)) & MASK


def descriptor_word(memory, node, offset):
    return get_word(memory, (descriptor(memory, node) + offset) & MASK)


def set_descriptor_word(memory, node, offset, value):
    set_word(memory, (descriptor(memory, node) + offset) & MASK, value)


def run_function(definitions, memory, handle=None, name=TARGET, args=None,
                 fast_words=True, resume=None, instruction_limit=200000000):
    state = memory.clone()
    vm = VM(definitions, fast_words, instruction_limit)
    actual = [state, handle] if args is None else [state if v == "__MEMORY__" else v for v in args]
    try:
        returned = vm.call(name, actual, resume)
        outcome = {"kind": "returned", "values": returned}
    except ModelTrap as error:
        outcome = {"kind": "trap", "trap": error.record}
    return {"outcome": outcome, "memory": state, "vm": vm}


def compare_runs(left, right, label, descriptor_trace=True, byte_trace=False):
    require(left["outcome"] == right["outcome"], label + ": result/first trap differs")
    require(left["memory"].state() == right["memory"].state(), label + ": full modeled Owner differs")
    require(left["vm"].audit_rows == right["vm"].audit_rows, label + ": original audit values differ")
    if descriptor_trace:
        require(left["vm"].descriptors == right["vm"].descriptors, label + ": descriptor visit/read differs")
    if byte_trace:
        require(left["memory"].events == right["memory"].events, label + ": ordered byte events differ")


def summarize_run(run):
    vm, memory = run["vm"], run["memory"]
    return {"outcome": run["outcome"], "state": memory.state_record(),
            "byte_reads": memory.read_count, "byte_writes": memory.write_count,
            "ssa_instructions": vm.instructions, "word_summaries": dict(vm.summary_calls),
            "functions_executed": dict(sorted(vm.executed_functions.items())),
            "ops_executed": dict(sorted(vm.executed_ops.items())),
            "target_blocks": dict(sorted(vm.target_blocks.items())),
            "descriptors_visited": len(vm.descriptors),
            "complete_descriptor_trace": pin(json_bytes(vm.descriptors)),
            "audit_rows": vm.audit_rows}


def exact_once(text, before, after, label):
    require(text.count(before) == 1, "nonunique exact edit: " + label)
    return text.replace(before, after, 1)


def helper_calibration(definitions, original, base):
    """Run the actual reader SSA, including every byte and the first failing byte."""
    rows = []
    variants = []
    for length in (0, 1, 7, 8, 9, 15, 16, 139279, 139280, 139287, 139288):
        raw = bytes((i * 29 + 7) & 255 for i in range(length))
        variants.append(("extent-" + str(length), Memory(raw, trace=True),
                         [0, 1, max(0, length - 8), max(0, length - 7), length, TAG, MASK]))
    wrap_slot = ((-17426) * pow(69, -1, 1 << 61)) % (1 << 61)
    for slots in (0, 1, 64, MASK, wrap_slot):
        memory = base.clone(trace=True)
        set_raw_word(memory, 139280, slots)
        variants.append(("slots-" + str(slots), memory,
                         [0, 7, 4096, len(memory.data) - 8, len(memory.data) - 7,
                          TAG - 8, TAG - 1, TAG, TAG + 1, TAG + 4096, MASK - 7, MASK]))
    for label, memory, addresses in variants:
        for address in addresses:
            reference = run_function(definitions, memory, name="getw",
                                     args=["__MEMORY__", address], fast_words=False)
            for name in sorted(PURE_WORD_READS):
                full = run_function(definitions, memory, name=name,
                                    args=["__MEMORY__", address], fast_words=False)
                summary = run_function(definitions, memory, name=name,
                                       args=["__MEMORY__", address], fast_words=True)
                compare_runs(full, summary, label + "/" + name, byte_trace=True)
                if name in WORD_READS:
                    compare_runs(reference, full, label + "/generic-vs-local", byte_trace=True)
                rows.append({"case": label, "reader": name, "address": address,
                             "outcome": full["outcome"], "complete_byte_events": full["memory"].events,
                             "full_ssa_equals_summary": True,
                             "generic_equals_original_local": name in WORD_READS})
    before = original.decode("ascii")
    first = before.index("  query96_dptr_v2:u64")
    last = before.index("  life_owner_scan_x47:", first)
    fragment = before[first:last]
    fragment_name = "model_original_inline_dptr_fragment"
    fragment_source = (
        "fn " + fragment_name +
        "(life_owner_scan_l_s:mutbuf,life_owner_scan_l_i:u64) -> (u64) effects(read,write,trap) entry(start)\n"
        "block start(life_owner_scan_l_s:mutbuf,life_owner_scan_l_i:u64)\n" +
        fragment + "  ret(life_owner_scan_x46)\nend\n").encode()
    helpers = dict(definitions, **{fragment_name: fragment_source})
    dptr_rows = []
    def check_dptr(label, memory, node):
        left = run_function(helpers, memory, name=fragment_name,
                            args=["__MEMORY__", node], fast_words=False)
        right = run_function(helpers, memory, name="dptr",
                             args=["__MEMORY__", node], fast_words=False)
        compare_runs(left, right, label, byte_trace=True)
        dptr_rows.append({"case": label, "node": node, "outcome": left["outcome"],
                          "complete_byte_events": left["memory"].events})
    for page in (0, 1, 2, 255):
        for present in range(9):
            extent = 4096 + page * 8 + present
            memory = Memory(bytes((i * 13 + 17) & 255 for i in range(extent)), trace=True)
            node = 1 if page == 0 else page * 256
            check_dptr("page-table-byte-truncation-" + str(page) + "-" + str(present), memory, node)
    for value in (0, 1, TAG - 673, TAG - 672, TAG - 1, TAG, TAG + 1, MASK - 672, MASK - 1, MASK):
        memory = base.clone(trace=True)
        for page in (0, 1, 2, 255):
            set_raw_word(memory, 4096 + 8 * page, value)
        for node in (0, 1, 255, 256, 257, 511, 512, 65535):
            check_dptr("pointer-" + str(value), memory, node)
    virtual = Memory(bytes(base.data), MASK, trace=True)
    check_dptr("u64-node-upper-bound-address-only", virtual, MASK)
    return {"readers": rows, "dptr": dptr_rows,
            "original_inline_fragment": {"source": fragment_source.decode(), **pin(fragment_source)},
            "reader_comparisons": len(rows), "dptr_comparisons": len(dptr_rows)}


def load_fixture(record, bind):
    packed = bind(record)
    raw = lzma.decompress(packed)
    require(pin(raw) == record["decoded"], "decoded Owner pin mismatch")
    census_raw = bind(record["census"])
    census = parse_json(census_raw)
    memory = Memory(raw)
    require(get_word(memory, 8) == census["next_node"], "fixture next-node mismatch")
    require(raw_word(memory, 139280) == census["slots"], "fixture slots mismatch")
    for text, words in census["all_live_descriptors84"].items():
        node = int(text)
        actual = [descriptor_word(memory, node, 8 * i) for i in range(84)]
        require(actual == words, "fixture full 84-word census mismatch: " + text)
    holders = []
    for text, words in census["all_live_descriptors84"].items():
        if words[5] == 63325 and words[0] == 0 and words[72] == 0 and words[9] == 1:
            holders.append({"node": int(text), "handle": words[24], "target": words[6]})
    require(holders, "fixture has no original valid lease holder")
    return {"record": record, "memory": memory, "census": census,
            "holders": sorted(holders, key=lambda x: x["node"])}


def build_cases(fixtures):
    cases = []
    def add(name, memory, holder, expected_error=None, expected_return=None, notes=""):
        cases.append({"name": name, "memory": memory, "handle": holder["handle"],
                      "holder": holder, "expected_error": expected_error,
                      "expected_return": expected_return, "notes": notes})
    for fixture in fixtures:
        for holder in fixture["holders"]:
            add(fixture["record"]["role"] + "-original-holder-" + str(holder["node"]),
                fixture["memory"].clone(), holder,
                notes="Complete unchanged captured Owner, actual original public handle.")
    short = next(f for f in fixtures if f["record"]["role"] == "short")
    base = short["memory"]
    nonleaf = next(h for h in short["holders"] if descriptor_word(base, h["target"], 40) != 0)
    leaf = next(h for h in short["holders"] if descriptor_word(base, h["target"], 40) == 0)
    require(nonleaf["target"] == 3 and nonleaf["node"] == 4 and leaf["target"] == 2,
            "pinned fixture geometry changed")
    for limit in (0, 1, 2, 255, 256, 257, 258, 65537):
        memory = base.clone()
        set_word(memory, 8, limit)
        add("limit-" + str(limit), memory, nonleaf)
    for value in (1, 9, MASK):
        memory = base.clone()
        set_word(memory, 0, value)
        add("preexisting-error-" + str(value), memory, nonleaf,
            expected_error=value, expected_return=0)
    for handle in (0, 1, MASK, nonleaf["handle"] ^ (1 << 32), 254 << 24):
        holder = dict(nonleaf, handle=handle)
        add("invalid-public-handle-" + str(handle), base.clone(), holder,
            expected_error=1, expected_return=0)
    mutations = [
        ("holder-kind-invalid", nonleaf["node"], 40, 0, 9, 0),
        ("holder-rank-invalid", nonleaf["node"], 0, 1, 9, 0),
        ("holder-dtype-invalid", nonleaf["node"], 576, 1, 9, 0),
        ("holder-dead", nonleaf["node"], 304, 0, 1, 0),
        ("holder-public-zero", nonleaf["node"], 200, 0, 1, 0),
        ("parent-zero", nonleaf["node"], 48, 0, 9, 0),
        ("parent-at-limit", nonleaf["node"], 48, 7, 9, 0),
        ("parent-edge-disabled", nonleaf["node"], 72, 0, 9, 0),
        ("parent-edge-audit-invalid-two", nonleaf["node"], 72, 2, 9, 0),
        ("target-rank-above-64", nonleaf["target"], 0, 65, 9, 0),
        ("target-not-live", nonleaf["target"], 304, 0, 9, 0),
        ("target-dtype-invalid", nonleaf["target"], 576, 3, 9, 0),
        ("target-incoming-underflow", nonleaf["target"], 208, 0, 9, 0),
        ("target-nonleaf-no-public", nonleaf["target"], 200, 0, 0, 0),
        ("target-nonleaf-retired-public", nonleaf["target"], 200, 2, 0, 0),
    ]
    for name, node, offset, value, error, returned in mutations:
        memory = base.clone()
        set_descriptor_word(memory, node, offset, value)
        add(name, memory, nonleaf, error, returned)
    for refs, expected_error, returned in ((0, 9, 0), (1, 0, 0), (2, 0, 1)):
        memory = base.clone()
        set_descriptor_word(memory, leaf["target"], 88, refs)
        add("leaf-enabled-refs-" + str(refs), memory, leaf, expected_error, returned)
    memory = base.clone()
    set_descriptor_word(memory, nonleaf["target"], 200, 0)
    set_descriptor_word(memory, nonleaf["target"], 208, 2)
    add("nonleaf-extra-incoming", memory, nonleaf, 0, 1)

    # A real contiguous zero page can be shared by inactive historical descriptors.
    page_start = len(base.data)
    extended = Memory(bytes(base.data) + bytes(672 * 256))
    for page in range(1, 256):
        set_raw_word(extended, 4096 + 8 * page, page_start)
    for limit in (255, 256, 257, 258, 512, 513, 65536):
        memory = extended.clone()
        set_word(memory, 8, limit)
        if limit % 256 == 0:
            slot = 4096 + 8 * (limit // 256)
            memory.forbidden = frozenset(range(slot, slot + 8))
        add("complete-scan-" + str(limit), memory, nonleaf, 0, 1,
            "Real contiguous appended zero page; page aliases are read only; next unused slot is forbidden.")
    for node in (1, 255, 256, 257):
        for enabled in (0, 1, 2):
            memory = extended.clone()
            set_word(memory, 8, max(258, node + 1))
            for offset, value in ((40, 63325), (48, nonleaf["target"]), (72, enabled), (304, 1)):
                set_descriptor_word(memory, node, offset, value)
            set_descriptor_word(memory, nonleaf["target"], 208, 2)
            add("lease-at-" + str(node) + "-enabled-" + str(enabled), memory, nonleaf,
                9 if enabled == 2 else 0, 0 if enabled == 2 else 1)

    for label, page in (("zero-page", 0), ("header-alias", 0), ("page-table-alias", 4096),
                        ("unaligned-page", page_start + 1), ("past-end-page", len(extended.data)),
                        ("partial-live-word", len(extended.data) - 308),
                        ("dead-live-then-kind-trap", MASK - 100)):
        memory = extended.clone()
        set_word(memory, 8, 258)
        set_raw_word(memory, 4104, page)
        add("page-" + label, memory, nonleaf)
    for label, value in (("tag-transition", TAG - 1000), ("u64-transition", MASK - 1000)):
        memory = Memory(bytes(extended.data), MASK)
        set_word(memory, 8, 260)
        set_raw_word(memory, 4104, value)
        add("logical-" + label, memory, nonleaf,
            notes="Synthetic virtual zero extension, not an allocatable native Owner claim.")
    require(len({case["name"] for case in cases}) == len(cases), "duplicate model case")
    return cases


def algebra_controls():
    rows = []
    seeds = [0, 1, 4096, TAG - 673, TAG - 672, TAG - 1, TAG, TAG + 1,
             MASK - 673, MASK - 672, MASK - 1, MASK]
    for seed in seeds:
        pages = [((seed + p * 0x9e3779b97f4a7c15) & MASK) for p in range(256)]
        cursor = (pages[0] + 672) & MASK
        digest = hashlib.sha256()
        page_reads = [0]
        for node in range(1, 65536):
            if node % 256 == 0:
                cursor = pages[node >> 8]
                page_reads.append(node >> 8)
            direct = (pages[node >> 8] + 672 * (node & 255)) & MASK
            require(cursor == direct, "u64 cursor induction counterexample")
            digest.update(node.to_bytes(8, "little") + direct.to_bytes(8, "little"))
            cursor = (cursor + 672) & MASK
        require(page_reads == list(range(256)), "address-only page extent")
        rows.append({"seed": seed, "positions_compared": 65535, "pages_read": page_reads,
                     "ordered_node_pointer_bytes_sha256": digest.hexdigest()})
    return rows


def negative_mutants(candidate):
    text = candidate.decode("ascii")
    mutations = {}
    start = "  branch cp_boundary life_owner_refresh(cp_s,cp_n,cp_p,cp_limit,cp_i,cp_raw,cp_enabled) life_owner_scan(cp_s,cp_n,cp_p,cp_limit,cp_i,cp_raw,cp_enabled,cp_cursor)\n"
    replacement = "  jump life_owner_scan(cp_s,cp_n,cp_p,cp_limit,cp_i,cp_raw,cp_enabled,cp_cursor)\n"
    mutations["missing-page-refresh"] = exact_once(text, start, replacement, "remove refresh")
    altered = exact_once(text, '  query96_cursor_stride:u64 = const() {"value":672}\n',
                         '  query96_cursor_stride:u64 = const() {"value":673}\n', "fast stride")
    altered = exact_once(altered, '  cn_stride:u64 = const() {"value":672}\n',
                         '  cn_stride:u64 = const() {"value":673}\n', "lease stride")
    mutations["incorrect-673-byte-stride"] = altered
    start = "  life_owner_loop_x45:bool = compare.lt(life_owner_loop_l_i,life_owner_loop_l_limit)\n"
    replacement = '  model_eager_cursor:u64 = call(life_owner_loop_l_s,life_owner_loop_l_i) {"function":"dptr"}\n' + start
    mutations["eager-next-page-read"] = exact_once(text, start, replacement, "prefetch before extent")
    mutations["incorrect-512-node-page"] = exact_once(
        text, '  cp_mask:u64 = const() {"value":255}\n',
        '  cp_mask:u64 = const() {"value":511}\n', "bad page mask")
    mutations["original-audit-disabled-one"] = exact_once(
        text, "life_owner_count_x64:bool = compare.le(life_owner_count_x62,life_owner_count_x63)",
        "life_owner_count_x64:bool = compare.lt(life_owner_count_x62,life_owner_count_x63)", "bad audit")
    mutations["loop-reads-end-descriptor"] = exact_once(
        text, "life_owner_loop_x45:bool = compare.lt(life_owner_loop_l_i,life_owner_loop_l_limit)",
        "life_owner_loop_x45:bool = compare.le(life_owner_loop_l_i,life_owner_loop_l_limit)", "bad extent")
    return {name: source.encode() for name, source in mutations.items()}


def run_frontiers(definitions, candidate_definitions, maximum_case, maximum_runs):
    rows = []
    original_function = Function(definitions[TARGET])
    candidate_function = Function(candidate_definitions[TARGET])
    for boundary in range(256, 65537, 256):
        memory = maximum_case["memory"].clone()
        set_word(memory, 8, boundary)
        next_slot = 4096 + 8 * (boundary >> 8)
        set_raw_word(memory, next_slot, MASK)
        memory.forbidden = frozenset(range(next_slot, next_slot + 8))
        runs = []
        for functions, function, full in ((definitions, original_function, maximum_runs[0]),
                                          (candidate_definitions, candidate_function, maximum_runs[1])):
            checkpoint = full["vm"].checkpoints[boundary]
            values = dict(checkpoint["parameters"], life_owner_loop_l_limit=boundary)
            actual = ["__MEMORY__" if kind == "mutbuf" else values[name]
                      for name, kind in function.blocks[checkpoint["block"]]["params"]]
            runs.append(run_function(functions, memory, args=actual, resume=checkpoint["block"]))
        compare_runs(*runs, "page-tail-" + str(boundary))
        require(runs[0]["outcome"] == {"kind": "returned", "values": [1]},
                "page tail did not finish the original whole-function tail")
        require(not runs[0]["vm"].descriptors and not runs[1]["vm"].descriptors,
                "page tail entered a descriptor")
        require(all(not run["memory"].page_byte_reads.get(i, 0)
                    for run in runs for i in range(next_slot, next_slot + 8)),
                "page tail read missing next page")
        rows.append({"boundary": boundary, "missing_next_page_slot": next_slot,
                     "source": "Checkpoints taken by complete start-to-return SSA runs at limit 65536.",
                     "continuation_scope": "Original loop and complete original terminal tail; not a second entry run.",
                     "prefix_reachability": "Only the stopping extent and an unread next-page slot change. All preceding loops keep their original i<limit result; target and holder remain below every tested extent.",
                     "original_checkpoint": maximum_runs[0]["vm"].checkpoints[boundary],
                     "candidate_checkpoint": maximum_runs[1]["vm"].checkpoints[boundary],
                     "original": summarize_run(runs[0]), "candidate": summarize_run(runs[1]),
                     "full_state_equal": True, "next_page_bytes_read": 0})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--request-sha256", required=True)
    args = parser.parse_args()
    started = time.monotonic()
    request_raw = args.request.read_bytes()
    require(sha(request_raw) == args.request_sha256, "request pin mismatch")
    request = parse_json(request_raw)
    require(request["schema"] == "heptatorch.r47.page-cursor.whole-ssa.request.v1", "request schema")
    require(request["allow_native_execution"] is False and request["allow_compilation"] is False,
            "this controller has no native execution authority")
    output = Path(request["output"])
    require(output.is_absolute() and not output.exists(), "create-only model output required")
    output.mkdir()
    inputs = {str(args.request): {"raw": request_raw, "pin": pin(request_raw)}}
    report = {"schema": "heptatorch.r47.page-cursor.whole-ssa.report.v1", "status": "RUNNING",
              "native_executed": False, "compiled": False, "source_qualification": None,
              "full3043_qualification": None, "full_pytorch_rewrite_complete": False,
              "model_scope": "Complete original/candidate target SSA with actual callees and pinned byte-reader summaries. Reader summaries are separately compared with complete actual helper SSA.",
              "external_alias_abi_assumption_added": False, "allocation_path_changed": False,
              "original_native_budget_seconds": 1200, "original_native_budget_changed": False}
    detail = {}
    def bind(record):
        raw = read_exact(record["path"], record)
        key = record["path"]
        require(key not in inputs or inputs[key]["raw"] == raw, "bound input changed")
        inputs[key] = {"raw": raw, "pin": pin(raw)}
        return raw
    def save():
        path = output / "REPORT.json"
        temporary = output / "REPORT.json.tmp"
        temporary.write_bytes(json_bytes(report))
        temporary.replace(path)
    try:
        require(Path(request["controller"]["path"]).resolve() == Path(__file__).resolve(), "controller path")
        bind(request["controller"])
        builder_raw = bind(request["builder"])
        builder = types.ModuleType("pinned_original_source_parser")
        builder.__dict__["__file__"] = request["builder"]["path"]
        exec(compile(builder_raw, request["builder"]["path"], "exec"), builder.__dict__)
        require(builder.LIMITS == request["original_14_limits"], "original limits changed")
        runtime_raw = bind(request["runtime"])
        parsed = builder.parse_source(runtime_raw)
        definitions = parsed["definitions"]
        original = bind(request["before"])
        candidate = bind(request["after"])
        require(definitions[TARGET] == original, "original function does not equal bound runtime")
        require(len(definitions) == 4470, "full runtime population changed")
        require(parsed["blocks"] == 44438 and parsed["instructions"] == 210404, "runtime shape")
        derivation = parse_json(bind(request["derivation"]))
        text = original.decode()
        require(len(derivation["edits"]) == 12, "twelve exact edits required")
        for edit in derivation["edits"]:
            text = exact_once(text, edit["before"], edit["after"], edit["label"])
        require(text.encode() == candidate, "forward exact reconstruction")
        for edit in reversed(derivation["edits"]):
            text = exact_once(text, edit["after"], edit["before"], edit["label"])
        require(text.encode() == original, "reverse exact reconstruction")
        chain = parse_json(bind(request["read_chain"]))
        for group in ("pure_functions", "unchanged_terminal_error_functions"):
            for name, record in chain[group].items():
                raw = record["whole_utf8"].encode()
                require(pin(raw) == {"bytes": record["bytes"], "sha256": record["sha256"]},
                        "chain source pin")
                require(definitions[name] == raw, "chain differs from actual runtime")
        for name, record in request["byte_summary_source_pins"].items():
            require(name in PURE_WORD_READS and pin(definitions[name]) == record, "summary body identity")
        require(set(request["byte_summary_source_pins"]) == PURE_WORD_READS, "unbound summary")
        before_function, after_function = Function(original), Function(candidate)
        require(len(before_function.blocks) == 15 and len(after_function.blocks) == 18, "target block shape")
        require(sum(len(b["ops"]) for b in before_function.blocks.values()) == 115 and
                sum(len(b["ops"]) for b in after_function.blocks.values()) == 115, "target instruction shape")
        candidate_definitions = dict(definitions, **{TARGET: candidate})
        closure, pending = set(), [TARGET]
        while pending:
            name = pending.pop()
            if name in closure:
                continue
            closure.add(name)
            require(name in definitions, "missing source in complete static closure")
            pending.extend(parsed["calls"][name])
        require(len(closure) == 395, "original static callee closure changed")
        detail["source_custody"] = {
            "complete_runtime": pin(runtime_raw),
            "full_target_before": pin(original), "full_target_after": pin(candidate),
            "twelve_step_forward_and_reverse": True,
            "complete_static_call_closure": {name: pin(definitions[name]) for name in sorted(closure)},
            "new_function_count": 0, "new_declared_import_count": 0,
            "native_object_or_image_qualification": None}
        fixtures = [load_fixture(record, bind) for record in request["fixtures"]]
        short = next(f for f in fixtures if f["record"]["role"] == "short")
        detail["helper_calibration"] = helper_calibration(definitions, original, short["memory"])
        detail["arbitrary_u64_cursor_algebra"] = algebra_controls()
        cases = build_cases(fixtures)
        detail["whole_function_cases"] = []
        retained = {}
        union_original, union_candidate = set(), set()
        for case in cases:
            left = run_function(definitions, case["memory"], case["handle"])
            right = run_function(candidate_definitions, case["memory"], case["handle"])
            compare_runs(left, right, case["name"])
            if case["expected_error"] is not None:
                require(get_word(left["memory"], 0) == case["expected_error"],
                        case["name"] + ": expected error did not occur")
            if case["expected_return"] is not None:
                require(left["outcome"] == {"kind": "returned", "values": [case["expected_return"]]},
                        case["name"] + ": expected result did not occur")
            union_original.update(left["vm"].target_blocks)
            union_candidate.update(right["vm"].target_blocks)
            if case["name"] == "complete-scan-65536":
                require([row[0] for row in left["vm"].descriptors] == list(range(1, 65536)),
                        "upper-bound whole SSA scan omitted/duplicated descriptor")
                require(set(left["vm"].checkpoints) == set(range(256, 65537, 256)),
                        "missing original page checkpoint")
                require(set(right["vm"].checkpoints) == set(range(256, 65537, 256)),
                        "missing candidate page checkpoint")
            detail["whole_function_cases"].append({
                "name": case["name"], "handle": case["handle"], "holder": case["holder"],
                "notes": case["notes"], "complete_input": case["memory"].complete_input(),
                "original": summarize_run(left), "candidate": summarize_run(right),
                "all_owner_bytes_equal": True,
                "complete_descriptor_read_sequence": left["vm"].descriptors,
                "identical_first_trap_or_return": True})
            retained[case["name"]] = (case, left, right)
        require(union_original == set(before_function.blocks), "original target block not exercised")
        require(union_candidate == set(after_function.blocks), "candidate target block not exercised")
        # Calibrate the same complete target from its real entry without any word summary.
        whole_calibration = []
        for case in cases[:2]:
            for label, program in (("original", definitions), ("candidate", candidate_definitions)):
                full = run_function(program, case["memory"], case["handle"], fast_words=False)
                fast = run_function(program, case["memory"], case["handle"], fast_words=True)
                compare_runs(full, fast, "whole-reader-calibration-" + case["name"])
                whole_calibration.append({"name": case["name"], "version": label,
                                          "full_ssa": summarize_run(full), "summarized": summarize_run(fast)})
        detail["whole_entry_without_word_summaries"] = whole_calibration
        maximum_case, maximum_left, maximum_right = retained["complete-scan-65536"]
        detail["all_256_page_tail_continuations"] = run_frontiers(
            definitions, candidate_definitions, maximum_case, (maximum_left, maximum_right))
        mutant_cases = ["complete-scan-256", "complete-scan-257", "complete-scan-258",
                        "short-original-holder-4", "logical-tag-transition", "page-dead-live-then-kind-trap"]
        detail["negative_mutants"] = []
        for name, mutant in negative_mutants(candidate).items():
            Function(mutant)  # Reject malformed controls instead of counting parse failure as detection.
            program = dict(definitions, **{TARGET: mutant})
            detections = []
            for case_name in mutant_cases:
                case, original_run, _ = retained[case_name]
                changed = run_function(program, case["memory"], case["handle"])
                try:
                    compare_runs(original_run, changed, name + "/" + case_name)
                except AssertionError as error:
                    detections.append({"case": case_name, "reason": str(error),
                                       "mutant": summarize_run(changed)})
            require(detections, "negative control was not detected: " + name)
            detail["negative_mutants"].append({"name": name, "source": mutant.decode(),
                                                **pin(mutant), "detections": detections})
        for path, record in inputs.items():
            require(read_exact(path, record["pin"]) == record["raw"], "input changed after complete model")
        detail_raw = json_bytes(detail)
        packed = zlib.compress(detail_raw, 9)
        require(zlib.decompress(packed) == detail_raw, "detail exact compression readback")
        detail_path = output / "COMPLETE_MODEL_DETAILS.json.zlib"
        detail_path.write_bytes(packed)
        require(detail_path.read_bytes() == packed, "detail file readback")
        report.update(status="PASS_MODEL_ONLY", elapsed_seconds=time.monotonic() - started,
                      source_custody=detail["source_custody"],
                      full_function_cases=len(cases),
                      full_original_blocks_exercised=sorted(union_original),
                      full_candidate_blocks_exercised=sorted(union_candidate),
                      complete_upper_bound_scan_descriptors=65535,
                      page_tail_continuations=len(detail["all_256_page_tail_continuations"]),
                      byte_reader_comparisons=detail["helper_calibration"]["reader_comparisons"],
                      original_inline_dptr_comparisons=detail["helper_calibration"]["dptr_comparisons"],
                      negative_mutants_detected=len(detail["negative_mutants"]),
                      all_inputs_unchanged=True,
                      inputs={path: record["pin"] for path, record in sorted(inputs.items())},
                      complete_details={"path": str(detail_path), **pin(packed), "decoded": pin(detail_raw)})
        save()
        print(json.dumps({"status": report["status"], "elapsed_seconds": report["elapsed_seconds"],
                          "full_function_cases": len(cases), "complete_upper_bound_scan_descriptors": 65535,
                          "page_tail_continuations": 256, "native_executed": False}))
        return 0
    except Exception as error:
        report.update(status="FAIL_MODEL", elapsed_seconds=time.monotonic() - started,
                      error_type=type(error).__name__, error=str(error),
                      inputs={path: record["pin"] for path, record in sorted(inputs.items())})
        if detail:
            partial = json_bytes(detail)
            (output / "PARTIAL_MODEL_DETAILS.json.zlib").write_bytes(zlib.compress(partial, 9))
            report["partial_details_decoded"] = pin(partial)
        save()
        print(json.dumps({"status": "FAIL_MODEL", "error": str(error)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
