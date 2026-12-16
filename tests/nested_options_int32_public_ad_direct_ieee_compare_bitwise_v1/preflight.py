#!/usr/bin/env python3
"""Preserve both full parent gates and qualify complete2469 source/cold inputs without numerical claims."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CURRENT = ROOT / "tools/current_runtime"
DIRECTORY = CURRENT / "nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1"
PARENT_DIRECTORY = CURRENT / "nested_options_int32_public_ad_direct_layout_compare_bitwise_v1"
IEEE_DIRECTORY = CURRENT / "nested_options_int32_public_ad_direct_ieee_v1"
OWN = [
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/compose.py",
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/derive.py",
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/build.py",
    "tests/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/binding.py",
    "tests/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/preflight.py"
]
PINS = {
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/compose.py": {
        "bytes": 36602,
        "sha256": "cff0b44b4a5ba6d98720d3be24bb6257403e7b3c6910e7621f413d9285ee1ac9"
    },
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/derive.py": {
        "bytes": 14776,
        "sha256": "f77a3ebbf56dd54112bb4001b00e6f1217d67d3eb9ca4fbbfa0b9e285a19c601"
    },
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/build.py": {
        "bytes": 966,
        "sha256": "b84254fb7e6f07e6d327a4de7351e281178c91564fa8bc1c8307c27f17d4d9d5"
    },
    "tests/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/binding.py": {
        "bytes": 29685,
        "sha256": "c7a78c896e1be93079784dd586da1c75b10cf3575c6db9a04adaa6252af365cb"
    },
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/compose.py": {
        "bytes": 26810,
        "sha256": "8a36da4de14f350f16d7a97e122f28faa59097918d9e7fef19627422d12d6d5e"
    },
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/derive.py": {
        "bytes": 15144,
        "sha256": "a54916a2c7c5ab91d7f34b2c0cf35e88965fd71a1db9cf8e27733589f6d441d8"
    },
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/build.py": {
        "bytes": 971,
        "sha256": "399657a1586ede7d48f3dd77d41db098d870773d423c55b8e443694d9384c48e"
    },
    "tests/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/binding.py": {
        "bytes": 43266,
        "sha256": "a5122935f827417f9b46a1032de6c0642a7989bf70e91556eb8e6d34693e9933"
    },
    "tests/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/preflight.py": {
        "bytes": 50197,
        "sha256": "135630e12185c58e526340657191d20d8ff088d065117c7a8abdc39014555714"
    },
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_v1/compose.py": {
        "bytes": 30658,
        "sha256": "6a2c5546e3e4ab5620a393eccc6e4faf6257c18838846a537916355808353097"
    },
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_v1/derive.py": {
        "bytes": 6763,
        "sha256": "bd2a8f5426e422814582c54d765631dcd962395597f0a96912d92b1e840b5760"
    },
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_v1/build.py": {
        "bytes": 972,
        "sha256": "367d42bd6969697807f3328d991a9f39ec165ffaffe2c1bfccde1e608685e919"
    },
    "tests/nested_options_int32_public_ad_direct_ieee_v1/binding.py": {
        "bytes": 21291,
        "sha256": "aa191cb0592d28e0c817dbab2c6115cccdd9f655ffa837b581780fcadaf932f5"
    },
    "tests/nested_options_int32_public_ad_direct_ieee_v1/preflight.py": {
        "bytes": 30426,
        "sha256": "2961a387991b59d3cf91710dfc6b1fd3655cb0f57a05911adb7a349cfc1a4722"
    },
    ".github/workflows/hia-nested-options-int32-public-ad-direct-ieee.yml": {
        "bytes": 270244,
        "sha256": "198e692ab4eefc5ce2f43207f2e0b9ef9ad6b70c5ce0322dff148701b93452cf"
    },
    ".github/workflows/hia-nested-options-int32-public-ad-direct-layout-compare-bitwise.yml": {
        "bytes": 314849,
        "sha256": "a9d55d8e880ccaf988a29b89b59289136c73643ad8e72aede501865f938349d9"
    }
}

def need(ok, reason):
    if not ok:
        raise ValueError("complete2469 operand-layout/operator preflight: " + reason)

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


def source_budget_controls(old_body,body,builder_proof):
    edits = builder_proof["edits"]
    original2469 = derive_bytes(old_body,edits[:11])
    need(identity(original2469) == dict(bytes=55470,
             sha256="a370fb6d589d1c87183a2bd6f5e7eab342c4d98b3dfa4bd285c41bd22dd151ab")
         and builder_proof["complete_original2469_host_budget_builder_inverse"]
         and builder_proof["complete_original2469_builder"] == identity(original2469)
         and len(edits) == 12 and derive_bytes(original2469,edits[11:]) == body,
         "the complete original timed-out2469 builder is retained by one exact scoped host-budget inverse")
    scope = builder_proof["complete_final_source_composition_budget"]
    need(scope == dict(
             stage="composed",source_program="nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/compose.py",
             minimum_host_seconds=7200,original_default_process_seconds=1800,
             original_timeout_restored_in_finally=True,
             exact_original_stage_argv_and_all_source_predicates_unchanged=True,
             all_other_source_native_compiler_and_resource_deadlines_unchanged=True,
             original_timed_out_run=49772115422),
         "only the final Python source composer receives the explicit host floor")
    edit = edits[-1]
    need(edit["count"] == 1 and edit["after"] in body.decode()
         and edit["before"] in original2469.decode(),
         "the admitted entire timeout block is physically present in the current complete builder")
    original_lines = edit["before"].splitlines(keepends=True)
    current_lines = edit["after"].splitlines(keepends=True)
    need(all(not line.strip() or line.startswith("        ") for line in original_lines + current_lines),
         "complete original/current timeout statements retain their exact main scope")
    original_block = "".join(line[8:] if line.startswith("        ") else line for line in original_lines)
    current_block = "".join(line[8:] if line.startswith("        ") else line for line in current_lines)
    original_tree,current_tree = ast.parse(original_block),ast.parse(current_block)
    before_calls = [node for node in ast.walk(original_tree) if isinstance(node,ast.Call)
                    and isinstance(node.func,ast.Name) and node.func.id == "stage"]
    after_calls = [node for node in ast.walk(current_tree) if isinstance(node,ast.Call)
                   and isinstance(node.func,ast.Name) and node.func.id == "stage"]
    need(len(before_calls) == len(after_calls) == 1
         and ast.dump(before_calls[0],include_attributes=False) ==
             ast.dump(after_calls[0],include_attributes=False),
         "the entire original composed invocation and every original argument remain exact")
    code = compile(current_tree,"<complete2469-actual-host-budget-block>","exec",
                   dont_inherit=True,optimize=0)
    controls = []
    for original_timeout in (1800,9000):
        for stage_raises in (False,True):
            arguments = types.SimpleNamespace(timeout=original_timeout)
            captured = []
            marker = object()
            def stage(*values):
                captured.append(dict(timeout_seconds=arguments.timeout,label=values[0],
                    package=values[1],arguments=[str(value) for value in values[2]],
                    functions=values[3],expected=values[4]))
                if stage_raises:
                    raise ValueError("injected-final-source-failure")
                return marker
            namespace = dict(args=arguments,report={},HERE=DIRECTORY,
                ieee2469_parent=ROOT / "control-parent2468",
                ieee2469_sibling=ROOT / "control-sibling2462",
                output=ROOT / "control-application",FUNCTIONS=2469,stage=stage)
            observed_exception = None
            try:
                exec(code,namespace)
            except ValueError as error:
                observed_exception = str(error)
            need(observed_exception == ("injected-final-source-failure" if stage_raises else None)
                 and arguments.timeout == original_timeout and len(captured) == 1
                 and captured[0]["timeout_seconds"] == max(original_timeout,7200)
                 and captured[0]["label"] == "composed"
                 and captured[0]["package"] == "nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1"
                 and captured[0]["functions"] == 2469
                 and captured[0]["expected"] == "PASS_COMPLETE2469_IEEE_COMPARE_BITWISE_SOURCE_INVERSES"
                 and (stage_raises or namespace["corrected"] is marker),
                 "both actual success and exception paths restore the original subsequent/compiler deadline")
            budget = namespace["report"]["final_source_composition_budget"]
            need(budget["original_process_timeout_seconds"] == original_timeout
                 and budget["source_process_timeout_seconds"] == max(original_timeout,7200)
                 and budget["restored_process_timeout_seconds"] == original_timeout
                 and budget["restored_in_finally"] is True
                 and budget["source_program"] == str((DIRECTORY / "compose.py").resolve(strict=True)),
                 "the full actual report records the extended source budget and restored native budget")
            controls.append(dict(original_timeout_seconds=original_timeout,
                injected_exception=stage_raises,complete_stage_call=captured[0],report=budget))
    return dict(complete_original2469_builder=identity(original2469),
        complete_current_builder=identity(body),complete_original_scope=scope,
        entire_current_timeout_block=identity(current_block.encode()),
        complete_original_stage_call_unchanged=True,restoration_controls=controls,
        original_1800_second_native_compiler_default_unchanged=True,
        original20_128_24_56MiB_and_all_native_request_limits_unchanged=True,
        original_failed_run=49772115422,source_control_only=True,
        actual_native_or_Torch_executed=False)

def workflow_inverse(capture):
    original_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-direct-layout-compare-bitwise.yml"
    current_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-direct-ieee-compare-bitwise.yml"
    original = capture(original_path, PINS[original_path.relative_to(ROOT).as_posix()])
    current = capture(current_path)
    ledger_raw = capture(DIRECTORY / "workflow-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.directieeecomparebitwise2469.complete-workflow-inverse.v1"
         and ledger["original_path"] == original_path.relative_to(ROOT).as_posix()
         and ledger["current_path"] == current_path.relative_to(ROOT).as_posix()
         and ledger["original"] == identity(original) and ledger["current"] == identity(current)
         and ledger["original_assertion_count"] == 2097
         and ledger["all_original_source_toolchain_cold_artifact_predicates_preserved"]
         and ledger["both_complete_frozen_parent_preflights_executed"]
         and ledger["only_current_final_image_cold_built_twice"]
         and ledger["current_actual_builder_pointer_and_complete_source_pins_checked"]
         and not ledger["numerical_qualification_transferred"],
         "full2097-predicate parent workflow, both unchanged source gates and current cold scope")
    need(derive_bytes(original, ledger["edits"]) == current,
         "every current workflow byte restores the entire old2468 workflow by both inverses")
    assertions = lambda raw: sum(line.lstrip().startswith(b"assert ") for line in raw.splitlines())
    need(assertions(original) == 2097 and assertions(current) == ledger["current_assertion_count"]
         and assertions(current) > 2097, "complete old and added assertion populations counted from real source")
    for path in (
        b"tests/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/preflight.py",
        b"tests/nested_options_int32_public_ad_direct_ieee_v1/preflight.py",
        b"tests/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/preflight.py"):
        need(b"python3.12 -I -S -B " + path + b" --" in current,
             "actual isolated invocation of each entire parent and current preflight")
    need(b"            tools\n            tests\n            compatibility\n            validation\n            .github/workflows\n" in current
         and b"--include workspace/tools --include workspace/tests --include workspace/compatibility --include workspace/validation --include workspace/.github/workflows" in current
         and b"            reports/nested_options_int32_public_ad_direct_layout_v1/compile49730913966\n" in current
         and b"--include workspace/reports/nested_options_int32_public_ad_direct_layout_v1/compile49730913966" in current,
         "all complete source, workflow and exact original compiler AB inputs retained in checkout and archive")
    old_launcher = capture(PARENT_DIRECTORY / "build.py")
    launcher = capture(DIRECTORY / "build.py")
    wrapper = ledger["complete_build_launcher_inverse"]
    need(wrapper["original"] == identity(old_launcher) and wrapper["current"] == identity(launcher)
         and len(wrapper["edits"]) == 4 and derive_bytes(old_launcher, wrapper["edits"]) == launcher,
         "entire old2468 launcher retained by all four positive source inverses")
    return dict(original=identity(original), current=identity(current), ledger=identity(ledger_raw),
        exact_positive_edits=len(ledger["edits"]), original_assertion_count=2097,
        current_assertion_count=assertions(current), whole_original_workflow_inverse=True,
        whole_original_launcher_inverse=True, both_entire_parent_preflight_invocations_preserved=True,
        all_source_and_evidence_paths_covered_by_checkout_and_archive=True,
        numerical_qualification_transferred=False)


def launcher_controls(build_raw, derive_raw, parent_derive_raw):
    tree = ast.parse(build_raw)
    targets = [node for node in tree.body if isinstance(node, ast.Assert)
               and "hexdigest" in ast.dump(node.test, include_attributes=False)]
    expected = ast.parse('assert hashlib.sha256(raw).hexdigest() == "f77a3ebbf56dd54112bb4001b00e6f1217d67d3eb9ca4fbbfa0b9e285a19c601"').body[0]
    need(len(targets) == 1 and ast.dump(targets[0], include_attributes=False) ==
         ast.dump(expected, include_attributes=False), "actual launcher guard binds entire current derive")
    statement = compile(ast.Module(body=targets, type_ignores=[]),
                        "<actual-complete2469-launcher-guard>", "exec", dont_inherit=True, optimize=0)
    exec(statement, {"hashlib": hashlib, "raw": derive_raw})
    rejected = []
    for label, raw in (("old-complete2468-derive", parent_derive_raw),
                       ("changed-current-derive", derive_raw + b"\n")):
        try:
            exec(statement, {"hashlib": hashlib, "raw": raw})
        except AssertionError:
            rejected.append(label)
        else:
            raise ValueError("accepted wrong actual launcher dependency: " + label)
    expected_main = ast.parse('if __name__ == "__main__":\n    module.main()\n').body[0]
    need(ast.dump(tree.body[-1], include_attributes=False) ==
         ast.dump(expected_main, include_attributes=False), "launcher executes the complete current coordinator")
    return dict(actual_guard_AST=ast.dump(targets[0], include_attributes=False),
        current_derive_identity=identity(derive_raw), complete_actual_launcher_guard_executed=True,
        positive_current_guard=1, rejected_actual_launcher_dependencies=rejected,
        rejected_actual_launcher_dependency_count=2, entire_builder_or_native_executed_by_controls=False)

def embedded_constructor_pins(raw, capture):
    tree = ast.parse(raw)
    expected = {
        "ieee2469_composer_path": DIRECTORY / "compose.py",
        "cfg2468_composer_path": PARENT_DIRECTORY / "compose.py",
        "bitwise2468_composer_path": CURRENT / "nested_options_int32_public_ad_direct_layout_compare_bitwise_base_v1/compose.py",
        "union2465_composer_path": CURRENT / "nested_options_int32_public_ad_direct_layout_compare_v1/compose.py",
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
             and len(nodes[0].args[1].keywords) == 2, "one actual complete embedded source pin: " + variable)
        pin = {part.arg: ast.literal_eval(part.value) for part in nodes[0].args[1].keywords}
        need(pin == identity(capture(path)), "actual bytes and SHA agree before cold: " + variable)
        found[str(path)] = pin
    return found


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized preflight without site or bytecode")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-report", type=Path, required=True)
    parser.add_argument("--ieee-report", type=Path, required=True)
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
        need(expected is None or fact == expected, "whole fixed input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "all repeated complete source bytes equal")
        return raw
    need({p.name for p in DIRECTORY.glob("*.py")} == {"compose.py", "derive.py", "build.py"}
         and {p.name for p in HERE.glob("*.py")} == {"binding.py", "preflight.py"},
         "exact five new complete source/cold producers")
    for relative in OWN:
        raw = capture(ROOT / relative)
        compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    for relative, fact in PINS.items():
        raw = capture(ROOT / relative, fact)
        if relative.endswith(".py"):
            compile(ast.parse(raw, filename=relative), relative, "exec", dont_inherit=True, optimize=0)
    need(len(PINS) == 16, "four current, ten complete parent Python producers and both entire parent workflows")
    workflow_proof = workflow_inverse(capture)
    parent_raw, ieee_raw = capture(args.parent_report), capture(args.ieee_report)
    parent, ieee_report = json.loads(parent_raw), json.loads(ieee_raw)
    need(parent["schema"] == "heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.preflight.v2"
         and parent["status"] == "PASS_COMPLETE2468_BITWISE_CFG_SOURCE_AST_AND_INVERSES"
         and (parent["final_functions"], parent["parent_functions"], parent["bitwise_functions"],
              parent["common_functions"]) == (2468,2465,2443,2440)
         and parent["own_python_source_count"] == 5 and parent["fixed_source_input_count"] == 23
         and parent["complete_original1975_workflow_inverse"]["current_assertion_count"] == 2097
         and parent["complete_original1975_workflow_inverse"]["whole_original_workflow_inverse"]
         and parent["actual_builder_pointer_binding_count"] == 2
         and parent["current_builder_coordinator_proof_verified_before_cold"]
         and parent["obsolete_parent_builder_pointer_rejected_before_cold"]
         and parent["embedded_source_identity_count"] == 5
         and parent["complete_original_helper_definition_count"] == 13
         and parent["dense_bound_operand_layout_IEEE_correction_not_in_this_image"],
         "entire original2468 gate retained with its historical math scope and all exact source/cold checks")
    need(ieee_report["schema"] == "heptatorch.nested-options-int32-public-ad-direct-ieee.preflight.v1"
         and ieee_report["status"] == "PASS_COMPLETE2462_DIRECT_IEEE_SOURCE_AST_AND_INVERSES"
         and (ieee_report["final_functions"], ieee_report["parent_functions"]) == (2462,2461)
         and (ieee_report["changed_parent_functions"], ieee_report["added_functions"],
              ieee_report["unchanged_parent_functions"]) == (4,1,2457)
         and ieee_report["mathematical_changed_parent_functions"] == ieee_report["structural_changed_parent_functions"] == 2
         and ieee_report["own_python_source_count"] == 5 and ieee_report["fixed_source_input_count"] == 19
         and ieee_report["complete_original1649_workflow_inverse"]["current_assertion_count"] == 1835
         and ieee_report["complete_original1649_workflow_inverse"]["whole_original_workflow_inverse"]
         and ieee_report["complete_original_helper_definition_count"] == 13
         and ieee_report["actual_existing_bound_operand_geometry_preserved"]
         and ieee_report["complete_original_shared_IEEE_pass_preserved"],
         "entire mapped2462 gate and exact original bound-operand semantics retained")
    common_report = parent["complete_original2465_preflight"]["complete_original_direct2461_preflight"]
    need(canonical(common_report) == canonical(ieee_report["complete_original_direct2461_preflight"]),
         "both entire parent reports bind the identical complete frozen2461 source report")
    for report in (parent, ieee_report):
        need(report["source_only"] and report["entire_receiving_source_not_yet_composed"]
             and report["complete_pool_policy_count"] == 12
             and report["complete_Owner_function_count"] == 10 and report["complete_Owner_import_count"] == 19
             and report["source_arithmetic_scalar_cases"] == 21561
             and report["original_source_control_count"] == 6 and report["clone_source_control_count"] == 7
             and report["original_resource_limits_bytes"] == [20 << 20,128 << 20]
             and report["original_resource_comparisons_unchanged"]
             and report["original_frozen_refusal_sources_and_history_must_remain_unchanged"]
             and report["new_noncontiguous_public_user_view_source_present"] is False
             and report["no_gradient_Version_reset_or_synthetic_Tensor_identity"]
             and report["actual_final_planner_units_required_without_a_fixed_count"]
             and not any(report[key] for key in ("compiler_executed","native_executed","actual_Torch_executed",
                 "mixed_operation_graphs_qualified","typed_triangle_gradients_qualified",
                 "public_reference_lifetimes_qualified","Int32_autograd_qualified",
                 "old_image_evidence_transferred","runtime_qualified","full_pytorch_rewrite_complete")),
             "all complete original Owner/resource/domain obligations and unexecuted qualification scope retained")
        for path,fact in report["complete_inputs"].items():
            capture(path,fact)
    parent_preflight = load(ROOT / "tests/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/preflight.py",
                            "ieee2469_entire_frozen2468_preflight")
    pointer_preflight = load(ROOT / "tests/nested_options_int32_public_ad_direct_layout_compare_v1/preflight.py",
                             "ieee2469_entire_frozen2465_pointer_guard")
    composer = load(DIRECTORY / "compose.py","ieee2469_complete_source_controls")
    static = composer.check_sources()
    need(static["schema"] == "heptatorch.nested-options-int32-public-ad-direct-ieee-compare-bitwise.source-controls.v1"
         and static["status"] == "PASS_COMPLETE2469_IEEE_COMPARE_BITWISE_SOURCE_CONTROLS"
         and (static["functions"],static["parent_functions"],static["ieee_functions"],static["common_functions"]) ==
             (2469,2468,2462,2461)
         and static["changed_parent_functions"] == list(composer.CHANGED)
         and static["added_functions"] == list(composer.ADDED)
         and (len(composer.CHANGED),len(composer.ADDED)) == (2,1)
         and static["changed_ieee_parent_functions"] == list(composer.OPERATOR_CHANGED)
         and static["added_ieee_parent_functions"] == list(composer.OPERATOR_ADDED)
         and (len(composer.OPERATOR_CHANGED),len(composer.OPERATOR_ADDED)) == (2,7)
         and not set(composer.CHANGED) & set(composer.OPERATOR_CHANGED)
         and not set(composer.ADDED) & set(composer.OPERATOR_ADDED)
         and static["complete_both_parent_admissions_and_every_ancestor_required"]
         and static["exact_corrected2461_common_source_reconstruction_required"]
         and static["strict_original_mathematical_patch_and_CFG_count_domains_unmodified"]
         and static["original_unfixed2461_source_retained_by_complete_inverses"]
         and static["all_original_2468_and2462_same_image_populations_and_resources_required"]
         and static["complete_actual_operand_math_and_all_original_operator_bodies_required"]
         and static["all_current_function_CFGs_and_full_native_call_graph_required"]
         and static["source_only"] and not any(static[key] for key in (
             "native_built","native_executed","actual_Torch_executed","runtime_qualified",
             "old_image_qualification_transferred","full_pytorch_rewrite_complete")),
         "actual current union source gate preserves complete disjoint deltas and original strict domains")
    need(canonical(static["complete_original2468_source_controls"]) ==
             canonical(parent["complete_native_source_preflight"])
         and canonical(static["complete_original2462_source_controls"]) ==
             canonical(ieee_report["complete_native_source_preflight"])
         and canonical(static["complete_common_original2461_source_controls"]) ==
             canonical(common_report["complete_native_source_preflight"]),
         "all fields of both complete parent source gates and common original report independently reproduced")
    for path,fact in static["inputs"].items():
        capture(path,fact)
    _,_,_,structural = composer.layers(capture)
    cfg_controls = parent_preflight.exact_CFG_controls(structural,
        static["complete_original2468_source_controls"]["complete_CFG_source_controls"])
    actual_AB = parent_preflight.actual_compiler_AB(capture)
    need(canonical(cfg_controls) == canonical(parent["complete_CFG_source_controls"])
         and canonical(actual_AB) == canonical(parent["complete_actual_compiler_AB"]),
         "entire actual compiler AB and all three exact dead-block refusal controls independently rechecked")
    builder = load(DIRECTORY / "derive.py","ieee2469_complete_current_builder")
    body,builder_proof = builder.derive()
    old_builder = load(PARENT_DIRECTORY / "derive.py","ieee2469_complete_original2468_builder")
    old_body,old_proof = old_builder.derive()
    need(identity(old_body) == dict(bytes=52319,
             sha256="33af453022599395419795e752496500450d922e813453cb201aa90b1f693458")
         and canonical(old_proof) == canonical(parent["complete_builder_derivation"])
         and identity(body) == dict(bytes=56495,
             sha256="2191bebe2ac1e9a6242c1d69f45d286fd4c32909f9b12a2888c81349bfd24cdf")
         and builder_proof["complete_original_source_inverse"]
         and builder_proof["complete_literal_and_position_inverses"]
         and len(builder_proof["edits"]) == 12
         and derive_bytes(old_body,builder_proof["edits"]) == body
         and canonical(builder_proof["previous_builder_derivation"]) == canonical(old_proof),
         "all original52319 builder bytes and all current56495 bytes linked by both full twelve-edit inverses")
    host_budget = source_budget_controls(old_body,body,builder_proof)
    for key in (
        "complete_original2468_builder_and_every_ancestor_reexecuted",
        "complete_original2468_and_mapped2462_source_and_admission_inverses_required",
        "original_corrected2461_and_frozen2461_common_inverses_required",
        "strict_original_mathematical_patch_and_CFG_parent_domains_unchanged",
        "all_original_source_process_stream_and_two_cold_build_predicates_preserved",
        "all_original_Owner10_19_clone_planner_and_resource_boundaries_preserved",
        "complete_original_operator_and_mapped_backward_transitive_bodies_preserved",
        "all_current_function_CFGs_checked_before_partition",
        "actual_planner_units_dynamic_without_a_fixed_count",
        "historical2468_IEEE_and_changed_count_claims_explicitly_scoped",
        "current_operand_layout_math_source_present_without_qualification_transfer",
        "every_original104_3104_comparison_bitwise_clone_and_resource_population_required"):
        need(builder_proof[key], "complete builder predicate: " + key)
    need(not builder_proof["numerical_qualification_transferred"],"builder derivation grants no numerical qualification")
    binding = load(HERE / "binding.py","ieee2469_complete_current_artifact_reader")
    inverse = binding.BINDING_DERIVATION
    need(identity(binding._original_bytes) == dict(bytes=115314,
             sha256="e32189853c30281ab9a1898f1cb1bd76247af6a50f87cbe97a25a13051b58795")
         and identity(binding._derived) == dict(bytes=131231,
             sha256="cdceb7c2385b8ea818c9cc2ee6132f61fa15eb4c6809881194b89eccdb648fc1")
         and binding._inverse == binding._literal_inverse == binding._original_bytes
         and inverse["complete_original_source_inverse"] and inverse["complete_literal_and_position_inverses"]
         and len(inverse["explicit_edits"]) == 34
         and derive_bytes(binding._original_bytes,inverse["explicit_edits"]) == binding._derived
         and canonical(binding.INT32_PUBLIC_AD_DIRECT_LAYOUT_COMPARE_BITWISE_BINDING_DERIVATION) ==
             canonical(parent["complete_binding_derivation"])
         and binding.PROFILES == {"nestedint32publicaddirectieeecomparebitwise_2469":
             {"functions":2469,"prefix":"hianestedint32publicaddirectieeecomparebitwise"}}
         and composer.ARGUMENTS == ("parent","parent_admission","ieee_parent","ieee_admission")
         and not inverse["numerical_qualification_transferred"],
         "entire original115314 reader, all current131231 bytes and explicit four-input artifact-first admission")
    for key in (
        "complete_original115314_byte2468_artifact_reader_reexecuted",
        "complete_original2468_and2462_admissions_reexecuted_without_omitting_fields",
        "complete_original_corrected2461_and_frozen2461_source_inverses_required",
        "current_actual_builder_pointer_to_complete2469_derive_required",
        "all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved",
        "all_original_unchanged_reader_helper_definitions_preserved",
        "changed_admission_bind_and_main_definitions_preserved_through_complete_inverse",
        "strict_original_mathematical_patch_and_CFG_parent_domains_unchanged",
        "complete_original_Owner10_19_and_all_resource_limits_preserved",
        "complete_original_operator_and_mapped_backward_transitive_bodies_preserved",
        "all_current_function_CFGs_checked_before_partition",
        "complete_actual_planner_units_bound_without_fixed_count",
        "old2468_IEEE_scope_and_changed_count_claims_explicitly_historical",
        "current_operand_layout_source_present_without_numerical_qualification",
        "all_original104_3104_comparison_bitwise_clone_5436_720_and_resource_populations_required",
        "original_failed_builds_and_original_failed_model_history_preserved"):
        need(inverse[key],"complete reader predicate: " + key)
    pointers = {
        "ieee2469": pointer_preflight.actual_builder_pointer(
            binding._derived,DIRECTORY / "derive.py",body,builder_proof,capture),
        "bitwise2468": pointer_preflight.actual_builder_pointer(
            binding._original_bytes,PARENT_DIRECTORY / "derive.py",old_body,old_proof,capture),
    }
    need(canonical(pointers["bitwise2468"]) ==
             canonical(parent["complete_actual_builder_pointer_bindings"]["bitwise2468"]),
         "entire actual parent builder AST pointer and complete coordinator proof independently retained")
    current_pointer = b'    builder_path = ROOT / "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/derive.py"\n'
    obsolete_pointer = b'    builder_path = ROOT / "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/derive.py"\n'
    need(binding._derived.count(current_pointer) == 1,"one actual current2469 builder pointer")
    rejected_pointer = False
    try:
        pointer_preflight.actual_builder_pointer(
            binding._derived.replace(current_pointer,obsolete_pointer),
            DIRECTORY / "derive.py",body,builder_proof,capture)
    except (ValueError,AssertionError):
        rejected_pointer = True
    need(rejected_pointer,"actual obsolete parent pointer refused before either cold build")
    embedded = embedded_constructor_pins(binding._derived,capture)
    need(len(embedded) == 6 and all(embedded[path] == fact for path,fact in
             parent["complete_embedded_source_identities"].items()),
         "all six actual embedded bytes/SHA pins include every complete inherited source identity")
    helpers = {}
    for label,old,new,names in (
        ("builder",old_body,body,
         ("dump","main.save","main.capture","main.child_report","main.run","main.source","main.stage")),
        ("binding",binding._original_bytes,binding._derived,
         ("need","identity","read","load","Inputs","reader"))):
        before,after = whole_definitions(old),whole_definitions(new)
        for name in names:
            need(name in before and name in after and before[name] == after[name],
                 "entire original helper unchanged: " + label + "." + name)
            helpers[label + "." + name] = identity(before[name])
    need(len(helpers) == 13 and canonical(helpers) == canonical(parent["complete_original_helper_definitions"])
         and canonical(helpers) == canonical(ieee_report["complete_original_helper_definitions"]),
         "all thirteen selected complete helpers identical across both whole receiving parents")
    for label,raw in (("complete2469-builder",body),("complete2469-reader",binding._derived)):
        tree = ast.parse(raw,filename=label)
        compile(tree,label,"exec",dont_inherit=True,optimize=0)
        expected_main = ast.parse('if __name__ == "__main__":\n    main()\n').body[0]
        need(ast.dump(tree.body[-1],include_attributes=False) ==
             ast.dump(expected_main,include_attributes=False),"complete current producer main guard")
    inherited_names = sorted({node.id for node in ast.walk(ast.parse(binding._derived))
        if isinstance(node,ast.Name) and isinstance(node.ctx,ast.Load)
        and node.id.endswith("BINDING_DERIVATION")})
    need(len(inherited_names) == 21 and all(hasattr(binding,name) for name in inherited_names),
         "all twenty-one complete artifact reader derivation variables defined")
    old_names = {node.id for node in ast.walk(ast.parse(binding._original_bytes)) if isinstance(node,ast.Name)}
    current_names = {node.id for node in ast.walk(ast.parse(binding._derived)) if isinstance(node,ast.Name)}
    new_names = sorted(name for name in current_names if name.startswith("ieee2469_"))
    need(len(new_names) == 7 and not set(new_names) & old_names,
         "all seven actual new admission locals are disjoint from the entire original reader")
    launcher = launcher_controls(capture(DIRECTORY / "build.py"),
        capture(DIRECTORY / "derive.py"),capture(PARENT_DIRECTORY / "derive.py"))
    need(canonical(composer.check_sources()) == canonical(static),
         "all complete current and parent source proofs remain identical after imports and AST controls")
    for path,fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact,"every complete source/preflight input unchanged")
    report = dict(
        schema="heptatorch.nested-options-int32-public-ad-direct-ieee-compare-bitwise.preflight.v1",
        status="PASS_COMPLETE2469_IEEE_COMPARE_BITWISE_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5,fixed_source_input_count=16,fixed_parent_python_source_count=10,
        final_functions=2469,parent_functions=2468,ieee_functions=2462,common_functions=2461,
        changed_parent_functions=2,added_functions=1,unchanged_parent_functions=2466,
        changed_ieee_parent_functions=2,added_ieee_parent_functions=7,unchanged_ieee_parent_functions=2460,
        changed_corrected_common_functions=4,added_corrected_common_functions=8,unchanged_corrected_common_functions=2457,
        changed_original_common_functions=6,added_original_common_functions=8,unchanged_original_common_functions=2455,
        complete_original2468_preflight=parent,complete_original2468_preflight_identity=identity(parent_raw),
        complete_original2462_preflight=ieee_report,complete_original2462_preflight_identity=identity(ieee_raw),
        complete_original2097_workflow_inverse=workflow_proof,
        complete_native_source_preflight=static,complete_CFG_source_controls=cfg_controls,
        complete_actual_compiler_AB=actual_AB,complete_builder_derivation=builder_proof,
        complete_binding_derivation=inverse,complete_actual_launcher_controls=launcher,
        complete_final_source_composition_budget=host_budget,
        original_source_timeout_failure_preserved=True,
        source_budget_restoration_success_and_exception_controls=4,
        complete_actual_builder_pointer_bindings=pointers,actual_builder_pointer_binding_count=2,
        current_builder_coordinator_proof_verified_before_cold=True,
        obsolete_parent_builder_pointer_rejected_before_cold=rejected_pointer,
        complete_embedded_source_identities=embedded,embedded_source_identity_count=6,
        all_embedded_source_bytes_and_SHA_verified_before_cold=True,
        complete_original_helper_definitions=helpers,complete_original_helper_definition_count=13,
        complete_defined_reader_derivation_names=inherited_names,new_reader_variable_names=new_names,
        all_original_source_control_populations_reexecuted_without_reduction=True,
        complete_both_parent_preflights_retained_without_field_omission=True,
        complete_original2097_source_cold_predicates_preserved_by_whole_inverse=True,
        complete_both_parents_corrected2461_and_frozen2461_inverses_required=True,
        strict_original_mathematical_patch_and_CFG_parent_domains_unmodified=True,
        original_same_layout_IEEE_body_preserved=True,
        current_actual_bound_operand_layout_IEEE_correction_present=True,
        original16_failed_model_rows_require_explicit_mathematical_migration=True,
        original_failed2461_and2465_builds_not_reclassified=True,
        actual_original_compiler_AB_processes=5,actual_original_compiler_AB_exit_codes=[2,2,2,0,0],
        actual_original_compiler_AB_does_not_qualify_current_image=True,
        original_source_control_count=6,clone_source_control_count=7,comparison_source_control_count=9,
        bitwise_source_control_count=11,prior_empty_source_control_count=12,prior_layout_source_control_count=12,
        prior_binary_source_control_count=7,prior_unary_source_control_count=7,source_arithmetic_scalar_cases=21561,
        complete_pool_policy_count=12,complete_Owner_function_count=10,complete_Owner_import_count=19,
        new_noncontiguous_direct_leaf_source_present=True,new_noncontiguous_public_user_view_source_present=False,
        original_four_nonC_direct_refusals_require_explicit_current_domain_successes=True,
        original_frozen_refusal_sources_and_history_must_remain_unchanged=True,
        current_first_gradient_Version_depends_on_actual_leaf_layout=True,
        no_gradient_Version_reset_or_synthetic_Tensor_identity=True,
        original_resource_limits_bytes=[20 << 20,128 << 20],
        original_comparison_resource_limit_bytes=24 << 20,original_bitwise_resource_limit_bytes=56 << 20,
        original_resource_comparisons_unchanged=True,
        all_original4944_906_5436_720_3104_and_current104_same_image_gates_required=True,
        full_I64_and_Int32_comparison_and_bitwise_same_image_populations_required=True,
        complete_original_shared_leaf_alias_Version_and_Owner_rollback_required=True,
        actual_final_planner_units_required_without_a_fixed_count=True,
        complete_inputs=inputs,entire_receiving_source_not_yet_composed=True,
        source_only=True,compiler_executed=False,native_executed=False,actual_Torch_executed=False,
        current104_gradients_qualified=False,mixed_operation_graphs_qualified=False,
        typed_triangle_gradients_qualified=False,public_reference_lifetimes_qualified=False,
        Int32_autograd_qualified=False,new_direct_layout_gradients_qualified=False,
        Int32_comparison_numerical_populations_qualified=False,Int32_bitwise_numerical_populations_qualified=False,
        old_image_evidence_transferred=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False) + "\n")
    print(json.dumps({key:report[key] for key in (
        "status","own_python_source_count","final_functions","parent_functions",
        "ieee_functions","common_functions","complete_original_helper_definition_count")},sort_keys=True))


if __name__ == "__main__":
    main()
