#!/usr/bin/env python3
"""Admit complete old I64 and four-byte bitwise producers without running native or Torch."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "4673c33e41b274d40c121e0a8a4c2cb851f6e28a646e2dd7db28744b6de480e8"


def need(ok, reason):
    if not ok:
        raise AssertionError("complete bitwise2469 source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw, "whole physical producer unchanged during import")
    return value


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


def capture_active(modules, source_proof):
    records = source_proof["complete_inputs"]
    result = {}
    for module in modules:
        path = Path(module.__file__).resolve(strict=True)
        need(str(path) in records, "actual callable module belongs to the complete admitted sources")
        raw = path.read_bytes()
        need(identity(raw) == records[str(path)], "actual callable module retains every admitted byte")
        row = live_code(module, raw, str(path))
        need(result.setdefault(str(path), row) == row, "same source has identical actual callables on every use")
    need(result, "nonempty actual producer callable census")
    return result


def matrix_sources(modules):
    current32 = modules["tests/rankn_int32_bitwise_v1/cases.py"]
    current64 = modules["tests/union2469_i64_bitwise_v1/cases.py"]
    original32 = load(ROOT / "tests/rankn_int32_binary_v1/cases.py", "bitwise_complete_previous_int32_recipes")
    original64 = load(ROOT / "tests/rankn_i64_bitwise/cases.py", "bitwise_complete_original_i64_recipes")
    rows32, rows64 = current32.cases(), current64.cases()
    need(rows32 == original32.cases() and rows64 == original64.cases(),
         "all complete physical recipes equal the fixed prior dtype-specific sources")
    need(len(rows32) == len(rows64) == 2559
         and current32.ACTIONS == current64.ACTIONS ==
             {1: "bitwise_and", 2: "bitwise_or", 3: "bitwise_xor"},
         "all2559 pairs and three original bitwise operations per dtype")
    largest_stride = 0
    for new, old in zip(rows32, rows64):
        need({key: value for key, value in new.items() if key not in ("left", "right")} ==
             {key: value for key, value in old.items() if key not in ("left", "right")},
             "every original case id, rank, pattern, relation and ordering remains")
        for side in ("left", "right"):
            a, b = new[side], old[side]
            need(all(a[key] == b[key] for key in ("shape", "strides", "offset", "storage_elements", "layout")),
                 "all original geometry retains complete64-bit values")
            need(a["dtype"] == 7 and a["width"] == 4 and b["dtype"] == 2 and b["width"] == 8
                 and len(bytes.fromhex(a["physical_hex"])) == 4 * a["storage_elements"]
                 and len(bytes.fromhex(b["physical_hex"])) == 8 * b["storage_elements"],
                 "only typed input data width changes")
            need(current32.geometry(a) == struct.pack("<" + "Q" * (4 + 2 * len(a["shape"])),
                a["dtype"], len(a["shape"]), a["offset"], a["storage_elements"], *a["shape"], *a["strides"]),
                 "all wire geometry fields remain unsigned64-bit")
            largest_stride = max(largest_stride, max(a["strides"], default=0))
    need(largest_stride == (1 << 63) - 1, "complete maximum64-bit singleton and empty geometry remains")
    def specs(path):
        tree = ast.parse((ROOT / path).read_bytes())
        function = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                        and node.name == "refusal_cases")
        values = [ast.literal_eval(node.value) for node in function.body if isinstance(node, ast.Assign)
                  and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                  and node.targets[0].id == "specs"]
        need(len(values) == 1, "one complete actual wrong-dtype population")
        return values[0]
    old_specs = specs("tests/rankn_i64_bitwise/qualify.py")
    new_specs = specs("tests/rankn_int32_bitwise_v1/qualify.py")
    need(set(old_specs) == {0, 1, 4, 5, 6}
         and new_specs == (old_specs | {2: (8, 1)}),
         "all original wrong-dtype cases remain with one additional real I64 source per rank")
    return dict(input_pairs_per_dtype=2559, operator_calls_per_dtype=7677,
                old_I64_recipes_exact=True, prior_Int32_recipes_exact=True,
                maximum_geometry_stride=str(largest_stride), all_geometry_words64bit=True,
                added_mixed_dtype_source_frames=3, added_mixed_dtype_refusals=18,
                added_I32_native_frames=21, mathematical_native_or_Torch_execution=False)


def check(inputs=None):
    need(not sys.flags.optimize, "all complete source assertions execute")
    records = {}
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        need(path.is_file() and path.is_relative_to(ROOT), "whole physical repository source")
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "full source bytes and SHA: " + str(path.relative_to(ROOT)))
        need(records.setdefault(str(path), fact) == fact, "same complete source on every access")
        if path.suffix == ".py":
            ast.parse(raw, filename=str(path))
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        if inputs is not None:
            inputs.read(path, fact)
        return raw
    ledger = json.loads(read(HERE / "source-edits.json", dict(sha256=LEDGER_SHA)))
    need(ledger["schema"] == "heptatorch.rankn158.complete2469.int32-and-original-i64.source-derivations.v1"
         and ledger["source_only"] and not ledger["native_executed"] and not ledger["actual_Torch_executed"]
         and not ledger["numerical_qualification_transferred"],
         "explicit exact-source scope without transferred numerical evidence")
    need(ledger["original_I64_all_numerical_lifetime_Owner_resource_and_raw_replay_predicates_unchanged"]
         and ledger["all_original2559_recipe_ids_shapes_strides_offsets_relations_and_storage_elements_retained"]
         and ledger["Int32_input_geometry_equals_complete_prior_Int32_binary2559"]
         and ledger["Int32_data_only_width4_and_dtype7"]
         and ledger["all_geometry_and_protocol_words_remain64bit"]
         and ledger["all_original_56MiB_resource_and_native_transport_deadlines_unchanged"],
         "full original matrix, geometry and real native resource scope")
    expected = set()
    for directory, names in ledger["required_python"].items():
        root = ROOT / directory
        need(len(names) == len(set(names)) and {path.name for path in root.glob("*.py")} == set(names),
             "entire declared Python namespace: " + directory)
        expected.update(directory + "/" + name for name in names)
    need(len(expected) == 19 and len(ledger["files"]) == 18
         and set(ledger["files"]) == expected - {"tests/rankn_int32_bitwise_v1/sources.py"},
         "eighteen entire original producers and one independent source reader")
    raw_current = {path: read(ROOT / path) for path in sorted(expected)}
    derivations, negatives = {}, []
    def rejected(label, function):
        try:
            function()
        except (AssertionError, ValueError, KeyError, TypeError, SyntaxError):
            negatives.append(label)
            return
        raise AssertionError("source rejection control accepted: " + label)
    for path, item in ledger["files"].items():
        original = read(ROOT / item["path"], item["original"])
        current = read(ROOT / path, item["derived"])
        derived, retained = apply(original, item)
        need(derived == current, "every current byte follows its complete original derivation")
        inverse = literal_inverse(original, current, item)
        before_defs, after_defs = definitions(original), definitions(current)
        changed = [name for name in before_defs if before_defs[name] != after_defs.get(name)]
        added = [name for name in after_defs if name not in before_defs]
        need(changed == item["changed_complete_functions"] and added == item["added_complete_functions"],
             "complete function change census without omitted bodies")
        derivations[path] = dict(original=item["original"], current=item["derived"],
            complete_position_inverse=True, complete_global_literal_inverse=True,
            restored=inverse, complete_unchanged_functions=retained,
            changed_complete_functions=changed, added_complete_functions=added)
        rejected(path + ":original-full-byte", lambda original=original, item=item:
                 apply(original + b"\n", item))
        wrong_target = dict(item, derived=dict(item["derived"], bytes=item["derived"]["bytes"] + 1))
        rejected(path + ":derived-complete-extent", lambda original=original, item=wrong_target:
                 apply(original, item))
        if item["edits"]:
            wrong = dict(item, edits=[dict(row) for row in item["edits"]])
            wrong["edits"][0]["count"] += 1
            rejected(path + ":exact-context-count", lambda original=original, item=wrong: apply(original, item))
    originals = {path: identity(read(ROOT / path, fact))
                 for path, fact in ledger["original_I64_sources"].items()}
    need(len(originals) == 8, "all eight entire original I64 bitwise producers remain")
    for path, fact in ledger["fixed_dependencies"].items():
        read(ROOT / path, fact)
    parent_path = ROOT / "tests/rankn_int32_binary_v1/sources.py"
    parent = load(parent_path, "bitwise_complete_original_four_byte_support_source")
    inherited = parent.check(inputs)
    for path, fact in inherited["complete_inputs"].items():
        read(path, fact)
    helper = ledger["complete_source_census_helpers"]
    parent_helpers = definitions(read(ROOT / helper["path"], helper["source"]))
    own_helpers = definitions(raw_current["tests/rankn_int32_bitwise_v1/sources.py"])
    need(set(helper["definitions"]) == {"definitions", "apply", "code_record", "live_code"},
         "exact complete source and typed CodeType helper population")
    for name, fact in helper["definitions"].items():
        need(identity(parent_helpers[name]) == fact and own_helpers[name] == parent_helpers[name],
             "complete original independent source reader helper unchanged: " + name)
    modules, callables = {}, {}
    for index, path in enumerate(sorted(expected)):
        module = load(ROOT / path, "whole_bitwise2469_source_" + str(index))
        modules[path] = module
        callables[path] = live_code(module, raw_current[path], str(ROOT / path))
    matrix = matrix_sources(modules)
    for a, b in (("1", "True"), ("1", "1.0"), ("0.0", "-0.0"), ("(1,)", "(True,)")):
        first = compile("value = " + a + "\n", "<fixed-type-control>", "exec", dont_inherit=True, optimize=0)
        second = compile("value = " + b + "\n", "<fixed-type-control>", "exec", dont_inherit=True, optimize=0)
        need(code_record(first) != code_record(second), "all typed constant bits remain distinguishable")
        negatives.append("typed-constant:" + a + ":" + b)
    need(len(derivations) == 18 and len(callables) == 19 and len(negatives) == 49,
         "all whole-source, extent, context-count and typed-constant controls")
    binding = ledger["receiving_binding"]
    need(binding["functions"] == 2469 and binding["profile"] ==
             "nestedint32publicaddirectieeecomparebitwise_2469"
         and binding["artifact_first"] and binding["actual_planner_units"],
         "only the complete current2469 source and real cold pair")
    for path, fact in tuple(records.items()):
        need(identity(Path(path).read_bytes()) == fact, "all admitted complete sources unchanged")
    return dict(schema="heptatorch.rankn158.complete2469-source-proof.v1",
        status="PASS_COMPLETE2469_BITWISE_NUMERICAL_SOURCES_ONLY",
        complete_python_sources=19, complete_original_source_inverses=derivations,
        complete_original_I64_sources=originals, complete_live_callable_census=callables,
        original_four_byte_support_source_proof=inherited,
        complete_census_helpers=helper, complete_source_rejections=negatives,
        complete_source_rejection_count=len(negatives), complete_input_recipe_census=matrix,
        receiving_binding=binding, populations=ledger["populations"], complete_inputs=records,
        original_56MiB_native_resource_limit_unchanged=True,
        original_native_transport_timeout_unchanged=True,
        all_original_I64_numeric_and_Owner_predicates_unchanged=True,
        all_original_Int32_input_geometry_and_2559_bitwise_cases_present=True,
        source_only=True, native_executed=False, actual_Torch_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh complete source evidence path")
    proof = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(proof, indent=2, sort_keys=True) + "\n")
    print(json.dumps(dict(status=proof["status"], complete_python_sources=19,
        complete_original_source_inverses=18, complete_source_rejections=proof["complete_source_rejection_count"],
        complete_input_files=len(proof["complete_inputs"]), input_pairs_per_dtype=2559,
        native_executed=False, actual_Torch_executed=False), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
