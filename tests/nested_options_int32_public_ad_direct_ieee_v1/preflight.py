#!/usr/bin/env python3
"""Execute the complete frozen2461 gate, all mapped/CFG inverses and full current cold-source admissions."""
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
DIRECTORY = CURRENT / "nested_options_int32_public_ad_direct_ieee_v1"
OWN = [
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_v1/compose.py",
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_v1/derive.py",
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_v1/build.py",
    "tests/nested_options_int32_public_ad_direct_ieee_v1/binding.py",
    "tests/nested_options_int32_public_ad_direct_ieee_v1/preflight.py"
]
PINS = {
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_v1/compose.py": "6a2c5546e3e4ab5620a393eccc6e4faf6257c18838846a537916355808353097",
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_v1/derive.py": "bd2a8f5426e422814582c54d765631dcd962395597f0a96912d92b1e840b5760",
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_v1/build.py": "367d42bd6969697807f3328d991a9f39ec165ffaffe2c1bfccde1e608685e919",
    "tests/nested_options_int32_public_ad_direct_ieee_v1/binding.py": "aa191cb0592d28e0c817dbab2c6115cccdd9f655ffa837b581780fcadaf932f5",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/compose.py": "ce87cd2d5a4ff8c9f9687cd9a40ee346a0262fa6a2e1f367af75b05b282c29d3",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/derive.py": "c459e09950b51921c57c05a43415a3ca984e6d816441b45448dc165a82309035",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/build.py": "483e21adf6143eca6325c8284c3b0a75e7e705cc695fbc2d69b213d4ed143489",
    "tests/nested_options_int32_public_ad_direct_layout_v1/binding.py": "6c8979d276c00e6f39537f15195f739824e6fca466bfe45259d749afd667c21b",
    "tests/nested_options_int32_public_ad_direct_layout_v1/preflight.py": "5a14200329ff864dcd202252818f8a5b0dc914341e6e2fef98218a4c7295b856",
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/changes.hepta": "11bec758c241f16c995ba522f79d9c038410b56b891fdb7a3ed198d55234b71b",
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/source-edits.json": "550b7508a6091dca8e479421a4c90a9679b0244e8f2225504f8e3db7b159bb92",
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/patch.py": "6748297a0e540bd8cd8d00141213d4ae674a0e1d8412fe800be5628fc65a3a21",
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/README.md": "4ffa427e66dd9bcbd83ffc14dbc56a827e199f4b1997fd8b55c59019a6437bbe",
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/patch.py": "c62b49c5c0166c87e908fc9eb01de5279251f3f38ccc9867307a7c4c4d6b5fe5",
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/kernels.hepta": "4e3a675ee76def44940a63a93b6d6a392a0d9e04d731487c4839240ee78a680e",
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/changes.hepta": "7bb16e8dfa322eb4ec5f48ae182a63d784b3b5db89f0cb6544157771a5b5e9f0",
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/source-edits.json": "1fd73488a8680f7f8b070f9251ef5cbb70433ae9dc10ef435788ca1e1917a174",
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/README.md": "a4d82520a361df36af955969ef973028e96b4b00652c7d703ee0fdbba62b0de4",
    ".github/workflows/hia-nested-options-int32-public-ad-direct-layout.yml": "49a7abf1a97d57c5d5f6b1556197ebfd608f235cb7380310b0841397f7c1a96e"
}

def need(ok, reason):
    if not ok:
        raise ValueError("complete2462 direct IEEE preflight: " + reason)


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
    original_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-direct-layout.yml"
    current_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-direct-ieee.yml"
    original = capture(original_path, dict(bytes=240231,
        sha256="49a7abf1a97d57c5d5f6b1556197ebfd608f235cb7380310b0841397f7c1a96e"))
    current = capture(current_path)
    ledger_raw = capture(DIRECTORY / "workflow-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.directieee2462.complete-workflow-inverse.v1"
         and ledger["original_path"] == str(original_path.relative_to(ROOT))
         and ledger["current_path"] == str(current_path.relative_to(ROOT))
         and ledger["original"] == identity(original) and ledger["current"] == identity(current)
         and ledger["original_assertion_count"] == 1649
         and ledger["all_original_source_toolchain_cold_artifact_predicates_preserved"]
         and ledger["all_original_direct2461_source_and_historical_domain_fields_retained"]
         and ledger["new_noncontiguous_public_view_domain_not_enabled"]
         and not ledger["numerical_qualification_transferred"],
         "whole fixed1649-assertion workflow and every explicit executable successor edit")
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
    need(inverse == original, "all original1649 workflow source predicates recovered byte for byte")
    assertions = lambda raw: sum(line.lstrip().startswith(b"assert ") for line in raw.splitlines())
    need(assertions(original) == 1649 and assertions(current) == ledger["current_assertion_count"]
         and assertions(current) > 1649, "all original1649 and additional source/cold predicates")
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
        original_assertion_count=1649, current_assertion_count=assertions(current),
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
    need(len(PINS) == 19, "four current, five parent, nine complete native components and one entire parent workflow")
    workflow_proof = workflow_inverse(capture)
    parent_raw = capture(args.parent_report)
    parent = json.loads(parent_raw)
    need(parent["schema"] == "heptatorch.nested-options-int32-public-ad-direct-layout.preflight.v1"
         and parent["status"] == "PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_AST_AND_INVERSES"
         and parent["own_python_source_count"] == parent["fixed_parent_python_source_count"] == 5
         and parent["fixed_source_input_count"] == 17
         and (parent["final_functions"], parent["parent_functions"]) == (2461, 2440)
         and (parent["changed_parent_functions"], parent["added_functions"],
              parent["unchanged_parent_functions"]) == (9, 21, 2431)
         and parent["complete_parent_clone_count"] == 12 and parent["authored_private_helper_count"] == 9
         and parent["complete_original1420_workflow_inverse"]["whole_original_workflow_inverse"]
         and parent["complete_original1420_workflow_inverse"]["original_assertion_count"] == 1420
         and parent["complete_original1420_workflow_inverse"]["current_assertion_count"] == 1649
         and parent["complete_original_helper_definition_count"] == 13
         and parent["embedded_constructor_identity_verified_before_cold"]
         and parent["original_source_control_count"] == 6 and parent["clone_source_control_count"] == 7
         and parent["source_arithmetic_scalar_cases"] == 21561
         and parent["complete_pool_policy_count"] == 12
         and parent["complete_Owner_function_count"] == 10 and parent["complete_Owner_import_count"] == 19
         and parent["original_resource_limits_bytes"] == [20 << 20, 128 << 20]
         and parent["new_noncontiguous_public_user_view_source_present"] is False
         and parent["original_four_nonC_direct_refusals_require_explicit_current_domain_successes"]
         and parent["original_frozen_refusal_sources_and_history_must_remain_unchanged"]
         and parent["original_resource_comparisons_unchanged"]
         and parent["original4944_and906_and_both12_resource_gates_required"]
         and parent["original720_and5436_and_full3104_and_current_direct_layout_same_image_gates_required"]
         and parent["actual_final_planner_units_required_without_a_fixed_count"],
         "the complete frozen2461 source gate, historical source claims and every original same-image obligation")
    need(parent["source_only"] and parent["entire_receiving_source_not_yet_composed"]
         and not any(parent[name] for name in (
             "compiler_executed", "native_executed", "actual_Torch_executed",
             "new_direct_layout_gradients_qualified", "mixed_operation_graphs_qualified",
             "typed_triangle_gradients_qualified", "public_reference_lifetimes_qualified",
             "Int32_autograd_qualified", "old_image_evidence_transferred",
             "runtime_qualified", "full_pytorch_rewrite_complete")),
         "the complete historical source report grants no final-image qualification")
    for path, fact in parent["complete_inputs"].items():
        capture(path, fact)
    composer = load(DIRECTORY / "compose.py", "direct_ieee2462_complete_native_source_preflight")
    static = composer.check_sources()
    need(static["schema"] == "heptatorch.nested-options-int32-public-ad-direct-ieee.source-controls.v1"
         and static["status"] == "PASS_COMPLETE2462_DIRECT_IEEE_SOURCE_CONTROLS"
         and (static["functions"], static["parent_functions"]) == (2462, 2461)
         and static["changed_parent_functions"] == list(composer.CHANGED)
         and static["added_functions"] == list(composer.ADDED)
         and static["mathematical_changed_functions"] == list(composer.MATH_CHANGED)
         and static["structural_changed_functions"] == list(composer.CFG_CHANGED)
         and len(composer.CHANGED) == 4 and len(composer.ADDED) == 1
         and len(composer.MATH_CHANGED) == len(composer.CFG_CHANGED) == 2
         and not set(composer.MATH_CHANGED) & set(composer.CFG_CHANGED)
         and canonical(static["complete_original_direct2461_source_controls"]) ==
             canonical(parent["complete_native_source_preflight"])
         and static["complete_frozen2461_constructor_and_every_ancestor_still_required"]
         and static["full_intermediate_mapped2462_and_independent_CFG_inverses_required"]
         and static["original_complete_first_binding_copy_layout_Version_and_public_domain_preserved"]
         and static["original_shared_IEEE_pass_body_preserved"]
         and static["actual_existing_bound_operand_geometry_preserved"]
         and static["current_full_source_CFG_entry_reachability_still_required"]
         and static["complete_original_Owner10_19_and_native_resource_limits_preserved"]
         and static["all_original3104_and_current104_and_resource12_same_image_gates_required"]
         and static["original16_expected_gradient_rows_require_exact_current_mathematical_migration"],
         "complete whole-parent admission plus the independent two mathematical and two structural changes")
    need(static["source_only"] and not any(static[name] for name in (
             "native_built", "native_executed", "actual_Torch_executed", "runtime_qualified",
             "old_failed_build_or_numerical_qualification_transferred", "full_pytorch_rewrite_complete")),
         "neither the fixed original compiler failure nor source review becomes current runtime evidence")
    for path, fact in static["inputs"].items():
        capture(path, fact)
    mathematical = static["complete_mapped_operand_source_controls"]
    structural = static["complete_CFG_source_controls"]
    need(mathematical["status"] == "PASS_COMPLETE2462_DIRECT_IEEE_SOURCE_INVERSES"
         and mathematical["changed_functions"] == list(composer.MATH_CHANGED)
         and mathematical["added_functions"] == list(composer.ADDED)
         and len(mathematical["complete_function_inverses"]) == 2
         and len(mathematical["complete_original_backward_regions"]) == 3
         and mathematical["complete_original_pass_inverse"]
         and mathematical["source_only"] and not mathematical["whole_parent_and_call_audit_executed"]
         and not mathematical["native_built"] and not mathematical["native_executed"]
         and not mathematical["runtime_qualified"],
         "whole bound-input preparation/backward/pass inverses and all original first-binding/Version/cleanup regions")
    need(structural["status"] == "PASS_COMPLETE_DIRECT_CFG_SOURCE_AND_ORIGINAL30_INVERSES"
         and structural["changed_functions"] == list(composer.CFG_CHANGED)
         and structural["added_functions"] == []
         and set(structural["complete_function_inverses"]) == set(composer.CFG_CHANGED)
         and len(structural["original30_CFG"]) == len(structural["current30_CFG"]) == 30
         and all(row["full_original_inverse"] and row["full_reachable_bytes_unchanged"]
                 for row in structural["complete_function_inverses"].values())
         and all(not row["unreachable"] for row in structural["current30_CFG"].values())
         and structural["source_only"] and not structural["native_compiler_executed"]
         and not structural["runtime_qualified"],
         "two exact unreachable-block deletions with unchanged reachable instructions and complete30-body CFG census")
    framing = static["complete_frozen_HIA_source_framing"]
    need(canonical(framing) == canonical(parent["complete_frozen_HIA_source_framing"]) ==
         canonical(mathematical["complete_original2461_source_framing"]) ==
         canonical(structural["original_source_framing"])
         and framing["complete_pinned_inputs"] == 19
         and framing["HIA_inputs"] == len(framing["sources"]) == 11
         and framing["exact_frozen_range_inputs"] == 4
         and framing["strict_original_parser_inputs"] == 7
         and framing["whole_source_inverses"]
         and framing["original_strict_aggregate_parser_unchanged"]
         and framing["original_function_bytes_changed"] is False,
         "every complete predecessor fragment and its header/separator framing remains equal across all independent readers")
    builder = load(DIRECTORY / "derive.py", "direct_ieee2462_whole_builder_inverse")
    body, builder_proof = builder.derive()
    need(identity(body) == dict(bytes=45370,
             sha256="f068987fd7cc98ce1d560171150468f0f1d0c77739dfd45378f756f9decfbdac")
         and builder_proof["complete_original_source_inverse"] and len(builder_proof["edits"]) == 11
         and canonical(builder_proof["previous_builder_derivation"]) ==
             canonical(parent["complete_builder_derivation"])
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["entire_direct2461_builder_and_every_original_ancestor_reconstructed"]
         and builder_proof["complete_original_direct2461_source_and_full_admission_reexecuted"]
         and builder_proof["complete_mapped2462_and_independent_CFG_inverses_required"]
         and builder_proof["all_original_first_binding_copy_Version_ownership_and_resource_limits_preserved"]
         and builder_proof["actual_mixed_operand_geometry_required_for_existing_gradient_accumulation"]
         and builder_proof["complete_current_source_CFG_entry_reachability_required"]
         and builder_proof["old2461_original_source_and_compile_failure_preserved"]
         and builder_proof["complete_actual_planner_units_bound_without_a_fixed_count"]
         and not builder_proof["numerical_qualification_transferred"],
         "the entire43772-byte parent coordinator and every actual source/toolchain/cold process predicate")
    previous_builder = load(CURRENT / "nested_options_int32_public_ad_direct_layout_v1/derive.py",
                            "direct_ieee2462_original_builder_for_whole_helpers")
    original_builder, original_builder_proof = previous_builder.derive()
    need(identity(original_builder) == dict(bytes=43772,
             sha256="7d8a6b59ca7fe1aaaa5160862c35691d93278a1202508c7c92770219ada87c2a")
         and canonical(original_builder_proof) == canonical(builder_proof["previous_builder_derivation"]),
         "all original coordinator bytes and its complete derived ancestry independently reconstructed")
    binding = load(HERE / "binding.py", "direct_ieee2462_whole_artifact_reader")
    constructor_pin_nodes = [
        node for node in ast.walk(ast.parse(binding._derived))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name) and node.func.value.id == "inputs"
        and node.func.attr == "read" and len(node.args) == 2
        and isinstance(node.args[0], ast.Name) and node.args[0].id == "direct2462_composer_path"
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
    need(identity(binding._derived) == dict(bytes=85530,
             sha256="9e9fc45f822c1526a592a27e14fe43437c11b6c24871d92708e61077fa57527f")
         and identity(binding._original_bytes) == dict(bytes=74337,
             sha256="1d7fffad6682ed7ca28bbe8d44c5a31dcc0069ee0cbbe9e652776e797f49c86d")
         and binding._inverse == binding._original_bytes
         and inverse["complete_original_source_inverse"] and len(inverse["explicit_edits"]) == 25
         and canonical(binding.INT32_PUBLIC_AD_DIRECT_LAYOUT_BINDING_DERIVATION) ==
             canonical(parent["complete_binding_derivation"])
         and inverse["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and inverse["complete_original_direct2461_and_every_ancestor_admission_reexecuted"]
         and inverse["complete_original_direct2461_source_and_admission_physical_stage_preserved"]
         and inverse["complete_original_direct2461_admission_equal_without_omitting_fields"]
         and inverse["complete_intermediate_mapped2462_source_inverse_required"]
         and inverse["complete_independent_two_body_structural_CFG_inverse_required"]
         and inverse["all_final_native_blocks_entry_reachable_required"]
         and inverse["all2457_unaffected_complete_parent_functions_and_all4_existing_ABIs_preserved"]
         and inverse["historical_complete2461_accumulation_region_claim_explicitly_scoped"]
         and inverse["complete_original_first_binding_copy_layout_Version_and_public_domain_preserved"]
         and inverse["all_original_typed_binary_layout_reduction_clone_and_Owner_obligations_retained"]
         and inverse["current104_actual_operand_mathematical_migration_required"]
         and inverse["complete_original3104_and_resource12_on_the_exact_current_image_required"]
         and inverse["original20MiB_and128MiB_limits_unchanged_required"]
         and inverse["full_actual_planner_units_and_artifacts_bound_without_a_fixed_count"]
         and not inverse["old_failed_build_or_numerical_qualification_transferred"]
         and binding.PROFILES == {"nestedint32publicaddirectieee_2462":
                                  {"functions": 2462, "prefix": "hianestedint32publicaddirectieee"}}
         and composer.ARGUMENTS == ("parent", "parent_admission"),
         "the complete74337-byte original source/artifact/cold reader and explicit physical parent/mapped/current images")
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
    need(len(helper_identities) == 13
         and canonical(helper_identities) == canonical(parent["complete_original_helper_definitions"]),
         "all seven coordinator and six complete artifact helpers retain their whole predecessor identities")
    for name, raw in (("whole-direct-ieee2462-builder", body), ("whole-direct-ieee2462-reader", binding._derived)):
        compile(ast.parse(raw, filename=name), name, "exec", dont_inherit=True, optimize=0)
    need(canonical(composer.check_sources()) == canonical(static),
         "every complete original/current native source proof remains equal after all imports")
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "all complete source and preflight inputs unchanged")
    report = dict(
        schema="heptatorch.nested-options-int32-public-ad-direct-ieee.preflight.v1",
        status="PASS_COMPLETE2462_DIRECT_IEEE_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, fixed_source_input_count=19, fixed_parent_python_source_count=5,
        final_functions=2462, parent_functions=2461, changed_parent_functions=4,
        mathematical_changed_parent_functions=2, structural_changed_parent_functions=2,
        added_functions=1, unchanged_parent_functions=2457,
        complete_original_direct2461_preflight=parent,
        complete_original_direct2461_preflight_identity=identity(parent_raw),
        complete_original1649_workflow_inverse=workflow_proof,
        complete_builder_derivation=builder_proof, complete_binding_derivation=inverse,
        complete_embedded_constructor_identity=constructor_pin,
        embedded_constructor_identity_verified_before_cold=True,
        complete_native_source_preflight=static, complete_frozen_HIA_source_framing=framing,
        complete_original_helper_definitions=helper_identities, complete_original_helper_definition_count=13,
        original_rejected_source_controls=parent["original_rejected_source_controls"],
        clone_rejected_source_controls=parent["clone_rejected_source_controls"],
        original_source_control_count=6, clone_source_control_count=7, source_arithmetic_scalar_cases=21561,
        complete_original2461_and_every_ancestor_source_admission_retained=True,
        whole_mapped2462_and_independent_CFG_inverses_required=True,
        all2457_unaffected_complete_parent_bodies_and_all_existing_ABIs_preserved=True,
        original_complete_first_binding_copy_layout_Version_and_public_domain_preserved=True,
        complete_original_shared_IEEE_pass_preserved=True,
        actual_existing_bound_operand_geometry_preserved=True,
        all_current_native_blocks_entry_reachable_required=True,
        complete_pool_policy_count=12, complete_Owner_function_count=10, complete_Owner_import_count=19,
        new_noncontiguous_public_user_view_source_present=False,
        original_four_nonC_direct_refusals_require_explicit_current_domain_successes=True,
        original_frozen_refusal_sources_and_history_must_remain_unchanged=True,
        original16_expected_gradient_rows_require_exact_current_mathematical_migration=True,
        no_gradient_Version_reset_or_synthetic_Tensor_identity=True,
        original_resource_limits_bytes=[20 << 20, 128 << 20], original_resource_comparisons_unchanged=True,
        original4944_and906_and_both12_resource_gates_required=True,
        original720_and5436_and_full3104_and_current104_same_image_gates_required=True,
        actual_final_planner_units_required_without_a_fixed_count=True,
        complete_inputs=inputs, entire_receiving_source_not_yet_composed=True,
        source_only=True, compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        current104_gradients_qualified=False, mixed_operation_graphs_qualified=False,
        typed_triangle_gradients_qualified=False, public_reference_lifetimes_qualified=False,
        Int32_autograd_qualified=False, old_image_evidence_transferred=False,
        old_failed_build_or_numerical_qualification_transferred=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in (
        "status", "own_python_source_count", "final_functions", "parent_functions",
        "complete_original_helper_definition_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
