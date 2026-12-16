#!/usr/bin/env python3
"""Retain the whole acquire2440 preflight and all full-source comparison, builder and reader inverses."""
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
DIRECTORY = CURRENT / "nested_options_int32_compare_v1"
OWN = [
    "tools/current_runtime/nested_options_int32_compare_v1/compose.py",
    "tools/current_runtime/nested_options_int32_compare_v1/derive.py",
    "tools/current_runtime/nested_options_int32_compare_v1/build.py",
    "tests/nested_options_int32_compare_v1/binding.py",
    "tests/nested_options_int32_compare_v1/preflight.py"
]
PINS = {
    "tools/current_runtime/nested_options_int32_compare_v1/compose.py": "d89dbb5bc222ebf73fdc043aac6162ee2dbd42170859b25db2b27efe61f18168",
    "tools/current_runtime/nested_options_int32_compare_v1/derive.py": "461094aa8ed4f6acba12b36d50fabc2bc6dfd34a201bbf709826921083441cc0",
    "tools/current_runtime/nested_options_int32_compare_v1/build.py": "cff03d2d14f39b5a74074db3d829169745a1ab5f6be0b5a113b72add4cb367e8",
    "tests/nested_options_int32_compare_v1/binding.py": "216d6bb3c8b9335834595ddca34f210b18c9eeba104a37eba10e12cfccfc76ac",
    "tools/current_runtime/nested_options_int32_public_ad_acquire_v1/compose.py": "e91b5cdd3e4915b5bdfd246296977c72c4b664c81dda9ef672914c1b5b38c303",
    "tools/current_runtime/nested_options_int32_public_ad_acquire_v1/derive.py": "37c9c2357a987fecdba6b74089be982b47b1b69c988f38f26a33762e7b381a9e",
    "tools/current_runtime/nested_options_int32_public_ad_acquire_v1/build.py": "2f8c0e9c21c6ac36454c1d9d210785ff8d78d2c33b0331fbc9a14230c3319313",
    "tests/nested_options_int32_public_ad_acquire_v1/binding.py": "fb00274a69bf6e23fa81ac1a94d8b75da0aa318f9f41748a644e2c821ea89df1",
    "tests/nested_options_int32_public_ad_acquire_v1/preflight.py": "56456c8991a9a6c3faddfe99d5bc3d7919cb20e1d97c7488848b0957329189ef",
    ".github/workflows/hia-nested-options-int32-public-ad-acquire.yml": "5f1da438c66fd95784dec3d9d2d62abb1905bc40a8931fcf7a09a4ec4372e205",
    "tools/current_runtime/rankn_int32_compare_v1/kernels.hepta": "fa646523bf0cac28e01161a0948c0a4a856bee47fe9b6bf31c73786be8f82097",
    "tools/current_runtime/rankn_int32_compare_v1/command.hepta": "b2f79542c62b9ad2e0b5f7dd841f652868bb41a3134cf61914ad35d656510263",
    "tools/current_runtime/rankn_int32_compare_v1/source-edits.json": "24cbd1872d52bad87015084cc68ae572da424a6f48b53780c83d07c40451d12d",
    "tools/current_runtime/rankn_int32_compare_v1/patch.py": "0beb86f328997ec2156ebe507ee422920092572d88d4456402fd15f339702c26",
    "tools/current_runtime/rankn_int32_compare_v1/README.md": "f86549d1099b26a72504b8b5d0fc43c17e54fe36615d63e48580c3c7288785c5",
    "tools/current_runtime/rankn_int32_compare_v1/PROTOCOL.md": "852d9f6e7bb01b525058e088e4e5d14500586a182ef55f0bebb65fb6152e7005"
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete2444 Int32 comparison preflight: " + reason)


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
    original_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-acquire.yml"
    current_path = ROOT / ".github/workflows/hia-nested-options-int32-compare.yml"
    original = capture(original_path, dict(bytes=205972,
        sha256="5f1da438c66fd95784dec3d9d2d62abb1905bc40a8931fcf7a09a4ec4372e205"))
    current = capture(current_path)
    ledger_raw = capture(DIRECTORY / "workflow-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.int32compare2444.complete-workflow-inverse.v1"
         and ledger["original_path"] == str(original_path.relative_to(ROOT))
         and ledger["current_path"] == str(current_path.relative_to(ROOT))
         and ledger["original"] == identity(original) and ledger["current"] == identity(current)
         and ledger["original_assertion_count"] == 1420
         and ledger["all_original_source_toolchain_cold_artifact_predicates_preserved"]
         and ledger["all_original_acquire2440_source_and_unchanged_parent_fields_retained"]
         and ledger["intermediate_acquire2440_and_final2444_fields_explicitly_separated"]
         and not ledger["numerical_qualification_transferred"],
         "whole fixed1420-assertion workflow and every explicit current cold-source edit")
    derived, positions = original, []
    for row in ledger["edits"]:
        a, b, count = row["before"].encode(), row["after"].encode(), row["count"]
        need(type(count) is int and count > 0 and a != b and derived.count(a) == count,
             "each exact positive complete workflow edit")
        cursor = 0
        for _ in range(count):
            at = derived.index(a, cursor)
            derived = derived[:at] + b + derived[at+len(a):]
            positions.append((at, a, b))
            cursor = at + len(b)
    need(derived == current, "every current workflow byte equals its whole inherited derivation")
    inverse = current
    for at, a, b in reversed(positions):
        need(inverse[at:at+len(b)] == b, "each exact complete workflow inverse position")
        inverse = inverse[:at] + a + inverse[at+len(b):]
    need(inverse == original, "every byte of the complete original workflow restored")
    assertions = lambda raw: sum(line.lstrip().startswith(b"assert ") for line in raw.splitlines())
    need(assertions(original) == 1420 and assertions(current) == ledger["current_assertion_count"]
         and assertions(current) > 1420, "all original1420 and additional current predicates")
    for relative in (*OWN, *PINS, str((DIRECTORY / "workflow-edits.json").relative_to(ROOT)),
                     str(current_path.relative_to(ROOT))):
        need(relative.startswith(("tools/", "tests/", ".github/workflows/")),
             "every new fixed input is covered by the complete checkout and archive roots")
    need(b"            tools\n            tests\n            compatibility\n            validation\n            .github/workflows\n" in current
         and b"--include workspace/tools --include workspace/tests --include workspace/compatibility --include workspace/validation --include workspace/.github/workflows" in current,
         "checkout and archive retain every complete current and inherited source")
    need(b"            reports/f32_public_ad_lifecycle_v3/public-reference49704851847\n" in current
         and b"--include workspace/reports/f32_public_ad_lifecycle_v3/public-reference49704851847" in current,
         "the exact ancestor native-acquire diagnostic is checked out and archived")
    return dict(original=identity(original), current=identity(current), ledger=identity(ledger_raw),
        whole_original_workflow_inverse=True, exact_positive_edits=len(ledger["edits"]),
        original_assertion_count=1420, current_assertion_count=assertions(current),
        all_original_source_toolchain_cold_artifact_predicates_preserved=True,
        all_current_and_inherited_source_paths_covered_by_checkout_and_archive=True,
        numerical_qualification_transferred=False)


def launcher_controls(build_raw, derive_raw, parent_derive_raw):
    tree = ast.parse(build_raw)
    targets = [node for node in tree.body if isinstance(node, ast.Assert)
               and "hexdigest" in ast.dump(node.test, include_attributes=False)]
    expected = ast.parse('assert hashlib.sha256(raw).hexdigest() == "461094aa8ed4f6acba12b36d50fabc2bc6dfd34a201bbf709826921083441cc0"').body[0]
    need(len(targets) == 1 and ast.dump(targets[0], include_attributes=False) ==
         ast.dump(expected, include_attributes=False),
         "the actual executable build launcher guard binds the current complete derive file")
    statement = compile(ast.Module(body=targets, type_ignores=[]),
                        "<actual-complete2444-build-launcher-guard>", "exec",
                        dont_inherit=True, optimize=0)
    exec(statement, {"hashlib":hashlib, "raw":derive_raw})
    rejected = []
    for label, raw in (("old-acquire2440-derive", parent_derive_raw),
                       ("changed-current-derive", derive_raw + b"\n")):
        try:
            exec(statement, {"hashlib":hashlib, "raw":raw})
        except AssertionError:
            rejected.append(label)
        else:
            raise ValueError("accepted wrong actual launcher dependency: " + label)
    expected_main = ast.parse('if __name__ == "__main__":\n    module.main()\n').body[0]
    need(ast.dump(tree.body[-1], include_attributes=False) ==
         ast.dump(expected_main, include_attributes=False),
         "the actual subprocess launcher executes the entire derived coordinator")
    return dict(actual_guard_AST=ast.dump(targets[0], include_attributes=False),
        current_derive_identity=identity(derive_raw),
        complete_actual_launcher_guard_executed=True, positive_current_guard=1,
        rejected_actual_launcher_dependencies=rejected, rejected_actual_launcher_dependency_count=2,
        entire_builder_or_native_executed_by_controls=False)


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
    need(len(PINS) == 16, "four current, five parent, six native files and one entire parent workflow")
    workflow_proof = workflow_inverse(capture)
    parent_raw = capture(args.parent_report)
    parent = json.loads(parent_raw)
    need(parent["schema"] == "heptatorch.nested-options-int32-public-ad-acquire.preflight.v1"
         and parent["status"] == "PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"] == parent["fixed_parent_python_source_count"] == 5
         and parent["fixed_source_input_count"] == 15
         and parent["final_functions"] == parent["parent_functions"] == 2440
         and (parent["changed_parent_functions"], parent["added_functions"],
              parent["unchanged_parent_functions"]) == (1, 0, 2439)
         and parent["complete_original1284_workflow_inverse"]["whole_original_workflow_inverse"]
         and parent["complete_original1284_workflow_inverse"]["original_assertion_count"] == 1284
         and parent["complete_original1284_workflow_inverse"]["current_assertion_count"] == 1420
         and parent["complete_original_helper_definition_count"] == 13
         and parent["original_source_control_count"] == 6 and parent["clone_source_control_count"] == 7
         and parent["source_arithmetic_scalar_cases"] == 21561
         and parent["complete_original_source_controls_and_all_native_populations_preserved"]
         and parent["complete_pool_policy_count"] == 12
         and parent["complete_Owner_function_count"] == 10 and parent["complete_Owner_import_count"] == 19
         and parent["complete_original_typed2440_source_inverse_still_required"]
         and parent["original_all_getters_and_existing_acquire_and_drop_bodies_unchanged"]
         and parent["original_exact720_count3_and_three_releases_retained"]
         and parent["original_temporary_getters_must_acquire_only_their_own_additional_references"]
         and parent["complete_original_typed_direct_and_view_scatter_IEEE_bodies_preserved"]
         and parent["original_resource_limits_bytes"] == [20 << 20, 128 << 20]
         and parent["original_resource_comparisons_unchanged"]
         and parent["original4944_and906_and_both12_resource_gates_required"]
         and parent["all_original2440_and720_and5436_same_image_populations_required"]
         and parent["direct_noncontiguous_leaf_implementation_still_missing"],
         "entire acquire2440 source controls, exact public references, Owner and resource obligations")
    need(parent["source_only"] and parent["entire_receiving_source_not_yet_composed"]
         and not any(parent[name] for name in (
             "compiler_executed", "native_executed", "actual_Torch_executed", "mixed_operation_graphs_qualified",
             "typed_triangle_gradients_qualified", "public_reference_lifetimes_qualified",
             "Int32_autograd_qualified", "old_image_evidence_transferred",
             "runtime_qualified", "full_pytorch_rewrite_complete")),
         "whole original preflight grants no current numerical qualification")
    for path, fact in parent["complete_inputs"].items():
        capture(path, fact)
    composer = load(DIRECTORY / "compose.py", "int32compare2444_complete_source_preflight")
    static = composer.check_sources()
    need(static["schema"] == "heptatorch.nested-options-int32-compare.source-controls.v1"
         and static["status"] == "PASS_COMPLETE2444_INT32_COMPARE_SOURCE_CONTROLS"
         and static["functions"] == 2444 and static["parent_functions"] == 2440
         and static["changed_parent_functions"] == list(composer.CHANGED) == ["rankn_i64_compare_command"]
         and static["added_functions"] == list(composer.ADDED) == [
             "rankn_int32_compare_combine", "rankn_int32_compare_fill",
             "rankn_int32_compare_tensor", "rankn_int32_compare_dispatch"]
         and canonical(static["complete_original_acquire2440_source_controls"]) ==
             canonical(parent["complete_native_source_preflight"])
         and static["complete_original2440_source_inverse_still_required"]
         and static["original_I64_comparison_math_and_Bool_layout_unchanged"]
         and static["complete_original_clone_planner_and_Owner10_19_preserved"]
         and static["complete_original_typed_direct_and_view_scatter_IEEE_bodies_preserved"]
         and static["all_original_resource_limits_and_numerical_populations_required"]
         and static["direct_noncontiguous_leaf_implementation_still_missing"]
         and static["source_only"] and not any(static[name] for name in (
             "native_built", "native_executed", "actual_Torch_executed",
             "runtime_qualified", "full_pytorch_rewrite_complete")),
         "whole original preflight plus four private signed32 comparison bodies")
    extension = static["complete_int32_comparison_source_controls"]
    need(extension["schema"] == "heptatorch.int32-compare.static-source.v1"
         and extension["status"] == "PASS_COMPLETE_INT32_COMPARE_SOURCE_INVERSES"
         and extension["functions"] == 2444 and extension["parent_functions"] == 2440
         and extension["parent_profile"] == "nestedint32publicadacquire_2440"
         and extension["new_opcodes"] == []
         and extension["whole_original_function_inverses"] == 4
         and extension["complete_original_I64_bodies"] == 12
         and extension["complete_existing_layout_and_constructor_bodies"] == 7
         and extension["existing_four_byte_available_inverse"]
         and extension["fixed_parent_helpers"] == 19
         and extension["rejected_source_control_count"] == len(extension["rejected_source_controls"]) == 9
         and extension["complete_prior_unary_source"]["rejected_source_control_count"] == 7
         and extension["old_I64_math_and_layout_unchanged"]
         and extension["complete_parent_reconstruction_required"]
         and not extension["parent_reconstructed_by_this_patch"],
         "all full source inverses, whole original bodies and nine plus seven rejected controls")
    for path, fact in static["inputs"].items():
        capture(path, fact)
    builder = load(DIRECTORY / "derive.py", "int32compare2444_whole_builder_inverse")
    body, builder_proof = builder.derive()
    need(identity(body) == dict(bytes=43322,
             sha256="5f809325dd4d99dba1340ca5eb9082968584d4c450a549759e424a9c7f69cae7")
         and builder_proof["complete_original_source_inverse"] and len(builder_proof["edits"]) == 12
         and canonical(builder_proof["previous_builder_derivation"]) ==
             canonical(parent["complete_builder_derivation"])
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["entire_acquire2440_builder_and_every_original_ancestor_reconstructed"]
         and builder_proof["complete_original2440_source_and_full_admission_reexecuted"]
         and builder_proof["complete_original2440_source_inverse_required"]
         and builder_proof["original_typed_and_acquire2440_stage_function_counts_retained"]
         and builder_proof["intermediate_original_typed2440_unchanged_body_count_explicitly_scoped"]
         and builder_proof["all_original_getter_VJP_clone_layout_reduction_and_resource_obligations_retained"]
         and builder_proof["all_original_I64_and_new_Int32_comparison_same_image_populations_required"]
         and builder_proof["original_I64_comparison_math_and_Bool_layout_bodies_unchanged_required"]
         and builder_proof["original_comparison24MiB6_allocation_failures_and6_recoveries_required"]
         and builder_proof["all_original_raw_Owner_and_private_reference_custody_required"]
         and not builder_proof["numerical_qualification_transferred"],
         "entire original41502-byte cold coordinator and the exact four-function successor")
    previous_builder = load(CURRENT / "nested_options_int32_public_ad_acquire_v1/derive.py",
                            "int32compare2444_original_builder_for_whole_helpers")
    original_builder, original_proof = previous_builder.derive()
    need(identity(original_builder) == dict(bytes=41502,
             sha256="9a68bfc093326f0817ee5d8b0cc10a3a070104cbc2d3f19a5efaaf3773e24269")
         and canonical(original_proof) == canonical(builder_proof["previous_builder_derivation"]),
         "every original acquire2440 builder byte and its entire derivation")
    binding = load(HERE / "binding.py", "int32compare2444_whole_artifact_reader")
    inverse = binding.BINDING_DERIVATION
    need(identity(binding._derived) == dict(bytes=69937,
             sha256="bbdd1681d4d2901cf8434d4571fb0f7721819fd835f5ccf50fdc1633f02f475f")
         and identity(binding._original_bytes) == dict(bytes=61104,
             sha256="8201e7d5565f3f9ba92cee6d3e72727527593616ada155772dab732374460359")
         and binding._inverse == binding._original_bytes
         and inverse["complete_original_source_inverse"] and len(inverse["explicit_edits"]) == 23
         and canonical(binding.INT32_PUBLIC_AD_ACQUIRE_BINDING_DERIVATION) ==
             canonical(parent["complete_binding_derivation"])
         and inverse["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and inverse["complete_original_acquire2440_and_every_ancestor_admission_reexecuted"]
         and inverse["complete_original2440_source_inverse_required"]
         and inverse["complete_original2440_admission_equal_without_omitting_fields"]
         and inverse["intermediate_original_typed2440_unchanged_body_count_explicitly_scoped"]
         and inverse["artifact_first_return_and_same_Inputs_candidate_ABI_unchanged"]
         and inverse["complete_actual_comparison_source_and_full_native_closures_bound"]
         and inverse["original_I64_comparison_math_and_Bool_layout_bodies_unchanged_required"]
         and inverse["all_original_I64_and_new_Int32_comparison_same_image_populations_required"]
         and inverse["original_comparison24MiB6_allocation_failures_and6_recoveries_required"]
         and inverse["all_original_typed_binary_layout_reduction_clone_acquire_and_Owner_obligations_retained"]
         and inverse["all_original_resource_limits_and_numerical_populations_required"]
         and not inverse["numerical_qualification_transferred"]
         and binding.PROFILES == {"nestedint32compare_2444":
                                  {"functions":2444, "prefix":"hianestedint32compare"}}
         and composer.ARGUMENTS == ("parent", "parent_admission"),
         "all original artifact, source, process and cold predicates with explicit complete current binding")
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
                 "entire original source/process/artifact helper unchanged: " + label + "." + name)
            helper_identities[label + "." + name] = identity(before[name])
    need(len(helper_identities) == 13, "all seven coordinator and six artifact helper definitions unchanged")
    for name, raw in (("whole-int32compare2444-builder", body),
                      ("whole-int32compare2444-reader", binding._derived)):
        tree = ast.parse(raw, filename=name)
        compile(tree, name, "exec", dont_inherit=True, optimize=0)
        expected_main = ast.parse('if __name__ == "__main__":\n    main()\n').body[0]
        need(ast.dump(tree.body[-1], include_attributes=False) ==
             ast.dump(expected_main, include_attributes=False),
             "entire executable cold and artifact reader retains the actual main guard")
    inherited_names = sorted({node.id for node in ast.walk(ast.parse(binding._derived))
                             if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)
                             and node.id.endswith("BINDING_DERIVATION")})
    need(len(inherited_names) == 18
         and all(hasattr(binding, name) for name in inherited_names),
         "all eighteen actual complete reader derivation variables are supplied")
    launcher = launcher_controls(capture(DIRECTORY / "build.py"),
        capture(DIRECTORY / "derive.py"),
        capture(CURRENT / "nested_options_int32_public_ad_acquire_v1/derive.py"))
    need(canonical(composer.check_sources()) == canonical(static),
         "all full native-source proofs remain equal after every whole adapter import")
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "every complete source/preflight input unchanged")
    report = dict(
        schema="heptatorch.nested-options-int32-compare.preflight.v1",
        status="PASS_COMPLETE2444_INT32_COMPARE_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, fixed_source_input_count=16, fixed_parent_python_source_count=5,
        final_functions=2444, parent_functions=2440, changed_parent_functions=1,
        added_functions=4, unchanged_parent_functions=2439,
        complete_original_acquire2440_preflight=parent,
        complete_original_acquire2440_preflight_identity=identity(parent_raw),
        complete_original1420_workflow_inverse=workflow_proof,
        complete_builder_derivation=builder_proof, complete_binding_derivation=inverse,
        complete_native_source_preflight=static, complete_actual_launcher_controls=launcher,
        complete_original_helper_definitions=helper_identities, complete_original_helper_definition_count=13,
        complete_defined_reader_derivation_names=inherited_names,
        original_rejected_source_controls=parent["original_rejected_source_controls"],
        clone_rejected_source_controls=parent["clone_rejected_source_controls"],
        comparison_rejected_source_controls=extension["rejected_source_controls"],
        original_source_control_count=6, clone_source_control_count=7,
        comparison_source_control_count=9, prior_unary_source_control_count=7,
        source_arithmetic_scalar_cases=21561,
        complete_original_source_controls_and_all_native_populations_preserved=True,
        complete_pool_policy_count=12, complete_Owner_function_count=10, complete_Owner_import_count=19,
        complete_original_acquire2440_source_inverse_still_required=True,
        original_all_getters_and_existing_acquire_and_drop_bodies_unchanged=True,
        original_exact720_count3_and_three_releases_retained=True,
        complete_original_typed_direct_and_view_scatter_IEEE_bodies_preserved=True,
        direct_noncontiguous_leaf_implementation_still_missing=True,
        mixed_dtype_comparison_promotion_still_missing=True,
        original_resource_limits_bytes=[20 << 20, 128 << 20],
        original_comparison_resource_limit_bytes=24 << 20,
        original_resource_comparisons_unchanged=True,
        full_original_I64_comparison2566_inputs15396_calls_required=True,
        full_original_I64_comparison8_raw_controls_required=True,
        original_comparison6_allocation_failures_and6_recoveries_required=True,
        full_new_Int32_comparison_Bool_layout_Owner_and_resource_gates_required=True,
        all_original_acquire2440_populations_required_on_this_successor=True,
        complete_inputs=inputs, entire_receiving_source_not_yet_composed=True,
        source_only=True, compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        mixed_operation_graphs_qualified=False, typed_triangle_gradients_qualified=False,
        public_reference_lifetimes_qualified=False, Int32_autograd_qualified=False,
        Int32_comparison_numerical_populations_qualified=False,
        old_image_evidence_transferred=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in (
        "status", "own_python_source_count", "final_functions", "parent_functions",
        "comparison_source_control_count", "complete_original_helper_definition_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
