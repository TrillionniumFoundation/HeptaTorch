#!/usr/bin/env python3
"""Check complete original60011 source and all ancestor reader/coordinator inverses."""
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
    "tools/current_runtime/nested_options_triangle_ad_v1/compose.py",
    "tools/current_runtime/nested_options_triangle_ad_v1/derive.py",
    "tools/current_runtime/nested_options_triangle_ad_v1/build.py",
    "tests/nested_options_triangle_ad_v1/binding.py",
    "tests/nested_options_triangle_ad_v1/preflight.py",
)
PARENT_PREFLIGHT = "tests/nested_options_int32_unary_v1/preflight.py"
PARENT_PREFLIGHT_SHA = "9b5c873f8b0653a1331135a2a8ce18e7cc17253d200180b3424f7b4e7e30b74b"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "complete imported producer remains unchanged")
    return value


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated Python without site or bytecode")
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
        need(inputs.setdefault(str(path), fact) == fact, "complete repeated source remains stable")
        return raw

    need({p.name for p in (CURRENT / "nested_options_triangle_ad_v1").glob("*.py")} ==
         {"compose.py", "derive.py", "build.py"} and
         {p.name for p in HERE.glob("*.py")} == {"binding.py", "preflight.py"},
         "exact complete five-file native source and artifact admission package")
    for relative in OWN:
        raw = capture(ROOT / relative)
        compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    parent_raw = capture(args.parent_report)
    parent = json.loads(parent_raw)
    need(parent["schema"] == "heptatorch.nested-options-int32-unary.preflight.v1"
         and parent["status"] == "PASS_COMPLETE_UNARY_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"] == 5
         and parent["final_functions"] == 2371 and parent["parent_functions"] == 2366
         and parent["unary_original_function_inverses"] == 5
         and parent["existing_four_byte_helper_inverses"] == 3
         and parent["rejected_unary_source_controls"] == 7
         and parent["original_parent_source_controls_preserved"]
         and parent["entire_receiving_source_not_yet_composed"] and parent["source_only"]
         and parent["compiler_executed"] is parent["native_executed"] is
             parent["actual_Torch_executed"] is parent["runtime_qualified"] is False,
         "complete original2371 source preflight remains a required independent predecessor")
    for path, fact in parent["complete_inputs"].items():
        capture(path, fact)
    capture(ROOT / PARENT_PREFLIGHT, dict(sha256=PARENT_PREFLIGHT_SHA))
    composer = load(CURRENT / "nested_options_triangle_ad_v1/compose.py",
                    "triangle_ad_complete_static_composer")
    for relative, pin in composer.MODULES.items():
        raw = capture(CURRENT / relative, dict(sha256=pin))
        if relative.endswith(".py"):
            compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    native = composer.check_sources()
    need(native["status"] == "PASS_COMPLETE_ORIGINAL_TRIANGLE_AD_SOURCE_CONTROLS"
         and native["frozen_native_functions"] == 5 and native["frozen_dispatchers"] == 4
         and native["literal_graph_hooks"] == 2 and native["frozen_direct_helpers"] == 20
         and native["rejected_source_control_count"] == 8
         and native["original_functions_and_dispatchers_byte_identical"]
         and native["complete_receiving_parent_reconstruction_required"]
         and not native["native_executed"] and not native["actual_Torch_executed"]
         and not native["numerical_qualification_transferred"],
         "all five complete original kernels, four graph wrappers, two literals and eight controls")
    for path, fact in native["inputs"].items():
        capture(path, fact)
    builder = load(CURRENT / "nested_options_triangle_ad_v1/derive.py",
                   "triangle_ad_complete_builder_inverse")
    body, builder_proof = builder.derive()
    need(builder_proof["complete_original_source_inverse"] and len(builder_proof["edits"]) == 9
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["complete_original2371_parent_and_all_original_donors_reconstructed"],
         "entire original2371 builder and every prior source/process/cold predicate retained")
    compile(ast.parse(body, filename="complete-triangle-ad2380-builder"),
            "complete-triangle-ad2380-builder", "exec", dont_inherit=True, optimize=0)
    binding = load(HERE / "binding.py", "triangle_ad_complete_binding_inverse")
    need(binding.BINDING_DERIVATION["complete_original_source_inverse"]
         and len(binding.BINDING_DERIVATION["explicit_edits"]) == 16
         and binding.BINDING_DERIVATION["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and binding.PROFILES == {"nestedtrianglead_2380": {"functions": 2380, "prefix": "hianestedtrianglead"}}
         and composer.FUNCTIONS == 2380 and composer.PARENT_FUNCTIONS == 2371,
         "entire original2371 artifact reader and exactly one explicit2380 profile")
    compile(ast.parse(binding._derived, filename="complete-triangle-ad2380-binding"),
            "complete-triangle-ad2380-binding", "exec", dont_inherit=True, optimize=0)
    # The previous nested binding SHA contains the digits2380. Only enumerated
    # complete profile/call contexts are rewritten; every original pin is intact.
    old_pin = b"7ff62e1fc6a7dcee362fe7ac13c6fb60a699367dd1099eb66c238038e987364a"
    need(binding._original_bytes.count(old_pin) == binding._derived.count(old_pin) == 1,
         "complete original nested binding pin unchanged by explicit count adaptation")
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "every complete preflight input unchanged")
    report = dict(schema="heptatorch.nested-options-triangle-ad.preflight.v1",
        status="PASS_COMPLETE_TRIANGLE_AD_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, final_functions=2380, parent_functions=2371,
        original2371_preflight=identity(parent_raw),
        complete_builder_derivation=builder_proof,
        complete_binding_derivation=binding.BINDING_DERIVATION,
        complete_native_source_preflight=native,
        original_parent_source_controls_preserved=True,
        frozen_native_functions=5, frozen_dispatchers=4, literal_graph_hooks=2,
        frozen_direct_helpers=20, rejected_triangle_ad_source_controls=8,
        whole_original2314_reconstruction_required=True,
        actual_generic_graph_hook_and_nested_dual_conflict_checks_required=True,
        complete_inputs=inputs, entire_receiving_source_not_yet_composed=True,
        source_only=True, compiler_executed=False, native_executed=False,
        actual_Torch_executed=False, original906_numerical_population_executed=False,
        mixed_generic_and_typed_graphs_qualified=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in
        ("status", "own_python_source_count", "frozen_native_functions",
         "frozen_dispatchers", "literal_graph_hooks", "rejected_triangle_ad_source_controls")},
        sort_keys=True))


if __name__ == "__main__":
    main()
