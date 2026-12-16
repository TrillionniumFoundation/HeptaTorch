"""Derive complete family sources and bind every actual callable to all19 CodeType fields."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "c65565287cafa4458a7b8344a97e2ee32f0aa65389cb504837a93cf051d6a27d"
PARENT_DERIVE = "tests/nested_int32_compare_qualification_v1/derive.py"
PARENT_DERIVE_SHA = "d28c7cf797001e565f0132a743caf649232e67daeff95cf8d8abcc6cb9257315"
PARENT_SOURCE = "tests/rankn_int32_compare_v1/sources.py"
PARENT_SOURCE_SHA = "789370ff614bd85ebb0122fa09bb47f6247f0c1254d0e7e3f01bc9090c5067b3"


def need(ok, reason):
    if not ok:
        raise AssertionError("complete comparison-family source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, pin=None):
    raw = path.read_bytes()
    need(pin is None or identity(raw)["sha256"] == pin, "entire physical source admission")
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    need(path.read_bytes() == raw, "whole physical source unchanged during import")
    return module


def definitions(raw):
    lines, result = raw.splitlines(keepends=True), {}
    def visit(body, prefix):
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                name = ".".join((*prefix, node.name))
                need(name not in result, "unique complete function")
                result[name] = b"".join(lines[node.lineno - 1:node.end_lineno])
                visit(node.body, (*prefix, node.name))
            elif isinstance(node, ast.ClassDef):
                visit(node.body, (*prefix, node.name))
    visit(ast.parse(raw).body, ())
    return result


def apply(original, item):
    need(identity(original) == item["original"], "the entire original producer identity")
    current, positions = original, []
    for edit in item["edits"]:
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(before != after and type(count) is int and count > 0 and current.count(before) == count,
             "each explicit complete source context and positive multiplicity")
        cursor = 0
        for _ in range(count):
            offset = current.index(before, cursor)
            positions.append((offset, before, after))
            current = current[:offset] + after + current[offset + len(before):]
            cursor = offset + len(after)
    restored = current
    for offset, before, after in reversed(positions):
        need(restored[offset:offset + len(after)] == after, "whole positional inverse context")
        restored = restored[:offset] + before + restored[offset + len(after):]
    need(restored == original and identity(current) == item["derived"],
         "the complete original source is restored and exact target reached")
    before_definitions, after_definitions = definitions(original), definitions(current)
    retained = {}
    for name in item["preserved_complete_functions"]:
        need(name in before_definitions and before_definitions[name] == after_definitions[name],
             "entire original callable source preserved: " + name)
        retained[name] = identity(before_definitions[name])
    compile(current, "<complete-comparison-family-derived-source>", "exec", dont_inherit=True, optimize=0)
    return current, retained


def code_record(code):
    def constant(value):
        if isinstance(value, types.CodeType):
            return dict(type="code", value=code_record(value))
        if value is None:
            return dict(type="None")
        if value is Ellipsis:
            return dict(type="Ellipsis")
        if type(value) is bool:
            return dict(type="bool", value=value)
        if type(value) is int:
            return dict(type="int", decimal=str(value))
        if type(value) is float:
            return dict(type="float", IEEE754_binary64=struct.pack(">d", value).hex())
        if type(value) is complex:
            return dict(type="complex", real=struct.pack(">d", value.real).hex(),
                        imaginary=struct.pack(">d", value.imag).hex())
        if type(value) is str:
            return dict(type="str", value=value)
        if type(value) is bytes:
            return dict(type="bytes", value=value.hex())
        if type(value) is tuple:
            return dict(type="tuple", values=[constant(item) for item in value])
        if type(value) is frozenset:
            values = [constant(item) for item in value]
            return dict(type="frozenset", values=sorted(values, key=lambda item:
                json.dumps(item, sort_keys=True, separators=(",", ":"), allow_nan=False)))
        raise AssertionError(("unknown immutable source constant", type(value).__name__))
    fields = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
        "co_stacksize", "co_flags", "co_name", "co_qualname", "co_firstlineno", "co_filename",
        "co_names", "co_varnames", "co_freevars", "co_cellvars")
    result = {name: getattr(code, name) for name in fields}
    for name in ("co_code", "co_lnotab", "co_linetable", "co_exceptiontable"):
        result[name] = getattr(code, name).hex()
    result["co_consts"] = [constant(item) for item in code.co_consts]
    need(len(result) == 19, "every declared immutable CodeType field is represented")
    return result


def live_code(module, raw, filename):
    tree = ast.parse(raw, filename=str(filename))
    root = compile(raw, str(filename), "exec", dont_inherit=True, optimize=0)
    constants = {item.co_name: item for item in root.co_consts if isinstance(item, types.CodeType)}
    facts = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            actual = getattr(module, node.name)
            need(isinstance(actual, types.FunctionType), "actual declared function exists")
            expected = code_record(constants[node.name])
            need(code_record(actual.__code__) == expected,
                 "all19 live function fields and typed constants equal the complete producer: " + node.name)
            facts[node.name] = identity(json.dumps(expected, sort_keys=True,
                separators=(",", ":"), allow_nan=False).encode())
        elif isinstance(node, ast.ClassDef):
            current = getattr(module, node.name)
            compiled = {item.co_name: item for item in constants[node.name].co_consts
                        if isinstance(item, types.CodeType)}
            for method in node.body:
                if not isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                actual = getattr(current, method.name)
                if isinstance(actual, types.MethodType):
                    actual = actual.__func__
                need(isinstance(actual, types.FunctionType), "actual declared method exists")
                expected = code_record(compiled[method.name])
                need(code_record(actual.__code__) == expected,
                     "all19 live method fields and typed constants equal the complete source")
                facts[node.name + "." + method.name] = identity(json.dumps(expected, sort_keys=True,
                    separators=(",", ":"), allow_nan=False).encode())
    need(facts, "nonempty complete live callable census")
    return dict(source=identity(raw), filename=str(filename), callables=facts,
        all19_CodeType_fields_equal=True, all_typed_constant_bits_preserved=True,
        complete_nested_CodeTypes_recursively_compared=True, no_numeric_execution=True)


def loop_body(raw, current):
    tree = ast.parse(raw)
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "execute")
    found = [node for node in function.body if isinstance(node, ast.For)
             and isinstance(node.target, ast.Name) and node.target.id == "dtype"]
    need(len(found) == 1 and not found[0].orelse, "one whole original comparison population loop")
    node = found[0]
    need(isinstance(node.iter, ast.Tuple) and
         ((current and len(node.iter.elts) == 1 and isinstance(node.iter.elts[0], ast.Name)
           and node.iter.elts[0].id == "selected_dtype") or
          (not current and [ast.literal_eval(value) for value in node.iter.elts] == ["i64", "int32"])),
         "the only population split selects exactly one original dtype family")
    lines = raw.splitlines(keepends=True)
    return b"".join(lines[node.body[0].lineno - 1:node.end_lineno])


def derive():
    ledger_path = HERE / "source-edits.json"
    raw = ledger_path.read_bytes()
    need(identity(raw)["sha256"] == LEDGER_SHA, "whole fixed family source ledger")
    ledger = json.loads(raw)
    need(ledger["schema"] == "heptatorch.compare2444.family-complete-source-inverses.v1"
         and set(ledger["files"]) == {"population", "driver", "verify"}
         and ledger["whole_original_numerical_Owner_resource_and_supervisor_predicates_preserved"]
         and ledger["explicit_single_dtype_jobs"] and ledger["original_family_stage_count"] == 6
         and ledger["original_per_family_counts"] == {
             "i64":dict(cases=2566,matrix_calls=15396,successful_matrix_calls=15012,raw_frames=8502,
                        structural_cases=179,successes_with_lifecycle_and_recovery=15096),
             "int32":dict(cases=2569,matrix_calls=15414,successful_matrix_calls=15030,raw_frames=8550,
                          structural_cases=182,successes_with_lifecycle_and_recovery=15114)}
         and ledger["original_per_family_native_children"] == 83
         and ledger["original_resource_limit_bytes"] == 24 << 20
         and not ledger["old_numerical_qualification_transferred"],
         "explicit disjoint complete family scope with all original numerical and resource populations")
    constructor_path = ROOT / PARENT_DERIVE
    constructor_raw = constructor_path.read_bytes()
    constructor = load(constructor_path, "comparison_family_original_complete_driver_constructor", PARENT_DERIVE_SHA)
    original_driver, driver, original_driver_proof = constructor.derive()
    parent_code = live_code(constructor, constructor_raw, constructor_path)
    originals = {"driver": driver}
    complete_inputs = {str(ledger_path): identity(raw), str(constructor_path): identity(constructor_raw),
                      str(ROOT / original_driver_proof["original_path"]): identity(original_driver)}
    parent_ledger = constructor_path.with_name("source-edits.json")
    complete_inputs[str(parent_ledger)] = identity(parent_ledger.read_bytes())
    for key in ("population", "verify"):
        path = ROOT / ledger["files"][key]["original_path"]
        originals[key] = path.read_bytes()
        complete_inputs[str(path)] = identity(originals[key])
    expected_counts = {"population": (9, 4), "driver": (12, 9), "verify": (25, 5)}
    sources, proofs = {}, {}
    for name, item in ledger["files"].items():
        need((len(item["edits"]), len(item["preserved_complete_functions"])) == expected_counts[name],
             "every original producer edit and retained-helper census: " + name)
        derived, retained = apply(originals[name], item)
        sources[name] = derived
        proofs[name] = dict(original=item["original"], derived=item["derived"],
            original_source_location=item.get("original_path", item.get("virtual_original_constructor")),
            edits=item["edits"], preserved_complete_functions=retained,
            complete_original_source_inverse=True)
    old_loop, new_loop = loop_body(originals["population"], False), loop_body(sources["population"], True)
    need(old_loop == new_loop and identity(old_loop) == ledger["whole_original_population_loop_body"],
         "every byte of the complete original actual reference/native/replay/geometry loop remains unchanged")
    need((HERE / "verify.py").read_bytes() == sources["verify"],
         "the actual final-reader physical source is the complete admitted derived producer")
    need(constructor.derive() == (original_driver, driver, original_driver_proof)
         and constructor_path.read_bytes() == constructor_raw and ledger_path.read_bytes() == raw,
         "both entire original and family source derivations remain stable")
    proof = dict(schema="heptatorch.compare2444.family-entire-source-inverses.v1",
        complete_original_driver_derivation=original_driver_proof,
        complete_actual_original_driver_constructor_code=parent_code,
        source_ledger=identity(raw), complete_derivations=proofs,
        complete_original_numerical_loop=identity(old_loop),
        entire_original_numerical_loop_byte_identical=True,
        complete_inputs=complete_inputs, all_original24MiB_and_native_request_limits_unchanged=True,
        all_original_private_and_supervisor_bodies_preserved=True,
        each_family_has_six_complete_original_stages=True,
        all19_live_CodeType_fields_required=True, source_only=True,
        actual_Torch_executed=False, native_executed=False, old_qualification_transferred=False)
    return originals, sources, proof
