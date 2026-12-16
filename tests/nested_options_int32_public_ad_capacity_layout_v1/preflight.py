#!/usr/bin/env python3
"""Retain complete capacity2409/2379 preflights, old790 workflow, all source inverses and original six controls."""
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
DIRECTORY = CURRENT / "nested_options_int32_public_ad_capacity_layout_v1"
OWN = (
    "tools/current_runtime/nested_options_int32_public_ad_capacity_layout_v1/compose.py",
    "tools/current_runtime/nested_options_int32_public_ad_capacity_layout_v1/derive.py",
    "tools/current_runtime/nested_options_int32_public_ad_capacity_layout_v1/build.py",
    "tests/nested_options_int32_public_ad_capacity_layout_v1/binding.py",
    "tests/nested_options_int32_public_ad_capacity_layout_v1/preflight.py",
)
PINS = {
    "tools/current_runtime/nested_options_int32_public_ad_capacity_v1/compose.py": "1f8da7d25967d7f29ff5389fc2e23c87a42432086db270310010d092b237605e",
    "tools/current_runtime/nested_options_int32_public_ad_capacity_v1/derive.py": "000ba12381c25cc86d995b9a775885b410ecccbd2ef6feb79b0a4df5fa9582e8",
    "tools/current_runtime/nested_options_int32_public_ad_capacity_v1/build.py": "220e455bfbfb1add187ece596dd4ff23cb83ad6146938ad73b13ef94ccde76ab",
    "tests/nested_options_int32_public_ad_capacity_v1/binding.py": "fe2a382e9c28943da15fe2aaa41d7bb983d6af5d9ba812fceff2073e015fe050",
    "tests/nested_options_int32_public_ad_capacity_v1/preflight.py": "6d93f210f87ca950af0a4755efa82a7643995df6da5c9b02875e20a9cba99973",
    "tools/current_runtime/nested_options_int32_binary_empty_layout_v1/compose.py": "4df7d7b5beab71fd90ee8b76572827b34a0485bede7a75c7e39e42e2c60cc75c",
    "tools/current_runtime/nested_options_int32_binary_empty_layout_v1/derive.py": "fe0999943f09a6431a7a5a7bace5074016129dc03fe796180cef23e0d4e753ef",
    "tools/current_runtime/nested_options_int32_binary_empty_layout_v1/build.py": "50381c33d757623715fa1b95381d660af73f10d7989cede618ff638250148e34",
    "tests/nested_options_int32_binary_empty_layout_v1/binding.py": "0660a5a8d18e3e53e674e34411b459954211f3f59fc8e5b2777bfbf3775f0f8e",
    "tests/nested_options_int32_binary_empty_layout_v1/preflight.py": "7b381598eb5d0fb7cc17004d7b2e9d4507a8f18cb1e2b992d7a12f1c7cb7c48b",
    "tools/current_runtime/nested_options_int32_binary_layout_v1/compose.py": "221ca2e391b234b4f48951534924af54fe7adeb84a5adf5cbc5cf926429822f0",
    "tools/current_runtime/nested_options_int32_binary_layout_v1/derive.py": "a41b3d955893de4076fd89c2647b0251f390bdd95511f80fd45d5272938811c5",
    "tools/current_runtime/nested_options_int32_binary_layout_v1/build.py": "c964f011df6078e1ca5a403b028b805c9c3ac51bd098c70e2304f758ac3bff2d",
    "tests/nested_options_int32_binary_layout_v1/binding.py": "a545ffe4681806428449c3b3e8c301f1bd601cf2461b59e6a6efcfcc62465ccf",
    "tests/nested_options_int32_binary_layout_v1/preflight.py": "1c640e66bc6cf0129a4ffe995f89766123d4b7e2b68ff5dd4d5844efcd2d9760"
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete2413 source preflight: " + reason)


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
    original_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-capacity.yml"
    current_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-capacity-layout.yml"
    original = capture(original_path, dict(bytes=109477,
        sha256="c131d84c0394ea7b070d89ce601482837b9a2e8097c4ff1de00aff33f2e5a6f8"))
    current = capture(current_path)
    ledger_raw = capture(DIRECTORY / "workflow-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.capacity2413.complete-workflow-inverse.v1"
         and ledger["original_path"] == str(original_path.relative_to(ROOT))
         and ledger["current_path"] == str(current_path.relative_to(ROOT))
         and ledger["original"] == identity(original) and ledger["current"] == identity(current)
         and ledger["original_assertion_count"] == 790
         and ledger["all_original_source_toolchain_cold_artifact_predicates_preserved"]
         and not ledger["numerical_qualification_transferred"],
         "the complete fixed790-assertion workflow and explicit executable successor")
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
    need(assertions(original) == 790 and assertions(current) == ledger["current_assertion_count"]
         and assertions(current) > 790, "all old790 and the additional current source predicates")
    return dict(original=identity(original), current=identity(current), ledger=identity(ledger_raw),
        whole_original_workflow_inverse=True, exact_positive_edits=len(ledger["edits"]),
        original_assertion_count=790, current_assertion_count=assertions(current),
        all_original_source_toolchain_cold_artifact_predicates_preserved=True,
        numerical_qualification_transferred=False)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized source preflight without site or bytecode")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-report", type=Path, required=True)
    parser.add_argument("--donor-report", type=Path, required=True)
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
        compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    need(len(PINS) == 15, "complete five receiving and ten donor/predecessor Python producers")
    workflow_proof = workflow_inverse(capture)
    parent_raw = capture(args.parent_report)
    parent = json.loads(parent_raw)
    need(parent["schema"] == "heptatorch.nested-options-int32-public-ad-capacity.preflight.v1"
         and parent["status"] == "PASS_COMPLETE2409_CAPACITY_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"] == 5
         and parent["final_functions"] == parent["parent_functions"] == 2409
         and parent["changed_function"] == "storage_capacity"
         and parent["changed_parent_functions"] == 1 and parent["added_functions"] == 0
         and parent["unchanged_parent_functions"] == 2408
         and parent["complete_pool_policy_count"] == 10
         and parent["complete_Owner_function_count"] == 10 and parent["complete_Owner_import_count"] == 19
         and parent["original_resource_limit_bytes"] == 20 << 20
         and parent["original_resource_comparison_unchanged"]
         and parent["complete_original_six_control_source_bytes_unchanged"]
         and parent["rejected_source_control_count"] == 6
         and parent["original_all_parent_source_controls_preserved"]
         and parent["complete_actual2409_and_all_ancestor_inverses_required"]
         and parent["complete_original2405_F32_2388_and_common2384_inverses_required"]
         and parent["original4944_resource12_new804_expand3997_same_image_gates_required"],
         "all complete original capacity2409 source, Owner and same-image population requirements")
    need(parent["entire_receiving_source_not_yet_composed"] and parent["source_only"]
         and not any(parent[name] for name in (
             "compiler_executed", "native_executed", "actual_Torch_executed",
             "mixed_operation_graphs_qualified", "Int32_autograd_qualified",
             "original2366_capacity_numerical_qualification_transferred",
             "runtime_qualified", "full_pytorch_rewrite_complete")),
         "every original source-only scope remains explicit")
    donor_raw = capture(args.donor_report)
    donor = json.loads(donor_raw)
    need(donor["schema"] == "heptatorch.nested-options-int32-binary-empty-layout.preflight.v1"
         and donor["status"] == "PASS_COMPLETE_BINARY_EMPTY_LAYOUT_SOURCE_AST_AND_INVERSES"
         and donor["own_python_source_count"] == donor["complete_cli_entrypoints_checked"] == 5
         and donor["final_functions"] == 2379 and donor["parent_functions"] == 2378
         and donor["original_parent_source_controls_preserved"]
         and donor["empty_layout_original_function_inverses"] == 3
         and donor["rejected_empty_layout_source_controls"] == donor["retained_layout_source_controls"] == 12
         and donor["retained_binary_source_controls"] == donor["retained_unary_source_controls"] == 7
         and not donor["existing_C_byte_domain_gap_preserved"]
         and donor["empty_C_extension_source_present"] and donor["nonempty_whole_original_suffix_preserved"]
         and donor["full_binary_contract"] == "HOLD_PENDING_COMPLETE_ACTUAL_BOUNDARY_AND_PARENT_POPULATIONS"
         and donor["entire_receiving_source_not_yet_composed"] and donor["source_only"]
         and not any(donor[name] for name in (
             "compiler_executed", "native_executed", "actual_Torch_executed",
             "runtime_qualified", "full_pytorch_rewrite_complete")),
         "complete original2379 source and workflow inverses and every preceding source control")
    for proof in (parent, donor):
        for path, fact in proof["complete_inputs"].items():
            capture(path, fact)
    composer = load(DIRECTORY / "compose.py", "layout2413_complete_source_preflight")
    for relative, pin in composer.MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    static = composer.check_sources()
    need(static["status"] == "PASS_COMPLETE2413_CAPACITY_LAYOUT_SOURCE_CONTROLS"
         and static["functions"] == 2413 and static["parent_functions"] == 2409
         and static["donor_functions"] == 2379 and static["common_functions"] == 2375
         and static["parent_source_sha256"] ==
             "fbf366e66cb0f5d40b9dd854b07a1f12e97ef961f99db3c56f8de5a155d14169"
         and static["common_source_sha256"] ==
             "6ef9da0805e89ec8ee556fddaeb8c985121dcd12861ea22b064d6a5fd0928ddd"
         and static["added_functions"] == list(composer.ADDED)
         and static["changed_functions"] == ["rankn_int32_binary_tensor"]
         and static["exact_tensor_callee_edits"] == 1
         and canonical(static["complete_capacity_parent_static_preflight"]) ==
             canonical(parent["complete_native_source_preflight"])
         and canonical(static["complete_layout_donor_static_preflight"]) ==
             canonical(donor["complete_native_source_preflight"])
         and static["complete_original_capacity_patch_and_Owner_unit_preserved"]
         and static["complete_both_source_and_admission_reconstructions_required"]
         and static["original12_empty_and12_private_layout_controls_preserved"]
         and static["source_only"] and not static["native_executed"]
         and not static["actual_Torch_executed"] and not static["runtime_qualified"],
         "both complete static source proofs, four full helpers and one complete caller edit")
    for path, fact in static["inputs"].items():
        capture(path, fact)
    previous_preflight = capture(ROOT / "tests/nested_options_int32_public_ad_capacity_v1/preflight.py")
    marker, terminator = b"\n    fixture = composer.HEADER + b", b"\n    builder = load(DIRECTORY"
    need(previous_preflight.count(marker) == previous_preflight.count(terminator) == 1,
         "the entire original six-refusal source interval")
    start = previous_preflight.index(marker) + 1
    finish = previous_preflight.index(terminator, start) + 1
    original_controls = previous_preflight[start:finish]
    need(identity(original_controls) == parent["complete_original_capacity_source_control_body"]
         and capture(HERE / "preflight.py").count(original_controls) == 1,
         "all1268 bytes of the six original source refusal predicates remain unchanged")
    patch = load(CURRENT / "extent_tail_growth_v1/patch.py", "layout2413_original_capacity_controls")
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "layout2413_original_control_parser")
    original, replacement, policies, capacity_static = patch.source_check()
    need(capacity_static == static["complete_capacity_parent_static_preflight"]["complete_capacity_static_proof"],
         "the exact original capacity static proof")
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
    builder = load(DIRECTORY / "derive.py", "layout2413_complete_builder_inverse")
    body, builder_proof = builder.derive()
    need(builder_proof["complete_original_source_inverse"] and len(builder_proof["edits"]) == 10
         and canonical(builder_proof["previous_builder_derivation"]) == canonical(parent["complete_builder_derivation"])
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["complete_original_capacity2409_and_all_original_ancestors_reconstructed"]
         and builder_proof["complete_original2379_2378_and_fixed2375_inverses_required"]
         and builder_proof["exact_capacity2409_and_common2375_source_SHA_required"]
         and builder_proof["all2408_other_native_bodies_and_actual_Owner10_19_unchanged_required"]
         and builder_proof["original20MiB_and_all_binary_and_capacity_populations_required"]
         and not builder_proof["numerical_qualification_transferred"],
         "the entire original cold coordinator, all its original stages and both cold builds")
    binding = load(HERE / "binding.py", "layout2413_complete_cold_reader")
    inverse = binding.BINDING_DERIVATION
    need(inverse["complete_original_source_inverse"] and len(inverse["explicit_edits"]) == 22
         and canonical(binding.INT32_PUBLIC_AD_CAPACITY_BINDING_DERIVATION) ==
             canonical(parent["complete_binding_derivation"])
         and inverse["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and inverse["complete_original_capacity2409_and_all_ancestor_admissions_reexecuted"]
         and inverse["complete_original2379_2378_and_fixed2375_inverses_required"]
         and inverse["complete_original_capacity_planner_and_all2408_other_receiving_bodies_unchanged_required"]
         and inverse["complete_Owner10_19_and_all_dependency_bodies_preserved_required"]
         and inverse["complete_JSON_ABI_admission_equal_without_omitting_fields"]
         and inverse["original20MiB_and_all_binary_and_capacity_populations_required"]
         and not inverse["numerical_qualification_transferred"]
         and binding.PROFILES == {"nestedint32publicadcapacitylayout_2413":
                                  {"functions":2413, "prefix":"hianestedint32publicadcapacitylayout"}}
         and composer.ARGUMENTS == ("parent", "parent_admission", "layout_parent", "layout_admission"),
         "all original source, process, full artifact and both cold-build reader predicates")
    donor_builder = load(CURRENT / "nested_options_int32_binary_empty_layout_v1/derive.py",
                         "layout2413_complete_original2379_builder")
    donor_body, donor_builder_proof = donor_builder.derive()
    need(identity(donor_body) == dict(bytes=27217,
         sha256="427a780b47d5cb12d901095a4b550ebc71666123231a761ac1b50501f9b5c874")
         and canonical(donor_builder_proof) == canonical(donor["complete_builder_derivation"])
         and donor_builder_proof["complete_original_source_inverse"]
         and donor_builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and donor_builder_proof["complete_original2378_parent_and_all_original_donors_reconstructed"]
         and not donor_builder_proof["numerical_qualification_transferred"],
         "the whole unchanged original2379 cold coordinator")
    donor_binding = load(ROOT / "tests/nested_options_int32_binary_empty_layout_v1/binding.py",
                         "layout2413_complete_original2379_reader")
    need(identity(donor_binding._derived) == dict(bytes=18439,
         sha256="aaf41dacfe44df40c32496d37664cf3051078f4438cb5d21944db8efc953845a")
         and canonical(donor_binding.BINDING_DERIVATION) == canonical(donor["complete_binding_derivation"])
         and donor_binding.BINDING_DERIVATION["complete_original_source_inverse"]
         and donor_binding.BINDING_DERIVATION[
             "all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and not donor_binding.BINDING_DERIVATION["numerical_qualification_transferred"],
         "the whole unchanged original2379 artifact reader")
    for name, raw in (("whole-current2413-builder", body), ("whole-current2413-reader", binding._derived),
                      ("whole-original2379-builder", donor_body), ("whole-original2379-reader", donor_binding._derived)):
        compile(ast.parse(raw, filename=name), name, "exec", dont_inherit=True, optimize=0)
    need(canonical(composer.check_sources()) == canonical(static),
         "complete source proofs remain unchanged after all original/current builder and reader imports")
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "every complete preflight input unchanged")
    report = dict(schema="heptatorch.nested-options-int32-public-ad-capacity-layout.preflight.v1",
        status="PASS_COMPLETE2413_CAPACITY_LAYOUT_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, fixed_parent_donor_python_source_count=15,
        final_functions=2413, parent_functions=2409, donor_functions=2379, common_functions=2375,
        complete_original_capacity2409_preflight=identity(parent_raw),
        complete_original2379_preflight=identity(donor_raw),
        complete_original790_workflow_inverse=workflow_proof,
        complete_original2379_workflow_inverse=donor["complete_original_workflow_inverse"],
        complete_builder_derivation=builder_proof, complete_binding_derivation=inverse,
        complete_original2379_builder_derivation=donor_builder_proof,
        complete_original2379_binding_derivation=donor_binding.BINDING_DERIVATION,
        complete_native_source_preflight=static,
        complete_original_capacity_source_control_body=identity(original_controls),
        complete_original_six_control_source_bytes_unchanged=True,
        rejected_source_controls=rejected, rejected_source_control_count=len(rejected),
        original12_empty_and12_private_layout_source_controls_preserved=True,
        original_all_parent_source_controls_preserved=True, added_functions=4, changed_parent_functions=1,
        unchanged_parent_functions=2408, exact_tensor_callee_edits=1,
        complete_pool_policy_count=10, complete_Owner_function_count=10, complete_Owner_import_count=19,
        original_resource_limit_bytes=20 << 20, original_resource_comparison_unchanged=True,
        complete_actual_capacity2409_and2379_and_all_ancestor_inverses_required=True,
        original_binary_boundary_resource_and_capacity2409_same_image_gates_required=True,
        complete_inputs=inputs, entire_receiving_source_not_yet_composed=True,
        source_only=True, compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        mixed_operation_graphs_qualified=False, Int32_autograd_qualified=False,
        old_image_evidence_transferred=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in (
        "status", "own_python_source_count", "final_functions", "parent_functions",
        "donor_functions", "rejected_source_control_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
