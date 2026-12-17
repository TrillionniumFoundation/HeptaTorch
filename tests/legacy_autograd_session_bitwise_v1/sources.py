#!/usr/bin/env python3
"""Admit both whole bitwise populations and all original/current four-cold sources without numerical execution."""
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
LEDGER_SHA = "4ed88099192e5d73c79aa2525e1c3f1a6dfc57dd25b73f9d675a377e2cb728d2"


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
    current32 = modules["tests/legacy_autograd_session_bitwise_v1/cases.py"]
    current64 = modules["tests/legacy_autograd_session_bitwise_i64_v1/cases.py"]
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
    new_specs = specs("tests/legacy_autograd_session_bitwise_v1/qualify.py")
    need(set(old_specs) == {0, 1, 4, 5, 6}
         and new_specs == (old_specs | {2: (8, 1)}),
         "all original wrong-dtype cases remain with one additional real I64 source per rank")
    return dict(input_pairs_per_dtype=2559, operator_calls_per_dtype=7677,
                old_I64_recipes_exact=True, prior_Int32_recipes_exact=True,
                maximum_geometry_stride=str(largest_stride), all_geometry_words64bit=True,
                added_mixed_dtype_source_frames=3, added_mixed_dtype_refusals=18,
                added_I32_native_frames=21, mathematical_native_or_Torch_execution=False)


def receiving_definitions(raw):
    """Visit every AST container; only function/class nodes create name scopes."""
    lines, result = raw.splitlines(keepends=True), {}
    def visit(node, prefix):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            name = ".".join((*prefix, node.name))
            need(name not in result, "unique complete receiving function")
            result[name] = b"".join(lines[node.lineno - 1:node.end_lineno])
            prefix = (*prefix, node.name)
        elif isinstance(node, ast.ClassDef):
            prefix = (*prefix, node.name)
        for child in ast.iter_child_nodes(node):
            visit(child, prefix)
    visit(ast.parse(raw), ())
    return result


def receiving_apply(original, item):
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
    before_definitions, after_definitions = receiving_definitions(original), receiving_definitions(current)
    retained = {}
    for name in item["preserved_complete_functions"]:
        need(name in before_definitions and before_definitions[name] == after_definitions[name],
             "entire original callable source preserved: " + name)
        retained[name] = identity(before_definitions[name])
    compile(current, "<complete-binary-family-derived-source>", "exec", dont_inherit=True, optimize=0)
    return current, retained


def receiving_definition_controls(raw_current):
    fixture = b"""def outer():
    for item in (0,):
        def in_for():
            return 1
    try:
        def in_try():
            return 2
    except Exception:
        def in_except():
            return 3
    else:
        def in_else():
            return 4
    finally:
        def in_finally():
            return 5
    with manager():
        def in_with():
            return 6
    if condition:
        def in_if():
            return 7
    match subject:
        case 0:
            def in_match():
                return 8
    class Nested:
        if condition:
            async def method():
                return 9
    def sibling():
        return 10
"""
    expected = {"outer", "outer.in_for", "outer.in_try", "outer.in_except",
                "outer.in_else", "outer.in_finally", "outer.in_with", "outer.in_if",
                "outer.in_match", "outer.Nested.method", "outer.sibling"}
    need(set(receiving_definitions(fixture)) == expected,
         "all AST statement containers with only actual lexical callable/class scopes")
    targets = (
        ("tests/legacy_autograd_session_bitwise_v1/replay.py", "main.owner"),
        ("tests/legacy_autograd_session_bitwise_i64_v1/replay.py", "main.owner"),
        ("tests/legacy_autograd_session_bitwise_v1/wire.py", "main.owner"),
        ("tests/legacy_autograd_session_bitwise_v1/wire.py", "main.stage"),
    )
    rejected = []
    for path, name in targets:
        raw = raw_current[path]
        functions = receiving_definitions(raw)
        need(name in functions and "main.owner.stage" not in functions,
             "actual nested Owner reader and later sibling have their true AST scopes")
        body = functions[name]
        need(raw.count(body) == 1 and b"return " in body,
             "one entire actual nested reader for each source control")
        changed_body = body.replace(b"return ", b"return 1 or ", 1)
        changed = raw.replace(body, changed_body)
        item = dict(original=identity(raw), derived=identity(changed),
                    edits=[dict(before=body.decode(), after=changed_body.decode(), count=1)],
                    preserved_complete_functions=[name])
        try:
            receiving_apply(raw, item)
        except AssertionError as error:
            need(str(error) == "complete bitwise2469 source: entire original callable source preserved: " + name,
                 "the actual whole nested callable assertion rejects its changed body")
            rejected.append(dict(path=path, name=name, original=identity(body),
                                 changed=identity(changed_body), rejected=True))
        else:
            raise AssertionError("changed nested Owner reader admitted: " + path + ":" + name)
    need(len(rejected) == 4, "all four real nested reader corruption controls reject")
    return dict(complete_AST_container_fixture=identity(fixture),
                complete_fixture_functions=sorted(expected),
                complete_actual_nested_reader_controls=rejected,
                original_49_source_controls_remain_separate=True)


def receiving_check(inputs=None):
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
    need(ledger["schema"] == "heptatorch.legacy-session2487.complete-bitwise-numerical-source-derivations.v1"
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
         and set(ledger["files"]) == expected - {"tests/legacy_autograd_session_bitwise_v1/sources.py"},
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
        derived, retained = receiving_apply(original, item)
        need(derived == current, "every current byte follows its complete original derivation")
        inverse = literal_inverse(original, current, item)
        before_defs, after_defs = receiving_definitions(original), receiving_definitions(current)
        changed = [name for name in before_defs if before_defs[name] != after_defs.get(name)]
        added = [name for name in after_defs if name not in before_defs]
        need(changed == item["changed_complete_functions"] and added == item["added_complete_functions"],
             "complete function change census without omitted bodies")
        derivations[path] = dict(original=item["original"], current=item["derived"],
            complete_position_inverse=True, complete_global_literal_inverse=True,
            restored=inverse, complete_unchanged_functions=retained,
            changed_complete_functions=changed, added_complete_functions=added)
        rejected(path + ":original-full-byte", lambda original=original, item=item:
                 receiving_apply(original + b"\n", item))
        wrong_target = dict(item, derived=dict(item["derived"], bytes=item["derived"]["bytes"] + 1))
        rejected(path + ":derived-complete-extent", lambda original=original, item=wrong_target:
                 receiving_apply(original, item))
        if item["edits"]:
            wrong = dict(item, edits=[dict(row) for row in item["edits"]])
            wrong["edits"][0]["count"] += 1
            rejected(path + ":exact-context-count", lambda original=original, item=wrong: receiving_apply(original, item))
    receiving_controls = receiving_definition_controls(raw_current)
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
    own_helpers = definitions(raw_current["tests/legacy_autograd_session_bitwise_v1/sources.py"])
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
    need(binding["functions"] == 2487 and binding["profile"] ==
             "legacy-autograd-session2487-v1"
         and binding["artifact_first"] and binding["actual_planner_units"],
         "only the complete canonical2483 source and real cold pair")
    for path, fact in tuple(records.items()):
        need(identity(Path(path).read_bytes()) == fact, "all admitted complete sources unchanged")
    return dict(schema="heptatorch.legacy-session2487.complete-bitwise-source-proof.v1",
        status="PASS_COMPLETE_LEGACY_SESSION2487_BITWISE_NUMERICAL_SOURCES_ONLY",
        complete_python_sources=19, complete_original_source_inverses=derivations,
        complete_original_I64_sources=originals, complete_live_callable_census=callables,
        original_four_byte_support_source_proof=inherited,
        complete_census_helpers=helper, complete_source_rejections=negatives,
        complete_receiving_definition_controls=receiving_controls,
        complete_source_rejection_count=len(negatives), complete_input_recipe_census=matrix,
        receiving_binding=binding, populations=ledger["populations"], complete_inputs=records,
        original_56MiB_native_resource_limit_unchanged=True,
        original_native_transport_timeout_unchanged=True,
        all_original_I64_numeric_and_Owner_predicates_unchanged=True,
        all_original_Int32_input_geometry_and_2559_bitwise_cases_present=True,
        source_only=True, native_executed=False, actual_Torch_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)


def receiving_inverse(original, current, item):
    need(identity(original) == item["original"] and identity(current) == item["derived"],
         "both entire receiving-source identities")
    result, positions = original, []
    for row in item["edits"]:
        before, after, count = row["before"].encode(), row["after"].encode(), row["count"]
        need(before != after and type(count) is int and count > 0 and result.count(before) == count,
             "whole receiving source context and positive multiplicity")
        cursor = 0
        for _ in range(count):
            at = result.index(before, cursor)
            positions.append((at, before, after))
            result = result[:at] + after + result[at + len(before):]
            cursor = at + len(after)
    need(result == current, "every current receiving byte follows its complete original")
    for at, before, after in reversed(positions):
        need(result[at:at + len(after)] == after, "whole receiving positional inverse context")
        result = result[:at] + before + result[at + len(after):]
    need(result == original, "entire receiving positional inverse")
    literal_inverse(original, current, item)
    if item["current_path"].endswith(".py"):
        old, new = receiving_definitions(original), receiving_definitions(current)
        for name in item["preserved_complete_functions"]:
            need(old[name] == new[name], "complete preserved receiving callable: " + name)
    return dict(original=item["original"], current=item["derived"],
        complete_forward=True, complete_position_inverse=True, complete_global_literal_inverse=True,
        preserved_complete_functions=item["preserved_complete_functions"])


def recorded_inverse(original, current, item):
    """Recheck the entire literal/position inverse and every declared function or class body."""
    base = dict(item, preserved_complete_functions=item.get("preserved_complete_functions", []))
    proof = receiving_inverse(original, current, base)
    journal, rebuilt = [], original
    for edit in item["edits"]:
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(rebuilt.count(before) == count, "all recorded forward occurrences")
        if "input" in edit:
            need(identity(rebuilt) == edit["input"], "entire declared before-stage source")
        cursor = 0
        for _ in range(count):
            at = rebuilt.index(before, cursor)
            journal.append([at, edit["before"], edit["after"]])
            rebuilt = rebuilt[:at] + after + rebuilt[at + len(before):]
            cursor = at + len(after)
        if "output" in edit:
            need(identity(rebuilt) == edit["output"], "entire declared after-stage source")
    need(rebuilt == current and journal == item["positions"], "all actual recorded byte positions")
    if "original_source" in item:
        need(original == item["original_source"].encode(), "the complete embedded original source")
    def bodies(raw):
        lines, result = raw.splitlines(keepends=True), {}
        def visit(node, prefix):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = ".".join((*prefix, node.name))
                need(name not in result, "one whole lexical callable or class")
                result[name] = b"".join(lines[node.lineno - 1:node.end_lineno])
                prefix = (*prefix, node.name)
            for child in ast.iter_child_nodes(node):
                visit(child, prefix)
        visit(ast.parse(raw), ())
        return result
    retained = {}
    if item["current_path"].endswith(".py"):
        before, after = bodies(original), bodies(current)
        declared = dict(item.get("protected_definitions", {}),
                        **item.get("nested_protected_definitions", {}))
        for name in item.get("preserved_complete_functions", []):
            declared[name] = identity(before[name])
        for name, fact in declared.items():
            need(before[name] == after[name] and identity(before[name]) == fact,
                 "entire original protected function/class: " + name)
            retained[name] = fact
    return dict(proof, complete_recorded_positions=journal, complete_unchanged_definitions=retained)


def check(inputs=None):
    parent_path = ROOT / "tests/rankn_int32_bitwise_v1/sources.py"
    parent_raw = parent_path.read_bytes()
    need(identity(parent_raw) == dict(bytes=21212,
        sha256="6e28f0d38b56311b567aed6d17995f18ebc486a58779a0bd339ae57d404ad6ae"),
        "the whole frozen2469 numerical source checker")
    parent = load(parent_path, "canonical2483_entire_original2469_bitwise_sources")
    original = parent.check(inputs)
    need(original["status"] == "PASS_COMPLETE2469_BITWISE_NUMERICAL_SOURCES_ONLY"
         and original["complete_python_sources"] == 19
         and len(original["complete_original_source_inverses"]) == 18
         and original["complete_source_rejection_count"] == 49
         and original["original_56MiB_native_resource_limit_unchanged"]
         and original["original_native_transport_timeout_unchanged"]
         and not original["native_executed"] and not original["actual_Torch_executed"]
         and not original["numerical_qualification_transferred"],
         "the complete original2469 source gate executes unchanged with all its original controls")
    frozen_path = ROOT / "tests/canonical_leaf2483_bitwise_v1/sources.py"
    frozen_raw = frozen_path.read_bytes()
    need(identity(frozen_raw) == dict(bytes=32885,
        sha256="90381968a8884dd84b0db649e667e9552c3f20accbea16f686a263399c3891df"),
        "the entire immutable successful canonical2483 bitwise source gate")
    frozen_module = load(frozen_path, "legacy_session_entire_canonical2483_bitwise_sources")
    frozen = frozen_module.check(inputs)
    need(frozen_path.read_bytes() == frozen_raw
         and frozen["status"] == "PASS_COMPLETE_CANONICAL2483_BITWISE_NUMERICAL_SOURCES_ONLY"
         and frozen["complete_frozen2469_source_proof"] == original
         and frozen["complete_receiving_inverse_count"] == 20
         and frozen["complete_python_sources"] == 19
         and frozen["complete_source_rejection_count"] == 49
         and frozen["receiving_binding"]["functions"] == 2483
         and not frozen["numerical_qualification_transferred"]
         and not frozen["native_executed"] and not frozen["actual_Torch_executed"],
         "all complete original2483 and original2469 source gates and every negative control execute unchanged")
    result = receiving_check(inputs)
    need(result["populations"] == original["populations"]
         and result["complete_input_recipe_census"] == original["complete_input_recipe_census"],
         "all original inputs, geometry, mixed-dtype refusals, frames and resource counts are unchanged")
    records = dict(original["complete_inputs"])
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        need(path.is_relative_to(ROOT) and path.is_file(), "whole receiving producer inside this checkout")
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or fact == expected, "entire pinned receiving producer")
        need(records.setdefault(str(path), fact) == fact, "one complete identity per producer")
        if inputs is not None:
            inputs.read(path, fact)
        return raw
    for path, fact in result["complete_inputs"].items():
        read(path, fact)
    for path, fact in frozen["complete_inputs"].items():
        read(path, fact)
    read(parent_path, identity(parent_raw))
    read(frozen_path, identity(frozen_raw))
    ledger = json.loads(read(HERE / "receiver-edits.json"))
    expected = {path.relative_to(ROOT).as_posix()
        for folder in (HERE, ROOT / "tests/legacy_autograd_session_bitwise_i64_v1") for path in folder.glob("*.py")}
    expected.add((HERE / "source-edits.json").relative_to(ROOT).as_posix())
    need(ledger["schema"] == "heptatorch.legacy-session2487.bitwise-receiving-source-inverses.v1"
         and set(ledger["files"]) == expected and len(expected) == 20
         and ledger["all_original_numerical_Owner_resource_and_reference_predicates_preserved"]
         and not ledger["original_fixtures_or_expected_values_changed"]
         and not ledger["old_qualification_transferred"],
         "all nineteen receiving Python producers and their full original derivation ledger")
    inverses = {}
    for path, item in ledger["files"].items():
        need(item["current_path"] == path, "exact physical receiving source path")
        before = read(ROOT / item["path"], item["original"])
        current = read(ROOT / path, item["derived"])
        inverses[path] = recorded_inverse(before, current, item)
    numeric = json.loads(read(HERE / "source-edits.json"))
    need(numeric["frozen2483_receiving_binding"] == frozen["receiving_binding"]
         and numeric["frozen2483_complete_source_check_required"]
         and numeric["complete_original_bitwise_binding_required"]
         and numeric["complete_original_and_repaired_four_cold_binding_required"]
         and not numeric["new_native_identity_predicted"]
         and not numeric["original_failure_reclassified"],
         "exact original and current admission roles without native evidence transfer")
    for path, fact in numeric["complete_four_cold_source_inputs"].items():
        read(ROOT / path, fact)
    infrastructure = {}
    for path, item in numeric["native_infrastructure_inverses"].items():
        need(path == item["current_path"], "exact shared four-cold source location")
        infrastructure[path] = recorded_inverse(
            read(ROOT / item["path"], item["original"]), read(ROOT / path, item["derived"]), item)
    need(len(infrastructure) == 2, "whole original/current native builder and four-cold reader inverses")
    composer = load(ROOT / "tools/current_runtime/legacy_autograd_session_v1/compose.py",
                    "legacy_session_complete_bitwise_native_source")
    parent_source = read(ROOT / "reports/legacy_autograd_session_v1/original2483.hepta")
    candidate_source, legacy = composer.compose(parent_source)
    need(candidate_source == read(ROOT / "reports/legacy_autograd_session_v1/candidate2487.hepta")
         and legacy["status"] == "PASS_COMPLETE_LEGACY_SESSION_SOURCE_ONLY"
         and legacy["functions"] == 2487 and legacy["unchanged_function_count"] == 2480
         and legacy["full_forward"] and legacy["full_position_inverse"] and legacy["full_global_inverse"]
         and legacy["new_version_and_explicit_mixed_routes_excluded"]
         and not legacy["numeric_and_current_dispatch_bodies_changed"]
         and not legacy["allocator_and_Owner_transaction_bodies_changed"]
         and not legacy["old_tests_or_expected_errors_changed"]
         and not legacy["original_failure_reclassified"]
         and not legacy["native_executed"] and not legacy["Torch_executed"],
         "all four complete gateways and all unchanged bitwise/numerical/Owner bodies")
    need(set(ledger["support_files"]) == {
             "tests/legacy_autograd_session_bitwise_v1/README.md", "tests/legacy_autograd_session_bitwise_i64_v1/README.md"},
         "both complete current numerical scope documents")
    support_inverses = {}
    for path, item in ledger["support_files"].items():
        need(item["current_path"] == path, "the complete current scope document path")
        support_inverses[path] = recorded_inverse(
            read(ROOT / item["path"], item["original"]), read(ROOT / path, item["derived"]), item)
    need(set(original["complete_inputs"]) <= set(records)
         and parent_path.read_bytes() == parent_raw
         and (HERE / "build_binding.py").read_bytes() ==
             (ROOT / "tests/legacy_autograd_session_bitwise_i64_v1/build_binding.py").read_bytes(),
         "the whole original source closure and one identical canonical build binder are retained")
    for path, fact in records.items():
        need(identity(Path(path).read_bytes()) == fact, "all complete source inputs remain unchanged")
    result.update(complete_frozen2469_source_proof=original,
        complete_frozen2483_source_proof=frozen, complete_legacy_session_source=legacy,
        complete_native_infrastructure_inverses=infrastructure,
        complete_receiving_support_inverses=support_inverses,
        original_cold_images_required=2, repaired_cold_images_required=2,
        complete_cold_images_required=4, new_native_identity_predicted=False,
        original2483_numerical_qualification_transferred=False,
        complete_receiving_source_inverses=inverses, complete_receiving_inverse_count=20,
        complete_inputs=records, frozen2469_source_gate_executed_unchanged=True,
        original_run49818328009_reclassified=False, source_only=True,
        native_executed=False, actual_Torch_executed=False,
        numerical_qualification_transferred=False)
    return result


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
