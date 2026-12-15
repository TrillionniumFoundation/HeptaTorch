#!/usr/bin/env python3
"""Admit both complete sibling preflights and the full2384 source, builder and artifact-reader inverses."""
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
    "tools/current_runtime/nested_options_binary_triangle_ad_v1/compose.py",
    "tools/current_runtime/nested_options_binary_triangle_ad_v1/derive.py",
    "tools/current_runtime/nested_options_binary_triangle_ad_v1/build.py",
    "tests/nested_options_binary_triangle_ad_v1/binding.py",
    "tests/nested_options_binary_triangle_ad_v1/preflight.py",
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
    parser.add_argument("--binary-report", type=Path, required=True)
    parser.add_argument("--ad-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "whole fixed source input " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "every repeated complete input unchanged")
        return raw

    need({p.name for p in (CURRENT / "nested_options_binary_triangle_ad_v1").glob("*.py")} ==
         {"compose.py", "derive.py", "build.py"}
         and {p.name for p in HERE.glob("*.py")} == {"binding.py", "preflight.py"},
         "exact five complete source-construction and artifact-admission Python entries")
    for relative in OWN:
        raw = capture(ROOT / relative)
        compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    binary_raw, ad_raw = capture(args.binary_report), capture(args.ad_report)
    binary, ad = json.loads(binary_raw), json.loads(ad_raw)
    need(binary["schema"] == "heptatorch.nested-options-int32-binary.preflight.v1"
         and binary["status"] == "PASS_COMPLETE_BINARY_SOURCE_AST_AND_INVERSES"
         and binary["own_python_source_count"] == 5 and binary["final_functions"] == 2375
         and binary["parent_functions"] == 2371 and binary["binary_original_function_inverses"] == 4
         and binary["existing_four_byte_helper_inverses"] == 3
         and binary["rejected_binary_source_controls"] == 7 and binary["retained_unary_source_controls"] == 7,
         "complete unchanged2375 source preflight and every original binary/unary control")
    need(ad["schema"] == "heptatorch.nested-options-triangle-ad.preflight.v1"
         and ad["status"] == "PASS_COMPLETE_TRIANGLE_AD_SOURCE_AST_AND_INVERSES"
         and ad["own_python_source_count"] == 5 and ad["final_functions"] == 2380
         and ad["parent_functions"] == 2371 and ad["frozen_native_functions"] == 5
         and ad["frozen_dispatchers"] == 4 and ad["literal_graph_hooks"] == 2
         and ad["frozen_direct_helpers"] == 20 and ad["rejected_triangle_ad_source_controls"] == 8
         and ad["whole_original2314_reconstruction_required"]
         and ad["actual_generic_graph_hook_and_nested_dual_conflict_checks_required"],
         "complete unchanged2380 source preflight and every original triangular graph source control")
    need(binary["original2371_preflight"] == ad["original2371_preflight"],
         "both independent source preflights retain the exact same full2371 preflight")
    for proof in (binary, ad):
        need(proof["original_parent_source_controls_preserved"]
             and proof["entire_receiving_source_not_yet_composed"] and proof["source_only"]
             and not proof["compiler_executed"] and not proof["native_executed"]
             and not proof["actual_Torch_executed"] and not proof["runtime_qualified"]
             and not proof["full_pytorch_rewrite_complete"],
             "both parent preflights preserve complete source-only qualification boundaries")
        for path, fact in proof["complete_inputs"].items():
            capture(path, fact)
    composer = load(CURRENT / "nested_options_binary_triangle_ad_v1/compose.py",
                    "union2384_complete_source_preflight")
    for relative, pin in composer.MODULES.items():
        raw = capture(CURRENT / relative, dict(sha256=pin))
        if relative.endswith(".py"):
            compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    static = composer.check_sources()
    need(static["status"] == "PASS_COMPLETE_BINARY_AND_TRIANGLE_AD_SOURCE_CONTROLS"
         and static["binary_static"] == binary["complete_native_source_preflight"]
         and static["triangle_ad_static"] == ad["complete_native_source_preflight"]
         and static["binary_added_functions"] == 4 and static["triangle_ad_added_functions"] == 9
         and static["total_added_functions"] == 13 and static["total_changed_common_functions"] == 7
         and static["declared_function_names_disjoint"]
         and static["original_binary_parent_admission_unchanged"]
         and static["original_triangle_AD_parent_admission_unchanged"]
         and static["complete_actual_parent_reconstruction_required"]
         and not static["native_executed"] and not static["actual_Torch_executed"],
         "both complete independently repeated original source checks and disjoint declared changes")
    for path, fact in static["inputs"].items():
        capture(path, fact)
    builder = load(CURRENT / "nested_options_binary_triangle_ad_v1/derive.py",
                   "union2384_complete_builder_source_inverse")
    builder_body, builder_proof = builder.derive()
    need(builder_proof["complete_original_source_inverse"]
         and len(builder_proof["edits"]) == 9
         and builder_proof["previous_builder_derivation"] == ad["complete_builder_derivation"]
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["complete_both_sibling_sources_and_all_original_ancestors_reconstructed"]
         and builder_proof["independent_common2371_binary2375_and_triangleAD2380_inverses_required"],
         "entire complete2380 coordinator retained with both sibling source executions and one final union")
    compile(ast.parse(builder_body, filename="whole2384-cold-builder"),
            "whole2384-cold-builder", "exec", dont_inherit=True, optimize=0)
    binding = load(HERE / "binding.py", "union2384_complete_cold_pair_reader")
    need(binding.BINDING_DERIVATION["complete_original_source_inverse"]
         and len(binding.BINDING_DERIVATION["explicit_edits"]) == 18
         and binding.TRIANGLE_AD_BINDING_DERIVATION == ad["complete_binding_derivation"]
         and binding.BINDING_DERIVATION["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and binding.BINDING_DERIVATION["complete_both_sibling_and_common_source_admissions_reexecuted"]
         and binding.PROFILES ==
             {"nestedbinarytrianglead_2384": {"functions": 2384, "prefix": "hianestedbinarytrianglead"}}
         and composer.FUNCTIONS == 2384 and composer.COMMON_FUNCTIONS == 2371
         and composer.ARGUMENTS == ("binary_parent", "binary_admission", "ad_parent", "ad_admission"),
         "one complete2384 artifact-reader profile with both full sibling admissions")
    compile(ast.parse(binding._derived, filename="whole2384-cold-reader"),
            "whole2384-cold-reader", "exec", dont_inherit=True, optimize=0)
    old_pin = b"7ff62e1fc6a7dcee362fe7ac13c6fb60a699367dd1099eb66c238038e987364a"
    need(binding._original_bytes.count(old_pin) == binding._derived.count(old_pin) == 1,
         "all original hash bytes retained despite embedded2380 digits")
    need(composer.check_sources() == static,
         "every complete binary/unary/graph source and control unchanged after all imports")
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "all complete preflight input bytes unchanged")
    report = dict(schema="heptatorch.nested-options-binary-triangle-ad.preflight.v1",
        status="PASS_COMPLETE_BINARY_TRIANGLE_AD_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, final_functions=2384, common_functions=2371,
        binary_parent_functions=2375, ad_parent_functions=2380,
        complete_binary2375_preflight=identity(binary_raw),
        complete_triangleAD2380_preflight=identity(ad_raw),
        identical_common2371_preflight=binary["original2371_preflight"],
        complete_builder_derivation=builder_proof,
        complete_binding_derivation=binding.BINDING_DERIVATION,
        complete_native_source_preflight=static,
        original_both_parent_source_controls_preserved=True,
        binary_added_functions=4, triangle_AD_added_functions=9, total_added_functions=13,
        changed_common_functions=7, unchanged_common_functions=2364,
        rejected_binary_source_controls=7, retained_unary_source_controls=7,
        rejected_triangle_AD_source_controls=8,
        complete_actual_both_sibling_and_common_inverses_required=True,
        complete_inputs=inputs, entire_receiving_source_not_yet_composed=True,
        source_only=True, compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        mixed_operation_graphs_qualified=False, Int32_autograd_qualified=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in
        ("status", "own_python_source_count", "final_functions",
         "total_added_functions", "changed_common_functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
