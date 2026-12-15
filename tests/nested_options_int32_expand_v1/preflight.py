#!/usr/bin/env python3
"""Retain the full2400 preflight and admit every complete2405 true-view source and reader."""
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
    "tools/current_runtime/nested_options_int32_expand_v1/compose.py",
    "tools/current_runtime/nested_options_int32_expand_v1/derive.py",
    "tools/current_runtime/nested_options_int32_expand_v1/build.py",
    "tests/nested_options_int32_expand_v1/binding.py",
    "tests/nested_options_int32_expand_v1/preflight.py",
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

    need({p.name for p in (CURRENT / "nested_options_int32_expand_v1").glob("*.py")} ==
         {"compose.py","derive.py","build.py"}
         and {p.name for p in HERE.glob("*.py")} == {"binding.py","preflight.py"},
         "exact five full construction and artifact-admission Python entries")
    for relative in OWN:
        raw = capture(ROOT / relative)
        compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    parent_raw = capture(args.parent_report)
    parent = json.loads(parent_raw)
    need(parent["schema"] == "heptatorch.nested-options-int32-triangle-reduction.preflight.v1"
         and parent["status"] == "PASS_COMPLETE_INT32_TRIANGLE_REDUCTION_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"] == 5
         and parent["parent_functions"] == 2388 and parent["final_functions"] == 2400
         and parent["common_functions"] == 2384 and parent["reduction_sibling_functions"] == 2396
         and parent["int32_reduction_kernel_functions"] == 11
         and parent["int32_reduction_added_functions"] == 12
         and parent["changed_parent_functions"] == 1
         and parent["original_function_inverses"] == 8 and parent["authored_complete_helpers"] == 4
         and parent["original_I64_complete_functions"] == 30 and parent["fixed_parent_helpers"] == 33
         and parent["rejected_reduction_source_controls"] == 12
         and parent["retained_binary_source_controls"] == 7
         and parent["retained_unary_source_controls"] == 7
         and parent["retained_triangle_source_controls"] == 8
         and parent["original_parent_source_controls_preserved"]
         and parent["complete_actual2388_parent_and2396_sibling_and2384_common_inverses_required"]
         and parent["complete_actual_receiving_opcode_collision_scan_required"],
         "the whole original2400 preflight preserves every ancestor, source/control and sibling predicate")
    need(parent["entire_receiving_source_not_yet_composed"] and parent["source_only"]
         and not parent["compiler_executed"] and not parent["native_executed"]
         and not parent["actual_Torch_executed"] and not parent["mixed_operation_graphs_qualified"]
         and not parent["Int32_autograd_qualified"] and not parent["runtime_qualified"]
         and not parent["full_pytorch_rewrite_complete"],
         "all original unexecuted numerical qualifications remain explicit")
    for path, fact in parent["complete_inputs"].items():
        capture(path, fact)
    capture(ROOT / "tests/nested_options_int32_triangle_reduction_v1/preflight.py",
            dict(sha256="3f4c3995965bb01599c524237dec3babaf30c04d6113007ca97dd134d94c4861"))

    composer = load(CURRENT / "nested_options_int32_expand_v1/compose.py",
                    "int32_expand_full_source_preflight")
    for relative, pin in composer.MODULES.items():
        raw = capture(CURRENT / relative, dict(sha256=pin))
        if relative.endswith(".py"):
            compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    original_union = load(CURRENT / "nested_options_binary_triangle_ad_v1/compose.py",
                          "int32_expand_original_union_controls")
    original_static = original_union.check_sources()
    need(original_static == parent["complete_original_native_source_preflight"],
         "the complete original binary and triangular graph controls reexecute unchanged")
    reduction = load(CURRENT / "rankn_int32_reduction_v1/patch.py",
                     "int32_expand_original_reduction_controls")
    reduction_static = reduction.check_sources()
    need(reduction_static == parent["complete_native_source_preflight"],
         "all original reduction bodies, thirty I64 functions and source controls reexecute unchanged")
    patch = load(CURRENT / "rankn_int32_expand_v1/patch.py",
                 "int32_expand_full_native_controls")
    static = patch.check_sources()
    need(static["status"] == "PASS_COMPLETE_INT32_EXPAND_SOURCE_INVERSES"
         and static["whole_original_function_inverses"] == 5
         and static["whole_original_expand_functions"] == 10
         and static["complete_root_public_release_policies"] == 13
         and static["rejected_source_control_count"] == 14
         and len(set(static["rejected_source_controls"])) == 14
         and static["prior_triangle_source_control_count"] == 8
         and static["complete_prior_triangle_source"] == parent["complete_original_triangle_source_preflight"]
         and static["complete_prior_triangle_source"]["prior_unary_source_control_count"] == 7
         and static["source_and_target_int32_dispatch"] and static["true_root_retained_view"]
         and static["original_non_int32_source_and_target_tensor_unchanged"]
         and static["original_shape_storage_version_and_root_predicates_unchanged"]
         and static["complete_parent_reconstruction_required"]
         and not static["parent_reconstructed_by_this_patch"]
         and static["source_only"] and not static["native_executed"]
         and not static["actual_Torch_executed"] and not static["runtime_qualified"]
         and not static["full_pytorch_rewrite_complete"],
         "complete native225 copies, both dtype directions and all unchanged root/Owner/release policies")
    momentum = static["complete_existing_momentum_base_gateway"]
    need(momentum["current_name"] == "rankn_views_base_private"
         and momentum["current"] == dict(bytes=1364,
             sha256="cda74561542e2c82b91adedee3d3ba8af6b5834efa9020daf41210b5d5071511")
         and momentum["alias_name"] == "tmv_previous_views_base_private"
         and momentum["alias"] == dict(bytes=3124,
             sha256="d33eb1ec207fda405e9e646333c576571a6f6a09625b0cd5d80fc5233a0a3f4c")
         and momentum["original_gateway_alias_source_identical"]
         and momentum["current_dual_momentum_wrapper_unchanged"]
         and momentum["session_family_guard_removed_by_existing_dual_composer"],
         "entire current dual momentum gateway and complete retained original root alias")
    for receipt in (original_static, reduction_static, static):
        for path, fact in receipt["inputs"].items():
            capture(path, fact)

    builder = load(CURRENT / "nested_options_int32_expand_v1/derive.py",
                   "int32_expand_complete_builder_source_inverse")
    builder_body, builder_proof = builder.derive()
    need(builder_proof["complete_original_source_inverse"]
         and len(builder_proof["edits"]) == 9
         and builder_proof["previous_builder_derivation"] == parent["complete_builder_derivation"]
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["complete_original2400_and_all_original_ancestors_reconstructed"]
         and builder_proof["complete_true225_and_unchanged_root_Storage_Version_release_required"]
         and builder_proof["both_expand_as_mixed_dtype_directions_required"]
         and not builder_proof["numerical_qualification_transferred"],
         "every full original source/build stage remains in the complete2405 coordinator")
    compile(ast.parse(builder_body, filename="whole2405-cold-builder"),
            "whole2405-cold-builder", "exec", dont_inherit=True, optimize=0)
    binding = load(HERE / "binding.py", "int32_expand_complete_cold_pair_reader")
    need(binding.BINDING_DERIVATION["complete_original_source_inverse"]
         and len(binding.BINDING_DERIVATION["explicit_edits"]) == 17
         and binding.INT32_TRIANGLE_REDUCTION_BINDING_DERIVATION == parent["complete_binding_derivation"]
         and binding.BINDING_DERIVATION[
             "all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and binding.BINDING_DERIVATION[
             "complete_original2400_and_all_original_ancestor_admissions_reexecuted"]
         and binding.BINDING_DERIVATION["complete_true225_and_unchanged_root_Storage_Version_release_required"]
         and binding.BINDING_DERIVATION["both_expand_as_mixed_dtype_directions_required"]
         and not binding.BINDING_DERIVATION["numerical_qualification_transferred"]
         and binding.PROFILES ==
             {"nestedint32expand_2405":{"functions":2405,"prefix":"hianestedint32expand"}}
         and composer.FUNCTIONS == 2405 and composer.PARENT_FUNCTIONS == 2400
         and composer.ARGUMENTS == ("parent","parent_admission"),
         "whole2405 artifact reader retains the full2400 builder, ancestry and two cold populations")
    compile(ast.parse(binding._derived, filename="whole2405-cold-reader"),
            "whole2405-cold-reader", "exec", dont_inherit=True, optimize=0)
    need(patch.check_sources() == static and original_union.check_sources() == original_static
         and reduction.check_sources() == reduction_static,
         "every full old/new source and altered-source control remains unchanged after imports")
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "all complete preflight inputs unchanged")
    report = dict(schema="heptatorch.nested-options-int32-expand.preflight.v1",
        status="PASS_COMPLETE_INT32_EXPAND_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, parent_functions=2400, final_functions=2405,
        complete_original2400_preflight=identity(parent_raw),
        complete_builder_derivation=builder_proof,
        complete_binding_derivation=binding.BINDING_DERIVATION,
        complete_native_source_preflight=static,
        complete_original_reduction_source_preflight=reduction_static,
        complete_original_union_source_preflight=original_static,
        original_parent_source_controls_preserved=True,
        int32_expand_added_functions=5, changed_parent_functions=1,
        original_function_inverses=5, complete_original_expand_functions=10,
        complete_root_public_release_policies=13, rejected_expand_source_controls=14,
        retained_reduction_source_controls=12, retained_binary_source_controls=7,
        retained_unary_source_controls=7, retained_triangle_source_controls=8,
        complete_actual2400_parent_and_all_ancestor_inverses_required=True,
        source_and_target_int32_dispatch_required=True, true_root_retained_view_required=True,
        original_storage_version_root_and_release_policies_unchanged=True,
        complete_inputs=inputs, entire_receiving_source_not_yet_composed=True,
        source_only=True, compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        mixed_operation_graphs_qualified=False, Int32_autograd_qualified=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key:report[key] for key in
        ("status","own_python_source_count","parent_functions","final_functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
