#!/usr/bin/env python3
"""Retain the complete1025-assertion workflow and all source controls before the typed union cold build."""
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
DIRECTORY = CURRENT / "nested_options_int32_public_ad_typed_triangle_v1"
OWN = (
    "tools/current_runtime/nested_options_int32_public_ad_typed_triangle_v1/compose.py",
    "tools/current_runtime/nested_options_int32_public_ad_typed_triangle_v1/derive.py",
    "tools/current_runtime/nested_options_int32_public_ad_typed_triangle_v1/build.py",
    "tests/nested_options_int32_public_ad_typed_triangle_v1/binding.py",
    "tests/nested_options_int32_public_ad_typed_triangle_v1/preflight.py",
)
PINS = {
    "tools/current_runtime/nested_options_int32_public_ad_typed_triangle_v1/compose.py": "bd3d5b23687a0af2dd7af3b947f4051931054087e68668f68ddad627d0589578",
    "tools/current_runtime/nested_options_int32_public_ad_typed_triangle_v1/derive.py": "e7ba09f0684f14d48cff95a6abae8dd1201f45a6b2d52502d4151cc98666ee55",
    "tools/current_runtime/nested_options_int32_public_ad_typed_triangle_v1/build.py": "a525ac11a632b2c57be820d4660d656c88fa249bc432ddf706daa8d5a3df4a2b",
    "tests/nested_options_int32_public_ad_typed_triangle_v1/binding.py": "4c5e72a947353e1aec297dd970e6159228528b79109a4f931aaa0b3f027b32ad",
    "tools/current_runtime/nested_options_int32_public_ad_clone_v1/compose.py": "25649c8edbcd559fdf8ec108019d9f6f51ef8d2d563033b9f278cc1a5e7b26ef",
    "tools/current_runtime/nested_options_int32_public_ad_clone_v1/derive.py": "3565cdee8ba9fc426a1d11629612b76160ca9ac8a7955c29e848af0e94b49d24",
    "tools/current_runtime/nested_options_int32_public_ad_clone_v1/build.py": "090b6fcd15b33b1f72df546707a775c68e3ee18810bdcf6f94d23f3d01112694",
    "tests/nested_options_int32_public_ad_clone_v1/binding.py": "1aed765acdf2806aeb95a170ad20a4b6746c3dc3499234b06e8e41fdfbc4b150",
    "tests/nested_options_int32_public_ad_clone_v1/preflight.py": "38c7747aad7d8c7445f4c85054ba5def5e35e0ba8cae3bcc53de07a40ea7ab13",
    "tools/current_runtime/typed_triangle60011_v2/kernels.hepta": "6fb91b8175bceb14fd15651678d20f1d63d74409c4e95d7d625823d4bd356f7e",
    "tools/current_runtime/typed_triangle60011_v2/gateways.hepta": "f998d173d7f1aa8cacedd9a998bd30c32beb42edf5a684225ac68bdd91a94982",
    "tools/current_runtime/typed_triangle60011_v2/source-edits.json": "2a5f2781c68083a5a1299a4505ad4d6cb1bb75dc78d201fec6676a47af26bb2a",
    "tools/current_runtime/typed_triangle60011_v2/compose.py": "d384142785b717fee07654aa81c9bb9d4813968134cd9e9ea0dc250fec424c6f",
    ".github/workflows/hia-nested-options-int32-public-ad-clone.yml": "3f263bba5383fc0b3a8c331e08325fa2b954f993f4c216ba96a09d686db7dbe0",
    "tools/current_runtime/nested_options_int32_public_ad_typed_triangle_base_v1/compose.py": "964a11280479cc2fdeb0b21d6ac43343102276a7949e0e5623c2c903663a74a5",
    "tools/current_runtime/typed_triangle60011_direct_v1/patch.py": "f90459b793fb3c97d4a6616b39e136e81c7ae0dcd446bd44a8a68ec3a1551d5a",
    "tools/current_runtime/typed_triangle60011_direct_v1/changes.hepta": "9c21f609e57f2f2384db0c3ea285927ac342dab2bb2939199fa72d4f9b0548a4",
    "tools/current_runtime/typed_triangle60011_direct_v1/source-edits.json": "1210d86b42dbee195a64441e14db3b4059f29ef7a4e69070197e64be0e0e1a8b",
    "tools/current_runtime/typed_triangle60011_direct_v1/README.md": "1e7e3d0a074eb6ff2d3aef943b01d393d3d540d4fbf6ce1bd55e48625320aeb4"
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
    original_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-clone.yml"
    current_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-typed-triangle.yml"
    original = capture(original_path, dict(bytes=145512,
        sha256="3f263bba5383fc0b3a8c331e08325fa2b954f993f4c216ba96a09d686db7dbe0"))
    current = capture(current_path)
    ledger_raw = capture(DIRECTORY / "workflow-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.typedtriangle2440.complete-workflow-inverse.v2"
         and ledger["original_path"] == str(original_path.relative_to(ROOT))
         and ledger["current_path"] == str(current_path.relative_to(ROOT))
         and ledger["original"] == identity(original) and ledger["current"] == identity(current)
         and ledger["original_assertion_count"] == 1025
         and ledger["all_original_source_toolchain_cold_artifact_predicates_preserved"]
         and ledger["all_original_clone_source_and_unchanged_parent_fields_retained"]
         and not ledger["numerical_qualification_transferred"],
         "entire fixed1025-assertion workflow and every explicit executable successor edit")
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
    need(assertions(original) == 1025 and assertions(current) == ledger["current_assertion_count"]
         and assertions(current) > 1025, "all old1025 and additional whole typed union predicates")
    for relative in (*OWN, *PINS, str((DIRECTORY / "workflow-edits.json").relative_to(ROOT)),
                     str(current_path.relative_to(ROOT))):
        need(relative.startswith(("tools/", "tests/", ".github/workflows/")),
             "every fixed input is covered by the complete checkout and archive roots")
    need(b"            tools\n            tests\n            compatibility\n            validation\n            .github/workflows\n" in current
         and b"--include workspace/tools --include workspace/tests --include workspace/compatibility --include workspace/validation --include workspace/.github/workflows" in current,
         "the checkout and archive both retain every complete current and inherited fixed source")
    return dict(original=identity(original), current=identity(current), ledger=identity(ledger_raw),
        whole_original_workflow_inverse=True, exact_positive_edits=len(ledger["edits"]),
        original_assertion_count=1025, current_assertion_count=assertions(current),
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
         "exact five complete current source and cold producers")
    for relative in OWN:
        raw = capture(ROOT / relative)
        compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    for relative, pin in PINS.items():
        raw = capture(ROOT / relative, dict(sha256=pin))
        if relative.endswith(".py"):
            compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    need(len(PINS) == 19, "four current, five whole clone, four unchanged donor, one workflow, one whole2439 constructor and four direct-first inputs")
    workflow_proof = workflow_inverse(capture)
    parent_raw = capture(args.parent_report)
    parent = json.loads(parent_raw)
    need(parent["schema"] == "heptatorch.nested-options-int32-public-ad-clone.preflight.v1"
         and parent["status"] == "PASS_COMPLETE2413_CLONE_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"] == parent["fixed_parent_python_source_count"] == 5
         and parent["fixed_source_input_count"] == 13
         and parent["final_functions"] == parent["parent_functions"] == 2413
         and parent["changed_function"] == "storage_capacity"
         and parent["changed_parent_functions"] == 1 and parent["added_functions"] == 0
         and parent["unchanged_parent_functions"] == 2412
         and parent["complete_original913_workflow_inverse"]["whole_original_workflow_inverse"]
         and parent["complete_original913_workflow_inverse"]["original_assertion_count"] == 913
         and parent["complete_original913_workflow_inverse"]["current_assertion_count"] == 1025
         and parent["complete_original_six_control_source_bytes_unchanged"]
         and parent["original_rejected_source_control_count"] == len(parent["original_rejected_source_controls"]) == 6
         and parent["clone_rejected_source_control_count"] == len(set(parent["clone_rejected_source_controls"])) == 7
         and parent["source_arithmetic_scalar_cases"] == 21561
         and parent["original_all_parent_source_controls_preserved"]
         and parent["complete_pool_policy_count"] == 12
         and parent["complete_Owner_function_count"] == 10 and parent["complete_Owner_import_count"] == 19
         and parent["original_resource_limits_bytes"] == [20 << 20, 128 << 20]
         and parent["original_resource_comparisons_unchanged"]
         and parent["complete_actual_original2413_and_all_ancestor_inverses_required"]
         and parent["original4944_and906_and_both12_resource_gates_required"],
         "every original source control, planner arithmetic, Owner and complete resource obligation")
    need(parent["entire_receiving_source_not_yet_composed"] and parent["source_only"]
         and not any(parent[name] for name in (
             "compiler_executed","native_executed","actual_Torch_executed","mixed_operation_graphs_qualified",
             "Int32_autograd_qualified","old_image_evidence_transferred","runtime_qualified",
             "full_pytorch_rewrite_complete")), "entire original source-only scope remains explicit")
    for path, fact in parent["complete_inputs"].items():
        capture(path, fact)
    composer = load(DIRECTORY / "compose.py", "typedtriangle2440_complete_source_preflight")
    static = composer.check_sources()
    need(static["schema"] == "heptatorch.nested-options-int32-public-ad-typed-triangle.source-controls.v2"
         and static["status"] == "PASS_COMPLETE2440_TYPED_TRIANGLE_SOURCE_CONTROLS"
         and (static["functions"], static["parent_functions"], static["donor_functions"], static["common_functions"])
             == (2440, 2413, 2435, 2409)
         and canonical(static["complete_clone2413_source_controls"]) ==
             canonical(parent["complete_native_source_preflight"])
         and static["complete_source_inverses_still_required"]
         and len(static["added_functions"]) == 27 and len(static["changed_parent_functions"]) == 5
         and static["added_functions"] == list(composer.ADDED)
         and static["changed_parent_functions"] == list(composer.CHANGED)
         and static["retained_private_binary_layout_functions"] == list(composer.LAYOUT_ADDED)
         and len(composer.LAYOUT_ADDED) == 4
         and static["receiving_common_function_differences"] == ["storage_capacity", "rankn_int32_binary_tensor"]
         and static["complete_original_clone_planner_and_Owner10_19_preserved"]
         and static["intermediate2439_original_typed11_helpers10_clones5_fallbacks_preserved"]
         and static["all_original_resource_limits_and_numerical_populations_required"]
         and static["intermediate_functions"] == 2439
         and static["changed_intermediate2439_functions"] == list(composer.DIRECT_CHANGED)
         and static["added_to_intermediate2439_functions"] == list(composer.DIRECT_ADDED)
         and static["complete_original_view_first_binding_scatter_and_IEEE_regions_preserved"]
         and static["no_separate2439_cold_build_required"]
         and static["direct_noncontiguous_leaf_implementation_still_missing"],
         "complete original clone controls, exact typed donor and both explicit receiving differences")
    intermediate = static["complete_intermediate2439_source_controls"]
    direct = static["complete_direct_first_source_controls"]
    need(intermediate["schema"] == "heptatorch.nested-options-int32-public-ad-typed-triangle.source-controls.v1"
         and intermediate["status"] == "PASS_COMPLETE2439_TYPED_TRIANGLE_SOURCE_CONTROLS"
         and intermediate["functions"] == 2439
         and intermediate["added_functions"] == list(composer.ADDED[:-1])
         and intermediate["changed_parent_functions"] == list(composer.CHANGED)
         and intermediate["complete_original_typed11_helpers10_clones5_fallbacks_preserved"]
         and intermediate["complete_source_inverses_still_required"]
         and canonical(intermediate["complete_clone2413_source_controls"]) ==
             canonical(static["complete_clone2413_source_controls"])
         and canonical(intermediate["complete_typed2435_source_controls"]) ==
             canonical(static["complete_typed2435_source_controls"])
         and not intermediate["native_built"] and not intermediate["runtime_qualified"],
         "every original2439 static predicate is retained as an explicitly scoped intermediate")
    need(direct["status"] == "PASS_COMPLETE_TYPED_DIRECT_FIRST_SOURCE_INVERSES"
         and direct["functions"] == 2440 and direct["parent_functions"] == 2439
         and direct["changed_functions"] == list(composer.DIRECT_CHANGED)
         and direct["added_functions"] == list(composer.DIRECT_ADDED)
         and len(direct["complete_function_inverses"]) == 4
         and all(row["complete_function_inverse"] for row in direct["complete_function_inverses"].values())
         and direct["complete_original_backward_regions_preserved"]
         and direct["source_only"] and not direct["native_executed"]
         and not direct["actual_Torch_executed"] and not direct["runtime_qualified"],
         "every direct-first whole function inverse and inherited view/IEEE source region")
    donor = static["complete_typed2435_source_controls"]
    need(donor["schema"] == "heptatorch.typed-triangle60011-v2.source-controls.v1"
         and donor["status"] == "PASS_COMPLETE_TYPED_TRIANGLE_SOURCE_CONTROLS"
         and donor["functions"] == 2435 and donor["parent_functions"] == 2409
         and donor["authored_functions"] == 11 and donor["cloned_functions"] == 10
         and donor["fallback_aliases"] == 5
         and donor["changed_functions"] == list(composer.CHANGED)
         and donor["new_forward_version"] == 2 and donor["new_backward_version"] == 3
         and donor["old_versions_unchanged"]
         and donor["exact_mixed_217_provenance_uses_current_cross_contract"]
         and donor["whole_parent_and_all_clone_inverses_still_required"]
         and donor["source_only"] and not donor["native_executed"]
         and not donor["runtime_qualified"],
         "unchanged full typed native source and exact original fallback requirements")
    for path, fact in static["inputs"].items():
        capture(path, fact)
    need(static["source_only"] and not any(static[name] for name in (
        "native_built", "native_executed", "actual_Torch_executed", "runtime_qualified",
        "full_pytorch_rewrite_complete")), "source validation grants no runtime or numerical qualification")
    builder = load(DIRECTORY / "derive.py", "typedtriangle2440_whole_builder_inverse")
    body, builder_proof = builder.derive()
    need(identity(body) == dict(bytes=39779, sha256="ef1b42ae303283accfe8d59fec88f36bc5f756776df481eb7af7d5dafe3cb4d7")
         and builder_proof["complete_original_source_inverse"] and len(builder_proof["edits"]) == 15
         and canonical(builder_proof["previous_builder_derivation"]) ==
             canonical(parent["complete_builder_derivation"])
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["complete_clone2413_typed2435_common2409_and_all_original_ancestors_reconstructed"]
         and builder_proof["exact_actual_clone2413_source_SHA_required"]
         and builder_proof["original_clone2413_intermediate_claims_scoped_without_weakening_predicates"]
         and builder_proof["complete_two_parent_and_common_source_inverses_required"]
         and builder_proof["all2408_unchanged_clone_bodies_and_actual_Owner10_19_required"]
         and builder_proof["complete_clone_planner_and_four_private_binary_helpers_preserved_required"]
         and builder_proof["intermediate2439_all26_typed_helpers_clones_aliases_and_five_complete_gateways_preserved_required"]
         and builder_proof["final2440_direct_first_four_body_and_one_helper_source_inverse_required"]
         and builder_proof["complete_intermediate2439_source_and_all_three_original_parent_inverses_required"]
         and builder_proof["complete_old_view_first_layout_scatter_and_IEEE_regions_preserved_required"]
         and builder_proof["no_separate2439_cold_build_required"]
         and builder_proof["original4944_and906_and_both12_resource_gates_required"]
         and builder_proof["original20MiB_and128MiB_limits_unchanged_required"]
         and builder_proof["all_original_and_new_typed_numeric_Owner_lifetime_resource_gates_required"]
         and not builder_proof["numerical_qualification_transferred"],
         "entire original cold coordinator, every old gate and the one final2440 stage")
    previous_builder = load(CURRENT / "nested_options_int32_public_ad_clone_v1/derive.py",
                            "typedtriangle2440_original_builder_for_whole_helpers")
    original_builder, original_proof = previous_builder.derive()
    need(identity(original_builder) == dict(bytes=36989,
             sha256="476473424c0bc2e21cc8ede6c3e3529b1615c064a64094a33a9a041f4ed10e87")
         and canonical(original_proof) == canonical(builder_proof["previous_builder_derivation"]),
         "entire fixed original36989-byte cold coordinator")
    binding = load(HERE / "binding.py", "typedtriangle2440_complete_cold_reader")
    inverse = binding.BINDING_DERIVATION
    need(identity(binding._derived) == dict(bytes=52313, sha256="d2ac8d1536af40e1678e5edc96583f567f19fe98a9241c2ffa6ded55b85cd41b")
         and identity(binding._original_bytes) == dict(bytes=33699,
             sha256="546937df56e3381bfd309b3888ae28cdfe01e2f7443e64f58402c86aa0999876")
         and binding._inverse == binding._original_bytes
         and inverse["complete_original_source_inverse"] and len(inverse["explicit_edits"]) == 28
         and canonical(binding.INT32_PUBLIC_AD_CLONE_BINDING_DERIVATION) ==
             canonical(parent["complete_binding_derivation"])
         and inverse["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and inverse["complete_clone2413_typed2435_common2409_and_all_ancestor_admissions_reexecuted"]
         and inverse["complete_original_clone2413_parent_admission_and_each_original_predicate_retained"]
         and inverse["exact_actual_clone2413_source_SHA_required"]
         and inverse["complete_two_parent_and_common_source_inverses_required"]
         and inverse["original_clone2413_intermediate_claims_scoped_without_weakening_predicates"]
         and inverse["complete_clone_planner_four_private_binary_helpers_and_Owner10_19_preserved_required"]
         and inverse["intermediate2439_all26_typed_helpers_clones_aliases_and_five_complete_gateways_preserved_required"]
         and inverse["complete_intermediate2439_source_inverse_and_four_direct_first_body_inverses_required"]
         and inverse["complete_old_view_first_layout_scatter_and_IEEE_regions_preserved_required"]
         and inverse["no_separate2439_cold_build_required"]
         and inverse["complete_JSON_ABI_admission_equal_without_omitting_fields"]
         and inverse["original4944_and906_and_both12_resource_gates_required"]
         and inverse["original20MiB_and128MiB_limits_unchanged_required"]
         and inverse["all_original_and_new_typed_numeric_Owner_lifetime_resource_gates_required"]
         and not inverse["numerical_qualification_transferred"]
         and binding.PROFILES == {"nestedint32publicadtypedtriangle_2440":
                                  {"functions": 2440, "prefix": "hianestedint32publicadtypedtriangle"}}
         and composer.ARGUMENTS == ("parent", "parent_admission"),
         "every original source/artifact/process/cold-reader predicate plus exact final source admission")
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
    need(len(helper_identities) == 13, "seven whole coordinator helpers and six whole artifact reader definitions")
    for name, raw in (("whole-typedtriangle2440-builder", body), ("whole-typedtriangle2440-reader", binding._derived)):
        compile(ast.parse(raw, filename=name), name, "exec", dont_inherit=True, optimize=0)
    need(canonical(composer.check_sources()) == canonical(static),
         "entire source proofs unchanged after all complete adapter imports")
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "every complete preflight input unchanged")
    report = dict(
        schema="heptatorch.nested-options-int32-public-ad-typed-triangle.preflight.v2",
        status="PASS_COMPLETE2440_TYPED_TRIANGLE_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, fixed_source_input_count=19, fixed_parent_python_source_count=5,
        final_functions=2440, parent_functions=2413, donor_functions=2435, common_functions=2409,
        changed_parent_functions=5, added_functions=27, unchanged_parent_functions=2408,
        authored_helpers=12, intermediate2439_complete_original_clones=10,
        final_unchanged_original_clones=9, whole_fallback_aliases=5,
        intermediate_functions=2439, changed_intermediate_functions=4, added_to_intermediate_functions=1,
        complete_direct_first_source_controls=static["complete_direct_first_source_controls"],
        complete_intermediate2439_source_controls=static["complete_intermediate2439_source_controls"],
        complete_original_view_first_binding_scatter_and_IEEE_regions_preserved=True,
        no_separate2439_cold_build_required=True,
        direct_noncontiguous_leaf_implementation_still_missing=True,
        complete_original_clone2413_preflight=parent,
        complete_original_clone2413_preflight_identity=identity(parent_raw),
        complete_original1025_workflow_inverse=workflow_proof,
        complete_builder_derivation=builder_proof, complete_binding_derivation=inverse,
        complete_native_source_preflight=static, complete_original_helper_definitions=helper_identities,
        complete_original_helper_definition_count=13,
        original_rejected_source_controls=parent["original_rejected_source_controls"],
        clone_rejected_source_controls=parent["clone_rejected_source_controls"],
        original_source_control_count=6, clone_source_control_count=7,
        source_arithmetic_scalar_cases=21561,
        complete_original_source_controls_and_all_native_populations_preserved=True,
        complete_pool_policy_count=12, complete_Owner_function_count=10, complete_Owner_import_count=19,
        complete_clone_planner_and_all_four_private_binary_helpers_preserved_required=True,
        complete_two_parent_and_common_source_inverses_still_required=True,
        exact_actual_clone2413_source_sha256="74b4dbd2960db22d76bccaff91a7997281e6a7583a41d2905e0d9657012eada9",
        original_resource_limits_bytes=[20 << 20, 128 << 20],
        original_resource_comparisons_unchanged=True,
        original4944_and906_and_both12_resource_gates_required=True,
        typed2440_complete_actual_reference_native_owner_and_resource_populations_required=True,
        complete_inputs=inputs, entire_receiving_source_not_yet_composed=True,
        source_only=True, compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        mixed_operation_graphs_qualified=False, typed_triangle_gradients_qualified=False,
        Int32_autograd_qualified=False, old_image_evidence_transferred=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in (
        "status", "own_python_source_count", "final_functions", "parent_functions", "donor_functions",
        "common_functions", "complete_original_helper_definition_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
