#!/usr/bin/env python3
"""Admit both complete Int32 and F32 source lines and the whole2409 cold-build readers."""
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
    "tools/current_runtime/nested_options_int32_public_ad_v1/compose.py",
    "tools/current_runtime/nested_options_int32_public_ad_v1/derive.py",
    "tools/current_runtime/nested_options_int32_public_ad_v1/build.py",
    "tests/nested_options_int32_public_ad_v1/binding.py",
    "tests/nested_options_int32_public_ad_v1/preflight.py",
)


def need(ok, message):
    if not ok:
        raise ValueError("whole2409 preflight: " + str(message))


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "every complete imported producer remains unchanged")
    return value


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated complete source validation without optimization or bytecode")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-report", type=Path, required=True)
    parser.add_argument("--ad-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        before = path.stat()
        need(path.is_file() and not path.is_symlink() and before.st_nlink == 1,
             "ordinary complete single-link input")
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
        need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
             "every complete input stable throughout reading")
        fact = identity(raw)
        need(expected is None or all(fact[k] == value for k, value in expected.items()),
             "complete fixed input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "all repeated complete observations equal")
        return raw

    need({p.name for p in (CURRENT / "nested_options_int32_public_ad_v1").glob("*.py")} ==
         {"compose.py", "derive.py", "build.py"}
         and {p.name for p in HERE.glob("*.py")} == {"binding.py", "preflight.py"},
         "exact five complete source-construction and artifact-admission Python entries")
    for relative in OWN:
        raw = capture(ROOT / relative)
        compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    parent_raw, donor_raw = capture(args.parent_report), capture(args.ad_report)
    parent, donor = json.loads(parent_raw), json.loads(donor_raw)
    need(parent["schema"] == "heptatorch.nested-options-int32-expand.preflight.v1"
         and parent["status"] == "PASS_COMPLETE_INT32_EXPAND_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"] == 5
         and parent["parent_functions"] == 2400 and parent["final_functions"] == 2405
         and parent["int32_expand_added_functions"] == 5 and parent["changed_parent_functions"] == 1
         and parent["original_function_inverses"] == 5 and parent["complete_original_expand_functions"] == 10
         and parent["complete_root_public_release_policies"] == 13
         and parent["rejected_expand_source_controls"] == 14
         and parent["retained_reduction_source_controls"] == 12
         and parent["retained_binary_source_controls"] == parent["retained_unary_source_controls"] == 7
         and parent["retained_triangle_source_controls"] == 8
         and parent["original_parent_source_controls_preserved"]
         and parent["complete_actual2400_parent_and_all_ancestor_inverses_required"]
         and parent["source_and_target_int32_dispatch_required"]
         and parent["true_root_retained_view_required"]
         and parent["original_storage_version_root_and_release_policies_unchanged"],
         "whole original2405 preflight retains every Int32, AD, reduction and root policy")
    need(donor["schema"] == "heptatorch.f32-public-autograd-v2.preflight.v1"
         and donor["status"] == "PASS_COMPLETE_F32_PUBLIC_AD_V2_SOURCE_AST_AND_INVERSES"
         and donor["own_python_source_count"] == 5
         and donor["parent_functions"] == 2384 and donor["final_functions"] == 2388
         and donor["added_functions"] == 4 and donor["changed_parent_functions"] == 1
         and donor["unchanged_parent_functions"] == 2383
         and donor["rejected_source_control_count"] == 12
         and donor["original_parent_source_controls_preserved"]
         and donor["complete_actual_parent_source_inverse_required"]
         and donor["explicit_version2_only"] and donor["version1_bodies_unchanged"]
         and donor["same_generic57_F32_engine"]
         and not donor["Half_typed_VJP_triangle_traversal_extended"],
         "whole original F32 public ADv2 preflight with its explicit interface and every ancestor")
    for proof in (parent, donor):
        need(proof["entire_receiving_source_not_yet_composed"] and proof["source_only"]
             and not any(proof[k] for k in (
                 "compiler_executed", "native_executed", "actual_Torch_executed",
                 "mixed_operation_graphs_qualified", "Int32_autograd_qualified",
                 "runtime_qualified", "full_pytorch_rewrite_complete")),
             "both original reports retain their actual source-only scope")
        for path, fact in proof["complete_inputs"].items():
            capture(path, fact)
    capture(ROOT / "tests/nested_options_int32_expand_v1/preflight.py",
            dict(sha256="9f84aeb5117595a2494c6c4e2f2d987b256b1002ad6d1aa1905cefb6f2db9fbb"))
    capture(ROOT / "tests/f32_public_autograd_v2/preflight.py",
            dict(sha256="2d6e35d01d5c7ee460f9cd157eb208a5d7dbf9789cf165d98eb13365f4220b55"))
    composer = load(CURRENT / "nested_options_int32_public_ad_v1/compose.py",
                    "publicad2409_complete_source_preflight")
    for relative, pin in composer.MODULES.items():
        raw = capture(CURRENT / relative, dict(sha256=pin))
        if relative.endswith(".py"):
            compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    static = composer.check_sources()
    need(static["schema"] == "heptatorch.nested-options-int32-public-ad.source-controls.v1"
         and static["status"] == "PASS_COMPLETE_INT32_AND_F32_PUBLIC_AD_SOURCE_CONTROLS"
         and static["functions"] == 2409 and static["parent_functions"] == 2405
         and static["donor_functions"] == 2388 and static["common_functions"] == 2384
         and static["original_F32_source_controls"] == 12
         and static["original_Int32_retained_view_source_controls"] == 14
         and canonical(static["complete_F32_source_controls"]) ==
             canonical(donor["complete_native_source_preflight"])
         and canonical(static["complete_Int32_retained_view_source_controls"]) ==
             canonical(parent["complete_native_source_preflight"])
         and static["original_F32_native_fragments_unchanged"]
         and static["original_Int32_native_fragments_unchanged"]
         and static["full_both_parent_reconstruction_required"]
         and static["source_only"] and not static["native_executed"]
         and not static["actual_Torch_executed"] and not static["runtime_qualified"],
         "all original Int32 view and F32 gateway controls fully reexecute")
    for path, fact in static["inputs"].items():
        capture(path, fact)
    builder = load(CURRENT / "nested_options_int32_public_ad_v1/derive.py",
                   "publicad2409_complete_builder_inverse")
    body, builder_proof = builder.derive()
    need(builder_proof["complete_original_source_inverse"]
         and len(builder_proof["edits"]) == 9
         and canonical(builder_proof["previous_builder_derivation"]) ==
             canonical(parent["complete_builder_derivation"])
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["complete_original2405_and_all_ancestor_stages_preserved"]
         and builder_proof["complete_original_F32_2388_donor_reconstructed"]
         and builder_proof["common2384_source_and_admission_bytes_equal_required"]
         and builder_proof["complete_60016_dispatch_retained_in_new_F32_fallback_required"]
         and not builder_proof["numerical_qualification_transferred"],
         "entire2405 coordinator retained before reconstructing the F32 donor and final union")
    compile(ast.parse(body, filename="whole2409-cold-builder"), "whole2409-cold-builder",
            "exec", dont_inherit=True, optimize=0)
    binding = load(HERE / "binding.py", "publicad2409_complete_cold_reader")
    inverse = binding.BINDING_DERIVATION
    need(inverse["complete_original_source_inverse"] and len(inverse["explicit_edits"]) == 19
         and canonical(binding.INT32_EXPAND_BINDING_DERIVATION) ==
             canonical(parent["complete_binding_derivation"])
         and inverse["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and inverse["complete_original2405_and_all_ancestor_admissions_reexecuted"]
         and inverse["complete_original_F32_2388_source_and_admission_reexecuted"]
         and inverse["common2384_source_and_admission_bytes_equal_required"]
         and inverse["complete_60016_dispatch_retained_in_new_F32_fallback_required"]
         and inverse["complete_JSON_ABI_admission_equal_without_omitting_fields"]
         and not inverse["numerical_qualification_transferred"]
         and binding.PROFILES ==
             {"nestedint32publicad_2409": {"functions": 2409, "prefix": "hianestedint32publicad"}}
         and composer.ARGUMENTS == ("parent", "parent_admission", "ad_parent", "ad_admission")
         and (composer.FUNCTIONS, composer.PARENT_FUNCTIONS, composer.DONOR_FUNCTIONS,
              composer.COMMON_FUNCTIONS) == (2409, 2405, 2388, 2384),
         "whole2409 cold reader binds both complete inputs and preserves every original artifact predicate")
    compile(ast.parse(binding._derived, filename="whole2409-cold-reader"), "whole2409-cold-reader",
            "exec", dont_inherit=True, optimize=0)
    need(canonical(composer.check_sources()) == canonical(static),
         "all complete native source checks remain identical after builder and reader imports")
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "every complete preflight input unchanged")
    report = dict(schema="heptatorch.nested-options-int32-public-ad.preflight.v1",
        status="PASS_COMPLETE_INT32_AND_F32_PUBLIC_AD_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, final_functions=2409, parent_functions=2405,
        donor_functions=2388, common_functions=2384,
        complete_original2405_preflight=identity(parent_raw),
        complete_original_F32_2388_preflight=identity(donor_raw),
        complete_builder_derivation=builder_proof, complete_binding_derivation=inverse,
        complete_native_source_preflight=static,
        original_both_parent_source_controls_preserved=True,
        added_functions=4, changed_parent_functions=1, unchanged_parent_functions=2404,
        donor_context_changed_functions=3, original_Int32_extra_functions=21,
        original_F32_source_controls=12, original_Int32_retained_view_source_controls=14,
        complete_actual_both_parent_and_common_source_inverses_required=True,
        complete_60016_and_all_prior_dispatch_routes_required=True,
        complete_true_Int32_expand_and_mixed_target_source_routes_required=True,
        explicit_version2_only=True, version1_and_Half_BFloat16_bodies_unchanged=True,
        complete_inputs=inputs, entire_receiving_source_not_yet_composed=True,
        source_only=True, compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        mixed_operation_graphs_qualified=False, Int32_autograd_qualified=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in
        ("status", "own_python_source_count", "final_functions", "parent_functions",
         "donor_functions", "common_functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
