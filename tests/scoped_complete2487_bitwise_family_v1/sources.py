"""Derive entire bitwise family producers with full parent custody and exact live CodeTypes."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "ec3d28cbc488a2fc3afb5ebac654cd43b5eed62c8eb930874d95e31612610300"
CORE_SOURCE = ROOT / "tests/scoped_complete2487_bitwise_v1/sources.py"
CORE_SOURCE_IDENTITY = {"bytes":42069,"sha256":"f79f7938f6959a4d9d37f8e178848082389cf58dc6b9a6b87db234337af65db2"}


def need(ok, reason):
    if not ok:
        raise AssertionError("complete bitwise family source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, expected=None):
    raw = path.read_bytes()
    need(expected is None or identity(raw) == expected, "entire physical dependency bytes and SHA")
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    need(path.read_bytes() == raw, "complete physical dependency stable through import")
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
    compile(current, "<complete-binary-family-derived-source>", "exec", dont_inherit=True, optimize=0)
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


def literal_inverse(original, current, item):
    restored = current
    for edit in reversed(item["edits"]):
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(type(count) is int and count > 0 and restored.count(after) == count,
             "whole reverse literal context and exact positive multiplicity")
        restored = restored.replace(after, before)
    need(restored == original, "global inverse restores every original byte")
    return identity(restored)



def derive():
    ledger_path = HERE / "source-edits.json"
    ledger_raw = ledger_path.read_bytes()
    need(identity(ledger_raw)["sha256"] == LEDGER_SHA, "entire source derivation ledger")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.scoped-complete2487.bitwise.complete-family-source-inverses.v1"
         and set(ledger["files"]) == {"entry", "driver", "verify", "custody", "transport", "join"}
         and ledger["whole_original_private_transport_supervision_and_cleanup_preserved"]
         and ledger["whole_original_bitwise_I64_and_Int32_numeric_producers_separately_admitted"]
         and ledger["each_family_bitwise_stages"] == 3 and ledger["each_family_private_stages"] == 2
         and ledger["original_per_family_input_pairs"] == 2559
         and ledger["original_per_family_bitwise_calls"] == 7677
         and ledger["original_per_family_native_children"] == 82
         and ledger["original_resource_limit_bytes"] == 56 << 20
         and ledger["complete_frozen2483_family_source_check_required"]
         and ledger["complete_frozen_legacy2487_family_source_check_required"]
         and ledger["complete_original_and_current_cold_images_required"] == 4
         and ledger["original_and_current_compiler_linker_children_required"] == 180
         and not ledger["new_native_identity_predicted"]
         and ledger["source_only"] and not ledger["native_executed"] and not ledger["actual_Torch_executed"]
         and not ledger["original_binary_numerical_qualification_transferred"],
         "exact full bitwise population and original custody scope without transferring old qualifications")
    complete_inputs = {}
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        need(path.is_relative_to(ROOT) and path.is_file(), "whole ordinary repository source")
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or fact == expected, "complete input byte length and SHA")
        need(complete_inputs.setdefault(str(path), fact) == fact, "one complete identity per input")
        if path.suffix == ".py":
            ast.parse(raw, filename=str(path))
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        return raw
    read(Path(__file__))
    read(ledger_path)
    core_raw = read(CORE_SOURCE, CORE_SOURCE_IDENTITY)
    core = load(CORE_SOURCE, "bitwise_family_all_original_numeric_sources", CORE_SOURCE_IDENTITY)
    core_proof = core.check()
    for path, fact in core_proof["complete_inputs"].items():
        read(path, fact)
    helper = ledger["complete_helpers"]
    need(helper["original_path"] == CORE_SOURCE.relative_to(ROOT).as_posix()
         and helper["source"] == CORE_SOURCE_IDENTITY
         and set(helper["functions"]) == {"definitions", "apply", "code_record", "live_code", "literal_inverse"},
         "five complete original source and typed-code helpers")
    old_defs, own_defs = definitions(core_raw), definitions(Path(__file__).read_bytes())
    for name, fact in helper["functions"].items():
        need(identity(old_defs[name]) == fact and own_defs[name] == old_defs[name],
             "entire original source/code helper remains byte-identical: " + name)
    constructor_row = ledger["parent_family_constructor"]
    constructor_path = ROOT / constructor_row["path"]
    constructor_identity = {key: constructor_row[key] for key in ("bytes", "sha256")}
    constructor_raw = read(constructor_path, constructor_identity)
    constructor = load(constructor_path, "bitwise_family_entire_parent_coordinator", constructor_identity)
    historical, parent_driver, parent_driver_proof = constructor.derive()
    parent_code = live_code(constructor, constructor_raw, str(constructor_path))
    parent_inputs = parent_driver_proof["complete_entire_source_inverse"]["complete_inputs"]
    for path, fact in parent_inputs.items():
        read(path, fact)
    read(constructor_path.with_name("sources.py"), {key: ledger["parent_family_source"][key]
                                                  for key in ("bytes", "sha256")})
    originals, current, proofs = {}, {}, {}
    expected_counts = {"entry":(3,4),"driver":(7,9),"verify":(14,6),"custody":(1,2),"transport":(1,17),"join":(11,6)}
    for key, item in ledger["files"].items():
        need((len(item["edits"]), len(item["preserved_complete_functions"])) == expected_counts[key],
             "complete explicit source edit and retained-body census: " + key)
        if key == "driver":
            need(item["virtual_original_constructor"] == constructor_row["path"],
                 "the complete virtual parent coordinator has its actual physical constructor")
            original = parent_driver
        else:
            original = read(ROOT / item["original_path"], item["original"])
        derived, retained = apply(original, item)
        inverse = literal_inverse(original, derived, item)
        if key != "driver":
            need(read(ROOT / item["current_path"], item["derived"]) == derived,
                 "actual complete physical producer equals its whole-source derivation")
        originals[key], current[key] = original, derived
        proofs[key] = dict(original=item["original"], current=item["derived"], edits=item["edits"],
            complete_positional_inverse=True, complete_global_literal_inverse=True,
            restored=inverse, preserved_complete_functions=retained)
    population_row = ledger["new_population_source"]
    population_path = ROOT / population_row["path"]
    read(population_path, {key: population_row[key] for key in ("bytes", "sha256")})
    need(constructor.derive() == (historical, parent_driver, parent_driver_proof)
         and core.check() == core_proof and ledger_path.read_bytes() == ledger_raw
         and live_code(constructor, constructor_raw, str(constructor_path)) == parent_code,
         "whole original coordinator and complete mathematical producers remain unchanged")
    for path, fact in complete_inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "all complete original and receiving source bytes stable")
    proof = dict(schema="heptatorch.scoped-complete2487.bitwise.family-entire-source-inverses.v1",
        complete_original_family_driver_derivation=parent_driver_proof,
        complete_actual_original_driver_constructor_code=parent_code,
        complete_original_bitwise_numeric_source_proof=core_proof,
        source_ledger=identity(ledger_raw), complete_derivations=proofs,
        complete_inputs=complete_inputs, all_original56MiB_and_native_request_limits_unchanged=True,
        all_original_private_and_supervisor_helpers_preserved=True,
        all_original_whole_archive_transport_and_restoration_predicates_preserved=True,
        each_family_has_three_complete_bitwise_stages=True, complete_private_before_after_stages=2,
        all19_live_CodeType_fields_required=True, source_only=True,
        actual_Torch_executed=False, native_executed=False, old_qualification_transferred=False)
    return originals, current, proof
