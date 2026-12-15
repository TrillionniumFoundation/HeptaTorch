#!/usr/bin/env python3
"""Admit complete2384 source preflight and every explicit F32 public AD v2 source inverse."""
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
    "tools/current_runtime/f32_public_autograd_v2/compose.py",
    "tools/current_runtime/f32_public_autograd_v2/derive.py",
    "tools/current_runtime/f32_public_autograd_v2/build.py",
    "tests/f32_public_autograd_v2/binding.py",
    "tests/f32_public_autograd_v2/preflight.py",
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
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "whole fixed source input " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "every repeated complete input unchanged")
        return raw

    need({p.name for p in (CURRENT / "f32_public_autograd_v2").glob("*.py")} ==
         {"compose.py", "derive.py", "build.py"}
         and {p.name for p in HERE.glob("*.py")} == {"binding.py", "preflight.py"},
         "exact five complete source-construction and artifact-admission Python entries")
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
         and parent["total_added_functions"] == 13 and parent["changed_common_functions"] == 7
         and parent["unchanged_common_functions"] == 2364
         and parent["rejected_binary_source_controls"] == 7
         and parent["retained_unary_source_controls"] == 7
         and parent["rejected_triangle_AD_source_controls"] == 8
         and parent["original_both_parent_source_controls_preserved"]
         and parent["complete_actual_both_sibling_and_common_inverses_required"],
         "entire original2384 source preflight with every complete binary/unary/triangle control")
    need(parent["entire_receiving_source_not_yet_composed"] and parent["source_only"]
         and not parent["compiler_executed"] and not parent["native_executed"]
         and not parent["actual_Torch_executed"] and not parent["runtime_qualified"]
         and not parent["full_pytorch_rewrite_complete"],
         "complete original preflight retains its actual source-only scope")
    for path, fact in parent["complete_inputs"].items():
        capture(path, fact)
    composer = load(CURRENT / "f32_public_autograd_v2/compose.py", "f32_ad_v2_complete_source_preflight")
    for relative, pin in composer.MODULES.items():
        raw = capture(CURRENT / relative, dict(sha256=pin))
        if relative.endswith(".py"):
            compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    static = composer.check_sources()
    need(static["status"] == "PASS_COMPLETE_F32_PUBLIC_AD_V2_SOURCE_CONTROLS"
         and static["complete_parent_source_controls"] == parent["complete_native_source_preflight"]
         and static["functions"] == 2388 and static["parent_functions"] == 2384
         and static["native_gateway_functions"] == 2 and static["complete_dispatchers"] == 1
         and static["whole_emitter_inverses"] == 1 and static["rejected_source_control_count"] == 12
         and static["explicit_version2_only"]
         and static["original_version1_numeric_and_refusal_bodies_unchanged"]
         and static["same_F32_generic_native_engine"] and not static["half_typed_VJP_extended"]
         and not static["native_executed"] and not static["actual_Torch_executed"]
         and not static["mixed_operation_graphs_qualified"] and not static["runtime_qualified"],
         "whole explicit new interface source and all twelve corruption controls")
    for path, fact in static["inputs"].items():
        capture(path, fact)
    builder = load(CURRENT / "f32_public_autograd_v2/derive.py", "f32_ad_v2_complete_builder_inverse")
    builder_body, builder_proof = builder.derive()
    need(builder_proof["complete_original_source_inverse"] and len(builder_proof["edits"]) == 9
         and builder_proof["previous_builder_derivation"] == parent["complete_builder_derivation"]
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["full2384_source_and_admission_reexecuted_before_extension"]
         and builder_proof["explicit_version2_only"]
         and builder_proof["original_version1_numerical_and_refusal_bodies_unchanged"]
         and not builder_proof["Half_typed_VJP_triangle_traversal_extended"]
         and not builder_proof["numerical_qualification_transferred"],
         "entire complete2384 coordinator and source path retained before the explicit v2 extension")
    compile(ast.parse(builder_body, filename="whole2388-F32-public-AD-v2-cold-builder"),
            "whole2388-F32-public-AD-v2-cold-builder", "exec", dont_inherit=True, optimize=0)
    binding = load(HERE / "binding.py", "f32_ad_v2_complete_cold_pair_reader")
    need(binding.BINDING_DERIVATION["complete_original_source_inverse"]
         and len(binding.BINDING_DERIVATION["explicit_edits"]) == 18
         and binding.BINARY_TRIANGLE_AD_BINDING_DERIVATION == parent["complete_binding_derivation"]
         and binding.BINDING_DERIVATION["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and binding.BINDING_DERIVATION["full2384_source_and_admission_reexecuted_before_extension"]
         and binding.BINDING_DERIVATION["explicit_version2_only"]
         and binding.BINDING_DERIVATION["original_version1_numerical_and_refusal_bodies_unchanged"]
         and not binding.BINDING_DERIVATION["Half_typed_VJP_triangle_traversal_extended"]
         and not binding.BINDING_DERIVATION["numerical_qualification_transferred"]
         and binding.PROFILES == {"f32publicad_2388": {"functions": 2388, "prefix": "hianestedf32publicad"}}
         and composer.FUNCTIONS == 2388 and composer.PARENT_FUNCTIONS == 2384
         and composer.ARGUMENTS == ("parent", "parent_admission"),
         "full source/cold artifact binding with every original2384 admission predicate")
    compile(ast.parse(binding._derived, filename="whole2388-F32-public-AD-v2-cold-reader"),
            "whole2388-F32-public-AD-v2-cold-reader", "exec", dont_inherit=True, optimize=0)
    old_pin = b"7ff62e1fc6a7dcee362fe7ac13c6fb60a699367dd1099eb66c238038e987364a"
    need(binding._original_bytes.count(old_pin) == binding._derived.count(old_pin) == 1,
         "all original hash bytes retained despite embedded profile digits")
    need(composer.check_sources() == static, "every whole source and corruption control unchanged after imports")
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "all complete preflight input bytes unchanged")
    report = dict(schema="heptatorch.f32-public-autograd-v2.preflight.v1",
        status="PASS_COMPLETE_F32_PUBLIC_AD_V2_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, final_functions=2388, parent_functions=2384,
        complete_parent2384_preflight=identity(parent_raw),
        complete_builder_derivation=builder_proof, complete_binding_derivation=binding.BINDING_DERIVATION,
        complete_native_source_preflight=static, original_parent_source_controls_preserved=True,
        added_functions=4, changed_parent_functions=1, unchanged_parent_functions=2383,
        rejected_source_control_count=12, complete_actual_parent_source_inverse_required=True,
        explicit_version2_only=True, version1_bodies_unchanged=True,
        same_generic57_F32_engine=True, Half_typed_VJP_triangle_traversal_extended=False,
        complete_inputs=inputs, entire_receiving_source_not_yet_composed=True,
        source_only=True, compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        mixed_operation_graphs_qualified=False, Int32_autograd_qualified=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in
        ("status", "own_python_source_count", "final_functions", "added_functions",
         "changed_parent_functions", "rejected_source_control_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
