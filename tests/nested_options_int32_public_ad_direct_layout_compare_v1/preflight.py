#!/usr/bin/env python3
"""Retain both exact sibling preflights and whole-source/cold readers for the complete2465 union."""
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
DIRECTORY = CURRENT / "nested_options_int32_public_ad_direct_layout_compare_v1"
OWN = [
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_v1/compose.py",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_v1/derive.py",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_v1/build.py",
    "tests/nested_options_int32_public_ad_direct_layout_compare_v1/binding.py",
    "tests/nested_options_int32_public_ad_direct_layout_compare_v1/preflight.py"
]
PINS = {
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_v1/compose.py": "64ec59129753a23c31a50044dc596da26794c212dcc3c5502f838e475a7e5f79",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_v1/derive.py": "7fc279822833fc8152cbd44147725725c4b7e49d2e36583ea89460fdb642c078",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_v1/build.py": "88df7cef31af661734190efd8dc9175314e4e4cf8c7ed6166b135782acf5cd9c",
    "tests/nested_options_int32_public_ad_direct_layout_compare_v1/binding.py": "128c505c8ef4af0e96dfe9f60caffc4414167d82e91dba76356d04dcb2e22eb7",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/compose.py": "ce87cd2d5a4ff8c9f9687cd9a40ee346a0262fa6a2e1f367af75b05b282c29d3",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/derive.py": "c459e09950b51921c57c05a43415a3ca984e6d816441b45448dc165a82309035",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/build.py": "483e21adf6143eca6325c8284c3b0a75e7e705cc695fbc2d69b213d4ed143489",
    "tests/nested_options_int32_public_ad_direct_layout_v1/binding.py": "6c8979d276c00e6f39537f15195f739824e6fca466bfe45259d749afd667c21b",
    "tests/nested_options_int32_public_ad_direct_layout_v1/preflight.py": "5a14200329ff864dcd202252818f8a5b0dc914341e6e2fef98218a4c7295b856",
    "tools/current_runtime/nested_options_int32_compare_v1/compose.py": "d89dbb5bc222ebf73fdc043aac6162ee2dbd42170859b25db2b27efe61f18168",
    "tools/current_runtime/nested_options_int32_compare_v1/derive.py": "461094aa8ed4f6acba12b36d50fabc2bc6dfd34a201bbf709826921083441cc0",
    "tools/current_runtime/nested_options_int32_compare_v1/build.py": "cff03d2d14f39b5a74074db3d829169745a1ab5f6be0b5a113b72add4cb367e8",
    "tests/nested_options_int32_compare_v1/binding.py": "216d6bb3c8b9335834595ddca34f210b18c9eeba104a37eba10e12cfccfc76ac",
    "tests/nested_options_int32_compare_v1/preflight.py": "a491af17be32c206dd8b1c0c1ccff76df88a477bb6fb9c8d4da8c83735a27812",
    ".github/workflows/hia-nested-options-int32-public-ad-direct-layout.yml": "49a7abf1a97d57c5d5f6b1556197ebfd608f235cb7380310b0841397f7c1a96e",
    ".github/workflows/hia-nested-options-int32-compare.yml": "5fe3d23b7034f3d5ff1bd91608902d3eaf1eff316323ac60f6664f48c96d3bad"
}

def need(ok, reason):
    if not ok:
        raise ValueError("complete2465 direct-layout/comparison preflight: " + reason)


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


def derive_bytes(original, edits):
    current, positions = original, []
    for edit in edits:
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(type(count) is int and count > 0 and before != after and current.count(before) == count,
             "every full-source derivation has an exact positive literal count")
        cursor = 0
        for _ in range(count):
            at = current.index(before, cursor)
            current = current[:at] + after + current[at+len(before):]
            positions.append((at, before, after))
            cursor = at + len(after)
    inverse = current
    for at, before, after in reversed(positions):
        need(inverse[at:at+len(after)] == after, "each complete source inverse range")
        inverse = inverse[:at] + before + inverse[at+len(after):]
    need(inverse == original, "whole original source restored byte for byte")
    global_inverse = current
    for edit in reversed(edits):
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(global_inverse.count(after) == count, "every whole global inverse has the same positive count")
        global_inverse = global_inverse.replace(after, before)
    need(global_inverse == original, "whole original source restored by literal global inverse")
    return current


def workflow_inverse(capture):
    original_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-direct-layout.yml"
    comparison_path = ROOT / ".github/workflows/hia-nested-options-int32-compare.yml"
    current_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-direct-layout-compare.yml"
    original = capture(original_path, dict(bytes=240231,
        sha256="49a7abf1a97d57c5d5f6b1556197ebfd608f235cb7380310b0841397f7c1a96e"))
    comparison = capture(comparison_path, dict(bytes=227820,
        sha256="5fe3d23b7034f3d5ff1bd91608902d3eaf1eff316323ac60f6664f48c96d3bad"))
    current = capture(current_path)
    ledger_raw = capture(DIRECTORY / "workflow-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.directlayoutcompare2465.complete-workflow-inverse.v1"
         and ledger["original_path"] == str(original_path.relative_to(ROOT))
         and ledger["current_path"] == str(current_path.relative_to(ROOT))
         and ledger["original"] == identity(original) and ledger["current"] == identity(current)
         and ledger["original_assertion_count"] == 1649
         and ledger["all_original_source_toolchain_cold_artifact_predicates_preserved"]
         and ledger["both_complete_source_preflights_and_strict2440_patch_contracts_preserved"]
         and ledger["complete_comparison_final_predicate_block_inverse"]
         and not ledger["numerical_qualification_transferred"],
         "whole fixed1649-assertion workflow and complete right-side final predicate derivation")
    need(derive_bytes(original, ledger["edits"]) == current, "every new workflow byte follows the full original inverse")
    comparison_ledger_path = CURRENT / "nested_options_int32_compare_v1/workflow-edits.json"
    comparison_ledger_raw = capture(comparison_ledger_path, dict(bytes=34545,
        sha256="06933a9acb89bc88b8470661f82c880eed41e3f8b680e51699ac313da0b48e90"))
    comparison_ledger = json.loads(comparison_ledger_raw)
    common_workflow = capture(ROOT / comparison_ledger["original_path"], comparison_ledger["original"])
    need(comparison_ledger["current"] == identity(comparison)
         and derive_bytes(common_workflow, comparison_ledger["edits"]) == comparison,
         "the complete right-side1575-assertion workflow still restores the exact common1420 workflow")
    rows = [edit["after"].encode() for edit in comparison_ledger["edits"]
            if edit["before"] == '          print(binding["status"], binding["source_sha256"], binding["native_sha256"])\n']
    need(len(rows) == 1, "one entire original comparison final-predicate block")
    block = ledger["comparison_final_block_derivation"]
    need(identity(rows[0]) == block["original"], "complete original comparison final block identity")
    derived_block = derive_bytes(rows[0], block["edits"])
    need(identity(derived_block) == block["current"] and current.count(derived_block) == 1,
         "the complete derived comparison block executes exactly once in the new full workflow")
    assertions = lambda raw: sum(line.lstrip().startswith(b"assert ") for line in raw.splitlines())
    need(assertions(original) == 1649 and assertions(comparison) == 1575
         and assertions(rows[0]) == block["original_assertion_count"]
         and assertions(derived_block) == block["current_assertion_count"]
         and assertions(derived_block) >= assertions(rows[0])
         and assertions(current) == ledger["current_assertion_count"]
         and assertions(current) > 1649,
         "all original sibling and newly added source/cold predicates counted directly from complete bytes")
    need(b"            tools\n            tests\n            compatibility\n            validation\n            .github/workflows\n" in current
         and b"--include workspace/tools --include workspace/tests --include workspace/compatibility --include workspace/validation --include workspace/.github/workflows" in current
         and b"            reports/f32_public_ad_lifecycle_v3/public-reference49704851847\n" in current
         and b"--include workspace/reports/f32_public_ad_lifecycle_v3/public-reference49704851847" in current,
         "complete original source, all three workflow files and original actual diagnostic remain in checkout/archive")
    return dict(original=identity(original), comparison=identity(comparison), current=identity(current),
        ledger=identity(ledger_raw), whole_original_workflow_inverse=True,
        complete_comparison_workflow_to_common_inverse=True,
        complete_comparison_final_predicate_block_inverse=True,
        exact_positive_edits=len(ledger["edits"]),
        original_assertion_count=1649, comparison_assertion_count=1575,
        comparison_final_original_assertions=assertions(rows[0]),
        comparison_final_current_assertions=assertions(derived_block),
        current_assertion_count=assertions(current),
        all_current_and_inherited_source_paths_covered_by_checkout_and_archive=True,
        numerical_qualification_transferred=False)


def launcher_controls(build_raw, derive_raw, parent_derive_raw):
    tree = ast.parse(build_raw)
    targets = [node for node in tree.body if isinstance(node, ast.Assert)
               and "hexdigest" in ast.dump(node.test, include_attributes=False)]
    expected = ast.parse('assert hashlib.sha256(raw).hexdigest() == "7fc279822833fc8152cbd44147725725c4b7e49d2e36583ea89460fdb642c078"').body[0]
    need(len(targets) == 1 and ast.dump(targets[0], include_attributes=False) ==
         ast.dump(expected, include_attributes=False),
         "the actual executable launcher guard binds the current complete derive file")
    statement = compile(ast.Module(body=targets, type_ignores=[]),
                        "<actual-complete2465-build-launcher-guard>", "exec",
                        dont_inherit=True, optimize=0)
    exec(statement, {"hashlib": hashlib, "raw": derive_raw})
    rejected = []
    for label, raw in (("old-direct2461-derive", parent_derive_raw),
                       ("changed-current-derive", derive_raw + b"\n")):
        try:
            exec(statement, {"hashlib": hashlib, "raw": raw})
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


def embedded_constructor_pins(raw, capture):
    tree = ast.parse(raw)
    expected = {
        "union2465_composer_path": DIRECTORY / "compose.py",
        "direct2461_composer_path": CURRENT / "nested_options_int32_public_ad_direct_layout_v1/compose.py",
        "union2465_comparison_binding_path": ROOT / "tests/nested_options_int32_compare_v1/binding.py",
    }
    found = {}
    for variable, path in expected.items():
        nodes = [node for node in ast.walk(tree)
                 if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                 and isinstance(node.func.value, ast.Name) and node.func.value.id == "inputs"
                 and node.func.attr == "read" and len(node.args) == 2
                 and isinstance(node.args[0], ast.Name) and node.args[0].id == variable
                 and isinstance(node.args[1], ast.Call) and isinstance(node.args[1].func, ast.Name)
                 and node.args[1].func.id == "dict"]
        need(len(nodes) == 1 and not nodes[0].args[1].args
             and {part.arg for part in nodes[0].args[1].keywords} == {"bytes", "sha256"}
             and len(nodes[0].args[1].keywords) == 2,
             "one exact complete embedded source identity for " + variable)
        pin = {part.arg: ast.literal_eval(part.value) for part in nodes[0].args[1].keywords}
        need(pin == identity(capture(path)), "actual full source length and SHA agree before cold: " + variable)
        found[str(path)] = pin
    return found



def actual_builder_pointer(raw, expected_path, expected_body, expected_proof, capture):
    tree = ast.parse(raw)
    functions = [node for node in tree.body
                 if isinstance(node, ast.FunctionDef) and node.name == "admit_application"]
    need(len(functions) == 1, "one complete actual artifact admission function")
    assignments = [node for node in ast.walk(functions[0]) if isinstance(node, ast.Assign)]
    pointers = [node for node in assignments
                if any(isinstance(target, ast.Name) and target.id == "builder_path" for target in node.targets)]
    relative = expected_path.relative_to(ROOT).as_posix()
    expected_pointer = ast.parse("builder_path = ROOT / " + repr(relative)).body[0]
    need(len(pointers) == 1
         and ast.dump(pointers[0], include_attributes=False) == ast.dump(expected_pointer, include_attributes=False),
         "actual unique builder_path points to the current full receiving derive source")
    loaders = [node for node in assignments
               if any(isinstance(target, ast.Name) and target.id == "builder" for target in node.targets)]
    need(len(loaders) == 1 and isinstance(loaders[0].value, ast.Call)
         and isinstance(loaders[0].value.func, ast.Name) and loaders[0].value.func.id == "load"
         and len(loaders[0].value.args) == 2 and not loaders[0].value.keywords
         and ast.dump(loaders[0].value.args[0], include_attributes=False) ==
             ast.dump(ast.parse("builder_path", mode="eval").body, include_attributes=False),
         "the actual builder module loads exactly the validated pointer")
    expected_derivation = ast.parse("_, builder_proof = builder.derive()").body[0]
    derivations = [node for node in assignments
                   if any(isinstance(target, ast.Tuple) and any(
                       isinstance(part, ast.Name) and part.id == "builder_proof" for part in target.elts)
                       for target in node.targets)]
    need(len(derivations) == 1
         and ast.dump(derivations[0], include_attributes=False) == ast.dump(expected_derivation, include_attributes=False),
         "the actual compared builder proof is the complete returned derive result")
    expected_comparison = ast.parse('candidate["coordinator_derivation"] == builder_proof', mode="eval").body
    comparisons = [node for node in ast.walk(functions[0]) if isinstance(node, ast.Call)
                   and isinstance(node.func, ast.Name) and node.func.id == "need"
                   and node.args and ast.dump(node.args[0], include_attributes=False) ==
                       ast.dump(expected_comparison, include_attributes=False)]
    need(len(comparisons) == 1,
         "the complete candidate coordinator proof is directly compared without omitting any field")
    actual_path = (ROOT / pointers[0].value.right.value).resolve(strict=True)
    need(actual_path == expected_path.resolve(strict=True), "actual builder source resolves to the receiving layer")
    actual_source = capture(actual_path)
    actual = load(actual_path, "direct_compare2465_ast_selected_complete_builder")
    current_body, current_proof = actual.derive()
    need(current_body == expected_body and canonical(current_proof) == canonical(expected_proof),
         "the selected builder returns exactly the complete candidate coordinator source and proof")
    return dict(path=str(actual_path), source=identity(actual_source), complete_builder=identity(current_body),
        complete_builder_proof=identity(canonical(current_proof)),
        unique_actual_pointer_and_load_and_derive_verified=True,
        exact_unprojected_candidate_coordinator_proof_comparison=True)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized preflight without site or bytecode")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-report", type=Path, required=True)
    parser.add_argument("--comparison-report", type=Path, required=True)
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
    need(len(PINS) == 16, "four fixed current, ten whole sibling and two complete sibling-workflow sources")
    workflow_proof = workflow_inverse(capture)
    left_raw, right_raw = capture(args.parent_report), capture(args.comparison_report)
    left, right = json.loads(left_raw), json.loads(right_raw)
    need(left["schema"] == "heptatorch.nested-options-int32-public-ad-direct-layout.preflight.v1"
         and left["status"] == "PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_AST_AND_INVERSES"
         and left["own_python_source_count"] == left["fixed_parent_python_source_count"] == 5
         and left["fixed_source_input_count"] == 17
         and left["final_functions"] == 2461 and left["parent_functions"] == 2440
         and (left["changed_parent_functions"], left["added_functions"], left["unchanged_parent_functions"]) ==
             (9, 21, 2431)
         and left["complete_parent_clone_count"] == 12 and left["authored_private_helper_count"] == 9
         and left["complete_original_helper_definition_count"] == 13
         and left["complete_original1420_workflow_inverse"]["whole_original_workflow_inverse"]
         and left["complete_original1420_workflow_inverse"]["original_assertion_count"] == 1420
         and left["complete_original1420_workflow_inverse"]["current_assertion_count"] == 1649
         and left["embedded_constructor_identity_verified_before_cold"]
         and left["complete_embedded_constructor_identity"] ==
             identity(capture(CURRENT / "nested_options_int32_public_ad_direct_layout_v1/compose.py"))
         and left["new_noncontiguous_direct_leaf_source_present"]
         and left["new_noncontiguous_public_user_view_source_present"] is False
         and left["original_four_nonC_direct_refusals_require_explicit_current_domain_successes"]
         and left["original_frozen_refusal_sources_and_history_must_remain_unchanged"]
         and left["current_first_gradient_Version_depends_on_actual_leaf_layout"]
         and left["no_gradient_Version_reset_or_synthetic_Tensor_identity"]
         and left["actual_final_planner_units_required_without_a_fixed_count"],
         "complete original2461 preflight, exact framing/byte pins and explicit historical domain migration")
    need(right["schema"] == "heptatorch.nested-options-int32-compare.preflight.v1"
         and right["status"] == "PASS_COMPLETE2444_INT32_COMPARE_SOURCE_AST_AND_INVERSES"
         and right["own_python_source_count"] == right["fixed_parent_python_source_count"] == 5
         and right["fixed_source_input_count"] == 16
         and right["final_functions"] == 2444 and right["parent_functions"] == 2440
         and (right["changed_parent_functions"], right["added_functions"], right["unchanged_parent_functions"]) ==
             (1, 4, 2439)
         and right["complete_original_helper_definition_count"] == 13
         and right["complete_original1420_workflow_inverse"]["whole_original_workflow_inverse"]
         and right["complete_original1420_workflow_inverse"]["original_assertion_count"] == 1420
         and right["complete_original1420_workflow_inverse"]["current_assertion_count"] == 1575
         and right["comparison_source_control_count"] == 9 and right["prior_unary_source_control_count"] == 7
         and right["complete_actual_launcher_controls"]["complete_actual_launcher_guard_executed"]
         and right["complete_actual_launcher_controls"]["positive_current_guard"] == 1
         and right["complete_actual_launcher_controls"]["rejected_actual_launcher_dependency_count"] == 2
         and right["full_original_I64_comparison2566_inputs15396_calls_required"]
         and right["full_original_I64_comparison8_raw_controls_required"]
         and right["original_comparison6_allocation_failures_and6_recoveries_required"]
         and right["full_new_Int32_comparison_Bool_layout_Owner_and_resource_gates_required"]
         and right["original_comparison_resource_limit_bytes"] == 24 << 20,
         "complete original2444 comparison preflight, all source controls and unchanged full numerical/resource obligations")
    need(canonical(left["complete_original_acquire2440_preflight"]) ==
             canonical(right["complete_original_acquire2440_preflight"])
         and left["complete_original_acquire2440_preflight_identity"] ==
             right["complete_original_acquire2440_preflight_identity"],
         "both complete sibling gates retain the exact same full common2440 source preflight")
    for proof in (left, right):
        need(proof["source_only"] and proof["entire_receiving_source_not_yet_composed"]
             and proof["original_source_control_count"] == 6 and proof["clone_source_control_count"] == 7
             and proof["source_arithmetic_scalar_cases"] == 21561
             and proof["complete_pool_policy_count"] == 12
             and proof["complete_Owner_function_count"] == 10 and proof["complete_Owner_import_count"] == 19
             and proof["original_resource_limits_bytes"] == [20 << 20, 128 << 20]
             and proof["original_resource_comparisons_unchanged"]
             and not any(proof[name] for name in
                 ("compiler_executed", "native_executed", "actual_Torch_executed",
                  "mixed_operation_graphs_qualified", "typed_triangle_gradients_qualified",
                  "public_reference_lifetimes_qualified", "Int32_autograd_qualified",
                  "old_image_evidence_transferred", "runtime_qualified", "full_pytorch_rewrite_complete")),
             "all original Owner/resource/control predicates remain source-only")
        for path, fact in proof["complete_inputs"].items():
            capture(path, fact)
    composer = load(DIRECTORY / "compose.py", "direct_compare2465_complete_native_source_preflight")
    static = composer.check_sources()
    need(static["schema"] ==
             "heptatorch.nested-options-int32-public-ad-direct-layout-compare.source-controls.v1"
         and static["status"] == "PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_SOURCE_CONTROLS"
         and (static["functions"], static["parent_functions"], static["comparison_functions"], static["common_functions"]) ==
             (2465, 2461, 2444, 2440)
         and canonical(static["complete_original2461_source_controls"]) ==
             canonical(left["complete_native_source_preflight"])
         and canonical(static["complete_original2444_source_controls"]) ==
             canonical(right["complete_native_source_preflight"])
         and static["changed_parent_functions"] == list(composer.CHANGED)
         and static["added_functions"] == list(composer.ADDED)
         and static["changed_common_functions"] == list(composer.PARENT_CHANGED + composer.CHANGED)
         and static["added_common_functions"] == list(composer.PARENT_ADDED + composer.ADDED)
         and static["disjoint_nine_plus_one_changes_and_twenty_one_plus_four_additions"]
         and static["both_original_strict2440_patch_contracts_unmodified"]
         and static["complete_both_parent_and_common_source_inverses_still_required"]
         and static["whole_original_I64_comparison_and_Bool_layout_bodies_preserved"]
         and static["direct_only_noncontiguous_raw16_leaf_scope_preserved"]
         and static["new_public_noncontiguous_view_domain_not_enabled"]
         and static["complete_original_Owner_clone_and_all_resource_limits_preserved"]
         and static["every_original_unaffected_population_and_explicit_four_case_domain_migration_required"]
         and static["all_comparison_2566_15396_24MiB_and_new_Int32_populations_required"]
         and static["source_only"]
         and not any(static[name] for name in
             ("native_built", "native_executed", "actual_Torch_executed", "runtime_qualified",
              "full_pytorch_rewrite_complete")),
         "complete merged source producer preserves both strict parent source contracts")
    for path, fact in static["inputs"].items():
        capture(path, fact)
    builder = load(DIRECTORY / "derive.py", "direct_compare2465_whole_builder_inverse")
    body, builder_proof = builder.derive()
    need(identity(body) == dict(bytes=47271,
             sha256="395ae38419fb69d3d669db9afd5f1a9ad4cbe9411710c7a3b229a5ddf05ddb8e")
         and builder_proof["complete_original_source_inverse"] and len(builder_proof["edits"]) == 11
         and canonical(builder_proof["previous_builder_derivation"]) == canonical(left["complete_builder_derivation"])
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["complete_original2461_and2444_and_common2440_sources_reexecuted"]
         and builder_proof["both_original_strict2440_patch_contracts_unmodified"]
         and builder_proof["complete_both_siblings_and_common_whole_source_inverses_required"]
         and builder_proof["full_I64_comparison_2566_15396_and24MiB_six_fail_six_recover_preserved"]
         and builder_proof["all_new_Int32_comparison_and_direct_layout_same_image_populations_required"]
         and builder_proof["complete_actual_planner_units_bound_without_a_fixed_count"]
         and not builder_proof["numerical_qualification_transferred"],
         "whole original43772-byte coordinator and all current two-parent cold/source predicates")
    previous_builder = load(CURRENT / "nested_options_int32_public_ad_direct_layout_v1/derive.py",
                            "direct_compare2465_complete_original_left_builder")
    original_builder, original_builder_proof = previous_builder.derive()
    need(identity(original_builder) == dict(bytes=43772,
             sha256="7d8a6b59ca7fe1aaaa5160862c35691d93278a1202508c7c92770219ada87c2a")
         and canonical(original_builder_proof) == canonical(left["complete_builder_derivation"])
         and derive_bytes(original_builder, builder_proof["edits"]) == body,
         "entire original left builder independently reconstructed by both complete inverse methods")
    comparison_builder = load(CURRENT / "nested_options_int32_compare_v1/derive.py",
                              "direct_compare2465_complete_original_right_builder")
    comparison_builder_body, comparison_builder_proof = comparison_builder.derive()
    need(identity(comparison_builder_body) == dict(bytes=43322,
             sha256="5f809325dd4d99dba1340ca5eb9082968584d4c450a549759e424a9c7f69cae7")
         and canonical(comparison_builder_proof) == canonical(right["complete_builder_derivation"]),
         "the entire original comparison builder and twelve whole-source edits remain preserved")
    binding = load(HERE / "binding.py", "direct_compare2465_complete_current_artifact_reader")
    inverse = binding.BINDING_DERIVATION
    need(identity(binding._derived) == dict(bytes=88716,
             sha256="7c14d4b650ee31e21d67397b9425087c1ad66dda8aeea827f0c90787dd26d1db")
         and identity(binding._original_bytes) == dict(bytes=74337,
             sha256="1d7fffad6682ed7ca28bbe8d44c5a31dcc0069ee0cbbe9e652776e797f49c86d")
         and binding._inverse == binding._original_bytes
         and inverse["complete_original_source_inverse"] and len(inverse["explicit_edits"]) == 22
         and derive_bytes(binding._original_bytes, inverse["explicit_edits"]) == binding._derived
         and canonical(binding.INT32_PUBLIC_AD_DIRECT_LAYOUT_BINDING_DERIVATION) ==
             canonical(left["complete_binding_derivation"])
         and inverse["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and inverse["complete_original_direct2461_and_compare2444_and_common2440_source_admissions_reexecuted"]
         and inverse["complete_both_parent_and_common_source_inverses_required"]
         and inverse["both_original_strict2440_patch_contracts_unmodified"]
         and inverse["entire_original2461_reader_and_all13_helper_definitions_preserved"]
         and inverse["complete_original_I64_2566_15396_and24MiB_resources_required"]
         and inverse["all_new_Int32_comparison_and_direct_layout_populations_on_one_same_image_required"]
         and inverse["full_actual_planner_units_and_artifacts_bound_without_a_fixed_count"]
         and not inverse["numerical_qualification_transferred"]
         and binding.PROFILES == {"nestedint32publicaddirectlayoutcompare_2465":
                                  {"functions": 2465, "prefix": "hianestedint32publicaddirectlayoutcompare"}},
         "the entire74337-byte source/cold/artifact reader retains all original predicates and final artifact-first binding")
    embedded_pins = embedded_constructor_pins(binding._derived, capture)
    comparison_binding = load(ROOT / "tests/nested_options_int32_compare_v1/binding.py",
                              "direct_compare2465_complete_comparison_source_reader")
    need(identity(comparison_binding._derived) == dict(bytes=69937,
             sha256="bbdd1681d4d2901cf8434d4571fb0f7721819fd835f5ccf50fdc1633f02f475f")
         and comparison_binding._inverse == comparison_binding._original_bytes
         and canonical(comparison_binding.BINDING_DERIVATION) ==
             canonical(right["complete_binding_derivation"]),
         "the complete original comparison reader's full source inverse remains independently bound")
    builder_pointers = {}
    for label, raw, path, expected_body, expected_proof in (
        ("union2465", binding._derived, DIRECTORY / "derive.py", body, builder_proof),
        ("direct2461", binding._original_bytes,
         CURRENT / "nested_options_int32_public_ad_direct_layout_v1/derive.py",
         original_builder, original_builder_proof),
        ("compare2444", comparison_binding._derived,
         CURRENT / "nested_options_int32_compare_v1/derive.py",
         comparison_builder_body, comparison_builder_proof),
    ):
        builder_pointers[label] = actual_builder_pointer(raw, path, expected_body, expected_proof, capture)
    current_pointer = b'    builder_path = ROOT / "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_v1/derive.py"\n'
    obsolete_pointer = b'    builder_path = ROOT / "tools/current_runtime/nested_options_int32_public_ad_direct_layout_v1/derive.py"\n'
    need(binding._derived.count(current_pointer) == 1, "one actual current2465 builder pointer")
    pointer_rejected = False
    try:
        actual_builder_pointer(binding._derived.replace(current_pointer, obsolete_pointer),
            DIRECTORY / "derive.py", body, builder_proof, capture)
    except (ValueError, AssertionError):
        pointer_rejected = True
    need(pointer_rejected and set(builder_pointers) == {"union2465", "direct2461", "compare2444"},
         "the exact obsolete parent pointer is refused before either cold build")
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
    need(len(helper_identities) == 13, "seven coordinator and six entire artifact helper definitions unchanged")
    for name, raw in (("whole-direct-compare2465-builder", body),
                      ("whole-direct-compare2465-reader", binding._derived),
                      ("whole-original-comparison2444-builder", comparison_builder_body),
                      ("whole-original-comparison2444-reader", comparison_binding._derived)):
        tree = ast.parse(raw, filename=name)
        compile(tree, name, "exec", dont_inherit=True, optimize=0)
        expected_main = ast.parse('if __name__ == "__main__":\n    main()\n').body[0]
        need(ast.dump(tree.body[-1], include_attributes=False) ==
             ast.dump(expected_main, include_attributes=False), "whole current and sibling producer main guard")
    inherited_names = sorted({node.id for node in ast.walk(ast.parse(binding._derived))
                             if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)
                             and node.id.endswith("BINDING_DERIVATION")})
    need(len(inherited_names) == 19 and all(hasattr(binding, name) for name in inherited_names),
         "all nineteen complete reader derivation variables are defined")
    old_names = {node.id for node in ast.walk(ast.parse(binding._original_bytes)) if isinstance(node, ast.Name)}
    current_names = {node.id for node in ast.walk(ast.parse(binding._derived)) if isinstance(node, ast.Name)}
    union_names = sorted(name for name in current_names if name.startswith("union2465_"))
    need(len(union_names) == 9 and not set(union_names) & old_names,
         "all nine union reader variables are disjoint from the entire original reader")
    launcher = launcher_controls(capture(DIRECTORY / "build.py"),
        capture(DIRECTORY / "derive.py"),
        capture(CURRENT / "nested_options_int32_public_ad_direct_layout_v1/derive.py"))
    need(canonical(composer.check_sources()) == canonical(static),
         "all complete native source proofs remain equal after all original/current producer imports")
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "every complete source/preflight input unchanged")
    report = dict(
        schema="heptatorch.nested-options-int32-public-ad-direct-layout-compare.preflight.v1",
        status="PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, fixed_source_input_count=16, fixed_sibling_python_source_count=10,
        final_functions=2465, parent_functions=2461, comparison_functions=2444, common_functions=2440,
        changed_parent_functions=1, added_functions=4, unchanged_parent_functions=2460,
        changed_comparison_parent_functions=9, added_comparison_parent_functions=21,
        unchanged_comparison_parent_functions=2435,
        changed_common_functions=10, added_common_functions=25, unchanged_common_functions=2430,
        complete_original_direct2461_preflight=left,
        complete_original_direct2461_preflight_identity=identity(left_raw),
        complete_original_compare2444_preflight=right,
        complete_original_compare2444_preflight_identity=identity(right_raw),
        complete_original1649_workflow_inverse=workflow_proof,
        complete_builder_derivation=builder_proof, complete_binding_derivation=inverse,
        complete_comparison_builder_derivation=comparison_builder_proof,
        complete_comparison_source_reader_derivation=comparison_binding.BINDING_DERIVATION,
        complete_native_source_preflight=static, complete_actual_launcher_controls=launcher,
        complete_actual_builder_pointer_bindings=builder_pointers,
        actual_builder_pointer_binding_count=len(builder_pointers),
        current_builder_coordinator_proof_verified_before_cold=True,
        obsolete_parent_builder_pointer_rejected_before_cold=pointer_rejected,
        complete_embedded_source_identities=embedded_pins,
        embedded_source_identity_count=len(embedded_pins),
        all_embedded_source_bytes_and_SHA_verified_before_cold=True,
        complete_original_helper_definitions=helper_identities, complete_original_helper_definition_count=13,
        complete_defined_reader_derivation_names=inherited_names, new_reader_variable_names=union_names,
        original_rejected_source_controls=left["original_rejected_source_controls"],
        clone_rejected_source_controls=left["clone_rejected_source_controls"],
        comparison_rejected_source_controls=right["comparison_rejected_source_controls"],
        original_source_control_count=6, clone_source_control_count=7,
        comparison_source_control_count=9, prior_unary_source_control_count=7,
        source_arithmetic_scalar_cases=21561,
        complete_pool_policy_count=12, complete_Owner_function_count=10, complete_Owner_import_count=19,
        both_original_strict2440_patch_contracts_unmodified=True,
        complete_both_parents_and_common_source_inverses_still_required=True,
        complete_original_Owner_resource_and_unaffected_numerical_populations_preserved=True,
        complete_original_comparison_final_predicate_block_preserved_by_inverse=True,
        new_noncontiguous_direct_leaf_source_present=True,
        new_noncontiguous_public_user_view_source_present=False,
        original_four_nonC_direct_refusals_require_explicit_current_domain_successes=True,
        original_frozen_refusal_sources_and_history_must_remain_unchanged=True,
        current_first_gradient_Version_depends_on_actual_leaf_layout=True,
        no_gradient_Version_reset_or_synthetic_Tensor_identity=True,
        original_resource_limits_bytes=[20 << 20, 128 << 20],
        original_comparison_resource_limit_bytes=24 << 20,
        original_resource_comparisons_unchanged=True,
        original4944_906_720_5436_full3104_and_current_direct_layout_same_image_gates_required=True,
        full_I64_2566_15396_and_new_Int32_comparison_same_image_gates_required=True,
        original_comparison_six_allocation_failures_and_six_recoveries_required=True,
        same_Owner_new_direct_layout_AD_and_Int32_comparison_both_orders_required=True,
        actual_final_planner_units_required_without_a_fixed_count=True,
        complete_inputs=inputs, entire_receiving_source_not_yet_composed=True,
        source_only=True, compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        mixed_operation_graphs_qualified=False, typed_triangle_gradients_qualified=False,
        public_reference_lifetimes_qualified=False, Int32_autograd_qualified=False,
        new_direct_layout_gradients_qualified=False, Int32_comparison_numerical_populations_qualified=False,
        old_image_evidence_transferred=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in (
        "status", "own_python_source_count", "final_functions", "parent_functions",
        "comparison_functions", "common_functions", "complete_original_helper_definition_count")},
        sort_keys=True))


if __name__ == "__main__":
    main()
