#!/usr/bin/env python3
"""Preserve the entire original2440 source preflight and verify the zero-addition public ownership successor."""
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
DIRECTORY = CURRENT / "nested_options_int32_public_ad_acquire_v1"
OWN = [
    "tools/current_runtime/nested_options_int32_public_ad_acquire_v1/compose.py",
    "tools/current_runtime/nested_options_int32_public_ad_acquire_v1/derive.py",
    "tools/current_runtime/nested_options_int32_public_ad_acquire_v1/build.py",
    "tests/nested_options_int32_public_ad_acquire_v1/binding.py",
    "tests/nested_options_int32_public_ad_acquire_v1/preflight.py"
]
PINS = {
    "tools/current_runtime/nested_options_int32_public_ad_acquire_v1/compose.py": "e91b5cdd3e4915b5bdfd246296977c72c4b664c81dda9ef672914c1b5b38c303",
    "tools/current_runtime/nested_options_int32_public_ad_acquire_v1/derive.py": "37c9c2357a987fecdba6b74089be982b47b1b69c988f38f26a33762e7b381a9e",
    "tools/current_runtime/nested_options_int32_public_ad_acquire_v1/build.py": "2f8c0e9c21c6ac36454c1d9d210785ff8d78d2c33b0331fbc9a14230c3319313",
    "tests/nested_options_int32_public_ad_acquire_v1/binding.py": "fb00274a69bf6e23fa81ac1a94d8b75da0aa318f9f41748a644e2c821ea89df1",
    "tools/current_runtime/nested_options_int32_public_ad_typed_triangle_v1/compose.py": "bd3d5b23687a0af2dd7af3b947f4051931054087e68668f68ddad627d0589578",
    "tools/current_runtime/nested_options_int32_public_ad_typed_triangle_v1/derive.py": "e7ba09f0684f14d48cff95a6abae8dd1201f45a6b2d52502d4151cc98666ee55",
    "tools/current_runtime/nested_options_int32_public_ad_typed_triangle_v1/build.py": "a525ac11a632b2c57be820d4660d656c88fa249bc432ddf706daa8d5a3df4a2b",
    "tests/nested_options_int32_public_ad_typed_triangle_v1/binding.py": "4c5e72a947353e1aec297dd970e6159228528b79109a4f931aaa0b3f027b32ad",
    "tests/nested_options_int32_public_ad_typed_triangle_v1/preflight.py": "7b69af6be25d60ba38f047d2c11ce2e1910035b30140a8bf11d43a45f4724382",
    "tools/current_runtime/f32_public_acquire_v1/patch.py": "b6a6406ba10ebb51c565958e7edb97b5c88e5cabadec5d87fa37c1a514c696a8",
    "tools/current_runtime/f32_public_acquire_v1/changes.hepta": "a361c797664d8f36d868d3212edcc703a7ad56f046ddf2edb982d0be58530e79",
    "tools/current_runtime/f32_public_acquire_v1/source-edits.json": "95a15958ea1f0eb32cc9d5e6b5f5a366d5eb52539b67bd625ccdd89ee59b8061",
    "tools/current_runtime/f32_public_acquire_v1/README.md": "fc073d08ce75c5cff62678a685cd2ca2d7518040d17a87dddcc2a34c4a2ee355",
    ".github/workflows/hia-nested-options-int32-public-ad-typed-triangle.yml": "165f3c3beddf18485182f3db2ba17f4e78208c0b081c12de9d1ba4b1428d4fb6",
    "reports/f32_public_ad_lifecycle_v3/public-reference49704851847/actual-readback.json": "77bbb609bc94c56d641d38f9758edf43bd632dc5c67a9a27613f77d625141123"
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete2440 typed triangle preflight: " + reason)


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


def whole_definitions(raw):
    tree = ast.parse(raw)
    rows = raw.splitlines(keepends=True)
    result = {}
    def visit(nodes, prefix):
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = ".".join((*prefix, node.name))
                need(name not in result and node.end_lineno is not None, "unique entire Python definition")
                first = min([node.lineno, *[part.lineno for part in node.decorator_list]])
                result[name] = b"".join(rows[first-1:node.end_lineno])
                visit(node.body, (*prefix, node.name))
    visit(tree.body, ())
    return result


def workflow_inverse(capture):
    original_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-typed-triangle.yml"
    current_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-acquire.yml"
    original = capture(original_path, dict(bytes=184774,
        sha256="165f3c3beddf18485182f3db2ba17f4e78208c0b081c12de9d1ba4b1428d4fb6"))
    current = capture(current_path)
    ledger_raw = capture(DIRECTORY / "workflow-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.publicacquire2440.complete-workflow-inverse.v1"
         and ledger["original_path"] == str(original_path.relative_to(ROOT))
         and ledger["current_path"] == str(current_path.relative_to(ROOT))
         and ledger["original"] == identity(original) and ledger["current"] == identity(current)
         and ledger["original_assertion_count"] == 1284
         and ledger["all_original_source_toolchain_cold_artifact_predicates_preserved"]
         and ledger["all_original_typed2440_source_and_unchanged_parent_fields_retained"]
         and not ledger["numerical_qualification_transferred"],
         "entire fixed1284-assertion workflow and every explicit executable successor edit")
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
    need(derived == current, "every workflow byte equals its complete inherited derivation")
    inverse = current
    for at, a, b in reversed(positions):
        need(inverse[at:at+len(b)] == b, "each exact whole-workflow inverse position")
        inverse = inverse[:at] + a + inverse[at+len(b):]
    need(inverse == original, "every byte of the complete original workflow restored")
    assertions = lambda raw: sum(line.lstrip().startswith(b"assert ") for line in raw.splitlines())
    need(assertions(original) == 1284 and assertions(current) == ledger["current_assertion_count"]
         and assertions(current) > 1284, "all old1284 and additional whole typed union predicates")
    for relative in (*OWN, *PINS, str((DIRECTORY / "workflow-edits.json").relative_to(ROOT)),
                     str(current_path.relative_to(ROOT))):
        need(relative.startswith(("tools/", "tests/", ".github/workflows/", "reports/f32_public_ad_lifecycle_v3/public-reference49704851847/")),
             "every fixed input is covered by the complete checkout and archive roots")
    need(b"            tools\n            tests\n            compatibility\n            validation\n            .github/workflows\n" in current
         and b"--include workspace/tools --include workspace/tests --include workspace/compatibility --include workspace/validation --include workspace/.github/workflows" in current,
         "the checkout and archive both retain every complete current and inherited fixed source")
    need(b"            reports/f32_public_ad_lifecycle_v3/public-reference49704851847\n" in current
         and b"--include workspace/reports/f32_public_ad_lifecycle_v3/public-reference49704851847" in current,
         "the complete actual-artifact diagnostic required by the native source patch is checked out and archived")
    return dict(original=identity(original), current=identity(current), ledger=identity(ledger_raw),
        whole_original_workflow_inverse=True, exact_positive_edits=len(ledger["edits"]),
        original_assertion_count=1284, current_assertion_count=assertions(current),
        all_original_source_toolchain_cold_artifact_predicates_preserved=True,
        all_current_and_inherited_source_paths_covered_by_checkout_and_archive=True,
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
        before = path.lstat()
        need(path.is_file() and not path.is_symlink() and before.st_nlink == 1,
             "ordinary complete single-link source input")
        raw = path.read_bytes()
        after = path.lstat()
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
         "exact five new complete source and cold producers")
    for relative in OWN:
        raw = capture(ROOT / relative)
        compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    for relative, pin in PINS.items():
        raw = capture(ROOT / relative, dict(sha256=pin))
        if relative.endswith(".py"):
            compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    need(len(PINS) == 15, "four current, five parent, four native patch, one workflow and one actual diagnostic")
    workflow_proof = workflow_inverse(capture)
    parent_raw = capture(args.parent_report)
    parent = json.loads(parent_raw)
    need(parent["schema"] == "heptatorch.nested-options-int32-public-ad-typed-triangle.preflight.v2"
         and parent["status"] == "PASS_COMPLETE2440_TYPED_TRIANGLE_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"] == parent["fixed_parent_python_source_count"] == 5
         and parent["fixed_source_input_count"] == 19
         and (parent["final_functions"], parent["parent_functions"], parent["donor_functions"],
              parent["common_functions"], parent["intermediate_functions"]) == (2440, 2413, 2435, 2409, 2439)
         and parent["changed_parent_functions"] == 5 and parent["added_functions"] == 27
         and parent["unchanged_parent_functions"] == 2408
         and parent["changed_intermediate_functions"] == 4
         and parent["added_to_intermediate_functions"] == 1
         and parent["complete_original1025_workflow_inverse"]["whole_original_workflow_inverse"]
         and parent["complete_original1025_workflow_inverse"]["original_assertion_count"] == 1025
         and parent["complete_original1025_workflow_inverse"]["current_assertion_count"] == 1284
         and parent["original_source_control_count"] == 6 and parent["clone_source_control_count"] == 7
         and parent["source_arithmetic_scalar_cases"] == 21561
         and parent["complete_original_source_controls_and_all_native_populations_preserved"]
         and parent["complete_pool_policy_count"] == 12
         and parent["complete_Owner_function_count"] == 10 and parent["complete_Owner_import_count"] == 19
         and parent["complete_clone_planner_and_all_four_private_binary_helpers_preserved_required"]
         and parent["complete_original_view_first_binding_scatter_and_IEEE_regions_preserved"]
         and parent["original_resource_limits_bytes"] == [20 << 20, 128 << 20]
         and parent["original_resource_comparisons_unchanged"]
         and parent["original4944_and906_and_both12_resource_gates_required"]
         and parent["typed2440_complete_actual_reference_native_owner_and_resource_populations_required"]
         and parent["direct_noncontiguous_leaf_implementation_still_missing"],
         "entire original2440 source controls, direct-origin contract, clone arithmetic, Owner and resource obligations")
    need(parent["source_only"] and parent["entire_receiving_source_not_yet_composed"]
         and not any(parent[name] for name in (
             "compiler_executed", "native_executed", "actual_Torch_executed", "mixed_operation_graphs_qualified",
             "typed_triangle_gradients_qualified", "Int32_autograd_qualified", "old_image_evidence_transferred",
             "runtime_qualified", "full_pytorch_rewrite_complete")),
         "the whole original preflight grants no current numeric qualification")
    for path, fact in parent["complete_inputs"].items():
        capture(path, fact)
    composer = load(DIRECTORY / "compose.py", "publicacquire2440_complete_source_preflight")
    static = composer.check_sources()
    need(static["schema"] == "heptatorch.nested-options-int32-public-ad-acquire.source-controls.v1"
         and static["status"] == "PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_CONTROLS"
         and static["functions"] == static["parent_functions"] == 2440
         and static["changed_parent_functions"] == list(composer.CHANGED) == ["f32_public_ad_v2_command"]
         and static["added_functions"] == list(composer.ADDED) == []
         and canonical(static["complete_original_typed2440_source_controls"]) ==
             canonical(parent["complete_native_source_preflight"])
         and static["complete_original2440_source_inverse_still_required"]
         and static["original_all_getters_and_existing_acquire_and_drop_bodies_unchanged"]
         and static["complete_original_clone_planner_and_Owner10_19_preserved"]
         and static["complete_original_typed_direct_and_view_scatter_IEEE_bodies_preserved"]
         and static["all_original_resource_limits_and_numerical_populations_required"]
         and static["direct_noncontiguous_leaf_implementation_still_missing"]
         and static["source_only"] and not any(static[name] for name in (
             "native_built", "native_executed", "actual_Torch_executed", "runtime_qualified",
             "full_pytorch_rewrite_complete")),
         "the whole original source preflight is retained alongside one zero-addition current dispatcher patch")
    for path, fact in static["inputs"].items():
        capture(path, fact)
    extension = static["complete_public_acquire_source_controls"]
    need(extension["status"] == "PASS_COMPLETE_F32_EXPLICIT_PUBLIC_ACQUIRE_SOURCE_INVERSES"
         and set(extension["complete_function_inverses"]) == {"f32_public_ad_v2_command"}
         and all(row["complete_function_inverse"] for row in extension["complete_function_inverses"].values())
         and len(extension["complete_typed_outer_and_F32_fallback"]) == 2
         and extension["native_contract"]["opcode"] == 221 and extension["native_contract"]["version"] == 2
         and extension["native_contract"]["action"] == 12
         and extension["native_contract"]["additional_owned_references"] == 1
         and extension["native_contract"]["rank_domain"] == [2, 3, 4]
         and extension["native_contract"]["dtype"] == 0
         and extension["native_contract"]["getter91_unchanged"]
         and extension["native_contract"]["getter217v2_action2_unchanged"]
         and extension["native_contract"]["getter221v2_action2_unchanged"]
         and extension["native_contract"]["typed_v1_and_v3_getters_unchanged"]
         and extension["native_contract"]["old_action11_refusal_unchanged"]
         and extension["native_contract"]["opcode217_action12_still_refused"]
         and extension["native_contract"]["public_acquire_implementation_reused_unchanged"]
         and extension["native_contract"]["whole_Owner_clone_and_commit_rollback_unchanged"],
         "the exact additional-owned-reference protocol, unchanged publication and complete native routing")
    builder = load(DIRECTORY / "derive.py", "publicacquire2440_whole_builder_inverse")
    body, builder_proof = builder.derive()
    need(identity(body) == dict(bytes=41502,
             sha256="9a68bfc093326f0817ee5d8b0cc10a3a070104cbc2d3f19a5efaaf3773e24269")
         and builder_proof["complete_original_source_inverse"] and len(builder_proof["edits"]) == 11
         and canonical(builder_proof["previous_builder_derivation"]) ==
             canonical(parent["complete_builder_derivation"])
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["entire_typed2440_builder_and_every_original_ancestor_reconstructed"]
         and builder_proof["complete_original2440_source_and_full_admission_reexecuted"]
         and builder_proof["complete_original2440_source_inverse_required"]
         and builder_proof["original_getters_and_original_public_lifetime_bodies_unchanged_required"]
         and builder_proof["all_original_typed_binary_layout_reduction_clone_and_Owner_obligations_retained"]
         and builder_proof["intermediate_typed2440_original_F32_body_claims_scoped_without_weakening_predicates"]
         and builder_proof["original_exact720_three_owned_references_and_all_complete_populations_required"]
         and builder_proof["all_original_resource_limits_and_numerical_populations_required"]
         and builder_proof["original20MiB_and128MiB_limits_unchanged_required"]
         and not builder_proof["numerical_qualification_transferred"],
         "entire original39779-byte cold coordinator with all process predicates and the exact final source layer")
    previous_builder = load(CURRENT / "nested_options_int32_public_ad_typed_triangle_v1/derive.py",
                            "publicacquire2440_original_builder_for_whole_helpers")
    original_builder, original_proof = previous_builder.derive()
    need(identity(original_builder) == dict(bytes=39779,
             sha256="ef1b42ae303283accfe8d59fec88f36bc5f756776df481eb7af7d5dafe3cb4d7")
         and canonical(original_proof) == canonical(builder_proof["previous_builder_derivation"]),
         "every original builder byte and its entire original derivation")
    binding = load(HERE / "binding.py", "publicacquire2440_whole_artifact_reader")
    inverse = binding.BINDING_DERIVATION
    need(identity(binding._derived) == dict(bytes=61104,
             sha256="8201e7d5565f3f9ba92cee6d3e72727527593616ada155772dab732374460359")
         and identity(binding._original_bytes) == dict(bytes=52313,
             sha256="d2ac8d1536af40e1678e5edc96583f567f19fe98a9241c2ffa6ded55b85cd41b")
         and binding._inverse == binding._original_bytes
         and inverse["complete_original_source_inverse"] and len(inverse["explicit_edits"]) == 20
         and canonical(binding.INT32_PUBLIC_AD_TYPED_TRIANGLE_BINDING_DERIVATION) ==
             canonical(parent["complete_binding_derivation"])
         and inverse["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and inverse["complete_original_typed2440_and_every_ancestor_admission_reexecuted"]
         and inverse["complete_original2440_source_inverse_required"]
         and inverse["complete_original2440_admission_equal_without_omitting_fields"]
         and inverse["intermediate_typed2440_original_F32_body_claims_scoped_without_weakening_predicates"]
         and inverse["original_getters_and_existing_acquire_and_drop_bodies_unchanged_required"]
         and inverse["original_exact720_count3_and_three_release_populations_required"]
         and inverse["all_original_typed_binary_layout_reduction_clone_and_Owner_obligations_retained"]
         and inverse["all_original_resource_limits_and_numerical_populations_required"]
         and inverse["original20MiB_and128MiB_limits_unchanged_required"]
         and not inverse["numerical_qualification_transferred"]
         and binding.PROFILES == {"nestedint32publicadacquire_2440":
                                  {"functions": 2440, "prefix": "hianestedint32publicadacquire"}}
         and composer.ARGUMENTS == ("parent", "parent_admission"),
         "all original source/artifact/cold predicates and explicit full original2440/new successor binding")
    helper_identities = {}
    for label, original, current, names in (
        ("builder", original_builder, body,
         ("dump", "main.save", "main.capture", "main.child_report", "main.run", "main.source", "main.stage")),
        ("binding", binding._original_bytes, binding._derived,
         ("need", "identity", "read", "load", "Inputs", "reader")),
    ):
        before, after = whole_definitions(original), whole_definitions(current)
        for name in names:
            need(name in before and name in after and before[name] == after[name],
                 "whole original source/process/artifact helper unchanged: " + label + "." + name)
            helper_identities[label + "." + name] = identity(before[name])
    need(len(helper_identities) == 13, "all seven coordinator and six artifact helper definitions unchanged")
    for name, raw in (("whole-public-acquire2440-builder", body), ("whole-public-acquire2440-reader", binding._derived)):
        compile(ast.parse(raw, filename=name), name, "exec", dont_inherit=True, optimize=0)
    need(canonical(composer.check_sources()) == canonical(static),
         "all complete native-source proofs remain identical after every whole adapter import")
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "every complete source/preflight input unchanged")
    report = dict(
        schema="heptatorch.nested-options-int32-public-ad-acquire.preflight.v1",
        status="PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, fixed_source_input_count=15, fixed_parent_python_source_count=5,
        final_functions=2440, parent_functions=2440, changed_parent_functions=1,
        added_functions=0, unchanged_parent_functions=2439,
        complete_original_typed2440_preflight=parent,
        complete_original_typed2440_preflight_identity=identity(parent_raw),
        complete_original1284_workflow_inverse=workflow_proof,
        complete_builder_derivation=builder_proof, complete_binding_derivation=inverse,
        complete_native_source_preflight=static,
        complete_original_helper_definitions=helper_identities, complete_original_helper_definition_count=13,
        original_rejected_source_controls=parent["original_rejected_source_controls"],
        clone_rejected_source_controls=parent["clone_rejected_source_controls"],
        original_source_control_count=6, clone_source_control_count=7, source_arithmetic_scalar_cases=21561,
        complete_original_source_controls_and_all_native_populations_preserved=True,
        complete_pool_policy_count=12, complete_Owner_function_count=10, complete_Owner_import_count=19,
        complete_original_typed2440_source_inverse_still_required=True,
        original_all_getters_and_existing_acquire_and_drop_bodies_unchanged=True,
        original_exact720_count3_and_three_releases_retained=True,
        original_temporary_getters_must_acquire_only_their_own_additional_references=True,
        complete_original_typed_direct_and_view_scatter_IEEE_bodies_preserved=True,
        direct_noncontiguous_leaf_implementation_still_missing=True,
        original_resource_limits_bytes=[20 << 20, 128 << 20],
        original_resource_comparisons_unchanged=True,
        original4944_and906_and_both12_resource_gates_required=True,
        all_original2440_and720_and5436_same_image_populations_required=True,
        complete_inputs=inputs, entire_receiving_source_not_yet_composed=True,
        source_only=True, compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        mixed_operation_graphs_qualified=False, typed_triangle_gradients_qualified=False,
        public_reference_lifetimes_qualified=False, Int32_autograd_qualified=False,
        old_image_evidence_transferred=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in (
        "status", "own_python_source_count", "final_functions", "parent_functions",
        "complete_original_helper_definition_count")}, sort_keys=True))



if __name__ == "__main__":
    main()
