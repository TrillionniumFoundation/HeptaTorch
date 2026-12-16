#!/usr/bin/env python3
"""Retain the complete913-assertion source/cold workflow and check one bounded reserve block."""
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
DIRECTORY = CURRENT / "nested_options_int32_public_ad_clone_v1"
OWN = (
    "tools/current_runtime/nested_options_int32_public_ad_clone_v1/compose.py",
    "tools/current_runtime/nested_options_int32_public_ad_clone_v1/derive.py",
    "tools/current_runtime/nested_options_int32_public_ad_clone_v1/build.py",
    "tests/nested_options_int32_public_ad_clone_v1/binding.py",
    "tests/nested_options_int32_public_ad_clone_v1/preflight.py",
)
PINS = {
    "tools/current_runtime/nested_options_int32_public_ad_clone_v1/compose.py": "25649c8edbcd559fdf8ec108019d9f6f51ef8d2d563033b9f278cc1a5e7b26ef",
    "tools/current_runtime/nested_options_int32_public_ad_clone_v1/derive.py": "3565cdee8ba9fc426a1d11629612b76160ca9ac8a7955c29e848af0e94b49d24",
    "tools/current_runtime/nested_options_int32_public_ad_clone_v1/build.py": "090b6fcd15b33b1f72df546707a775c68e3ee18810bdcf6f94d23f3d01112694",
    "tests/nested_options_int32_public_ad_clone_v1/binding.py": "1aed765acdf2806aeb95a170ad20a4b6746c3dc3499234b06e8e41fdfbc4b150",
    "tools/current_runtime/nested_options_int32_public_ad_capacity_layout_v1/compose.py": "5832f6744f6a5d943fe833902f8da69b892d73997189e787ab3f9296a1dd3556",
    "tools/current_runtime/nested_options_int32_public_ad_capacity_layout_v1/derive.py": "fc66bd4f190d2fdb4c8b7be5dff90042334074161c7642f759f6be79ed5a7a3c",
    "tools/current_runtime/nested_options_int32_public_ad_capacity_layout_v1/build.py": "ba38f596da6025e701acc0ba314a9eec2b953867b1d56955d56cbae50a038f27",
    "tests/nested_options_int32_public_ad_capacity_layout_v1/binding.py": "ea0d116327312d4ed69d9937d681020fbe93173e5f87cb23663e2346847755ff",
    "tests/nested_options_int32_public_ad_capacity_layout_v1/preflight.py": "ae4ef965d354187778ebb327276307143287dd7033d127d8b248684cf937a641",
    "tools/current_runtime/extent_clone_growth_v1/patch.py": "431446d1eef58f72e6f339c7f3a073aad0e6fdab33ceaf81255a4c39118d1111",
    "tools/current_runtime/extent_clone_growth_v1/storage_capacity.hepta": "5c441124c10360e5cf674b1ec11e6db1740b58176f3c9839abbb2d684a46bfd8",
    "tools/current_runtime/extent_clone_growth_v1/body-edit.json": "6f8bd356eb2a4041a3055d28856ec7ef0245dae6ec0e122df710c89d38933fe4",
    "tools/current_runtime/extent_clone_growth_v1/README.md": "6cfd719f08a60896b8736ee65bd3a09f9fef405fae4e7f582d7e5caed3796ee4"
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete2413 clone preflight: " + reason)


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

def workflow_inverse(capture):
    original_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-capacity-layout.yml"
    current_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-clone.yml"
    original = capture(original_path, dict(bytes=130728,
        sha256="a2cecb7e0fd67f41222e4f25b9148120c8f535286849f5606f8b7e92cf7ed664"))
    current = capture(current_path)
    ledger_raw = capture(DIRECTORY / "workflow-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.clone2413.complete-workflow-inverse.v1"
         and ledger["original_path"] == str(original_path.relative_to(ROOT))
         and ledger["current_path"] == str(current_path.relative_to(ROOT))
         and ledger["original"] == identity(original) and ledger["current"] == identity(current)
         and ledger["original_assertion_count"] == 913
         and ledger["all_original_source_toolchain_cold_artifact_predicates_preserved"]
         and not ledger["numerical_qualification_transferred"],
         "the complete fixed913-assertion workflow and explicit executable successor")
    derived, positions = original, []
    for row in ledger["edits"]:
        a, b, count = row["before"].encode(), row["after"].encode(), row["count"]
        need(type(count) is int and count > 0 and a != b and derived.count(a) == count,
             "each exact positive whole-workflow edit")
        cursor = 0
        for _ in range(count):
            at = derived.index(a, cursor)
            derived = derived[:at] + b + derived[at+len(a):]
            positions.append((at, a, b))
            cursor = at + len(b)
    need(derived == current, "every workflow byte equals the complete inherited derivation")
    inverse = current
    for at, a, b in reversed(positions):
        need(inverse[at:at+len(b)] == b, "each exact whole-workflow inverse position")
        inverse = inverse[:at] + a + inverse[at+len(b):]
    need(inverse == original, "every byte of the complete original workflow restored")
    assertions = lambda raw: sum(line.lstrip().startswith(b"assert ") for line in raw.splitlines())
    need(assertions(original) == 913 and assertions(current) == ledger["current_assertion_count"]
         and assertions(current) > 913, "all old913 and the additional current source predicates")
    return dict(original=identity(original), current=identity(current), ledger=identity(ledger_raw),
        whole_original_workflow_inverse=True, exact_positive_edits=len(ledger["edits"]),
        original_assertion_count=913, current_assertion_count=assertions(current),
        all_original_source_toolchain_cold_artifact_predicates_preserved=True,
        numerical_qualification_transferred=False)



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
             "ordinary complete single-link source input")
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
        need(len(raw) == before.st_size and
             all(getattr(before, name) == getattr(after, name) for name in fields),
             "entire source input stable throughout reading")
        fact = identity(raw)
        need(expected is None or all(fact[name] == value for name, value in expected.items()),
             "whole fixed input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "all repeated source bytes remain equal")
        return raw
    need({p.name for p in DIRECTORY.glob("*.py")} == {"compose.py", "derive.py", "build.py"}
         and {p.name for p in HERE.glob("*.py")} == {"binding.py", "preflight.py"},
         "exact five whole current source/cold producers")
    for relative in OWN:
        raw = capture(ROOT / relative)
        compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    for relative, pin in PINS.items():
        raw = capture(ROOT / relative, dict(sha256=pin))
        if relative.endswith(".py"):
            compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    need(len(PINS) == 13, "all four current identities, five fixed parent producers and four entire native inputs")
    workflow_proof = workflow_inverse(capture)
    parent_raw = capture(args.parent_report)
    parent = json.loads(parent_raw)
    need(parent["schema"] == "heptatorch.nested-options-int32-public-ad-capacity-layout.preflight.v1"
         and parent["status"] == "PASS_COMPLETE2413_CAPACITY_LAYOUT_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"] == 5 and parent["fixed_parent_donor_python_source_count"] == 15
         and (parent["final_functions"],parent["parent_functions"],parent["donor_functions"],parent["common_functions"])
             == (2413,2409,2379,2375)
         and parent["complete_original790_workflow_inverse"]["whole_original_workflow_inverse"]
         and parent["complete_original790_workflow_inverse"]["original_assertion_count"] == 790
         and parent["complete_original790_workflow_inverse"]["current_assertion_count"] == 913
         and parent["complete_original2379_workflow_inverse"]["all_original_source_cold_archive_and_failure_predicates_retained"]
         and parent["complete_original2379_workflow_inverse"]["no_numerical_qualification_transferred"]
         and parent["complete_original_six_control_source_bytes_unchanged"]
         and parent["rejected_source_control_count"] == len(parent["rejected_source_controls"]) == 6
         and parent["original12_empty_and12_private_layout_source_controls_preserved"]
         and parent["original_all_parent_source_controls_preserved"]
         and parent["added_functions"] == 4 and parent["changed_parent_functions"] == 1
         and parent["unchanged_parent_functions"] == 2408 and parent["exact_tensor_callee_edits"] == 1
         and parent["complete_pool_policy_count"] == 10
         and parent["complete_Owner_function_count"] == 10 and parent["complete_Owner_import_count"] == 19
         and parent["original_resource_limit_bytes"] == 20 << 20
         and parent["original_resource_comparison_unchanged"]
         and parent["complete_actual_capacity2409_and2379_and_all_ancestor_inverses_required"]
         and parent["original_binary_boundary_resource_and_capacity2409_same_image_gates_required"],
         "all complete frozen2413 source, source controls, Owner and same-image population requirements")
    need(parent["entire_receiving_source_not_yet_composed"] and parent["source_only"]
         and not any(parent[name] for name in (
             "compiler_executed","native_executed","actual_Torch_executed","mixed_operation_graphs_qualified",
             "Int32_autograd_qualified","old_image_evidence_transferred","runtime_qualified",
             "full_pytorch_rewrite_complete")), "entire original source-only scope remains explicit")
    for path,fact in parent["complete_inputs"].items():
        capture(path,fact)
    composer = load(DIRECTORY / "compose.py", "clone2413_complete_source_preflight")
    static = composer.check_sources()
    need(static["status"] == "PASS_COMPLETE2413_CLONE_SOURCE_CONTROLS"
         and static["functions"] == static["parent_functions"] == 2413
         and static["parent_source_sha256"] ==
             "7bb0d3be92c901e5d0a516a0d46dcffe706d391644424215756fa28ca8a98d09"
         and static["changed_function"] == "storage_capacity" and static["functions_added"] == 0
         and static["complete_pool_policy_count"] == 12
         and static["complete_owner_function_count"] == 10 and static["complete_owner_import_count"] == 19
         and static["all_original2413_static_controls_required"]
         and static["all_original_resource_limits_unchanged"]
         and canonical(static["complete_parent_static_preflight"]) ==
             canonical(parent["complete_native_source_preflight"])
         and static["source_only"] and not static["native_executed"]
         and not static["actual_Torch_executed"] and not static["runtime_qualified"],
         "whole receiving proof plus the single complete bounded reserve source change")
    for path,fact in static["inputs"].items():
        capture(path,fact)
    previous_preflight = capture(ROOT / "tests/nested_options_int32_public_ad_capacity_layout_v1/preflight.py")
    marker, terminator = b"\n    fixture = composer.HEADER + b", b"\n    builder = load(DIRECTORY"
    need(previous_preflight.count(marker) == previous_preflight.count(terminator) == 1,
         "the entire original six-refusal source interval")
    start = previous_preflight.index(marker) + 1
    finish = previous_preflight.index(terminator,start) + 1
    original_controls = previous_preflight[start:finish]
    need(identity(original_controls) == parent["complete_original_capacity_source_control_body"]
         and identity(original_controls) == dict(bytes=1268,
             sha256="907bf06ebf4c7809b2eeaa85f13ea1ad144c8da757660d452e842d670b8df1c6")
         and capture(HERE / "preflight.py").count(original_controls) == 1,
         "all1268 bytes of the original six source refusal predicates remain unchanged")
    patch = load(CURRENT / "extent_tail_growth_v1/patch.py", "clone2413_original_tail_controls")
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "clone2413_original_control_parser")
    original, replacement, policies, capacity_static = patch.source_check()
    need(capacity_static ==
         static["complete_parent_static_preflight"]["complete_capacity_parent_static_preflight"]["complete_capacity_static_proof"],
         "exact original capacity static proof")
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
    original_rejected = list(rejected)
    need(original_rejected == parent["rejected_source_controls"], "all original refusals reexecuted identically")
    clone_patch = load(CURRENT / "extent_clone_growth_v1/patch.py", "clone2413_new_source_controls")
    clone_old, clone_new, clone_policies, clone_static = clone_patch.source_check()
    need(clone_static == static["complete_clone_static_proof"]
         and clone_static["previous_complete_tail_source_inverse"] == capacity_static
         and len(clone_policies) == 13 and len(clone_static["all12_preserved_policy_functions"]) == 12
         and clone_static["complete_function_inverse"] and clone_static["literal_source_edits"] == 1
         and clone_static["arithmetic_source_checks"]["complete_scalar_cases"] == 21561,
         "complete old planner inverse, all twelve unchanged helpers and actual source arithmetic")

    reject("clone-wrong-complete-parent-hash", lambda: clone_patch.apply(fixture,2413,"0" * 64))
    reject("clone-wrong-complete-function-census",
           lambda: clone_patch.apply(fixture,2412,clone_patch.PARENT_SHA256))
    mutations = (
        ("clone-unclamped-increment",
         b"clone_bounded:u64 = select(clone_over_limit,clone_remaining,clone_increment)",
         b"clone_bounded:u64 = select(clone_over_limit,clone_increment,clone_increment)"),
        ("clone-wrong-growth-ratio",
         b'clone_shift:u64 = const() {"value":1}',
         b'clone_shift:u64 = const() {"value":2}'),
        ("clone-inverted-initial-threshold",
         b"clone_initial_growth:bool = compare.le(v149,clone_initial_pool)",
         b"clone_initial_growth:bool = compare.gt(v149,clone_initial_pool)"),
        ("clone-missing-reserve-alignment",
         b'clone_aligned:u64 = call(clone_bounded) {"function":"so_align16"}',
         b"clone_aligned:u64 = select(clone_initial_growth,clone_bounded,clone_bounded)"),
        ("clone-wrong-original-pool-cap",
         b'clone_maximum:u64 = const() {"value":1073741824}',
         b'clone_maximum:u64 = const() {"value":1073741808}'),
    )
    for label,before,after in mutations:
        need(clone_new.count(before) == 1 and before != after, "one concrete bounded-reserve mutation")
        changed = clone_new.replace(before,after,1)
        reject(label,lambda changed=changed:
               clone_patch.growth_source_checks(changed,clone_policies["so_align16"]))
    clone_rejected = rejected[len(original_rejected):]
    need(len(clone_rejected) == 7 and len(set(clone_rejected)) == 7,
         "seven actual whole-source and overflow/alignment/threshold/ratio source controls")
    builder = load(DIRECTORY / "derive.py", "clone2413_complete_builder_inverse")
    body,builder_proof = builder.derive()
    need(identity(body) == dict(bytes=36989,
             sha256="476473424c0bc2e21cc8ede6c3e3529b1615c064a64094a33a9a041f4ed10e87")
         and builder_proof["complete_original_source_inverse"] and len(builder_proof["edits"]) == 12
         and canonical(builder_proof["previous_builder_derivation"]) == canonical(parent["complete_builder_derivation"])
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["complete_original2413_and_all_original_ancestors_reconstructed"]
         and builder_proof["exact_original2413_source_SHA_required"]
         and builder_proof["all2412_other_native_bodies_and_actual_Owner10_19_unchanged_required"]
         and builder_proof["original_allocation_clone_migrate_free_bodies_and_ABI_unchanged_required"]
         and builder_proof["original4944_and906_and_both12_resource_gates_required"]
         and builder_proof["original20MiB_and128MiB_limits_unchanged_required"]
         and not builder_proof["numerical_qualification_transferred"],
         "entire frozen2413 cold coordinator and all source/process/cold predicates")
    binding = load(HERE / "binding.py", "clone2413_complete_cold_reader")
    inverse = binding.BINDING_DERIVATION
    need(identity(binding._derived) == dict(bytes=33699,
             sha256="546937df56e3381bfd309b3888ae28cdfe01e2f7443e64f58402c86aa0999876")
         and inverse["complete_original_source_inverse"] and len(inverse["explicit_edits"]) == 19
         and canonical(binding.INT32_PUBLIC_AD_CAPACITY_LAYOUT_BINDING_DERIVATION) ==
             canonical(parent["complete_binding_derivation"])
         and inverse["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and inverse["complete_original2413_and_all_ancestor_admissions_reexecuted"]
         and inverse["complete_original2413_parent_admission_and_each_original_predicate_retained"]
         and inverse["exact_original2413_source_SHA_required"]
         and inverse["complete_single_planner_inverse_and_all2412_other_bodies_unchanged_required"]
         and inverse["complete_Owner10_19_and_all_allocation_clone_migrate_release_bodies_preserved_required"]
         and inverse["complete_JSON_ABI_admission_equal_without_omitting_fields"]
         and inverse["original4944_and906_and_both12_resource_gates_required"]
         and inverse["original20MiB_and128MiB_limits_unchanged_required"]
         and not inverse["numerical_qualification_transferred"]
         and binding.PROFILES == {"nestedint32publicadclone_2413":
                                  {"functions":2413,"prefix":"hianestedint32publicadclone"}}
         and composer.ARGUMENTS == ("parent","parent_admission"),
         "every original source/artifact/Owner/process/cold-reader predicate plus exact final source admission")
    for name,raw in (("whole-clone2413-builder",body),("whole-clone2413-reader",binding._derived)):
        compile(ast.parse(raw,filename=name),name,"exec",dont_inherit=True,optimize=0)
    need(canonical(composer.check_sources()) == canonical(static),
         "entire source proofs unchanged after all actual source controls and complete adapter imports")
    for path,fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "every complete preflight input unchanged")
    report = dict(schema="heptatorch.nested-options-int32-public-ad-clone.preflight.v1",
        status="PASS_COMPLETE2413_CLONE_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, fixed_source_input_count=13, fixed_parent_python_source_count=5,
        final_functions=2413,parent_functions=2413,changed_function="storage_capacity",
        changed_parent_functions=1,added_functions=0,unchanged_parent_functions=2412,
        complete_original2413_preflight=identity(parent_raw),
        complete_original913_workflow_inverse=workflow_proof,
        complete_builder_derivation=builder_proof,complete_binding_derivation=inverse,
        complete_native_source_preflight=static,
        complete_original_capacity_source_control_body=identity(original_controls),
        complete_original_six_control_source_bytes_unchanged=True,
        original_rejected_source_controls=original_rejected,original_rejected_source_control_count=6,
        clone_rejected_source_controls=clone_rejected,clone_rejected_source_control_count=7,
        source_arithmetic_scalar_cases=21561,
        original_all_parent_source_controls_preserved=True,
        complete_pool_policy_count=12,complete_Owner_function_count=10,complete_Owner_import_count=19,
        original_resource_limits_bytes=[20 << 20,128 << 20],original_resource_comparisons_unchanged=True,
        complete_actual_original2413_and_all_ancestor_inverses_required=True,
        original4944_and906_and_both12_resource_gates_required=True,
        complete_inputs=inputs,entire_receiving_source_not_yet_composed=True,
        source_only=True,compiler_executed=False,native_executed=False,actual_Torch_executed=False,
        mixed_operation_graphs_qualified=False,Int32_autograd_qualified=False,
        old_image_evidence_transferred=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({key:report[key] for key in (
        "status","own_python_source_count","final_functions","parent_functions",
        "original_rejected_source_control_count","clone_rejected_source_control_count",
        "source_arithmetic_scalar_cases")},sort_keys=True))


if __name__ == "__main__":
    main()
