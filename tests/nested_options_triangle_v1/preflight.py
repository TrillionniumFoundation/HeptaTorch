#!/usr/bin/env python3
"""Check complete triangle builders and frozen HIA bodies before expensive reconstruction."""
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
    "tools/current_runtime/nested_options_triangle_v1/compose.py",
    "tools/current_runtime/nested_options_triangle_v1/derive.py",
    "tools/current_runtime/nested_options_triangle_v1/build.py",
    "tests/nested_options_triangle_v1/binding.py",
    "tests/nested_options_triangle_v1/preflight.py",
)
PARENT_PREFLIGHT = "tests/nested_options_int32_v1/preflight.py"
PARENT_PREFLIGHT_SHA = "01379c4295ccf2c684d6955a363be46d28faaca2bcd43bba897470969813f8d8"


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


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use unoptimized Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    records = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or all(fact[key] == expected[key] for key in expected), "whole input pin")
        need(records.setdefault(str(path), fact) == fact, "whole stable static producer")
        return raw

    need({p.name for p in (CURRENT / "nested_options_triangle_v1").glob("*.py")} ==
         {"compose.py", "derive.py", "build.py"}
         and {p.name for p in HERE.glob("*.py")} == {"binding.py", "preflight.py"},
         "exact complete five-file source/build/admission package")
    for relative in OWN:
        raw = capture(ROOT / relative)
        compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    parent_raw = capture(args.parent_report)
    parent = json.loads(parent_raw)
    need(parent["schema"] == "heptatorch.nested-options-int32.preflight.v1"
         and parent["status"] == "PASS_COMPLETE_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"] == 5
         and parent["explicit_python_source_count"] == 24
         and parent["original_receiving_python_source_count"] == 68
         and parent["literal_hook_negative_controls"] == 3
         and parent["complete_prior2357_dataflow_layer_required"] is True
         and parent["native_fill_changed_functions"] == 1
         and parent["native_fill_private_functions"] == 3
         and parent["source_only"] is True
         and parent["compiler_executed"] is parent["native_executed"] is
             parent["actual_Torch_executed"] is parent["runtime_qualified"] is False,
         "complete actually executed original2360 preflight remains a required independent predecessor")
    for path, fact in parent["complete_inputs"].items():
        capture(path, fact)
    capture(ROOT / PARENT_PREFLIGHT, dict(sha256=PARENT_PREFLIGHT_SHA))
    composer = load(CURRENT / "nested_options_triangle_v1/compose.py", "triangle_static_complete_composer")
    for relative, pin in composer.MODULES.items():
        raw = capture(CURRENT / relative, dict(sha256=pin))
        if relative.endswith(".py"):
            compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "triangle_static_complete_hia_reader")
    frozen = load(CURRENT / "rankn_triangle_v1/compose.py", "triangle_static_original_checker")
    kernels = capture(CURRENT / "rankn_triangle_v1/kernels.hepta")
    added = primitives.functions(kernels)
    need(tuple(added) == composer.NAMES == frozen.NAMES
         and b"".join(added.values()) == kernels
         and composer.FALLBACK == frozen.FALLBACK and composer.OPCODE == frozen.OPCODE == 60010,
         "all five complete original native bodies and exact router names")
    for name, body in {**added, "command": frozen.DISPATCH}.items():
        frozen.check_function(name, body)
    direct = {callee for body in added.values() for callee in primitives.direct(body)} - set(added)
    need(direct == composer.DIRECT_HELPERS and len(direct) == 21,
         "entire native direct helper inventory")
    need(set(primitives.direct(frozen.DISPATCH)) ==
         {"getr", "rankn_triangle60010_command", composer.FALLBACK},
         "only the exact new entry or complete inherited dispatcher is called")
    before = b"fn command("
    after = ("fn " + composer.FALLBACK + "(").encode()
    alias = primitives.once(frozen.DISPATCH, before, after)
    need(primitives.once(alias, after, before) == frozen.DISPATCH,
         "complete declaration-only dispatcher alias inverse")
    rejected = []
    malformed = (
        ("missing-complete-function", kernels[:-4]),
        ("duplicate-complete-function", kernels + added[composer.NAMES[0]]),
        ("unparsed-source-suffix", kernels + b"# hidden source\n"),
    )
    for label, body in malformed:
        try:
            primitives.functions(body)
        except ValueError:
            rejected.append(label)
        else:
            raise AssertionError("invalid complete HIA source accepted: " + label)
    mask = added[composer.NAMES[0]]
    duplicate_ssa = primitives.once(mask, b"  one:u64 = const()", b"  rows:u64 = const()")
    tensor = added["rankn_triangle60010_tensor"]
    bad_arity = primitives.once(tensor, b" shape_error(s)\n", b" shape_error(s,source)\n")
    for label, name, body in (("duplicate-SSA", composer.NAMES[0], duplicate_ssa),
                              ("wrong-block-arity", "rankn_triangle60010_tensor", bad_arity)):
        try:
            frozen.check_function(name, body)
        except ValueError:
            rejected.append(label)
        else:
            raise AssertionError("invalid full native function accepted: " + label)
    try:
        need(identity(kernels + b"\n")["sha256"] == composer.MODULES["rankn_triangle_v1/kernels.hepta"],
             "whole frozen implementation pin")
    except AssertionError:
        rejected.append("changed-complete-donor")
    else:
        raise AssertionError("changed complete original donor accepted")
    need(len(rejected) == 6, "all six actual whole-source/SSA/arity controls reject")
    builder = load(CURRENT / "nested_options_triangle_v1/derive.py", "triangle_complete_builder_inverse")
    body, builder_proof = builder.derive()
    need(builder_proof["complete_original_source_inverse"] and len(builder_proof["edits"]) == 9
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"],
         "entire original2360 builder recovered with all predicates retained")
    compile(ast.parse(body, filename="triangle-complete2366-builder"),
            "triangle-complete2366-builder", "exec", dont_inherit=True, optimize=0)
    binding = load(HERE / "binding.py", "triangle_complete_binding_inverse")
    need(binding.BINDING_DERIVATION["complete_original_source_inverse"]
         and len(binding.BINDING_DERIVATION["explicit_edits"]) == 13
         and binding.BINDING_DERIVATION[
             "all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"],
         "entire complete original2360 artifact/source reader inverse")
    compile(ast.parse(binding._derived, filename="triangle-complete2366-binding"),
            "triangle-complete2366-binding", "exec", dont_inherit=True, optimize=0)
    need(binding.PROFILES == {"nestedtriangle_2366": {"functions": 2366, "prefix": "hianestedtriangle"}}
         and composer.FUNCTIONS == 2366 and composer.PARENT_FUNCTIONS == 2360,
         "one exact final2366 profile and explicit complete2360 receiving population")
    for path, fact in records.items():
        need(identity(Path(path).read_bytes()) == fact, "complete static inputs unchanged")
    report = dict(schema="heptatorch.nested-options-triangle.preflight.v1",
        status="PASS_COMPLETE_TRIANGLE_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, original2360_preflight=identity(parent_raw),
        original2360_explicit_python_source_count=24, complete_inputs=records,
        complete_builder_derivation=builder_proof,
        complete_binding_derivation=binding.BINDING_DERIVATION,
        frozen_native_functions=5, frozen_direct_helpers=21,
        rejected_source_controls=rejected, rejected_source_control_count=6,
        final_functions=2366, parent_functions=2360,
        entire_receiving_source_not_yet_composed=True,
        source_only=True, compiler_executed=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({name: report[name] for name in
        ("status", "own_python_source_count", "frozen_native_functions", "rejected_source_control_count")},
        sort_keys=True))


if __name__ == "__main__":
    main()
