#!/usr/bin/env python3
"""Admit the complete2384 source preflight and full2388 Int32 triangle construction and readers."""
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
    "tools/current_runtime/nested_options_int32_triangle_v1/compose.py",
    "tools/current_runtime/nested_options_int32_triangle_v1/derive.py",
    "tools/current_runtime/nested_options_int32_triangle_v1/build.py",
    "tests/nested_options_int32_triangle_v1/binding.py",
    "tests/nested_options_int32_triangle_v1/preflight.py",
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
    need({p.name for p in (CURRENT / "nested_options_int32_triangle_v1").glob("*.py")} ==
         {"compose.py","derive.py","build.py"}
         and {p.name for p in HERE.glob("*.py")} == {"binding.py","preflight.py"},
         "exact five complete construction and artifact-admission Python entries")
    for relative in OWN:
        raw = capture(ROOT / relative)
        compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    parent_raw = capture(args.parent_report)
    parent = json.loads(parent_raw)
    need(parent["schema"] == "heptatorch.nested-options-binary-triangle-ad.preflight.v1"
         and parent["status"] == "PASS_COMPLETE_BINARY_TRIANGLE_AD_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"] == 5 and parent["final_functions"] == 2384
         and parent["common_functions"] == 2371
         and parent["binary_parent_functions"] == 2375 and parent["ad_parent_functions"] == 2380
         and parent["binary_added_functions"] == 4 and parent["triangle_AD_added_functions"] == 9
         and parent["total_added_functions"] == 13 and parent["changed_common_functions"] == 7
         and parent["unchanged_common_functions"] == 2364
         and parent["rejected_binary_source_controls"] == 7
         and parent["retained_unary_source_controls"] == 7
         and parent["rejected_triangle_AD_source_controls"] == 8
         and parent["original_both_parent_source_controls_preserved"]
         and parent["complete_actual_both_sibling_and_common_inverses_required"],
         "whole original2384 union preflight and complete sibling source controls")
    need(parent["entire_receiving_source_not_yet_composed"] and parent["source_only"]
         and not parent["compiler_executed"] and not parent["native_executed"]
         and not parent["actual_Torch_executed"] and not parent["mixed_operation_graphs_qualified"]
         and not parent["Int32_autograd_qualified"] and not parent["runtime_qualified"]
         and not parent["full_pytorch_rewrite_complete"],
         "entire original parent remains an unexecuted source preflight")
    for path,fact in parent["complete_inputs"].items():
        capture(path,fact)
    composer = load(CURRENT / "nested_options_int32_triangle_v1/compose.py",
                    "int32_triangle_complete_source_preflight")
    for relative,pin in composer.MODULES.items():
        raw = capture(CURRENT / relative, dict(sha256=pin))
        compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    previous = load(CURRENT / "nested_options_binary_triangle_ad_v1/compose.py",
                    "int32_triangle_complete_original_union_controls")
    original_static = previous.check_sources()
    need(original_static == parent["complete_native_source_preflight"],
         "entire original binary and triangular graph source preflight reexecuted without adaptation")
    for path,fact in original_static["inputs"].items():
        capture(path,fact)
    patch = load(CURRENT / "rankn_int32_triangle_v1/patch.py",
                 "int32_triangle_complete_native_source_controls")
    static = patch.check_sources()
    need(static["status"] == "PASS_COMPLETE_INT32_TRIANGLE_SOURCE_INVERSES"
         and static["whole_original_function_inverses"] == 3
         and static["whole_original_triangle_functions"] == 5
         and static["existing_raw_store_complete_inverse"]
         and static["fixed_parent_helpers"] == 32
         and static["rejected_source_control_count"] == 8
         and static["prior_unary_source_control_count"] == 7
         and static["original_six_dtype_implementations_unchanged"]
         and static["original_mask_and_fill_unchanged"]
         and static["complete_parent_reconstruction_required"]
         and not static["parent_reconstructed_by_this_patch"]
         and static["source_only"] and not static["native_executed"]
         and not static["actual_Torch_executed"] and not static["runtime_qualified"]
         and not static["full_pytorch_rewrite_complete"],
         "all whole original functions, private routing and complete source mutation controls")
    for path,fact in static["inputs"].items():
        capture(path,fact)
    builder = load(CURRENT / "nested_options_int32_triangle_v1/derive.py",
                   "int32_triangle_complete_builder_source_inverse")
    builder_body,builder_proof = builder.derive()
    need(builder_proof["complete_original_source_inverse"]
         and len(builder_proof["edits"]) == 9
         and builder_proof["previous_builder_derivation"] == parent["complete_builder_derivation"]
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["complete_union2384_and_all_original_ancestors_reconstructed"]
         and builder_proof["independent_union2384_source_inverse_required"]
         and not builder_proof["numerical_qualification_transferred"],
         "entire original2384 coordinator with one additional full-parent source stage")
    compile(ast.parse(builder_body, filename="whole2388-cold-builder"),
            "whole2388-cold-builder", "exec", dont_inherit=True, optimize=0)
    binding = load(HERE / "binding.py", "int32_triangle_complete_cold_pair_reader")
    need(binding.BINDING_DERIVATION["complete_original_source_inverse"]
         and len(binding.BINDING_DERIVATION["explicit_edits"]) == 18
         and binding.BINARY_TRIANGLE_AD_BINDING_DERIVATION == parent["complete_binding_derivation"]
         and binding.BINDING_DERIVATION["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and binding.BINDING_DERIVATION["complete_union2384_and_all_original_ancestor_admissions_reexecuted"]
         and not binding.BINDING_DERIVATION["numerical_qualification_transferred"]
         and binding.PROFILES == {"nestedint32triangle_2388":{"functions":2388,"prefix":"hianestedint32triangle"}}
         and composer.FUNCTIONS == 2388 and composer.PARENT_FUNCTIONS == 2384
         and composer.ARGUMENTS == ("parent","parent_admission"),
         "whole2388 artifact reader with an independently reconstructed complete2384 parent")
    compile(ast.parse(binding._derived, filename="whole2388-cold-reader"),
            "whole2388-cold-reader", "exec", dont_inherit=True, optimize=0)
    need(patch.check_sources() == static and previous.check_sources() == original_static,
         "every complete old and new source/control unchanged after all imports")
    for path,fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "all complete preflight input bytes unchanged")
    report = dict(schema="heptatorch.nested-options-int32-triangle.preflight.v1",
        status="PASS_COMPLETE_INT32_TRIANGLE_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, parent_functions=2384, final_functions=2388,
        complete_original2384_preflight=identity(parent_raw),
        complete_builder_derivation=builder_proof,
        complete_binding_derivation=binding.BINDING_DERIVATION,
        complete_native_source_preflight=static,
        complete_original_native_source_preflight=original_static,
        original_parent_source_controls_preserved=True,
        int32_triangle_added_functions=4, changed_parent_functions=1,
        original_function_inverses=3, complete_original_triangle_functions=5,
        existing_raw_store_complete_inverse=True, rejected_triangle_source_controls=8,
        retained_unary_source_controls=7, complete_actual2384_parent_inverse_required=True,
        complete_inputs=inputs, entire_receiving_source_not_yet_composed=True,
        source_only=True, compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        mixed_operation_graphs_qualified=False, Int32_autograd_qualified=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({key:report[key] for key in
        ("status","own_python_source_count","parent_functions","final_functions")},sort_keys=True))


if __name__ == "__main__":
    main()
