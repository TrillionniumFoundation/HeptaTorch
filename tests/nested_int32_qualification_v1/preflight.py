#!/usr/bin/env python3
"""Check every complete parent and new69-stage source before cold building the candidate."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OWN = [
    "ad_regressions.py",
    "adapters.py",
    "binding.py",
    "build_bridge.py",
    "cases.py",
    "coexistence_scope.py",
    "coupled.py",
    "fresh44.py",
    "focused.py",
    "gate_derivation.py",
    "inherit.py",
    "integration.py",
    "logical.py",
    "nested_coupled.py",
    "nested_gate.py",
    "nested_reference.py",
    "nested_training.py",
    "preflight.py",
    "prepare.py",
    "reference.py",
    "roll4602.py",
    "run.py",
    "training.py"
]
SHARED_ENTRY = ROOT / "tests/rankn_int32_logical_v1/execute.py"
SHARED_ENTRY_SHA = "23b8587539a6060f0f549b4d30b8c8e0a7319eeece133756613c547df31cc005"
FACTORY_ENTRY = ROOT / "tests/nested_int32_factory_v1/execute.py"
FACTORY_ENTRY_SHA = "de7008f3c673246d324e35f91c04493d9b0242e3176819272e102cc946207f9c"
FACTORY_PREFLIGHT_SHA = "cb85d0c6ded04084a72c34d7d9c9db95483efe45a5903d8d3fc76bbb9341dd6a"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def definitions(raw):
    return {node.name: ast.dump(node, include_attributes=False)
            for node in ast.parse(raw).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B with complete assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    records = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "entire exact preflight input: " + str(path))
        need(records.setdefault(str(path), fact) == fact, "whole input unchanged")
        return raw

    parent_raw = capture(args.parent_report)
    parent = json.loads(parent_raw)
    need(parent["schema"] == "heptatorch.nested-options-int32.preflight.v1"
         and parent["status"] == "PASS_COMPLETE_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"] == 5
         and parent["explicit_python_source_count"] == 24
         and parent["original_receiving_python_source_count"] == 68
         and parent["native_fill_changed_functions"] == 1
         and parent["native_fill_private_functions"] == 3
         and parent["complete_prior2357_dataflow_layer_required"]
         and parent["complete_fill_source_preflight"]["status"] ==
             "PASS_COMPLETE_INT32_FILL_STATIC_POLICY_INVERSES"
         and parent["source_only"] and not parent["compiler_executed"]
         and not parent["native_executed"] and not parent["actual_Torch_executed"]
         and not parent["runtime_qualified"],
         "entire exact five-source2360 and original68-source receiving preflight")
    for path, fact in parent["complete_inputs"].items():
        capture(path, fact)
    need({path.name for path in HERE.glob("*.py")} == set(OWN) and len(OWN) == 23,
         "every explicitly declared qualification Python file")
    for name in OWN:
        ast.parse(capture(HERE / name), filename=str(HERE / name))
    for name in ("source-lock.json", "source-edits.json", "receiver-edits.json"):
        json.loads(capture(HERE / name))
    binding = load(HERE / "binding.py", "qualification2360_full_cold_binding")
    need(binding.PROFILES == {"nestedint32_2360": {"functions": 2360, "prefix": "hianestedint32"}}
         and binding.BINDING_DERIVATION["complete_original_source_inverse"],
         "one exact full2360 image reader with whole parent inverse")
    ast.parse(binding._derived, filename="complete2360-cold-reader")
    inherited = load(HERE / "inherit.py", "qualification2360_complete_entries")
    inherited_proofs, inherited_bodies = {}, {}
    for name in inherited.EDITS:
        _, body, proof = inherited.derive(name)
        ast.parse(body, filename="complete2360-inherited:" + name)
        need(proof["complete_original_source_inverse"]
             and proof["complete_existing_nested_and_training_populations_preserved"]
             and proof["original_six_dtype_logical_populations_preserved"],
             "every whole original54-stage entry and population preserved")
        inherited_proofs[name], inherited_bodies[name] = proof, body
    nested_training = load(HERE / "nested_training.py", "qualification2360_nested_training")
    training_proofs = {}
    for name in nested_training.PINS:
        _, body, proof = nested_training.derive(name)
        need(proof["whole_original_source_inverse"], "whole nested training numerical producer")
        ast.parse(body, filename="complete2360-nested-training:" + name)
        training_proofs[name] = proof
    nested_gate = load(HERE / "gate_derivation.py", "qualification2360_mixed_gate")
    body, mixed_gate_proof = nested_gate.derive()
    need(mixed_gate_proof["whole_original_source_inverse"], "entire mixed88 coordinator inverse")
    ast.parse(body, filename="complete2360-mixed88")
    preparation = load(HERE / "prepare.py", "qualification2360_mixed_preparation")
    lock = json.loads(capture(HERE / "source-lock.json"))
    original_gate = ROOT / lock["original_package"]
    need({str(path.relative_to(original_gate)) for path in original_gate.rglob("*") if path.is_file()}
         == set(lock["files"]), "every entire original29-file mixed gate")
    for name, expected in lock["files"].items():
        capture(original_gate / name, expected)
    mixed_scope_proofs = {}
    for key, name in (("scope", "scope.py"), ("execution_counts", "frozen/execution_support_v2.py")):
        body, proof = preparation.derive(capture(original_gate / name), lock[key]["edits"])
        need(identity(body)["sha256"] == lock[key]["after"] and proof["whole_original_source_inverse"],
             "complete mixed coexistence scope or execution-count inverse")
        if key == "scope":
            need(body == capture(HERE / "coexistence_scope.py"),
                 "complete successful-readonly payload and late-failure full-Owner predicates")
        ast.parse(body, filename="complete2360-mixed-scope:" + name)
        mixed_scope_proofs[key] = proof
    adapters = load(HERE / "adapters.py", "qualification2360_original_six_dtype")
    sources, logical_proof = adapters.derive()
    for key, raw in sources.items():
        ast.parse(raw, filename=logical_proof["files"][key]["path"] + ":complete2360")
    for key, admitted_changes in (
        ("230-native.py", {"bind_build", "main"}), ("231-native.py", {"main"})
    ):
        path = Path(logical_proof["files"][key]["path"])
        old, new = definitions(capture(path)), definitions(sources[key])
        need(set(old) == set(new) and all(old[name] == new[name] for name in old if name not in admitted_changes),
             "all original native numeric, graph, lifetime, metadata, Owner and refusal definitions retained")
    shared_native = capture(ROOT / "tests/rankn_int32_logical230_v1/native.py")
    need(definitions(shared_native)["bind_build"] == definitions(sources["230-native.py"])["bind_build"],
         "entire same2360 native build reader used by original and added logical populations")
    capture(SHARED_ENTRY, dict(sha256=SHARED_ENTRY_SHA))
    shared = load(SHARED_ENTRY, "qualification2360_added_six_stages")
    checker = load(ROOT / "tests/rankn_int32_logical_v1/native_check.py",
                   "qualification2360_seven_dtype_source_check")
    extended_proof = checker.check()
    need(extended_proof["status"] == "PASS_COMPLETE_SEVEN_DTYPE_LOGICAL_NATIVE_SOURCES"
         and extended_proof["functions"] == 2360
         and not extended_proof["native_application_executed"]
         and not extended_proof["actual_Torch_executed"]
         and not extended_proof["native_numerical_qualification"],
         "whole added seven-dtype source inverses remain source-only")
    for path, fact in extended_proof["complete_python_sources"].items():
        capture(path, fact)
    for path, fact in extended_proof["complete_original_source_derivations"]["complete_inputs"].items():
        capture(path, fact)
    capture(FACTORY_ENTRY, dict(bytes=15950, sha256=FACTORY_ENTRY_SHA))
    factory = load(FACTORY_ENTRY, "qualification2360_complete_factory_six_stages")
    factory_check_path = ROOT / "tests/nested_int32_factory_v1/preflight.py"
    capture(factory_check_path, dict(bytes=6950, sha256=FACTORY_PREFLIGHT_SHA))
    factory_checker = load(factory_check_path, "qualification2360_factory_entire_source_check")
    factory_proof = factory_checker.check()
    need(factory_proof["status"] == "PASS_COMPLETE_INT32_FACTORY_RECEIVING_PREFLIGHT"
         and factory_proof["python_sources"] == 6 and factory_proof["rejected_source_controls"] == 18
         and factory_proof["actual_reference_inputs"] == 1354
         and factory_proof["mathematical_inputs"] == 50 and factory_proof["numerical_inputs"] == 1404
         and factory_proof["resource_sessions"] == 2
         and not factory_proof["compiler_executed"] and not factory_proof["native_executed"]
         and not factory_proof["actual_Torch_executed"] and not factory_proof["runtime_qualified"],
         "all complete original factory and actual-OOM predicates remain source-only")
    for path, fact in factory_proof["complete_source_proof"]["complete_inputs"].items():
        capture(path, fact)
    focused = load(HERE / "focused.py", "qualification2360_focused_source_and_stage_census")
    focused_proof = focused.source_check()
    need(focused_proof["original_source_inverses_preserved"] and not focused_proof["native_executed"],
         "all original focused dataflow and mutation predicate definitions retained")
    for path, fact in focused_proof["complete_inputs"].items():
        capture(path, fact)
    training = load(HERE / "training.py", "qualification2360_training_stage_census")
    nested = load(HERE / "integration.py", "qualification2360_nested_stage_census")
    logical = load(HERE / "logical.py", "qualification2360_logical_stage_census")
    base = {
        "private-before", "reference-roll4602", "native-roll4602", "roll-captures",
        "reference-expand2676", "native-expand2814", "expand-owners",
        "reference-repeat2004", "native-repeat2004", "repeat-controls",
        "reference-repeat-boundary432", "native-repeat-boundary432",
        "reference-unfold1800", "native-unfold1800", "expand-repeat36",
        "reference-fresh30", "native-fresh44", "mixed12", "shared8", "branch12", "ieee52", "finite284",
    }
    original54 = base | training.REQUIRED | nested.REQUIRED | logical.REQUIRED
    groups = (original54, shared.REQUIRED, factory.REQUIRED, focused.REQUIRED)
    required = set().union(*groups)
    need(tuple(len(group) for group in groups) == (54, 6, 6, 3)
         and sum(map(len, groups)) == len(required) == 69,
         "exact full54 inherited and all15 additional stages without collision, omission or selection")
    need(factory_checker.check() == factory_proof and focused.source_check() == focused_proof,
         "complete added factory and focused sources remain unchanged after preflight")
    need(all(identity(Path(path).read_bytes()) == fact for path, fact in records.items()),
         "all complete parent and new preflight input bytes unchanged")
    report = dict(schema="heptatorch.nested-int32-qualification.preflight.v1",
        status="PASS_ALL69_SOURCES_AND_COMPLETE_INVERSES", functions=2360,
        own_python_source_count=23, original_required_stage_count=54, additional_required_stage_count=15,
        required_stages=sorted(required), complete_inputs=records,
        parent_preflight=identity(parent_raw), whole_binding_derivation=binding.BINDING_DERIVATION,
        complete_inherited_entry_inverses=inherited_proofs, complete_nested_training_inverses=training_proofs,
        complete_mixed_gate_inverse=mixed_gate_proof, complete_mixed_scope_inverses=mixed_scope_proofs,
        complete_original_six_dtype_logical_inverses=logical_proof,
        complete_seven_dtype_source_preflight=extended_proof,
        complete_factory_source_preflight=factory_proof,
        complete_focused_source_preflight=focused_proof,
        planned_native_input_cases_excluding_controls=18992,
        planned_fresh_reference_cases=18084, planned_actual_native_gate_stages=31,
        pure_readers_are_not_native_execution=True,
        source_only=True, compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in
        ("status", "functions", "own_python_source_count", "original_required_stage_count",
         "additional_required_stage_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
