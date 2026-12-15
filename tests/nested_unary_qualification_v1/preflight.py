#!/usr/bin/env python3
"""Admit every original69-stage source and all receiving2371 triangle/unary predicates before compilation."""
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
    "focused.py",
    "fresh44.py",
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
    "training.py",
    "triangle.py"
]
SHARED_ENTRY = ROOT / "tests/nested_unary_logical_v1/execute.py"
SHARED_ENTRY_SHA = "4cbee0111dd9792af339ac1985fb22d466b14a4df62e8031598a6d25da13e5e5"
SHARED_CHECKER = ROOT / "tests/nested_unary_logical_v1/native_check.py"
SHARED_ADAPTERS = ROOT / "tests/nested_unary_logical_v1/native_adapters.py"
FACTORY_ENTRY = ROOT / "tests/nested_unary_factory_v1/execute.py"
FACTORY_ENTRY_SHA = "c97b7fa5bc0656231a948eaf6d868aec968386a6a6ed68da37a2919de2044356"
FACTORY_PREFLIGHT_SHA = "63d3cb2d0a6e41af15219ad17b17681f4622e00cc5b80754def85a8f2fec0e45"
UNARY_ENTRY = ROOT / "tests/rankn_int32_unary_v1/execute.py"
UNARY_ENTRY_SHA = "7c708530c7dca0a09e115b321dc61e94f2ea9a9a766808714cf2597e237e101e"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


def definitions(raw):
    return {node.name: ast.dump(node, include_attributes=False)
            for node in ast.parse(raw).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated asserted source-only preflight without site or bytecode")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent69-report", "current-report", "triangle-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    records = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "entire exact source preflight input: " + str(path))
        need(records.setdefault(str(path), fact) == fact, "every repeated whole input unchanged")
        return raw

    parent_raw = capture(args.parent69_report)
    parent = json.loads(parent_raw)
    need(parent["schema"] == "heptatorch.nested-int32-qualification.preflight.v1"
         and parent["status"] == "PASS_ALL69_SOURCES_AND_COMPLETE_INVERSES"
         and parent["functions"] == 2360 and parent["own_python_source_count"] == 23
         and parent["original_required_stage_count"] == 54
         and parent["additional_required_stage_count"] == 15
         and len(parent["required_stages"]) == 69
         and parent["planned_native_input_cases_excluding_controls"] == 18992
         and parent["planned_fresh_reference_cases"] == 18084
         and parent["source_only"] and not parent["compiler_executed"]
         and not parent["native_executed"] and not parent["actual_Torch_executed"]
         and not parent["runtime_qualified"],
         "all original69 source admissions and whole-source inverses are mandatory")
    current_raw = capture(args.current_report)
    current = json.loads(current_raw)
    need(current["schema"] == "heptatorch.nested-options-int32-unary.preflight.v1"
         and current["status"] == "PASS_COMPLETE_UNARY_SOURCE_AST_AND_INVERSES"
         and current["own_python_source_count"] == 5
         and current["final_functions"] == 2371 and current["parent_functions"] == 2366
         and current["unary_original_function_inverses"] == 5
         and current["existing_four_byte_helper_inverses"] == 3
         and current["rejected_unary_source_controls"] == 7
         and current["original_parent_source_controls_preserved"]
         and current["source_only"] and not current["compiler_executed"]
         and not current["native_executed"] and not current["actual_Torch_executed"]
         and not current["runtime_qualified"],
         "complete2371 constructor, native-source and original2366/2360 parent preflights")
    for proof in (parent, current):
        for path, fact in proof["complete_inputs"].items():
            capture(path, fact)
    need({path.name for path in HERE.glob("*.py")} == set(OWN) and len(OWN) == 24,
         "all twenty-four current qualification Python entries")
    for name in OWN:
        ast.parse(capture(HERE / name), filename=str(HERE / name))
    for name in ("source-lock.json", "source-edits.json", "source-inverses.json"):
        json.loads(capture(HERE / name))
    binding = load(HERE / "binding.py", "unary2371_full_cold_pair_reader")
    need(binding.PROFILES == {"nestedint32unary_2371": {"functions": 2371, "prefix": "hianestedint32unary"}}
         and binding.BINDING_DERIVATION["complete_original_source_inverse"],
         "one exact whole current source, artifact and cold-pair authority")
    ast.parse(binding._derived, filename="entire2371-cold-reader")
    inherited = load(HERE / "inherit.py", "unary2371_complete_parent69_entries")
    receiving = inherited.source_inverses()
    for path, fact in receiving["complete_inputs"].items():
        capture(path, fact)
    entry_proofs = {}
    for name in inherited.EDITS:
        _, body, proof = inherited.derive(name)
        ast.parse(body, filename="whole2371-entry:" + name)
        need(proof["complete_original_source_inverse"]
             and proof["complete_original69_required_stages_preserved"]
             and proof["complete_existing_nested_and_training_populations_preserved"]
             and proof["original_six_dtype_logical_populations_preserved"],
             "every complete original69-stage entry and original predicate population retained")
        entry_proofs[name] = proof
    nested_training = load(HERE / "nested_training.py", "unary2371_full_nested_training")
    training_proofs = {}
    for name in nested_training.PINS:
        _, body, proof = nested_training.derive(name)
        need(proof["whole_original_source_inverse"], "complete unchanged nested training producer")
        ast.parse(body, filename="whole2371-nested-training:" + name)
        training_proofs[name] = proof
    mixed = load(HERE / "gate_derivation.py", "unary2371_original_mixed_gate")
    body, mixed_proof = mixed.derive()
    need(mixed_proof["whole_original_source_inverse"], "entire original mixed88 coordinator")
    ast.parse(body, filename="whole2371-mixed88")
    preparation = load(HERE / "prepare.py", "unary2371_original_coexistence_scope")
    lock = json.loads(capture(HERE / "source-lock.json"))
    original_gate = ROOT / lock["original_package"]
    need({str(path.relative_to(original_gate)) for path in original_gate.rglob("*") if path.is_file()}
         == set(lock["files"]), "all original29-file mixed gate sources")
    for name, fact in lock["files"].items():
        capture(original_gate / name, fact)
    scope_proofs = {}
    for key, name in (("scope", "scope.py"), ("execution_counts", "frozen/execution_support_v2.py")):
        body, proof = preparation.derive(capture(original_gate / name), lock[key]["edits"])
        need(identity(body)["sha256"] == lock[key]["after"] and proof["whole_original_source_inverse"],
             "complete original mixed coexistence or execution-count source inverse")
        if key == "scope":
            need(body == capture(HERE / "coexistence_scope.py"),
                 "entire successful-readonly, strict adapted opcode and late-rollback predicates retained")
        ast.parse(body, filename="whole2371-coexistence:" + name)
        scope_proofs[key] = proof
    adapters = load(HERE / "adapters.py", "unary2371_all_original_six_dtype_producers")
    sources, logical_proof = adapters.derive()
    for key, raw in sources.items():
        ast.parse(raw, filename=logical_proof["files"][key]["path"] + ":whole2371")
    for key, allowed in (("230-native.py", {"bind_build", "main"}), ("231-native.py", {"main"})):
        original_path = Path(logical_proof["files"][key]["path"])
        old, new = definitions(capture(original_path)), definitions(sources[key])
        need(set(old) == set(new)
             and all(old[name] == new[name] for name in old if name not in allowed),
             "every original logical numeric, graph, Owner, lifetime and refusal definition")
    shared_adapter = load(SHARED_ADAPTERS, "unary2371_all_extended_logical_producers")
    shared_sources, shared_derivation = shared_adapter.derive()
    shared_native = shared_sources["tests/rankn_int32_logical230_v1/native.py"]
    need(definitions(shared_native)["bind_build"] == definitions(sources["230-native.py"])["bind_build"],
         "the complete original and extended logical populations share one exact2371 image reader")
    for path, fact in shared_derivation["complete_inputs"].items():
        capture(path, fact)
    capture(SHARED_ENTRY, dict(sha256=SHARED_ENTRY_SHA))
    shared = load(SHARED_ENTRY, "unary2371_extended_logical_stages")
    checker = load(SHARED_CHECKER, "unary2371_complete_seven_dtype_source_check")
    extended = checker.check()
    need(extended["status"] == "PASS_COMPLETE_SEVEN_DTYPE_LOGICAL_NATIVE_SOURCES"
         and extended["functions"] == 2371
         and not extended["native_application_executed"]
         and not extended["actual_Torch_executed"] and not extended["native_numerical_qualification"],
         "entire extended seven-dtype producer inverses remain source-only")
    need(extended["original_six_dtype_derivations"] == logical_proof
         and extended["complete_original_source_derivations"] == shared_derivation,
         "independent complete old and extended logical source admissions agree")
    need({path.name for path in SHARED_ENTRY.parent.glob("*.py")} ==
         {"build_binding.py", "execute.py", "native_adapters.py", "native_check.py", "receiver.py"},
         "all five explicit shared receiving Python sources")
    for path, fact in extended["complete_inputs"].items():
        capture(path, fact)
    for path, fact in extended["complete_python_sources"].items():
        capture(path, fact)
    for path, fact in extended["complete_original_source_derivations"]["complete_inputs"].items():
        capture(path, fact)
    capture(FACTORY_ENTRY, dict(bytes=15950, sha256=FACTORY_ENTRY_SHA))
    factory = load(FACTORY_ENTRY, "unary2371_complete_factory_six_stages")
    factory_path = FACTORY_ENTRY.with_name("preflight.py")
    capture(factory_path, dict(bytes=6950, sha256=FACTORY_PREFLIGHT_SHA))
    factory_checker = load(factory_path, "unary2371_full_factory_source_check")
    factory_proof = factory_checker.check()
    need(factory_proof["status"] == "PASS_COMPLETE_INT32_FACTORY_RECEIVING_PREFLIGHT"
         and factory_proof["python_sources"] == 6 and factory_proof["rejected_source_controls"] == 18
         and factory_proof["actual_reference_inputs"] == 1354
         and factory_proof["mathematical_inputs"] == 50 and factory_proof["numerical_inputs"] == 1404
         and factory_proof["resource_sessions"] == 2
         and not factory_proof["compiler_executed"] and not factory_proof["native_executed"]
         and not factory_proof["actual_Torch_executed"] and not factory_proof["runtime_qualified"],
         "entire original factory and actual-resource producers retain every source-only predicate")
    for path, fact in factory_proof["complete_source_proof"]["complete_inputs"].items():
        capture(path, fact)
    focused = load(HERE / "focused.py", "unary2371_focused_source_check")
    focused_proof = focused.source_check()
    need(focused_proof["original_source_inverses_preserved"] and not focused_proof["native_executed"],
         "whole focused factory/alias/copy/fill predicate sources")
    for path, fact in focused_proof["complete_inputs"].items():
        capture(path, fact)
    triangle = load(HERE / "triangle.py", "unary2371_complete_triangle_stage_hook")
    triangle_proof = triangle.source_check()
    triangle_raw = capture(args.triangle_report)
    triangle_report = json.loads(triangle_raw)
    need(triangle_report["status"] == "PASS_COMPLETE_ORIGINAL_TRIANGLE_GATE_SOURCE_ADMISSION"
         and triangle_report["own_python_source_count"] == 11
         and triangle_report["original_cases"] == 4944
         and triangle_report["original_resource_cases"] == 12
         and triangle_report["original_ad_refusals"] == 24
         and triangle_report["derivations"] == triangle_proof["complete_original_gate_derivations"]
         and triangle_report["every_original_numerical_owner_resource_main_body_preserved"]
         and triangle_report["complete_reference_private_custody_body_preserved"]
         and not triangle_report["native_executed"] and not triangle_report["torch_executed"]
         and not triangle_report["numerical_qualification_transferred"],
         "all original triangle producers, active callables, five entire mains and private-custody body")
    for proof, key in ((triangle_proof, "complete_inputs"), (triangle_report, "sources")):
        for path, fact in proof[key].items():
            capture(path, fact)
    capture(UNARY_ENTRY, dict(bytes=16292, sha256=UNARY_ENTRY_SHA))
    unary = load(UNARY_ENTRY, "unary2371_all_int32_and_original_i64_unary_stages")
    unary_proof = unary.source_check()
    need(unary_proof["status"] == "PASS_COMPLETE_INT32_AND_I64_UNARY_SOURCE_PREFLIGHT"
         and unary_proof["Python_sources"] == 14
         and unary_proof["inputs_per_dtype"] == 1295
         and unary_proof["unary_calls_per_dtype"] == 5180
         and unary_proof["original_geometry_recipes_preserved"] == 1295
         and len(unary_proof["huge_empty_inputs_preserved"]) == 32
         and len(unary_proof["source_controls_rejected"]) == 20
         and unary_proof["full64bit_wire_and_geometry_preserved"]
         and not unary_proof["native_executed"] and not unary_proof["actual_Torch_executed"]
         and not unary_proof["old_numerical_qualification_transferred"],
         "both full original I64 and Int32 unary input geometries and all complete producer inverses")
    for path, fact in unary_proof["complete_source_proof"]["complete_inputs"].items():
        capture(path, fact)
    training = load(HERE / "training.py", "qualification2371_training_stage_census")
    nested = load(HERE / "integration.py", "qualification2371_nested_stage_census")
    logical = load(HERE / "logical.py", "qualification2371_logical_stage_census")
    base = {
        "private-before", "reference-roll4602", "native-roll4602", "roll-captures",
        "reference-expand2676", "native-expand2814", "expand-owners",
        "reference-repeat2004", "native-repeat2004", "repeat-controls",
        "reference-repeat-boundary432", "native-repeat-boundary432",
        "reference-unfold1800", "native-unfold1800", "expand-repeat36",
        "reference-fresh30", "native-fresh44", "mixed12", "shared8", "branch12", "ieee52", "finite284",
    }
    original54 = base | training.REQUIRED | nested.REQUIRED | logical.REQUIRED
    original69 = original54 | shared.REQUIRED | factory.REQUIRED | focused.REQUIRED
    need(len(original54) == 54 and len(original69) == 69
         and original69 == set(parent["required_stages"]),
         "all exact original69 required labels retained without selection")
    groups = (original69, triangle.REQUIRED, unary.REQUIRED)
    required = set().union(*groups)
    need(tuple(len(group) for group in groups) == (69, 9, 8)
         and sum(map(len, groups)) == len(required) == 86,
         "all69 inherited, all9 compound triangle and all8 unary outer stages without collisions")
    need(factory_checker.check() == factory_proof and focused.source_check() == focused_proof
         and triangle.source_check() == triangle_proof and unary.source_check() == unary_proof
         and checker.check() == extended and inherited.source_inverses() == receiving,
         "all complete added and original receiving producers remain unchanged after preflight")
    need(all(identity(Path(path).read_bytes()) == fact for path, fact in records.items()),
         "all complete parent and current preflight input bytes unchanged")
    report = dict(schema="heptatorch.nested-unary-qualification.preflight.v1",
        status="PASS_ALL86_SOURCES_AND_COMPLETE_INVERSES", functions=2371,
        own_python_source_count=24, original_required_stage_count=69, additional_required_stage_count=17,
        required_stages=sorted(required), complete_inputs=records,
        original69_preflight=identity(parent_raw), current2371_preflight=identity(current_raw),
        original_triangle_gate_preflight=identity(triangle_raw),
        whole_binding_derivation=binding.BINDING_DERIVATION,
        complete_receiving_source_inverses=receiving,
        complete_inherited_entry_inverses=entry_proofs,
        complete_nested_training_inverses=training_proofs,
        complete_mixed_gate_inverse=mixed_proof, complete_mixed_scope_inverses=scope_proofs,
        complete_original_six_dtype_logical_inverses=logical_proof,
        complete_seven_dtype_source_preflight=extended,
        complete_factory_source_preflight=factory_proof,
        complete_focused_source_preflight=focused_proof,
        complete_triangle_source_preflight=triangle_report,
        complete_triangle_stage_source_proof=triangle_proof,
        complete_unary_source_preflight=unary_proof,
        planned_native_input_cases_excluding_controls=26526,
        planned_fresh_reference_cases=25618, planned_actual_native_outer_stages=34,
        planned_actual_native_leaf_gates=35, required_outer_stages=86,
        completed_outer_records_with_final_private_after=87,
        original69_native_inputs_excluding_controls=18992, original69_fresh_reference_cases=18084,
        additional_triangle_native_and_fresh_inputs=4944, additional_triangle_native_sessions=168,
        additional_triangle_resource_sessions=12, triangle_original_child_gates=5,
        triangle_actual_native_child_gates=2, triangle_compound_native_outer_stages=1,
        additional_unary_native_and_fresh_inputs=2590, additional_unary_matrix_calls=10360,
        additional_unary_native_processes=86, additional_unary_actual_allocation_failures=8,
        pure_readers_are_not_native_execution=True,
        input_cases_are_not_process_counts=True, compound_stage_is_not_one_native_session=True,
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
