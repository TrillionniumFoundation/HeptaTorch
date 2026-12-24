"""Finite semantic cases; the protocol fixture is SOURCE-only and never a native backend."""
import ast
import copy
import math
import struct
import sys
import textwrap
import threading
import weakref
from pathlib import Path

import truth_common as C

OPERATIONS = ("bool", "if", "not", "and", "or")
HANDLE = (1 << 32) | (1 << 24) | 1
DTYPES = ("float32", "float64", "int64", "bool", "complex64", "complex128")


def fixed_cases(root, inputs):
    raw, _ = C.physical(root / inputs["cases"]["path"], inputs["cases"])
    value = C.decode(raw)
    C.need(value["schema"] == "heptatorch.tensor-truth-value.fixed-cases.v1"
           and value["operations"] == list(OPERATIONS)
           and value["expected_cases"] == len(value["cases"]) == 79
           and value["expected_returns"] == 55 and value["expected_ambiguity_errors"] == 24,
           "complete finite case contract")
    ids = set()
    for row in value["cases"]:
        C.need(type(row) is dict and set(row) == {
            "id", "dtype", "base_raw", "base_shape", "shape", "stride",
            "storage_offset", "logical_raw", "layout", "requires_grad", "expected"},
            "exact complete case")
        C.need(type(row["id"]) is str and row["id"] not in ids
               and all(c.isalnum() or c in "-_" for c in row["id"]), "unique fixed safe case id")
        ids.add(row["id"])
        C.need(row["dtype"] in DTYPES and row["layout"] in ("direct", "offset-one", "transpose")
               and type(row["requires_grad"]) is bool, "fixed case mode")
        for key in ("base_shape", "shape", "stride"):
            C.need(type(row[key]) is list and len(row[key]) <= 4
                   and all(type(x) is int and 0 <= x <= 4 for x in row[key]), "bounded geometry")
        C.need(len(row["shape"]) == len(row["stride"])
               and type(row["storage_offset"]) is int and 0 <= row["storage_offset"] <= 1,
               "fixed stride and offset")
        width = {"float32": 4, "float64": 8, "int64": 8, "bool": 1,
                 "complex64": 8, "complex128": 16}[row["dtype"]]
        for key in ("base_raw", "logical_raw"):
            C.need(type(row[key]) is str and bytes.fromhex(row[key]).hex() == row[key],
                   "complete exact little-endian fixture bytes")
        C.need(len(bytes.fromhex(row["base_raw"])) == math.prod(row["base_shape"]) * width
               and len(bytes.fromhex(row["logical_raw"])) == math.prod(row["shape"]) * width,
               "whole fixture extent")
        size = math.prod(row["shape"])
        expected = row["expected"]
        if size == 1:
            C.need(set(expected) == {"kind", "value"} and expected["kind"] == "return"
                   and type(expected["value"]) is bool, "singleton truth expectation")
        else:
            message = ("Boolean value of Tensor with no values is ambiguous" if size == 0 else
                       "Boolean value of Tensor with more than one value is ambiguous")
            C.need(expected == {"kind": "raise", "type": "RuntimeError", "message": message},
                   "distinct exact ambiguity expectation")
        if row["requires_grad"]:
            C.need(row["dtype"] in ("float32", "float64") and not row["shape"],
                   "finite native gradient leaf cases")
    C.need(sum(r["expected"]["kind"] == "return" for r in value["cases"]) == 55,
           "exact positive and negative populations")
    return value["cases"]


def expected_operation(case, operation):
    if case["expected"]["kind"] == "raise":
        return dict(case["expected"])
    truth = case["expected"]["value"]
    if operation == "bool":
        value = truth
    elif operation == "if":
        value = "then" if truth else "else"
    elif operation == "not":
        value = not truth
    elif operation == "and":
        value = "marker" if truth else "tensor"
    elif operation == "or":
        value = "tensor" if truth else "marker"
    else:
        raise ValueError("unknown truth operation")
    return {"kind": "return", "value": value}


def observe_operation(tensor, operation):
    marker = object()
    try:
        if operation == "bool":
            value = bool(tensor)
        elif operation == "if":
            if tensor:
                value = "then"
            else:
                value = "else"
        elif operation == "not":
            value = not tensor
        elif operation == "and":
            value = tensor and marker
        elif operation == "or":
            value = tensor or marker
        else:
            raise ValueError("unknown truth operation")
        if operation in ("and", "or"):
            C.need(value is tensor or value is marker, "Python short-circuit result identity")
            value = "tensor" if value is tensor else "marker"
        return {"kind": "return", "value": value}
    except Exception as exc:
        return {"kind": "raise", **C.error(exc)}


class ProbeGate:
    def __init__(self):
        self.lock = threading.RLock()
        self.depth = 0

    def __enter__(self):
        self.lock.acquire()
        self.depth += 1
        return self

    def __exit__(self, kind, value, trace):
        self.depth -= 1
        self.lock.release()
        return False


class LiteralProtocolFixture:
    """Respond only with fixed metadata/value bytes. This starts no HIA process."""
    def __init__(self, package, gate, case):
        self.package = package
        self.gate = gate
        self.case = case
        self.calls = []
        self.closed = False
        self.corruption = None

    def request(self, commands):
        C.need(commands == [(13, HANDLE), (96, HANDLE, 0)], "SOURCE exact metadata request")
        C.need(self.gate.depth > 0, "actual frontend holds its gate")
        self.calls.append({"opcodes": [13, 96], "lock_depth": self.gate.depth})
        c = self.case
        dtype = getattr(self.package, c["dtype"])
        rank = len(c["shape"])
        words = [rank, math.prod(c["shape"]), int(c["requires_grad"])]
        words += c["shape"] + [0] * (4 - rank)
        words += c["stride"] + [0] * (4 - rank)
        words += [(1 << 32) | (2 << 24) | 1, (1 << 32) | (3 << 24) | 1, 0,
                  c["storage_offset"] * dtype.itemsize, len(bytes.fromhex(c["base_raw"]))]
        C.need(len(words) == 16, "complete metadata fixture")
        body = struct.pack("<16Q", *words)
        if self.corruption == "metadata":
            body = body[:-1]
        return [self.package.Response(13, HANDLE, body),
                self.package.Response(96, dtype.value,
                    struct.pack("<4Q", dtype.value, dtype.itemsize, 1, 1))]

    def command(self, opcode, handle, *fields):
        # SOURCE-only exact current physical metadata protocol. No HIA process.
        command = (opcode, handle, *fields)
        C.need(command in ((13, HANDLE), (96, HANDLE, 6), (98, HANDLE, 0, 1)),
               "SOURCE exact current metadata or singleton getter command")
        C.need(self.gate.depth > 0, "actual frontend holds its gate")
        packet = self.package.encode_packet([command])
        inspect = opcode == 96
        expected_packet = (b"HTINSP01" if inspect else b"HTORCH03") + struct.pack(
            "<3Q", 1, 96, int(inspect)) + struct.pack(
            "<8Q", *(command + (0,) * (8 - len(command))))
        C.need(packet == expected_packet, "whole original current native encoder result")
        c = self.case
        dtype = getattr(self.package, c["dtype"])
        if opcode == 13:
            rank = len(c["shape"])
            words = [rank, math.prod(c["shape"]), int(c["requires_grad"])]
            words += c["shape"] + [0] * (4 - rank)
            words += c["stride"] + [0] * (4 - rank)
            words += [(1 << 32) | (2 << 24) | 1, (1 << 32) | (3 << 24) | 1, 0,
                      c["storage_offset"] * dtype.itemsize, len(bytes.fromhex(c["base_raw"]))]
            C.need(len(words) == 16, "complete original metadata fixture")
            raw = struct.pack("<16Q", *words)
            if self.corruption == "metadata":
                raw = raw[:-1]
            value = HANDLE
        elif opcode == 96:
            raw = struct.pack("<5Q", dtype.value, dtype.itemsize, 1, 1, 0)
            value = dtype.value
        else:
            raw = bytes.fromhex(c["logical_raw"])
            if self.corruption == "values":
                raw = raw[:-1]
            value = 1
        self.calls.append({"opcodes": [opcode], "lock_depth": self.gate.depth,
                           "command": list(command), "encoded_packet_hex": packet.hex(),
                           "response_value": value, "complete_response_payload_hex": raw.hex()})
        return self.package.Response(opcode, value, raw)


def probe(package, case):
    session = object.__new__(package.TensorSession)
    session._gate = ProbeGate()
    session._tensors = weakref.WeakValueDictionary()
    session._grad_nodes = weakref.WeakValueDictionary()
    session.native = LiteralProtocolFixture(package, session._gate, case)
    tm = sys.modules[package.__name__ + "._tensor"]
    tensor = package.Tensor(session, HANDLE, _key=tm._TOKEN)
    return tensor, session


def check_method_derivation(root, inputs):
    before, _ = C.physical(root / inputs["baseline_tensor"]["path"], inputs["baseline_tensor"])
    after, _ = C.physical(root / inputs["client"]["_tensor.py"]["path"],
                          inputs["client"]["_tensor.py"])
    raw, _ = C.physical(root / inputs["derivation"]["path"], inputs["derivation"])
    proof = C.decode(raw)
    old = proof["before_method"].encode()
    new = proof["after_method"].encode()
    C.need(before.count(old) == after.count(new) == 1 and before.replace(old, new, 1) == after
           and after.replace(new, old, 1) == before, "complete whole-method forward and inverse")
    def stripped(body):
        tree = ast.parse(body)
        cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Tensor")
        nodes = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "__bool__"]
        C.need(len(nodes) == 1, "one actual Tensor truth method")
        cls.body.remove(nodes[0])
        return ast.dump(tree, include_attributes=False)
    C.need(stripped(before) == stripped(after), "every other complete AST node unchanged")
    old_scope = {}
    exec(compile(textwrap.dedent(old.decode()), "<whole-original-Tensor.__bool__>", "exec"),
         old_scope)
    C.need(callable(old_scope["__bool__"]), "actual original method compiled")
    return old_scope["__bool__"], {"whole_file_forward_inverse": True,
            "all_other_AST_unchanged": True, "native_arithmetic_implementation_added": False}


def source_cases(root, inputs, package):
    old_bool, derivation = check_method_derivation(root, inputs)
    rows = []
    for case in fixed_cases(root, inputs):
        tensor, session = probe(package, case)
        observed = []
        for operation in OPERATIONS:
            start = len(session.native.calls)
            actual = observe_operation(tensor, operation)
            expected = expected_operation(case, operation)
            calls = session.native.calls[start:]
            C.need(actual == expected, "actual full frontend SOURCE result: " + case["id"])
            pattern = ([[13], [96]] * 3 + [[98]] if case["expected"]["kind"] == "return"
                       else [[13], [96]])
            C.need([c["opcodes"] for c in calls] == pattern and session._gate.depth == 0
                   and [c["lock_depth"] for c in calls] == (
                       [3, 3, 4, 4, 5, 5, 3] if case["expected"]["kind"] == "return" else [3, 3]),
                   "SOURCE exact complete metadata/getter path and atomic gate")
            observed.append({"operation": operation, "result": actual, "complete_calls": calls})
        baseline_tensor, baseline_session = probe(package, case)
        try:
            old = {"kind": "return", "value": old_bool(baseline_tensor)}
        except Exception as exc:
            old = {"kind": "raise", **C.error(exc)}
        expected_old = (case["expected"] if case["expected"]["kind"] == "return" else
                        {"kind": "raise", "type": "ValueError",
                         "message": "item() requires exactly one Tensor element"})
        C.need(old == expected_old and baseline_session._gate.depth == 0,
               "original implementation reproduces the exact exception mismatch")
        if case["expected"]["kind"] == "raise":
            try:
                tensor.item()
            except Exception as exc:
                item = C.error(exc)
            else:
                raise ValueError("item unexpectedly accepted nonsingleton")
            C.need(item == {"type": "ValueError",
                           "message": "item() requires exactly one Tensor element"},
                   "independent item() error behavior remains unchanged")
        else:
            item = {"python_type": type(tensor.item()).__name__,
                    "truth": bool(tensor.item())}
            C.need(item["truth"] is case["expected"]["value"], "unchanged native scalar decoding")
        rows.append({"id": case["id"], "operations": observed, "old_method": old,
                     "item_behavior": item, "status": "PASS_SOURCE_FRONTEND_PROTOCOL_FIXTURE"})
    corruptions = []
    scalar = next(c for c in fixed_cases(root, inputs) if c["id"] == "float32-scalar-positive_one")
    for mode in ("metadata", "values", "released", "closed"):
        tensor, session = probe(package, scalar)
        if mode in ("metadata", "values"):
            session.native.corruption = mode
        elif mode == "released":
            tensor._released = True
        else:
            session.native.closed = True
        result = observe_operation(tensor, "bool")
        C.need(result["kind"] == "raise" and result["type"] == "ProtocolError"
               and session._gate.depth == 0, "actual malformed/lifetime error propagated")
        corruptions.append({"mode": mode, "result": result,
                            "complete_calls": session.native.calls})
    return {"cases": rows, "negative_protocol_controls": corruptions, "derivation": derivation,
            "cases_passed": len(rows), "truth_operations_passed": len(rows) * len(OPERATIONS),
            "original_mismatches_reproduced": 24,
            "protocol_fixture_only": True, "native_execution_performed": False}


def parse_requests(raw):
    frames = []
    at = 0
    while at < len(raw):
        C.need(at + 16 <= len(raw), "complete original request envelope")
        magic, length = struct.unpack_from("<8sQ", raw, at)
        C.need(magic == b"HTOWNR01" and 32 <= length <= 1048576
               and at + 16 + length <= len(raw), "complete native request extent")
        body = raw[at + 16:at + 16 + length]
        signature, count, slots, pool = struct.unpack_from("<8s3Q", body)
        C.need(signature == b"HTOSOBJ1" and 32 + count * 64 <= len(body),
               "complete native command records")
        frames.append([struct.unpack_from("<Q", body, 32 + i * 64)[0] for i in range(count)])
        at += 16 + length
    C.need(at == len(raw), "entire framed request consumed")
    return frames
