"""Exact combined3439 original94 application source, complete native custody and historical fixed92 reference."""
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMON = "tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"
COMMON_IDENTITY = dict(bytes=9237, sha256="ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188")
BASELINE = "34da88afacfc5680dc3274f8082edca87be4206a"
RUNNER = "tests/rankn_expand_v1/run.py"
PROTOCOL = "tests/differentiable_view_native_review/protocol.py"
OWNER = "tests/differentiable_view_native_review/owner_client.py"
CAS = "tests/rankn_views/owner_cas.py"
PROCESS = "tests/current_runtime_process.py"
REFERENCE_HELPER = "tests/pinned_reference_custody.py"


def load_base():
    path = ROOT / COMMON
    raw = path.read_bytes()
    if dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) != COMMON_IDENTITY:
        raise ValueError("whole original source-custody implementation")
    spec = importlib.util.spec_from_file_location("smallreduce_native_source_common", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


C = load_base()
need, identity, parse, dump = C.need, C.identity, C.parse, C.dump


def contract():
    value = parse(C.read(HERE / "contract.json")[0])
    need(value["schema"] == "heptatorch.int64-original94-combined3439.native-contract.v1"
         and value["baseline_commit"] == BASELINE
         and value["qualification"] == "HOLD"
         and value["source"] == dict(bytes=11299969, sha256="9e6dc820385807e5a357a23bd912653a3a339d33c03f1c5529ae83beb2d3cf51")
         and value["planned_population"] == dict(recipes=94, sides=2, native_processes=190,
              native_recipe_processes=188, prerequisite_factory_processes=2, forward_cases_per_side=80,
              matmul_refusals_per_side=11, factory_only_cases_per_side=1, resource_cases_per_side=2,
              historical_reference_cases=92, tensor_field_comparisons_per_side=3668)
         and value["candidate_native"] is None
         and value["actual_native_run"] is None and value["actual_reference_run"] is None
         and value["Torch_executed_this_run"] is False,
         "fixed exact combined3439 original94 application; future application identities unset")
    return value


def verify_actual(module, path, expected, bases=None):
    """Compare every actual top-level function and complete class method CodeType."""
    path = Path(path)
    raw, physical = C.read(path)
    need(identity(raw) == expected, "whole actual module source")
    tree = ast.parse(raw, filename=str(path))
    function_kinds = (ast.FunctionDef, ast.AsyncFunctionDef)
    definitions = [node for node in tree.body if isinstance(node, function_kinds + (ast.ClassDef,))]
    need(len({node.name for node in definitions}) == len(definitions)
         and all(not node.decorator_list for node in definitions),
         "complete unique original undecorated top-level definitions")
    assigned_functions = [node for node in tree.body if isinstance(node, (ast.Assign, ast.AnnAssign))
                          and isinstance(node.value, ast.Lambda)]
    need(not assigned_functions, "no unverified top-level function-valued assignments")
    compiled = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    codes = {code.co_name: code for code in compiled.co_consts
             if isinstance(code, types.CodeType)}
    functions = {key: value for key, value in vars(module).items()
                 if isinstance(value, types.FunctionType) and value.__module__ == module.__name__}
    classes = {key: value for key, value in vars(module).items()
               if isinstance(value, type) and value.__module__ == module.__name__}
    need(set(functions) == {node.name for node in definitions if isinstance(node, function_kinds)}
         and set(classes) == {node.name for node in definitions if isinstance(node, ast.ClassDef)},
         "all actual original definitions are present exactly")
    proof = {}
    for node in definitions:
        expected_code = codes[node.name]
        if isinstance(node, function_kinds):
            actual = functions[node.name]
            need(C.code_value(actual.__code__) == C.code_value(expected_code), "whole actual function " + node.name)
            proof[node.name] = C.code_value(expected_code)
            continue
        cls = classes[node.name]
        expected_bases = (bases or {}).get(node.name, (object,))
        need(type(cls) is type and cls.__bases__ == tuple(expected_bases)
             and not node.keywords
             and (bool(node.bases) == (node.name in (bases or {}))),
             "exact explicitly admitted original class inheritance")
        if node.bases:
            need(node.name == "Session" and len(node.bases) == 1
                 and ast.dump(node.bases[0], include_attributes=False)
                 == "Attribute(value=Name(id='transport', ctx=Load()), attr='OwnerSession', ctx=Load())",
                 "only the exact original protocol Session inheritance")
        methods = [part for part in node.body if isinstance(part, function_kinds)]
        need(all(not part.decorator_list for part in methods)
             and len({part.name for part in methods}) == len(methods), "whole undecorated original method census")
        actual_methods = {key: value for key, value in vars(cls).items() if isinstance(value, types.FunctionType)}
        need(set(actual_methods) == {part.name for part in methods}, "complete actual original method set")
        inner = {part.co_name: part for part in expected_code.co_consts if isinstance(part, types.CodeType)}
        for name, function in actual_methods.items():
            need(C.code_value(function.__code__) == C.code_value(inner[name]), "whole actual method " + node.name + "." + name)
            proof[node.name + "." + name] = C.code_value(inner[name])
    need(C.read(path) == (raw, physical), "complete imported source remained unchanged")
    return proof


def load(path, name, expected):
    return C.load_actual(Path(path), name, expected)


def local(name):
    row = contract()["local_inputs"][name]
    return load(HERE / name, "smallreduce_" + name.replace(".", "_"), row)


def original(relative, name):
    return load(ROOT / relative, name, contract()["original_stage_inputs"][relative])


class Reads:
    """Retain exact full-read identities; original files themselves remain in the archive."""
    def __init__(self):
        self.rows = {}

    def bind(self, path, expected=None):
        path = Path(path)
        before = path.lstat()
        need(path.is_absolute() and path == path.resolve(strict=True) and not path.is_symlink()
             and stat.S_ISREG(before.st_mode) and before.st_nlink >= 1,
             "canonical entire original regular file")
        raw = path.read_bytes()
        after = path.lstat()
        physical = {name: getattr(before, name) for name in C.PHYSICAL_FIELDS}
        need(len(raw) == before.st_size and physical == {name: getattr(after, name) for name in C.PHYSICAL_FIELDS},
             "complete stable read")
        fact = identity(raw)
        if expected is not None:
            need(fact == expected if isinstance(expected, dict) else fact["sha256"] == expected,
                 "complete expected input identity")
        row = dict(identity=fact, physical=physical)
        need(self.rows.setdefault(str(path), row) == row, "repeated complete file identity and physical record")
        return raw

    def unchanged(self):
        for path, row in list(self.rows.items()):
            self.bind(Path(path), row["identity"])
        return dict(sorted(self.rows.items()))


def json_lines(raw):
    need(not raw or raw.endswith(b"\n"), "whole JSONL EOF")
    rows = [parse(line) for line in raw.splitlines()]
    need(all(isinstance(row, dict) for row in rows), "complete object JSONL records")
    return rows


def source_inventory(reads):
    value = contract()
    for name, expected in value["local_inputs"].items():
        reads.bind(HERE / name, expected)
    reads.bind(HERE / "contract.json")
    for relative, expected in value["original_stage_inputs"].items():
        reads.bind(ROOT / relative, expected)
    reads.bind(ROOT / COMMON, COMMON_IDENTITY)
    return value


def runner_modules():
    value = contract()["original_stage_inputs"]
    runner, proof = load(ROOT / RUNNER, "smallreduce_original_runner", value[RUNNER])
    need(type(runner.Runner) is type and runner.Runner.__bases__ == (object,)
         and runner.Runner.__new__ is object.__new__, "original plain Runner allocation")
    wire = runner.wire
    protocol_proof = verify_actual(wire, ROOT / PROTOCOL, value[PROTOCOL],
                                  {"Session": (wire.transport.OwnerSession,)})
    owner_proof = verify_actual(wire.transport, ROOT / OWNER, value[OWNER])
    cas, cas_proof = load(ROOT / CAS, "smallreduce_original_owner_cas", value[CAS])
    return runner, wire, cas, dict(runner=proof, protocol=protocol_proof, owner=owner_proof, cas=cas_proof)


def verify_writer(writer, cas):
    need(type(writer).__name__ == "Writer" and type(writer).__bases__ == (object,), "actual original whole Owner writer class")
    expected = {name: value for name, value in vars(cas.Writer).items() if isinstance(value, types.FunctionType)}
    actual = {name: value for name, value in vars(type(writer)).items() if isinstance(value, types.FunctionType)}
    need(set(actual) == set(expected), "all original Writer methods")
    for name in expected:
        need(C.code_value(actual[name].__code__) == C.code_value(expected[name].__code__),
             "actual original Writer complete 19-field code")


def observe(owner, frame, label, handles, memory_type):
    need(set(owner) == {"pointer", "length", "bytes", "live"}
         and type(owner["pointer"]) is int and type(owner["length"]) is int
         and owner["pointer"] > 0 and owner["length"] == len(owner["bytes"]) and owner["live"] == 1,
         "entire original native Owner record")
    tensors = {}
    if handles:
        memory = memory_type(owner["bytes"])
        for name, token in handles.items():
            tensors[name] = memory.tensor(memory.public_node(token))
            tensors[name]["native_public_token"] = token
    return dict(label=label, frame=frame,
                owner=dict(pointer=owner["pointer"], length=owner["length"], live=owner["live"],
                           sha256=identity(owner["bytes"])["sha256"]),
                tensors=tensors)


def original_observer_source(raw):
    result = {}
    for name in ("object_address", "so_data_base", "so_slot_at", "dptr"):
        found = list(re.finditer(rb"^fn " + name.encode() + rb"\(.*?^end\n", raw, re.M | re.S))
        need(len(found) == 1, "complete actual native source observer body")
        result[name] = found[0].group()
    need(b'{"value":139264}' in result["object_address"]
         and b'{"value":552}' in result["so_data_base"]
         and b'{"value":672}' in result["dptr"], "original complete decoder address/slot/descriptor conventions")
    return {name: dict(identity=identity(body), complete_source=body.decode("ascii")) for name, body in result.items()}


def raw_transport(raw, magic):
    import struct
    at = 0
    bodies = []
    while at < len(raw):
        need(at + 16 <= len(raw), "complete outer transport header")
        observed, size = struct.unpack_from("<8sQ", raw, at)
        need(observed == magic and 32 <= size <= 1 << 20 and at + 16 + size <= len(raw),
             "original bounded complete outer frame")
        bodies.append(raw[at + 16:at + 16 + size])
        at += 16 + size
    need(at == len(raw), "entire transport file EOF")
    return bodies
