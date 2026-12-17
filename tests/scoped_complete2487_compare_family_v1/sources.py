"""Receive complete comparison families on guarded2487 with full original inverses and all19 CodeType fields."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "f5940f1cd41542a2e7cd42599181d3a7d6b29e2c20ffde2bbbad8d465d75953c"
PARENT_FAMILY = "tests/legacy_autograd_session_compare_family_v1/sources.py"
PARENT_FAMILY_SHA = "864c862fdb6f9db8bc7f47b43df04f5713a1bc976f75986a75a1a9af39c758ac"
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
            else:
                visit(list(ast.iter_child_nodes(node)), prefix)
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
    need([[at, before.decode(), after.decode()] for at, before, after in positions] == item["positions"],
         "every sequential complete-source replacement position is recorded exactly")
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
    need(identity(raw)["sha256"] == LEDGER_SHA, "whole fixed canonical-leaf family source ledger")
    ledger = json.loads(raw)
    need(ledger["schema"] == "heptatorch.scoped-complete2487.compare-family-complete-source-inverses.v1"
         and set(ledger["files"]) == {"population", "driver", "verify"}
         and ledger["whole_original_numerical_Owner_resource_and_supervisor_predicates_preserved"]
         and ledger["explicit_single_dtype_jobs"] and ledger["original_family_stage_count"] == 6
         and ledger["original_per_family_counts"] == {"i64":{"cases":2566,"matrix_calls":15396,"successful_matrix_calls":15012,"raw_frames":8502,"structural_cases":179,"successes_with_lifecycle_and_recovery":15096},"int32":{"cases":2569,"matrix_calls":15414,"successful_matrix_calls":15030,"raw_frames":8550,"structural_cases":182,"successes_with_lifecycle_and_recovery":15114}}
         and ledger["original_per_family_native_children"] == 83
         and ledger["original_resource_limit_bytes"] == 24 << 20
         and ledger["historical_original_family_ledger_complete_inverse_required"]
         and not ledger["old_numerical_qualification_transferred"],
         "complete original families and every unchanged numerical/Owner/resource population")
    parent_path = ROOT / PARENT_FAMILY
    parent_raw = parent_path.read_bytes()
    parent = load(parent_path, "canonical_leaf_comparison_whole_frozen_family", PARENT_FAMILY_SHA)
    parent_originals, originals, parent_proof = parent.derive()
    parent_code = live_code(parent, parent_raw, parent_path)
    parent_ledger_path = parent_path.with_name("source-edits.json")
    parent_ledger_raw = parent_ledger_path.read_bytes()
    need(ledger["original_family_source_constructor"] ==
             dict(path=PARENT_FAMILY, **identity(parent_raw))
         and ledger["complete_original_family_source_ledger"] ==
             dict(path=parent_ledger_path.relative_to(ROOT).as_posix(), **identity(parent_ledger_raw))
         and set(originals) == {"population", "driver", "verify"}
         and parent_proof["entire_original_numerical_loop_restored_by_receiver_only_inverse"]
         and parent_proof["all_original24MiB_and_native_request_limits_unchanged"],
         "execute the complete frozen six-stage family constructor and all original full-source inverses")
    complete_inputs = dict(parent_proof["complete_inputs"])
    complete_inputs.update({str(ledger_path): identity(raw), str(parent_path): identity(parent_raw),
                            str(parent_ledger_path): identity(parent_ledger_raw)})
    expected_counts = {"population": (4, 6), "driver": (9, 9), "verify": (15, 5)}
    sources, proofs = {}, {}
    for name, item in ledger["files"].items():
        need((len(item["edits"]), len(item["preserved_complete_functions"])) == expected_counts[name],
             "entire new receiving edit and preserved callable census: " + name)
        derived, retained = apply(originals[name], item)
        restored = derived
        for edit in reversed(item["edits"]):
            before, after = edit["before"].encode(), edit["after"].encode()
            need(restored.count(after) == edit["count"], "complete global inverse multiplicity")
            restored = restored.replace(after, before)
        need(restored == originals[name], "entire frozen family producer recovered by global inverse")
        sources[name] = derived
        proofs[name] = dict(original=item["original"], derived=item["derived"],
            original_source_location=item["original_path"],
            virtual_original_constructor=item["virtual_original_constructor"],
            current_source_location=item["current_path"],
            edits=item["edits"], preserved_complete_functions=retained,
            complete_original_source_inverse=True, complete_global_inverse=True)
    old_loop = loop_body(originals["population"], True)
    new_loop = loop_body(sources["population"], True)
    locations = ledger["complete_numerical_loop_receiver_edits"]
    need(locations == [{"before":"tests/legacy_autograd_session_compare_v1/entry.py","after":"tests/scoped_complete2487_compare_v1/entry.py","count":5},{"before":"            inverse = admission[\"complete_receiving_source_and_cold_admission\"]\n            need(inverse[\"complete_corrected_source_inverses_reexecuted\"]","after":"            inverse = admission[\"complete_receiving_source_and_cold_admission\"]\n            physical = admission[\"complete_receiving_physical_admissions\"]\n            need(inverse == context[\"inverse\"] and type(physical) is list and len(physical) == 1\n                 and admission[\"complete_physical_admissions_retained\"] is True\n                 and admission[\"physical_stat_fields_are_host_local\"] is True\n                 and context[\"paired_content_receipt\"](physical[0]) ==\n                     inverse[\"complete_paired_build_admission_content\"],\n                 \"complete entry source and cold content and its entire separately retained local physical admission\")\n            need(inverse[\"complete_corrected_source_inverses_reexecuted\"]","count":1}],
         "only five entry locations and the entire added physical-admission join change inside the numerical loop")
    restored_loop = new_loop
    for edit in reversed(locations):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(old_loop.count(before) == restored_loop.count(after) == edit["count"],
             "every explicit original and receiving entry location/status has its exact original multiplicity")
        restored_loop = restored_loop.replace(after, before)
    need(restored_loop == old_loop and identity(old_loop) == ledger["whole_original_population_loop_body"]
         == parent_proof["complete_current_numerical_loop"],
         "all original numerical/Owner/geometry/resource statements restored by entry and physical-receipt-only inverse")
    need((HERE / "verify.py").read_bytes() == sources["verify"],
         "physical final reader is the whole admitted selected-family source")
    complete_inputs[str(HERE / "verify.py")] = identity(sources["verify"])
    for name in ("source-edits.json", "receiver-edits.json"):
        path = ROOT / "tests/scoped_complete2487_compare_v1" / name
        complete_inputs[str(path)] = identity(path.read_bytes())
    core = ledger["current_core_roster"]
    need(core["complete_current_source_files"] == len(core["complete_current_source_identities"]) == 29,
         "all twenty-nine entire current physical core sources and support files")
    for relative, fact in core["complete_current_source_identities"].items():
        path = ROOT / relative
        value = path.read_bytes()
        need(identity(value) == fact, "entire current core source bytes: " + relative)
        complete_inputs[str(path)] = fact
    paired = ledger["complete_current_paired_native_admission"]
    paired_path = ROOT / paired["path"]
    paired_raw = paired_path.read_bytes()
    need(paired["path"] == "tests/scoped_complete2487_compare_family_v1/native_binding.py"
         and identity(paired_raw) == {key: paired[key] for key in ("bytes", "sha256")}
         and ledger["complete_local_physical_admissions_retained"] is True
         and ledger["cross_host_projection_field"] == "complete_input_bindings.<absolute-path>.stat"
         and ledger["complete_parent_and_candidate_cold_images"] == 4,
         "complete guarded paired native admission and explicit host-local physical receipt boundary")
    complete_inputs[str(paired_path)] = identity(paired_raw)
    need(parent.derive() == (parent_originals, originals, parent_proof)
         and parent_path.read_bytes() == parent_raw and parent_ledger_path.read_bytes() == parent_ledger_raw
         and ledger_path.read_bytes() == raw,
         "complete original and current family source derivations unchanged")
    proof = dict(schema="heptatorch.scoped-complete2487.compare-family-entire-source-inverses.v1",
        complete_original_driver_derivation=parent_proof["complete_original_driver_derivation"],
        complete_frozen2444_family_derivation=parent_proof["complete_frozen2444_family_derivation"],
        complete_frozen2483_family_derivation=parent_proof["complete_frozen2483_family_derivation"],
        complete_frozen_legacy2487_family_derivation=parent_proof,
        complete_actual_original_family_constructor_code=parent_code,
        source_ledger=identity(raw), complete_derivations=proofs,
        complete_original_numerical_loop=identity(old_loop), complete_current_numerical_loop=identity(new_loop),
        complete_numerical_loop_receiver_edits=locations,
        entire_original_numerical_loop_byte_identical=False,
        entire_original_numerical_loop_restored_by_receiver_only_inverse=True,
        complete_inputs=complete_inputs, all_original24MiB_and_native_request_limits_unchanged=True,
        all_original_private_and_supervisor_bodies_preserved=True,
        each_family_has_six_complete_original_stages=True,
        all19_live_CodeType_fields_required=True, source_only=True,
        actual_Torch_executed=False, native_executed=False, old_qualification_transferred=False)
    return originals, sources, proof
