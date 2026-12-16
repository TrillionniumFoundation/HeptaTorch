"""Admit every complete original reduction producer and the canonical-leaf2483 source/cold receiver."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER_SHA = "530a0de78caa14f600617fe7d5da5775b7dd1bc6fd1a181019ea9204da2b4f9b"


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
            return dict(code=code_record(value))
        if isinstance(value, bytes):
            return dict(bytes=value.hex())
        if isinstance(value, tuple):
            return dict(tuple=[constant(item) for item in value])
        if isinstance(value, frozenset):
            return dict(frozenset=sorted((constant(item) for item in value),
                                        key=lambda item: json.dumps(item, sort_keys=True)))
        if value is None or type(value) in (str, int, bool, float):
            return value
        raise AssertionError(("unsupported immutable code constant", type(value).__name__))
    fields = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
              "co_stacksize", "co_flags", "co_name", "co_qualname", "co_firstlineno",
              "co_names", "co_varnames", "co_freevars", "co_cellvars")
    value = {name: getattr(code, name) for name in fields}
    value.update(co_code=code.co_code.hex(),
                 co_consts=[constant(item) for item in code.co_consts],
                 co_linetable=code.co_linetable.hex(),
                 co_exceptiontable=code.co_exceptiontable.hex())
    return value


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
    need(binder["functions"] == 2483 and binder["profile"] == "public-leaf-canonical-handle2483-v1"
         and binder["path"] == "tests/canonical_leaf2483_binary_v1/binding.py",
         "the complete published canonical-leaf2483 ancestry and fresh two-cold receiver")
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
    receiver = json.loads(read(HERE / "receiver-edits.json"))
    need(receiver["schema"] == "heptatorch.canonical-leaf2483.reduction-complete-receiving-producer-inverses.v1"
         and receiver["original_ref"] == "6492a1026ecf02e2f5e08659e1847d34989dbabe"
         and receiver["original_package"] == "tests/typed_triangle_int32_reduction_v1/"
         and receiver["derived_package"] == "tests/canonical_leaf2483_reduction_v1/"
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
        receiving[name] = verify_derivation(original, current, item)
        inverse = current
        for change in reversed(item["edits"]):
            before, after = change["before"].encode(), change["after"].encode()
            need(inverse.count(after) == change["count"], "exact complete receiving global inverse multiplicity")
            inverse = inverse.replace(after, before)
        need(inverse == original, "every complete frozen2440 receiving source globally restored")
    need(len(receiving) == 24 and ledger["receiving_scope"] == {
    "functions": 2483,
    "profile": "public-leaf-canonical-handle2483-v1",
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
    "full_pytorch_compatibility": "HOLD"
}, "all22 original producers plus their complete source ledger and README")
    for path, expected in records.items():
        need(fact(path) == expected, "all complete sources stable after admission")
    return dict(schema="heptatorch.canonical-leaf2483.reduction-complete-source-proof.v1",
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
