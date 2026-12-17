"""Admit every original reduction producer and the complete original/repaired four-cold receiver."""
import ast
import hashlib
import importlib.util
import json
import struct
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "c7eae3010e38916605e4d0cb928dd63a1c4d116a346273ce0d883a37a465c602"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def fact(path):
    return identity(Path(path).read_bytes())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def transform(original, edits):
    current, history = original, []
    for edit in edits:
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(before and before != after and type(count) is int and count > 0
             and current.count(before) == count, "exact complete-source edit multiplicity")
        positions, start = [], 0
        while True:
            index = current.find(before, start)
            if index < 0:
                break
            positions.append(index)
            start = index + len(before)
        history.append((before, after, positions))
        current = current.replace(before, after)
    inverse = current
    for before, after, positions in reversed(history):
        for ordinal in range(len(positions) - 1, -1, -1):
            start = positions[ordinal] + ordinal * (len(after) - len(before))
            need(inverse[start:start + len(after)] == after, "exact recorded inverse extent")
            inverse = inverse[:start] + before + inverse[start + len(after):]
    need(inverse == original, "entire original source restored byte for byte")
    return current


def verify_derivation(original, derived, item):
    need(identity(original) == item["original"] and identity(derived) == item["derived"]
         and transform(original, item["edits"]) == derived, "all and only complete declared source edits")
    return dict(path=item["path"], original=item["original"], derived=item["derived"],
                edits=item["edits"], complete_original_source_inverse=True)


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


def live_code(module, path):
    """Compare every physical top-level function and every declared class method."""
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes()
    tree = ast.parse(raw, filename=str(path))
    root = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    constants = {c.co_name: c for c in root.co_consts if isinstance(c, types.CodeType)}
    facts = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            current = getattr(module, node.name)
            need(isinstance(current, types.FunctionType), "physical original function remains callable")
            expected, actual = code_record(constants[node.name]), code_record(current.__code__)
            need(actual == expected, "entire live function CodeType equals complete physical producer: " + node.name)
            facts[node.name] = identity(json.dumps(actual, sort_keys=True, separators=(",", ":")).encode())
        elif isinstance(node, ast.ClassDef):
            compiled = {c.co_name: c for c in constants[node.name].co_consts
                        if isinstance(c, types.CodeType)}
            current = getattr(module, node.name)
            for item in node.body:
                if not isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                method = getattr(current, item.name)
                if isinstance(method, types.MethodType):
                    method = method.__func__
                need(isinstance(method, types.FunctionType), "physical original class method remains callable")
                expected, actual = code_record(compiled[item.name]), code_record(method.__code__)
                name = node.name + "." + item.name
                need(actual == expected, "entire live method CodeType equals complete physical producer: " + name)
                facts[name] = identity(json.dumps(actual, sort_keys=True, separators=(",", ":")).encode())
    need(facts, "complete live numerical and observer callable census")
    return dict(source=identity(raw), callables=facts, entire_callable_CodeTypes_equal=True)


def live_body(module, raw, path):
    """Compare every physical top-level function and every declared class method."""
    path = Path(path).resolve(strict=True)
    tree = ast.parse(raw, filename=str(path))
    root = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    constants = {c.co_name: c for c in root.co_consts if isinstance(c, types.CodeType)}
    facts = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            current = getattr(module, node.name)
            need(isinstance(current, types.FunctionType), "physical original function remains callable")
            expected, actual = code_record(constants[node.name]), code_record(current.__code__)
            need(actual == expected, "entire live function CodeType equals complete physical producer: " + node.name)
            facts[node.name] = identity(json.dumps(actual, sort_keys=True, separators=(",", ":")).encode())
        elif isinstance(node, ast.ClassDef):
            compiled = {c.co_name: c for c in constants[node.name].co_consts
                        if isinstance(c, types.CodeType)}
            current = getattr(module, node.name)
            for item in node.body:
                if not isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                method = getattr(current, item.name)
                if isinstance(method, types.MethodType):
                    method = method.__func__
                need(isinstance(method, types.FunctionType), "physical original class method remains callable")
                expected, actual = code_record(compiled[item.name]), code_record(method.__code__)
                name = node.name + "." + item.name
                need(actual == expected, "entire live method CodeType equals complete physical producer: " + name)
                facts[name] = identity(json.dumps(actual, sort_keys=True, separators=(",", ":")).encode())
    need(facts, "complete live numerical and observer callable census")
    return dict(source=identity(raw), callables=facts, entire_callable_CodeTypes_equal=True)




def definitions(raw):
    lines = raw.splitlines(keepends=True)
    found = {}
    def visit(node, scope):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            name = ".".join((*scope, node.name))
            need(name not in found, "one complete lexical source definition: " + name)
            found[name] = b"".join(lines[node.lineno - 1:node.end_lineno])
            for child in node.body:
                visit(child, (*scope, node.name))
        else:
            for child in ast.iter_child_nodes(node):
                visit(child, scope)
    visit(ast.parse(raw), ())
    return found


def complete_inverse(before, current, item):
    proof = verify_derivation(before, current, item)
    journal, rebuilt = [], before
    for change in item["edits"]:
        left, right = change["before"].encode(), change["after"].encode()
        need(rebuilt.count(left) == change["count"], "whole forward source occurrence count")
        cursor = 0
        for _ in range(change["count"]):
            at = rebuilt.index(left, cursor)
            journal.append([at, change["before"], change["after"]])
            rebuilt = rebuilt[:at] + right + rebuilt[at + len(left):]
            cursor = at + len(right)
    need(rebuilt == current and journal == item["positions"],
         "complete sequential after-replacement source position journal")
    restored = current
    for change in reversed(item["edits"]):
        left, right = change["before"].encode(), change["after"].encode()
        need(restored.count(right) == change["count"], "whole global source inverse occurrence count")
        restored = restored.replace(right, left)
    need(restored == before, "every original source byte restored globally")
    protected = {}
    if item["path"].endswith(".py"):
        a, b = definitions(before), definitions(current)
        declared = dict(item.get("protected_definitions", {}),
                        **item.get("nested_protected_definitions", {}))
        for name in item.get("preserved_complete_functions", []) + item.get("preserved_complete_classes", []):
            declared[name] = identity(a[name])
        for name, fact in declared.items():
            need(name in a and name in b and a[name] == b[name] and identity(a[name]) == fact,
                 "whole original function/class and its complete lexical body: " + name)
            protected[name] = fact
    proof.update(complete_recorded_positions=journal, complete_global_inverse=True,
                 complete_unchanged_definitions=protected)
    return proof


def virtual(key):
    raw = (HERE / "source-edits.json").read_bytes()
    need(identity(raw)["sha256"] == LEDGER_SHA, "complete immutable source ledger")
    item = json.loads(raw)["original_I64_virtual_entries"][key]
    original = (ROOT / item["path"]).read_bytes()
    derived = transform(original, item["edits"])
    return derived, verify_derivation(original, derived, item)


def check(inputs=None):
    need(__debug__, "all original assertions enabled")
    records = {}
    def read(path, expected=None):
        path = Path(path)
        need(not path.is_symlink(), "ordinary immutable source path")
        path = path.resolve(strict=True)
        need(path.is_relative_to(ROOT), "all complete producer sources belong to this repository")
        raw = path.read_bytes()
        actual = identity(raw)
        if expected is not None:
            need(all(actual[key] == value for key, value in expected.items()),
                 "exact complete producer identity: " + str(path.relative_to(ROOT)))
        if path.suffix == ".py":
            ast.parse(raw, filename=str(path))
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        need(records.setdefault(str(path), actual) == actual, "stable complete input identity")
        if inputs is not None:
            inputs.read(path, actual)
        return raw
    ledger = json.loads(read(HERE / "source-edits.json", dict(sha256=LEDGER_SHA)))
    need(ledger["schema"] == "heptatorch.int32-reduction.complete-numerical-producers.v1"
         and ledger["source_wire_words_remain64bit"]
         and ledger["source_singleton_and_empty_maximum_geometry_stride_remains_I64_MAX"]
         and not ledger["old_I64_numerical_qualification_transferred"], "explicit finite source extension")
    names = ledger["required_python"]
    need(len(names) == len(set(names)) == 22 and {p.name for p in HERE.glob("*.py")} == set(names),
         "exact complete 22-file Python census")
    for name in names:
        read(HERE / name)
    derivations = {}
    for name, item in ledger["files"].items():
        original = read(ROOT / item["path"], item["original"])
        derived = read(HERE / name, item["derived"])
        derivations[name] = verify_derivation(original, derived, item)
    need(len(derivations) == 7, "all seven complete physical source inverses")
    original_inputs = {path: identity(read(ROOT / path, expected))
                       for path, expected in ledger["original_I64_sources"].items()}
    need(len(original_inputs) == 28, "entire original I64 three-suite source population")
    virtuals, unchanged = {}, {}
    for key, item in ledger["original_I64_virtual_entries"].items():
        before = read(ROOT / item["path"], item["original"])
        after = transform(before, item["edits"])
        virtuals[key] = verify_derivation(before, after, item)
        tree_before, tree_after = ast.parse(before), ast.parse(after)
        a = {node.name: node for node in tree_before.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
        b = {node.name: node for node in tree_after.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
        need(set(a) == set(b), "same complete original callable set")
        for name in a:
            if name != "main":
                need(ast.dump(a[name], include_attributes=False) == ast.dump(b[name], include_attributes=False),
                     "every original numeric/Owner/reference/replay function remains unchanged")
        unchanged[key] = sorted(name for name in a if name != "main")
    need(len(virtuals) == 4, "exact four complete original admission-only derivations")
    for name, expected in ledger["authored"].items():
        read(HERE / name, expected)
    completion = ledger["authored_entrypoint_completion"]
    entry = read(ROOT / completion["path"], completion["derived"])
    suffix = completion["append_literal"].encode()
    need(completion["path"] == "tests/rankn_int32_reduction_v1/entry.py"
         and completion["original_ref"] == "f6453a4cd9ead119a681a74fc8b7c668145726c2"
         and completion["original"] == dict(bytes=6198, sha256="7c046989e608a6ed8b1699ae50caf83a3d45507dd313f4b7c63c6c7a51b4c6e7")
         and suffix == b'\n\nif __name__ == "__main__":\n    main()\n'
         and entry.endswith(suffix) and identity(entry[:-len(suffix)]) == completion["original"]
         and completion["complete_original_prefix_preserved"]
         and completion["all_original_function_bodies_preserved"]
         and not completion["numerical_predicates_modified"],
         "whole original entry preserved with only its missing command-line main guard appended")
    repair = ledger["authored_reference_reader_repair"]
    repaired_reader = read(ROOT / repair["path"], repair["derived"])
    need(repair["path"] == "tests/rankn_int32_reduction_v1/reference_reader.py"
         and repair["original_ref"] == "259320b25fafa590ac21b6fbd978164d9c678c05"
         and repair["original"] == dict(bytes=7525, sha256="5dd2d16cac51c1c625d73d0502f7b5e7c4f1abb2c2603abdb873c09f2a7c25a4")
         and repair["complete_original_source_inverse"]
         and repair["original_reference_numeric_Owner_and_process_predicates_preserved"]
         and repair["request_loop_unchanged"]
         and repair["filename_census_binding_separated_from_request_loop"],
         "explicit full-source repair of the observed reference filename binding")
    original_reader = transform(repaired_reader, [
        dict(before=item["after"], after=item["before"], count=item["count"])
        for item in reversed(repair["edits"])])
    reference_reader_inverse = verify_derivation(original_reader, repaired_reader, repair)
    observer = ledger["observer"]
    observer_inverse = verify_derivation(read(ROOT / observer["original_path"], observer["original"]),
        read(ROOT / observer["path"], observer["derived"]), observer)
    for path, expected in ledger["fixed_dependencies"].items():
        read(ROOT / path, expected)
    binder = ledger["receiving_binding"]
    need(binder["functions"] == 2487 and binder["profile"] == "legacy-autograd-session2487-v1"
         and binder["path"] == "tests/legacy_autograd_session_backward422_v1/native_binding.py",
         "the complete original and repaired source ancestry and four fresh cold images")
    read(ROOT / binder["path"], {key: binder[key] for key in ("bytes", "sha256")})
    parent_path = ROOT / "tests/typed_triangle_int32_reduction_v1/sources.py"
    read(parent_path, dict(bytes=18879, sha256="b7e31b58b12b693ebe761c29c45343cfeaa440b2fe79065f44b38706be9d7d13"))
    previous = load(parent_path, "complete_frozen2440_reduction_source")
    previous_proof = previous.check(inputs)
    need(previous_proof["complete_python_sources"] == 22
         and previous_proof["complete_original_inverse_count"] == 11
         and previous_proof["complete_receiving_inverse_count"] == 24
         and previous_proof["receiving_binding"]["functions"] == 2440
         and previous_proof["populations"] == ledger["populations"]
         and previous_proof["receiving_scope"] == ledger["frozen2440_receiving_scope"]
         and previous_proof["numerical_qualification_transferred"] is False
         and previous_proof["native_executed"] is False
         and previous_proof["actual_Torch_executed"] is False,
         "the whole unchanged original2440 reader reexecutes all historical source and population predicates")
    for path, expected in previous_proof["complete_inputs"].items():
        read(path, expected)
    frozen_path = ROOT / "tests/canonical_leaf2483_reduction_v1/sources.py"
    frozen_raw = read(frozen_path, dict(bytes=20823,
        sha256="429f50a69fee0f79f7b671f5cf2aee713e1e30651d4648bfef30e3d915cabc16"))
    frozen_module = load(frozen_path, "legacy_session_complete_original_reduction_source")
    frozen = frozen_module.check(inputs)
    need(frozen_path.read_bytes() == frozen_raw
         and frozen["schema"] == "heptatorch.canonical-leaf2483.reduction-complete-source-proof.v1"
         and frozen["complete_python_sources"] == 22
         and frozen["complete_original_inverse_count"] == 11
         and frozen["complete_receiving_inverse_count"] == 24
         and frozen["receiving_binding"]["functions"] == 2483
         and frozen["complete_frozen2440_source_proof"] == previous_proof
         and frozen["populations"] == ledger["populations"]
         and frozen["receiving_scope"] == ledger["frozen2483_receiving_scope"]
         and frozen["numerical_qualification_transferred"] is False
         and frozen["native_executed"] is False and frozen["actual_Torch_executed"] is False,
         "the whole successful original2483 receiver and every earlier source gate execute unchanged")
    for path, expected in frozen["complete_inputs"].items():
        read(path, expected)
    for path, expected in ledger["complete_four_cold_source_inputs"].items():
        read(ROOT / path, expected)
    infrastructure = {}
    for path,item in ledger["native_infrastructure_inverses"].items():
        need(path == item["current_path"], "exact complete native infrastructure path")
        before = read(ROOT / item["path"],item["original"])
        current = read(ROOT / path,item["derived"])
        need(before == item["original_source"].encode(),
             "every byte of the original complete cold builder or binder")
        infrastructure[path] = complete_inverse(before,current,item)
    need(len(infrastructure) == 2, "both whole native builder and four-cold binder inverses")
    composer = load(ROOT / "tools/current_runtime/legacy_autograd_session_v1/compose.py",
                    "legacy_session_complete_reduction_HIA_source")
    parent_source = read(ROOT / "reports/legacy_autograd_session_v1/original2483.hepta")
    candidate_source,legacy = composer.compose(parent_source)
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
         "all original reduction, Owner, allocation and explicit-current-route HIA bodies remain unchanged")
    receiver = json.loads(read(HERE / "receiver-edits.json"))
    need(receiver["schema"] == "heptatorch.legacy-session2487.reduction-complete-receiving-producer-inverses.v1"
         and receiver["original_ref"] == "68859d67706bcbdd4a5178b15901a3c12a51d8fe"
         and receiver["original_package"] == "tests/canonical_leaf2483_reduction_v1/"
         and receiver["derived_package"] == "tests/legacy_autograd_session_reduction_v1/"
         and set(receiver["files"]) == set(names) | {"source-edits.json", "README.md"}
         and receiver["original_numeric_Owner_resource_and_private_predicates_preserved"]
         and not receiver["old_image_numerical_qualification_transferred"],
         "every whole frozen2440 producer and ledger has an explicit canonical-leaf2483 receiving inverse")
    receiving = {}
    for name, item in receiver["files"].items():
        need(item["path"] == receiver["original_package"] + name,
             "complete original receiving producer fixed path")
        original = read(ROOT / item["path"], item["original"])
        current = read(HERE / name, item["derived"])
        receiving[name] = complete_inverse(original, current, item)
        inverse = current
        for change in reversed(item["edits"]):
            before, after = change["before"].encode(), change["after"].encode()
            need(inverse.count(after) == change["count"], "exact complete receiving global inverse multiplicity")
            inverse = inverse.replace(after, before)
        need(inverse == original, "every complete frozen2440 receiving source globally restored")
    need(len(receiving) == 24 and ledger["receiving_scope"] == {
    "functions": 2487,
    "profile": "legacy-autograd-session2487-v1",
    "original2483_source_sha256": "d745b998427b33386b01593388d62e1063370975f150283bf915ff4e4cc85cb0",
    "canonical2483_source_sha256": "43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284",
    "complete_2400_reduction_ancestry_reconstructed": True,
    "complete_frozen2413_reduction_producers_preserved": True,
    "complete_frozen2440_reduction_producers_preserved": True,
    "full_original2483_union_ancestry_reexecution_required": True,
    "complete_current_two_cold_builds_required": True,
    "complete_original_typed2440_and_public_acquire_source_inverses_required": True,
    "capacity_planner_and_private_binary_layout_preserved": True,
    "canonical_leaf_return_source_inverse_required": True,
    "native_reduction_implementation_modified": False,
    "all_original_18_stages_and_2_private_gates_required": True,
    "original_56MiB_resource_limits_and_failure_counts_preserved": True,
    "int32_native_host_stage_budget_required_seconds": 14400,
    "native_request_timeouts_unchanged": True,
    "complete_result_rows_flushed_immediately": True,
    "original_fixtures_and_expected_values_changed": False,
    "old2440_qualification_transferred": False,
    "other2483_numeric_populations_qualified": False,
    "full_pytorch_compatibility": "HOLD",
    "legacy2487_source_sha256": "2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552",
    "complete_original_two_cold_builds_required": True,
    "complete_four_cold_builds_required": True,
    "original2483_qualification_transferred": False,
    "original2483_complete_reduction_receiver_unchanged": True,
    "new_native_identity_predicted": False,
    "all_original_reduction_numerical_Owner_resource_and_replay_predicates_preserved": True
}, "all22 original producers plus their complete source ledger and README")
    for path, expected in records.items():
        need(fact(path) == expected, "all complete sources stable after admission")
    return dict(schema="heptatorch.legacy-session2487.reduction-complete-source-proof.v1",
        complete_python_sources=22, complete_original_inverse_count=11,
        complete_original_I64_sources=original_inputs, original_I64_virtual_entries=virtuals,
        Int32_derivations=derivations, complete_observer_inverse=observer_inverse,
        unchanged_original_callable_bodies=unchanged, receiving_binding=binder,
        complete_inputs=records, populations=ledger["populations"],
        original_protocol_Owner_resource_reader_controls_preserved=True,
        complete_entrypoint_source_inverse=completion,
        complete_reference_reader_source_inverse=reference_reader_inverse,
        complete_frozen2400_source_proof=previous_proof["complete_frozen2400_source_proof"],
        complete_frozen2413_source_proof=previous_proof["complete_frozen2413_source_proof"],
        complete_frozen2440_source_proof=previous_proof,
        complete_receiving_source_inverses=receiving, complete_receiving_inverse_count=24,
        receiving_scope=ledger["receiving_scope"],
        complete_frozen2483_source_proof=frozen, complete_legacy_session_source=legacy,
        complete_native_infrastructure_inverses=infrastructure,
        original_cold_images_required=2, repaired_cold_images_required=2,
        all_ten_original_reduction_build_fields_preserved=True,
        complete_original_reduction_binding_required=True, old2483_numerical_qualification_transferred=False,
        new_native_identity_predicted=False, original_failure_reclassified=False,
        numerical_qualification_transferred=False, native_executed=False, actual_Torch_executed=False)


def retain(output, proof):
    target = Path(output) / "producer"
    target.mkdir(exist_ok=False)
    for absolute, expected in proof["complete_inputs"].items():
        path = Path(absolute)
        raw = path.read_bytes()
        need(identity(raw) == expected, "all retained complete original producer bytes")
        destination = target / "sources" / path.relative_to(ROOT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
    for key in proof["original_I64_virtual_entries"]:
        body, recorded = virtual(key)
        need(recorded == proof["original_I64_virtual_entries"][key], "same entire virtual original source")
        path = target / "derived-I64" / (key + ".py")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    (target / "source-proof.json").write_text(json.dumps(proof, indent=2, sort_keys=True) + "\n")


def source_check(inputs=None):
    return check(inputs)
