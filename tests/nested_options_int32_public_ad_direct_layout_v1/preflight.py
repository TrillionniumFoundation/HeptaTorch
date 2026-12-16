#!/usr/bin/env python3
"""Preserve the whole acquire2440 source gate and verify the bounded real direct-leaf layout successor."""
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
DIRECTORY = CURRENT / "nested_options_int32_public_ad_direct_layout_v1"
OWN = [
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/compose.py",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/derive.py",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/build.py",
    "tests/nested_options_int32_public_ad_direct_layout_v1/binding.py",
    "tests/nested_options_int32_public_ad_direct_layout_v1/preflight.py"
]
PINS = {
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/compose.py": "ce87cd2d5a4ff8c9f9687cd9a40ee346a0262fa6a2e1f367af75b05b282c29d3",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/derive.py": "c459e09950b51921c57c05a43415a3ca984e6d816441b45448dc165a82309035",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/build.py": "483e21adf6143eca6325c8284c3b0a75e7e705cc695fbc2d69b213d4ed143489",
    "tests/nested_options_int32_public_ad_direct_layout_v1/binding.py": "6c8979d276c00e6f39537f15195f739824e6fca466bfe45259d749afd667c21b",
    "tools/current_runtime/nested_options_int32_public_ad_acquire_v1/compose.py": "e91b5cdd3e4915b5bdfd246296977c72c4b664c81dda9ef672914c1b5b38c303",
    "tools/current_runtime/nested_options_int32_public_ad_acquire_v1/derive.py": "37c9c2357a987fecdba6b74089be982b47b1b69c988f38f26a33762e7b381a9e",
    "tools/current_runtime/nested_options_int32_public_ad_acquire_v1/build.py": "2f8c0e9c21c6ac36454c1d9d210785ff8d78d2c33b0331fbc9a14230c3319313",
    "tests/nested_options_int32_public_ad_acquire_v1/binding.py": "fb00274a69bf6e23fa81ac1a94d8b75da0aa318f9f41748a644e2c821ea89df1",
    "tests/nested_options_int32_public_ad_acquire_v1/preflight.py": "56456c8991a9a6c3faddfe99d5bc3d7919cb20e1d97c7488848b0957329189ef",
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/kernels.hepta": "b34c4a6ba5fe8ccfbe38506bac2783f24ab71fcbcc25e3652e0975c145868f95",
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/changes.hepta": "36169e793b51de035f2589c15d5a144b0333d9f15070ec42e313eae0838e6e57",
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/source-edits.json": "afd5a463b75798e362d9bdec69e62b2dc9bdf02c807e1a80433194a82df01c7e",
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/patch.py": "0176571bd3d81c2fc9ac74348387e849b2a343994356c9dc663112637c385853",
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/README.md": "494579096e7e1fbffba7fb413cc0007ec041515e3fdd0fa98ef65d99d0b2350b",
    ".github/workflows/hia-nested-options-int32-public-ad-acquire.yml": "5f1da438c66fd95784dec3d9d2d62abb1905bc40a8931fcf7a09a4ec4372e205",
    "tests/typed_triangle60011_layout_probe_v1/observe.py": "5e6f6d14bfcfbec4ba90ae92110bd12a2901e4299804894ea34667f2d4726afc",
    "tests/typed_triangle60011_layout_probe_v1/source-edits.json": "8e9a51d05c9fccdaf765df77b03fac91c7e4c257107287b12d321f545bc0d8ab"
}

def need(ok, reason):
    if not ok:
        raise ValueError("complete2461 direct layout preflight: " + reason)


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
    current_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-direct-layout.yml"
    original = capture(original_path, dict(bytes=205972,
        sha256="5f1da438c66fd95784dec3d9d2d62abb1905bc40a8931fcf7a09a4ec4372e205"))
    current = capture(current_path)
    ledger_raw = capture(DIRECTORY / "workflow-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.directlayout2461.complete-workflow-inverse.v1"
         and ledger["original_path"] == str(original_path.relative_to(ROOT))
         and ledger["current_path"] == str(current_path.relative_to(ROOT))
         and ledger["original"] == identity(original) and ledger["current"] == identity(current)
         and ledger["original_assertion_count"] == 1420
         and ledger["all_original_source_toolchain_cold_artifact_predicates_preserved"]
         and ledger["all_original_acquire2440_source_and_historical_domain_fields_retained"]
         and ledger["new_noncontiguous_public_view_domain_not_enabled"]
         and not ledger["numerical_qualification_transferred"],
         "whole fixed1420-assertion workflow and every explicit executable successor edit")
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
    need(derived == current, "every new workflow byte equals its full inherited derivation")
    inverse = current
    for at, a, b in reversed(positions):
        need(inverse[at:at+len(b)] == b, "each complete-workflow inverse position")
        inverse = inverse[:at] + a + inverse[at+len(b):]
    need(inverse == original, "all original1420 workflow source predicates recovered byte for byte")
    assertions = lambda raw: sum(line.lstrip().startswith(b"assert ") for line in raw.splitlines())
    need(assertions(original) == 1420 and assertions(current) == ledger["current_assertion_count"]
         and assertions(current) > 1420, "all original1420 and additional source/cold predicates")
    for relative in (*OWN, *PINS, str((DIRECTORY / "workflow-edits.json").relative_to(ROOT)),
                     str(current_path.relative_to(ROOT))):
        need(relative.startswith(("tools/", "tests/", ".github/workflows/")),
             "all new fixed source inputs lie inside complete checkout and archive roots")
    need(b"            tools\n            tests\n            compatibility\n            validation\n            .github/workflows\n" in current
         and b"--include workspace/tools --include workspace/tests --include workspace/compatibility --include workspace/validation --include workspace/.github/workflows" in current,
         "the complete current and inherited producer populations are checked out and archived")
    need(b"            reports/f32_public_ad_lifecycle_v3/public-reference49704851847\n" in current
         and b"--include workspace/reports/f32_public_ad_lifecycle_v3/public-reference49704851847" in current,
         "the original public-reference diagnostic remains in the checkout/archive closure")
    return dict(original=identity(original), current=identity(current), ledger=identity(ledger_raw),
        whole_original_workflow_inverse=True, exact_positive_edits=len(ledger["edits"]),
        original_assertion_count=1420, current_assertion_count=assertions(current),
        all_original_source_toolchain_cold_artifact_predicates_preserved=True,
        all_current_and_inherited_source_paths_covered_by_checkout_and_archive=True,
        numerical_qualification_transferred=False)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized preflight without site or bytecode")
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
             "every complete source stable throughout reading")
        fact = identity(raw)
        need(expected is None or all(fact[name] == value for name, value in expected.items()),
             "whole fixed input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "all repeated complete source bytes equal")
        return raw
    need({p.name for p in DIRECTORY.glob("*.py")} == {"compose.py", "derive.py", "build.py"}
         and {p.name for p in HERE.glob("*.py")} == {"binding.py", "preflight.py"},
         "exact five new complete source/cold producers")
    for relative in OWN:
        raw = capture(ROOT / relative)
        compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    for relative, pin in PINS.items():
        raw = capture(ROOT / relative, dict(sha256=pin))
        if relative.endswith(".py"):
            compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    need(len(PINS) == 17, "four current, five parent, five native, one old workflow and two actual observer sources")
    workflow_proof = workflow_inverse(capture)
    parent_raw = capture(args.parent_report)
    parent = json.loads(parent_raw)
    need(parent["schema"] == "heptatorch.nested-options-int32-public-ad-acquire.preflight.v1"
         and parent["status"] == "PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"] == parent["fixed_parent_python_source_count"] == 5
         and parent["fixed_source_input_count"] == 15
         and parent["final_functions"] == parent["parent_functions"] == 2440
         and (parent["changed_parent_functions"], parent["added_functions"], parent["unchanged_parent_functions"]) ==
             (1, 0, 2439)
         and parent["complete_original1284_workflow_inverse"]["whole_original_workflow_inverse"]
         and parent["complete_original1284_workflow_inverse"]["original_assertion_count"] == 1284
         and parent["complete_original1284_workflow_inverse"]["current_assertion_count"] == 1420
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
         and parent["direct_noncontiguous_leaf_implementation_still_missing"]
         and parent["original_resource_limits_bytes"] == [20 << 20, 128 << 20]
         and parent["original_resource_comparisons_unchanged"]
         and parent["original4944_and906_and_both12_resource_gates_required"]
         and parent["all_original2440_and720_and5436_same_image_populations_required"],
         "complete original acquire2440 source controls, historical C-only boundary, Owner and resource obligations")
    need(parent["source_only"] and parent["entire_receiving_source_not_yet_composed"]
         and not any(parent[name] for name in (
             "compiler_executed", "native_executed", "actual_Torch_executed", "mixed_operation_graphs_qualified",
             "typed_triangle_gradients_qualified", "public_reference_lifetimes_qualified", "Int32_autograd_qualified",
             "old_image_evidence_transferred", "runtime_qualified", "full_pytorch_rewrite_complete")),
         "whole historical preflight grants no current numerical qualification")
    for path, fact in parent["complete_inputs"].items():
        capture(path, fact)
    composer = load(DIRECTORY / "compose.py", "direct_layout2461_complete_native_source_preflight")
    static = composer.check_sources()
    need(static["schema"] == "heptatorch.nested-options-int32-public-ad-direct-layout.source-controls.v1"
         and static["status"] == "PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_CONTROLS"
         and static["functions"] == 2461 and static["parent_functions"] == 2440
         and static["changed_parent_functions"] == list(composer.CHANGED)
         and static["added_functions"] == list(composer.ADDED)
         and len(composer.CHANGED) == 9 and len(composer.ADDED) == 21
         and canonical(static["complete_original_acquire2440_source_controls"]) ==
             canonical(parent["complete_native_source_preflight"])
         and static["complete_original2440_source_inverse_still_required"]
         and static["complete_original_clone_planner_and_Owner10_19_preserved"]
         and static["complete_original_user_view_constructor_scatter_and_IEEE_regions_preserved"]
         and static["complete_original_F32_Int32_I64_and_explicit_acquire_domains_preserved"]
         and static["new_noncontiguous_direct_leaf_source_present"] is True
         and static["new_noncontiguous_public_user_view_source_present"] is False
         and static["original_noncontiguous_direct_refusals_require_explicit_current_domain_migration"]
         and static["all_original_resource_limits_and_unaffected_numerical_populations_required"]
         and static["source_only"] and not any(static[name] for name in (
             "native_built", "native_executed", "actual_Torch_executed", "runtime_qualified",
             "full_pytorch_rewrite_complete")),
         "the complete unchanged parent source gate with explicit direct-only extension and historical refusal migration")
    for path, fact in static["inputs"].items():
        capture(path, fact)
    extension = static["complete_direct_layout_source_controls"]
    need(extension["status"] == "PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_INVERSES"
         and len(extension["complete_function_inverses"]) == 9
         and len(extension["complete_parent_clones"]) == 12
         and len(extension["complete_original_backward_regions"]) == 3
         and extension["whole_final_parent_and_call_audit_executed"] is False
         and extension["source_only"] and not extension["native_built"]
         and not extension["native_executed"] and not extension["runtime_qualified"],
         "all30 whole authored/derived bodies with exact nine parent and twelve complete-clone inverses")
    frozen_source_framing = extension["complete_frozen_HIA_source_framing"]
    need(frozen_source_framing["schema"] == "heptatorch.typed-direct-layout.frozen-source-framing.v1"
         and frozen_source_framing["complete_pinned_inputs"] == 19
         and frozen_source_framing["HIA_inputs"] == len(frozen_source_framing["sources"]) == 11
         and frozen_source_framing["other_complete_inputs"] == 8
         and frozen_source_framing["exact_frozen_range_inputs"] == 4
         and frozen_source_framing["strict_original_parser_inputs"] == 7
         and frozen_source_framing["whole_source_inverses"]
         and frozen_source_framing["original_strict_aggregate_parser_unchanged"]
         and frozen_source_framing["original_function_bytes_changed"] is False
         and all(row["whole_source_inverse"] and row["original_strict_parser_unchanged"]
                 and row["all_original_function_bytes_unchanged"]
                 for row in frozen_source_framing["sources"].values()),
         "all frozen headers, declarations, function bodies and separators retain exact source coverage")
    need(frozen_source_framing == static["complete_frozen_HIA_source_framing"],
         "complete receiving composer preserves the same exact frozen-input proof")
    contract = extension["contract"]
    need(contract == static["native_contract"]
         and contract["leaf_enable_opcode"] == 202 and contract["leaf_enable_version"] == 1
         and contract["forward_opcode"] == 60011 and contract["forward_version"] == 2
         and contract["backward_opcodes"] == [217, 221] and contract["backward_version"] == 3
         and contract["dtypes"] == [5, 6] and contract["rank_domain"] == [5, 64]
         and contract["nonzero_logical_elements"] == [1, 262144] and contract["max_triangle_depth"] == 64
         and contract["new_public_noncontiguous_as_strided_views"] is False
         and contract["old_public_view_constructor_and_scatter_unchanged"]
         and contract["numerical_raw16_copy"] and not contract["gradient_version_reset"]
         and not contract["synthetic_tensor_identity"]
         and contract["original_gradient_reference_protocol"]
         and contract["original_public_gradient_getter_idempotence"]
         and contract["old_optimizer_domain_unchanged"]
         and not contract["noncontiguous_optimizer_parameter_support"]
         and contract["old_global_tb220_grad_valid_unchanged"]
         and contract["retained_all_original_F32_I64_Int32_paths"]
         and contract["original_Owner_transaction_clone_and_rollback_unchanged"],
         "bounded actual direct-leaf protocol, real allocation/copy/Version and unchanged public-view/optimizer scope")
    builder = load(DIRECTORY / "derive.py", "direct_layout2461_whole_builder_inverse")
    body, builder_proof = builder.derive()
    need(identity(body) == dict(bytes=43772,
             sha256="7d8a6b59ca7fe1aaaa5160862c35691d93278a1202508c7c92770219ada87c2a")
         and builder_proof["complete_original_source_inverse"] and len(builder_proof["edits"]) == 15
         and canonical(builder_proof["previous_builder_derivation"]) ==
             canonical(parent["complete_builder_derivation"])
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["entire_acquire2440_builder_and_every_original_ancestor_reconstructed"]
         and builder_proof["complete_original_acquire2440_source_and_full_admission_reexecuted"]
         and builder_proof["complete_original_acquire2440_source_inverse_required"]
         and builder_proof["historical_original_C_only_gradient_Version_and_domain_claims_explicitly_scoped"]
         and builder_proof["new_noncontiguous_direct_leaf_source_and_explicit_current_domain_migration_required"]
         and builder_proof["new_public_noncontiguous_view_domain_not_enabled"]
         and builder_proof["all_original_unaffected_typed_binary_layout_reduction_clone_and_Owner_obligations_retained"]
         and builder_proof["all_original_resource_limits_and_unchanged_populations_required"]
         and builder_proof["original20MiB_and128MiB_limits_unchanged_required"]
         and builder_proof["complete_actual_planner_units_bound_without_a_fixed_count"]
         and not builder_proof["numerical_qualification_transferred"],
         "whole original41502-byte coordinator, complete source/cold controls and no fixed planner count")
    previous_builder = load(CURRENT / "nested_options_int32_public_ad_acquire_v1/derive.py",
                            "direct_layout2461_original_builder_for_whole_helpers")
    original_builder, original_proof = previous_builder.derive()
    need(identity(original_builder) == dict(bytes=41502,
             sha256="9a68bfc093326f0817ee5d8b0cc10a3a070104cbc2d3f19a5efaaf3773e24269")
         and canonical(original_proof) == canonical(builder_proof["previous_builder_derivation"]),
         "all original builder bytes and its whole derivation preserved")
    binding = load(HERE / "binding.py", "direct_layout2461_whole_artifact_reader")
    constructor_pin_nodes = [
        node for node in ast.walk(ast.parse(binding._derived))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name) and node.func.value.id == "inputs"
        and node.func.attr == "read" and len(node.args) == 2
        and isinstance(node.args[0], ast.Name) and node.args[0].id == "direct2461_composer_path"
        and isinstance(node.args[1], ast.Call) and isinstance(node.args[1].func, ast.Name)
        and node.args[1].func.id == "dict"]
    need(len(constructor_pin_nodes) == 1 and not constructor_pin_nodes[0].args[1].args
         and {part.arg for part in constructor_pin_nodes[0].args[1].keywords} == {"bytes", "sha256"}
         and len(constructor_pin_nodes[0].args[1].keywords) == 2,
         "exact one complete embedded constructor identity in the whole derived reader")
    constructor_pin = {part.arg: ast.literal_eval(part.value)
                       for part in constructor_pin_nodes[0].args[1].keywords}
    need(constructor_pin == identity(capture(DIRECTORY / "compose.py")),
         "embedded constructor byte length and SHA both match the actual complete source before cold build")
    inverse = binding.BINDING_DERIVATION
    need(identity(binding._derived) == dict(bytes=74337,
             sha256="1d7fffad6682ed7ca28bbe8d44c5a31dcc0069ee0cbbe9e652776e797f49c86d")
         and identity(binding._original_bytes) == dict(bytes=61104,
             sha256="8201e7d5565f3f9ba92cee6d3e72727527593616ada155772dab732374460359")
         and binding._inverse == binding._original_bytes
         and inverse["complete_original_source_inverse"] and len(inverse["explicit_edits"]) == 29
         and canonical(binding.INT32_PUBLIC_AD_ACQUIRE_BINDING_DERIVATION) ==
             canonical(parent["complete_binding_derivation"])
         and inverse["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and inverse["complete_original_acquire2440_and_every_ancestor_admission_reexecuted"]
         and inverse["complete_original_acquire2440_source_inverse_required"]
         and inverse["complete_original_acquire2440_admission_equal_without_omitting_fields"]
         and inverse["historical_C_only_first_gradient_Version_and_original_domain_claims_explicitly_scoped"]
         and inverse["all_original_unaffected_populations_and_explicit_current_domain_migration_required"]
         and inverse["new_public_noncontiguous_view_domain_not_enabled"]
         and inverse["all_original_typed_binary_layout_reduction_clone_and_Owner_obligations_retained"]
         and inverse["original_exact720_count3_and_three_release_populations_required"]
         and inverse["all_original_resource_limits_and_unchanged_populations_required"]
         and inverse["original20MiB_and128MiB_limits_unchanged_required"]
         and inverse["full_actual_planner_units_and_artifacts_bound_without_a_fixed_count"]
         and not inverse["numerical_qualification_transferred"]
         and binding.PROFILES == {"nestedint32publicaddirectlayout_2461":
                                  {"functions": 2461, "prefix": "hianestedint32publicaddirectlayout"}}
         and composer.ARGUMENTS == ("parent", "parent_admission"),
         "complete original61k source/artifact/cold reader, all ancestry and the actual full final2461 image")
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
    need(len(helper_identities) == 13, "seven coordinator and six complete artifact helpers unchanged")
    for name, raw in (("whole-direct-layout2461-builder", body), ("whole-direct-layout2461-reader", binding._derived)):
        compile(ast.parse(raw, filename=name), name, "exec", dont_inherit=True, optimize=0)
    need(canonical(composer.check_sources()) == canonical(static),
         "all complete native source proofs remain equal after all original/current producer imports")
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "every complete source/preflight input unchanged")
    report = dict(
        schema="heptatorch.nested-options-int32-public-ad-direct-layout.preflight.v1",
        status="PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, fixed_source_input_count=17, fixed_parent_python_source_count=5,
        final_functions=2461, parent_functions=2440, changed_parent_functions=9,
        added_functions=21, unchanged_parent_functions=2431,
        complete_parent_clone_count=12, authored_private_helper_count=9,
        complete_original_acquire2440_preflight=parent,
        complete_original_acquire2440_preflight_identity=identity(parent_raw),
        complete_original1420_workflow_inverse=workflow_proof,
        complete_builder_derivation=builder_proof, complete_binding_derivation=inverse,
        complete_embedded_constructor_identity=constructor_pin,
        embedded_constructor_identity_verified_before_cold=True,
        complete_native_source_preflight=static,
        complete_frozen_HIA_source_framing=frozen_source_framing,
        complete_original_helper_definitions=helper_identities, complete_original_helper_definition_count=13,
        original_rejected_source_controls=parent["original_rejected_source_controls"],
        clone_rejected_source_controls=parent["clone_rejected_source_controls"],
        original_source_control_count=6, clone_source_control_count=7, source_arithmetic_scalar_cases=21561,
        complete_original_source_controls_and_all_unaffected_populations_preserved=True,
        complete_pool_policy_count=12, complete_Owner_function_count=10, complete_Owner_import_count=19,
        complete_original_acquire2440_source_inverse_still_required=True,
        original_exact720_count3_and_three_releases_retained=True,
        original_temporary_getters_must_acquire_only_their_own_additional_references=True,
        complete_original_user_view_constructor_scatter_and_IEEE_regions_preserved=True,
        complete_original_F32_Int32_I64_and_explicit_acquire_domains_preserved=True,
        new_noncontiguous_direct_leaf_source_present=True,
        new_noncontiguous_public_user_view_source_present=False,
        original_four_nonC_direct_refusals_require_explicit_current_domain_successes=True,
        original_frozen_refusal_sources_and_history_must_remain_unchanged=True,
        current_first_gradient_Version_depends_on_actual_leaf_layout=True,
        no_gradient_Version_reset_or_synthetic_Tensor_identity=True,
        original_resource_limits_bytes=[20 << 20, 128 << 20],
        original_resource_comparisons_unchanged=True,
        original4944_and906_and_both12_resource_gates_required=True,
        original720_and5436_and_full3104_and_current_direct_layout_same_image_gates_required=True,
        actual_final_planner_units_required_without_a_fixed_count=True,
        complete_inputs=inputs, entire_receiving_source_not_yet_composed=True,
        source_only=True, compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        new_direct_layout_gradients_qualified=False,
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
