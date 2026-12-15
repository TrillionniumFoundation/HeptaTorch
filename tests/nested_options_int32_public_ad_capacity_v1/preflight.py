#!/usr/bin/env python3
"""Retain every complete2409 source preflight and the exact original capacity refusal controls."""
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
DIRECTORY = CURRENT / "nested_options_int32_public_ad_capacity_v1"
OWN = (
    "tools/current_runtime/nested_options_int32_public_ad_capacity_v1/compose.py",
    "tools/current_runtime/nested_options_int32_public_ad_capacity_v1/derive.py",
    "tools/current_runtime/nested_options_int32_public_ad_capacity_v1/build.py",
    "tests/nested_options_int32_public_ad_capacity_v1/binding.py",
    "tests/nested_options_int32_public_ad_capacity_v1/preflight.py",
)
PARENT_PREFLIGHT = ROOT / "tests/nested_options_int32_public_ad_v1/preflight.py"
PARENT_PREFLIGHT_SHA = "34e2fafb452e116dfec0d72224e3ef4ffbbe0c73480d23b0cd7bdf1e4a9fb59a"
ORIGINAL_CAPACITY_PREFLIGHT = ROOT / "tests/nested_options_triangle_capacity_v1/preflight.py"
ORIGINAL_CAPACITY_PREFLIGHT_SHA = "1392c35d76247fac85897d2638f9a8b970aabaa1a07614a7a29061ccb1343991"


def need(ok, reason):
    if not ok:
        raise ValueError("complete2409 capacity preflight: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "whole imported producer remains unchanged")
    return value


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
        before = path.stat()
        need(path.is_file() and not path.is_symlink() and before.st_nlink == 1,
             "ordinary complete single-link input")
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
        need(len(raw) == before.st_size and
             all(getattr(before, name) == getattr(after, name) for name in fields),
             "entire input unchanged throughout reading")
        fact = identity(raw)
        need(expected is None or all(fact[name] == value for name, value in expected.items()),
             "whole fixed input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "every repeated complete input equal")
        return raw

    need({p.name for p in DIRECTORY.glob("*.py")} == {"compose.py", "derive.py", "build.py"}
         and {p.name for p in HERE.glob("*.py")} == {"binding.py", "preflight.py"},
         "exact five whole source-construction and artifact-admission Python files")
    for relative in OWN:
        raw = capture(ROOT / relative)
        compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    parent_raw = capture(args.parent_report)
    parent = json.loads(parent_raw)
    need(parent["schema"] == "heptatorch.nested-options-int32-public-ad.preflight.v1"
         and parent["status"] == "PASS_COMPLETE_INT32_AND_F32_PUBLIC_AD_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"] == 5
         and parent["final_functions"] == 2409 and parent["parent_functions"] == 2405
         and parent["donor_functions"] == 2388 and parent["common_functions"] == 2384
         and parent["added_functions"] == 4 and parent["changed_parent_functions"] == 1
         and parent["unchanged_parent_functions"] == 2404
         and parent["donor_context_changed_functions"] == 3
         and parent["original_Int32_extra_functions"] == 21
         and parent["original_F32_source_controls"] == 12
         and parent["original_Int32_retained_view_source_controls"] == 14
         and parent["original_both_parent_source_controls_preserved"]
         and parent["complete_actual_both_parent_and_common_source_inverses_required"]
         and parent["complete_60016_and_all_prior_dispatch_routes_required"]
         and parent["complete_true_Int32_expand_and_mixed_target_source_routes_required"]
         and parent["explicit_version2_only"] and parent["version1_and_Half_BFloat16_bodies_unchanged"],
         "the complete original2409 preflight and every original sibling, root and dispatch condition")
    need(parent["entire_receiving_source_not_yet_composed"] and parent["source_only"]
         and not any(parent[name] for name in (
             "compiler_executed", "native_executed", "actual_Torch_executed",
             "mixed_operation_graphs_qualified", "Int32_autograd_qualified",
             "runtime_qualified", "full_pytorch_rewrite_complete")),
         "every original parent scope remains source-only before complete construction")
    for path, fact in parent["complete_inputs"].items():
        capture(path, fact)
    capture(PARENT_PREFLIGHT, dict(sha256=PARENT_PREFLIGHT_SHA))
    original_preflight = capture(ORIGINAL_CAPACITY_PREFLIGHT,
                                 dict(sha256=ORIGINAL_CAPACITY_PREFLIGHT_SHA))
    marker = b"    fixture = composer.HEADER + b"
    terminator = b"    builder = load(DIRECTORY"
    need(original_preflight.count(marker) == 1 and original_preflight.count(terminator) == 1,
         "the complete original six-control source interval")
    start = original_preflight.index(marker)
    finish = original_preflight.index(terminator, start)
    original_controls = original_preflight[start:finish]
    need(capture(HERE / "preflight.py").count(original_controls) == 1,
         "every byte of all original six capacity refusals is present unchanged")

    composer = load(DIRECTORY / "compose.py", "capacity2409_complete_source_preflight")
    for relative, pin in composer.MODULES.items():
        raw = capture(CURRENT / relative, dict(sha256=pin))
        if relative.endswith(".py"):
            compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    static = composer.check_sources()
    need(static["status"] == "PASS_COMPLETE2409_CAPACITY_SOURCE_CONTROLS"
         and static["functions"] == static["parent_functions"] == 2409
         and static["changed_function"] == "storage_capacity" and static["functions_added"] == 0
         and canonical(static["complete_original2409_source_controls"]) ==
             canonical(parent["complete_native_source_preflight"])
         and static["original_one_function_source_inverse"]
         and static["complete_pool_policy_count"] == 10
         and static["complete_owner_function_count"] == 10
         and static["complete_owner_import_count"] == 19
         and static["original_capacity_source_controls_still_required"] == 6
         and static["entire_parent_reconstruction_still_required"]
         and static["source_only"] and not static["native_executed"]
         and not static["actual_Torch_executed"]
         and not static["original2366_capacity_numerical_qualification_transferred"]
         and not static["runtime_qualified"] and not static["full_pytorch_rewrite_complete"],
         "all current source controls, complete original planner inverse and every production Owner body")
    for path, fact in static["inputs"].items():
        capture(path, fact)
    patch = load(CURRENT / "extent_tail_growth_v1/patch.py", "capacity2409_original_control_patch")
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "capacity2409_original_control_parser")
    original, replacement, policies, capacity_static = patch.source_check()
    need(capacity_static == static["complete_capacity_static_proof"],
         "the original patch and complete policy proof remain identical")
    fixture = composer.HEADER + b"".join(policies.values())
    rejected = []

    def reject(label, action):
        try:
            action()
        except (AssertionError, ValueError, KeyError):
            rejected.append(label)
        else:
            raise AssertionError("changed complete source accepted: " + label)

    reject("wrong-complete-parent-hash", lambda: patch.apply(fixture, 11, "0" * 64))
    reject("wrong-complete-function-census", lambda: patch.apply(fixture, 12, identity(fixture)["sha256"]))
    changed_policy = policies["so_state_migrate"].replace(b"block ", b"block  ", 1)
    broken = fixture.replace(policies["so_state_migrate"], changed_policy, 1)
    need(broken != fixture, "actual complete policy mutation")
    reject("changed-preserved-policy-with-correct-whole-hash",
           lambda: patch.apply(broken, 11, identity(broken)["sha256"]))
    reject("truncated-replacement-function", lambda: primitives.functions(replacement[:-4]))
    reject("duplicate-replacement-function", lambda: primitives.functions(replacement + replacement))
    reject("unparsed-replacement-suffix", lambda: primitives.functions(replacement + b"# hidden\n"))
    need(len(rejected) == 6, "six complete source identity/census/policy/parser refusals")
    builder = load(DIRECTORY / "derive.py", "capacity2409_complete_builder_inverse")
    body, builder_proof = builder.derive()
    need(builder_proof["complete_original_source_inverse"]
         and len(builder_proof["edits"]) == 9
         and canonical(builder_proof["previous_builder_derivation"]) ==
             canonical(parent["complete_builder_derivation"])
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["complete_original2409_and_all_original_ancestors_reconstructed"]
         and builder_proof["complete_original2405_F32_2388_and_common2384_inverses_retained"]
         and builder_proof["exact_original_capacity_body_inverse_required"]
         and builder_proof["all2408_other_native_bodies_and_actual_Owner_unit_unchanged_required"]
         and builder_proof["original20MiB_resource_limit_and_complete4944_804_3997_same_image_gates_required"]
         and not builder_proof["numerical_qualification_transferred"],
         "the complete2409 coordinator and every original stage survive before the single capacity patch")
    compile(ast.parse(body, filename="whole-capacity2409-cold-builder"),
            "whole-capacity2409-cold-builder", "exec", dont_inherit=True, optimize=0)
    binding = load(HERE / "binding.py", "capacity2409_complete_cold_reader")
    inverse = binding.BINDING_DERIVATION
    need(inverse["complete_original_source_inverse"] and len(inverse["explicit_edits"]) == 14
         and canonical(binding.INT32_PUBLIC_AD_BINDING_DERIVATION) ==
             canonical(parent["complete_binding_derivation"])
         and inverse["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and inverse["complete_original2409_and_all_original_ancestor_admissions_reexecuted"]
         and inverse["original_single_capacity_patch_and_all2408_other_bodies_unchanged_required"]
         and inverse["original20MiB_resource_limit_and_full4944_804_3997_gates_required"]
         and inverse["complete_JSON_ABI_admission_equal_without_omitting_fields"]
         and not inverse["numerical_qualification_transferred"]
         and binding.PROFILES == {"nestedint32publicadcapacity_2409":
                                  {"functions":2409, "prefix":"hianestedint32publicadcapacity"}}
         and composer.ARGUMENTS == ("parent", "parent_admission")
         and composer.FUNCTIONS == composer.PARENT_FUNCTIONS == 2409,
         "all original full2409 artifact, both cold-build and transitive parent/donor predicates remain")
    compile(ast.parse(binding._derived, filename="whole-capacity2409-cold-reader"),
            "whole-capacity2409-cold-reader", "exec", dont_inherit=True, optimize=0)
    need(canonical(composer.check_sources()) == canonical(static),
         "all complete source proofs remain unchanged after every builder and reader import")
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "every complete preflight input unchanged")
    report = dict(schema="heptatorch.nested-options-int32-public-ad-capacity.preflight.v1",
        status="PASS_COMPLETE2409_CAPACITY_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, final_functions=2409, parent_functions=2409,
        complete_original2409_preflight=identity(parent_raw),
        complete_builder_derivation=builder_proof, complete_binding_derivation=inverse,
        complete_native_source_preflight=static,
        complete_original_capacity_source_control_producer=identity(original_preflight),
        complete_original_capacity_source_control_body=identity(original_controls),
        complete_original_six_control_source_bytes_unchanged=True,
        rejected_source_controls=rejected, rejected_source_control_count=len(rejected),
        original_all_parent_source_controls_preserved=True,
        changed_function="storage_capacity", changed_parent_functions=1,
        added_functions=0, unchanged_parent_functions=2408,
        complete_pool_policy_count=10, complete_Owner_function_count=10,
        complete_Owner_import_count=19, original_resource_limit_bytes=20 << 20,
        original_resource_comparison_unchanged=True,
        complete_actual2409_and_all_ancestor_inverses_required=True,
        complete_original2405_F32_2388_and_common2384_inverses_required=True,
        original4944_resource12_new804_expand3997_same_image_gates_required=True,
        complete_inputs=inputs, entire_receiving_source_not_yet_composed=True,
        source_only=True, compiler_executed=False, native_executed=False,
        actual_Torch_executed=False, mixed_operation_graphs_qualified=False,
        Int32_autograd_qualified=False, original2366_capacity_numerical_qualification_transferred=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in (
        "status", "own_python_source_count", "final_functions", "parent_functions",
        "rejected_source_control_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
