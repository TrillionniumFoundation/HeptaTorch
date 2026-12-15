#!/usr/bin/env python3
"""Admit the complete2388 preflight and full2400 union with every original source and reader predicate."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CURRENT = ROOT / "tools/current_runtime"
OWN = (
    "tools/current_runtime/nested_options_int32_triangle_reduction_v1/compose.py",
    "tools/current_runtime/nested_options_int32_triangle_reduction_v1/derive.py",
    "tools/current_runtime/nested_options_int32_triangle_reduction_v1/build.py",
    "tests/nested_options_int32_triangle_reduction_v1/binding.py",
    "tests/nested_options_int32_triangle_reduction_v1/preflight.py",
)


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, label):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "whole imported producer remains unchanged")
    return module


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized source preflight without site or bytecode")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key,value in expected.items()),
             "whole fixed source input " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "all repeated complete inputs unchanged")
        return raw
    need({p.name for p in (CURRENT / "nested_options_int32_triangle_reduction_v1").glob("*.py")} ==
         {"compose.py","derive.py","build.py"}
         and {p.name for p in HERE.glob("*.py")} == {"binding.py","preflight.py"},
         "exact five complete construction and artifact-admission Python entries")
    for relative in OWN:
        raw = capture(ROOT / relative)
        compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    parent_raw = capture(args.parent_report)
    parent = json.loads(parent_raw)
    need(parent["schema"] == "heptatorch.nested-options-int32-triangle.preflight.v1"
         and parent["status"] == "PASS_COMPLETE_INT32_TRIANGLE_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"] == 5
         and parent["parent_functions"] == 2384 and parent["final_functions"] == 2388
         and parent["int32_triangle_added_functions"] == 4 and parent["changed_parent_functions"] == 1
         and parent["original_function_inverses"] == 3 and parent["complete_original_triangle_functions"] == 5
         and parent["existing_raw_store_complete_inverse"]
         and parent["rejected_triangle_source_controls"] == 8
         and parent["retained_unary_source_controls"] == 7
         and parent["original_parent_source_controls_preserved"]
         and parent["complete_actual2384_parent_inverse_required"],
         "entire original2388 triangle and ancestor source preflight")
    need(parent["entire_receiving_source_not_yet_composed"] and parent["source_only"]
         and not parent["compiler_executed"] and not parent["native_executed"]
         and not parent["actual_Torch_executed"] and not parent["mixed_operation_graphs_qualified"]
         and not parent["Int32_autograd_qualified"] and not parent["runtime_qualified"]
         and not parent["full_pytorch_rewrite_complete"],
         "the whole parent preflight preserves explicit unexecuted numerical scope")
    for path,fact in parent["complete_inputs"].items():
        capture(path,fact)
    composer = load(CURRENT / "nested_options_int32_triangle_reduction_v1/compose.py",
                    "int32_triangle_reduction_complete_source_preflight")
    for relative,pin in composer.MODULES.items():
        raw = capture(CURRENT / relative, dict(sha256=pin))
        if relative.endswith(".py"):
            compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    parent_preflight = ROOT / "tests/nested_options_int32_triangle_v1/preflight.py"
    capture(parent_preflight, dict(sha256="8b28bcd846f179075b143fbc7a5711331de8ffd7549e9b7426c78c773e47e642"))
    previous = load(CURRENT / "nested_options_binary_triangle_ad_v1/compose.py",
                    "int32_reduction_complete_original_union_controls")
    original_static = previous.check_sources()
    need(original_static == parent["complete_original_native_source_preflight"],
         "the complete original binary and triangular graph source controls reexecute without adaptation")
    triangle_patch = load(CURRENT / "rankn_int32_triangle_v1/patch.py",
                          "int32_reduction_complete_original_triangle_controls")
    triangle_static = triangle_patch.check_sources()
    need(triangle_static == parent["complete_native_source_preflight"],
         "the whole original Int32 triangle source controls reexecute without adaptation")
    patch = load(CURRENT / "rankn_int32_reduction_v1/patch.py",
                 "int32_reduction_complete_native_source_controls")
    static = patch.check_sources()
    need(static["status"] == "PASS_COMPLETE_INT32_REDUCTION_SOURCE_INVERSES"
         and static["kernels"] == 11 and static["eventual_added_functions"] == 12
         and static["whole_original_function_inverses"] == 8 and static["authored_complete_helpers"] == 4
         and static["original_I64_complete_functions"] == 30 and static["fixed_parent_helpers"] == 33
         and static["rejected_source_control_count"] == 12
         and len(set(static["rejected_source_controls"])) == 12
         and static["prior_binary_source_controls"]["status"] == "PASS_COMPLETE_INT32_BINARY_SOURCE_INVERSES"
         and static["prior_binary_source_controls"]["rejected_source_control_count"] == 7
         and static["prior_binary_source_controls"]["prior_unary_source_control_count"] == 7
         and static["complete_original_I64_implementation_preserved"]
         and static["opcode"] == 60016 and static["version"] == 1
         and static["full_parent_collision_scan_required_before_composition"]
         and static["complete_parent_reconstruction_required"]
         and static["source_only"] and not static["parent_reconstructed_by_this_patch"]
         and not static["native_executed"] and not static["actual_Torch_executed"]
         and not static["runtime_qualified"] and not static["full_pytorch_rewrite_complete"],
         "all eight complete original inverses, thirty old functions and twelve new rejection controls")
    for receipt in (original_static, triangle_static, static):
        for path,fact in receipt["inputs"].items():
            capture(path,fact)
    builder = load(CURRENT / "nested_options_int32_triangle_reduction_v1/derive.py",
                   "int32_triangle_reduction_complete_builder_source_inverse")
    builder_body,builder_proof = builder.derive()
    need(builder_proof["complete_original_source_inverse"]
         and len(builder_proof["edits"]) == 9
         and builder_proof["previous_builder_derivation"] == parent["complete_builder_derivation"]
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["complete_triangle2388_and_all_original_ancestors_reconstructed"]
         and builder_proof["independent_reduction2396_and_common2384_source_inverses_required"]
         and not builder_proof["numerical_qualification_transferred"],
         "the full original2388 coordinator and every old source/build stage remain intact")
    compile(ast.parse(builder_body, filename="whole2400-cold-builder"),
            "whole2400-cold-builder", "exec", dont_inherit=True, optimize=0)
    binding = load(HERE / "binding.py", "int32_triangle_reduction_complete_cold_pair_reader")
    need(binding.BINDING_DERIVATION["complete_original_source_inverse"]
         and len(binding.BINDING_DERIVATION["explicit_edits"]) == 17
         and binding.INT32_TRIANGLE_BINDING_DERIVATION == parent["complete_binding_derivation"]
         and binding.BINDING_DERIVATION["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and binding.BINDING_DERIVATION["complete_triangle2388_and_all_original_ancestor_admissions_reexecuted"]
         and binding.BINDING_DERIVATION["complete_reduction2396_and_common2384_source_inverses_required"]
         and not binding.BINDING_DERIVATION["numerical_qualification_transferred"]
         and binding.PROFILES == {"nestedint32trianglereduction_2400":{"functions":2400,"prefix":"hianestedint32trianglereduction"}}
         and composer.FUNCTIONS == 2400 and composer.PARENT_FUNCTIONS == 2388
         and composer.COMMON_FUNCTIONS == 2384 and composer.REDUCTION_FUNCTIONS == 2396
         and composer.ARGUMENTS == ("parent","parent_admission"),
         "whole2400 artifact reader reconstructs the complete2388 parent and full2396 sibling over2384")
    compile(ast.parse(binding._derived, filename="whole2400-cold-reader"),
            "whole2400-cold-reader", "exec", dont_inherit=True, optimize=0)
    need(patch.check_sources() == static and previous.check_sources() == original_static
         and triangle_patch.check_sources() == triangle_static,
         "every complete old and new source/control unchanged after all imports")
    for path,fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "all complete preflight input bytes unchanged")
    report = dict(schema="heptatorch.nested-options-int32-triangle-reduction.preflight.v1",
        status="PASS_COMPLETE_INT32_TRIANGLE_REDUCTION_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5,parent_functions=2388,final_functions=2400,
        common_functions=2384,reduction_sibling_functions=2396,
        complete_original2388_preflight=identity(parent_raw),
        complete_builder_derivation=builder_proof,complete_binding_derivation=binding.BINDING_DERIVATION,
        complete_native_source_preflight=static,complete_original_native_source_preflight=original_static,
        complete_original_triangle_source_preflight=triangle_static,
        original_parent_source_controls_preserved=True,
        int32_reduction_kernel_functions=11,int32_reduction_added_functions=12,changed_parent_functions=1,
        original_function_inverses=8,authored_complete_helpers=4,
        original_I64_complete_functions=30,fixed_parent_helpers=33,
        rejected_reduction_source_controls=12,retained_binary_source_controls=7,
        retained_unary_source_controls=7,retained_triangle_source_controls=8,
        complete_actual2388_parent_and2396_sibling_and2384_common_inverses_required=True,
        complete_actual_receiving_opcode_collision_scan_required=True,
        complete_inputs=inputs,entire_receiving_source_not_yet_composed=True,
        source_only=True,compiler_executed=False,native_executed=False,actual_Torch_executed=False,
        mixed_operation_graphs_qualified=False,Int32_autograd_qualified=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({key:report[key] for key in
        ("status","own_python_source_count","parent_functions","final_functions")},sort_keys=True))


if __name__ == "__main__":
    main()
