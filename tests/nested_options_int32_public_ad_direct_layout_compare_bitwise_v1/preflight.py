#!/usr/bin/env python3
"""Retain every complete2465 and bitwise control, verify the exact dead-block correction and qualify full2468 cold inputs."""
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
DIRECTORY = CURRENT / "nested_options_int32_public_ad_direct_layout_compare_bitwise_v1"
PARENT_DIRECTORY = CURRENT / "nested_options_int32_public_ad_direct_layout_compare_v1"
OWN = [
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/compose.py",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/derive.py",
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/build.py",
    "tests/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/binding.py",
    "tests/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/preflight.py"
]
PINS = {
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
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_v1/compose.py": {
        "bytes": 41350,
        "sha256": "64ec59129753a23c31a50044dc596da26794c212dcc3c5502f838e475a7e5f79"
    },
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_v1/derive.py": {
        "bytes": 9250,
        "sha256": "7fc279822833fc8152cbd44147725725c4b7e49d2e36583ea89460fdb642c078"
    },
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_v1/build.py": {
        "bytes": 969,
        "sha256": "88df7cef31af661734190efd8dc9175314e4e4cf8c7ed6166b135782acf5cd9c"
    },
    "tests/nested_options_int32_public_ad_direct_layout_compare_v1/binding.py": {
        "bytes": 24489,
        "sha256": "128c505c8ef4af0e96dfe9f60caffc4414167d82e91dba76356d04dcb2e22eb7"
    },
    "tests/nested_options_int32_public_ad_direct_layout_compare_v1/preflight.py": {
        "bytes": 42877,
        "sha256": "54d0484a67d2a7e24d58b049274d4293136dc4f93457c32de21d47314c467ba7"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/patch.py": {
        "bytes": 29102,
        "sha256": "ffb19400dad6f6218d5efdfde704e0a5763f5db9a492d6dc710a12ab2e199ba1"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/source-edits.json": {
        "bytes": 15313,
        "sha256": "1645c1bc0a286fb0f713a77182f52f69f23934f8a7c669b4a059c3801580f2f0"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/kernels.hepta": {
        "bytes": 11427,
        "sha256": "88fabee987446d702f5151c24e8837fc379b95570f2b7f804546868b7323cac2"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/command.hepta": {
        "bytes": 3782,
        "sha256": "cdb8c55bbda3a3a7717c72acdc9c2a41f2eab71b50c7844d0c6ce3e42f78d2e7"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/README.md": {
        "bytes": 6078,
        "sha256": "b8c82a42eb7aafe5abfddf035e1c3d3b638487c802fb9c6071ad978bf9d189a2"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/PROTOCOL.md": {
        "bytes": 3206,
        "sha256": "257e56325cdf0c3517b02d25d9aea3d879cd9f4017275bedd7b74b8d1bb48131"
    },
    ".github/workflows/hia-nested-options-int32-public-ad-direct-layout-compare.yml": {
        "bytes": 290610,
        "sha256": "c75f193893acd1de1d2edea07d1affc91c26b46c1be7328dcffc6e3a5e22a620"
    },
    "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_base_v1/compose.py": {
        "bytes": 38888,
        "sha256": "f453cfd10266be14f39fe026e02fe150a245cd080f69ff90fd28c3b5419d38d0"
    },
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/patch.py": {
        "bytes": 15950,
        "sha256": "6748297a0e540bd8cd8d00141213d4ae674a0e1d8412fe800be5628fc65a3a21"
    },
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/changes.hepta": {
        "bytes": 2140,
        "sha256": "11bec758c241f16c995ba522f79d9c038410b56b891fdb7a3ed198d55234b71b"
    },
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/source-edits.json": {
        "bytes": 7653,
        "sha256": "550b7508a6091dca8e479421a4c90a9679b0244e8f2225504f8e3db7b159bb92"
    },
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/README.md": {
        "bytes": 3536,
        "sha256": "4ffa427e66dd9bcbd83ffc14dbc56a827e199f4b1997fd8b55c59019a6437bbe"
    },
    "reports/nested_options_int32_public_ad_direct_layout_v1/compile49730913966/compiler-AB49742122858-official-job.log": {
        "bytes": 1218255,
        "sha256": "94a69a30fb76a3c37f7708dd99c080f91c87d8d8235bdde25ee96d35faf9f163"
    },
    "reports/nested_options_int32_public_ad_direct_layout_v1/compile49730913966/compiler-AB49742122858-facts.json": {
        "bytes": 28620,
        "sha256": "c3ed425638ebcda85bfa6a2cb00ca41b0eb74604f372b2ecc323cb48a2dbab23"
    }
}

def need(ok, reason):
    if not ok:
        raise ValueError("complete2468 direct-layout/comparison/bitwise preflight: " + reason)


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
    original_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-direct-layout-compare.yml"
    current_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-direct-layout-compare-bitwise.yml"
    original = capture(original_path, dict(bytes=290610,
        sha256="c75f193893acd1de1d2edea07d1affc91c26b46c1be7328dcffc6e3a5e22a620"))
    current = capture(current_path)
    ledger_raw = capture(DIRECTORY / "workflow-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.directlayoutcomparebitwise2468.complete-workflow-inverse.v2"
         and ledger["original_path"] == original_path.relative_to(ROOT).as_posix()
         and ledger["current_path"] == current_path.relative_to(ROOT).as_posix()
         and ledger["original"] == identity(original) and ledger["current"] == identity(current)
         and ledger["original_assertion_count"] == 1975
         and ledger["all_original_source_toolchain_cold_artifact_predicates_preserved"]
         and ledger["complete_original2465_preflight_and_actual_builder_pointer_guards_preserved"]
         and ledger["strict_fixed2440_bitwise_source_contract_unmodified"]
         and ledger["complete_unfixed2468_source_retained_as_intermediate"]
         and ledger["exact_two_dead_block_successor_and_complete_final_CFG_required"]
         and not ledger["numerical_qualification_transferred"],
         "complete corrected2465 workflow and every source/cold predicate admitted")
    need(derive_bytes(original, ledger["edits"]) == current,
         "every final workflow byte restores the entire corrected parent by both inverse methods")
    assertions = lambda raw: sum(line.lstrip().startswith(b"assert ") for line in raw.splitlines())
    need(assertions(original) == 1975 and assertions(current) == ledger["current_assertion_count"]
         and assertions(current) > 1975, "all old1975 and added predicates counted from complete source")
    need(b"            tools\n            tests\n            compatibility\n            validation\n            .github/workflows\n" in current
         and b"--include workspace/tools --include workspace/tests --include workspace/compatibility --include workspace/validation --include workspace/.github/workflows" in current
         and b"--include workspace/reports/f32_public_ad_lifecycle_v3/public-reference49704851847" in current
         and b"            reports/nested_options_int32_public_ad_direct_layout_v1/compile49730913966\n" in current
         and b"--include workspace/reports/nested_options_int32_public_ad_direct_layout_v1/compile49730913966" in current,
         "all inherited source/workflow/diagnostic dependencies retained by checkout and complete archive")
    old_launcher = capture(PARENT_DIRECTORY / "build.py")
    launcher = capture(DIRECTORY / "build.py")
    wrapper = ledger["complete_build_launcher_inverse"]
    need(wrapper["original"] == identity(old_launcher) and wrapper["current"] == identity(launcher)
         and len(wrapper["edits"]) == 8 and derive_bytes(old_launcher, wrapper["edits"]) == launcher,
         "entire original launcher retained by its eight positive whole-source inverse edits")
    return dict(original=identity(original), current=identity(current), ledger=identity(ledger_raw),
        exact_positive_edits=len(ledger["edits"]), original_assertion_count=1975,
        current_assertion_count=assertions(current), whole_original_workflow_inverse=True,
        whole_original_launcher_inverse=True, complete_original_builder_pointer_guards_preserved=True,
        all_current_and_inherited_source_paths_covered_by_checkout_and_archive=True,
        numerical_qualification_transferred=False)


def launcher_controls(build_raw, derive_raw, parent_derive_raw):
    tree = ast.parse(build_raw)
    targets = [node for node in tree.body if isinstance(node, ast.Assert)
               and "hexdigest" in ast.dump(node.test, include_attributes=False)]
    expected = ast.parse('assert hashlib.sha256(raw).hexdigest() == "a54916a2c7c5ab91d7f34b2c0cf35e88965fd71a1db9cf8e27733589f6d441d8"').body[0]
    need(len(targets) == 1 and ast.dump(targets[0], include_attributes=False) ==
         ast.dump(expected, include_attributes=False), "actual launcher guard binds complete current derive")
    statement = compile(ast.Module(body=targets, type_ignores=[]),
                        "<actual-complete2468-launcher-guard>", "exec", dont_inherit=True, optimize=0)
    exec(statement, {"hashlib": hashlib, "raw": derive_raw})
    rejected = []
    for label, raw in (("old-union2465-derive", parent_derive_raw),
                       ("changed-current-derive", derive_raw + b"\n")):
        try:
            exec(statement, {"hashlib": hashlib, "raw": raw})
        except AssertionError:
            rejected.append(label)
        else:
            raise ValueError("accepted wrong actual launcher dependency: " + label)
    expected_main = ast.parse('if __name__ == "__main__":\n    module.main()\n').body[0]
    need(ast.dump(tree.body[-1], include_attributes=False) ==
         ast.dump(expected_main, include_attributes=False), "actual launcher executes entire current coordinator")
    return dict(actual_guard_AST=ast.dump(targets[0], include_attributes=False),
        current_derive_identity=identity(derive_raw), complete_actual_launcher_guard_executed=True,
        positive_current_guard=1, rejected_actual_launcher_dependencies=rejected,
        rejected_actual_launcher_dependency_count=2, entire_builder_or_native_executed_by_controls=False)


def embedded_constructor_pins(raw, capture):
    tree = ast.parse(raw)
    expected = {
        "cfg2468_composer_path": DIRECTORY / "compose.py",
        "bitwise2468_composer_path": CURRENT / "nested_options_int32_public_ad_direct_layout_compare_bitwise_base_v1/compose.py",
        "union2465_composer_path": PARENT_DIRECTORY / "compose.py",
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
             and len(nodes[0].args[1].keywords) == 2, "one complete embedded source pin: " + variable)
        pin = {part.arg: ast.literal_eval(part.value) for part in nodes[0].args[1].keywords}
        need(pin == identity(capture(path)), "actual complete source bytes and SHA agree before cold: " + variable)
        found[str(path)] = pin
    return found


def exact_CFG_controls(cfg_module, structural):
    _, _, _, _, _, _, changes, ledger, repeated = cfg_module.prepare()
    need(canonical(repeated) == canonical(structural), "every complete CFG source admission field reproduced")
    need(len(ledger["complete_function_inverses"]) == 2 and len(structural["current30_CFG"]) == 30,
         "whole actual original30 body population and exactly two changes")
    def require_reachable(bodies):
        checked = {}
        for name, body in bodies.items():
            row = cfg_module.cfg(body)
            need(not row["unreachable"], "actual complete function must have no unreachable block: " + name)
            checked[name] = row
        return checked
    original = {row["name"]:row["before_complete_utf8"].encode() for row in ledger["complete_function_inverses"]}
    positive = require_reachable(changes)
    rejected = []
    for label, bodies in (
        ("restore-contains-zero", {**changes, "tdl60011_contains":original["tdl60011_contains"]}),
        ("restore-descriptor-zero", {**changes, "tdl60011_descriptor_valid":original["tdl60011_descriptor_valid"]}),
        ("restore-both-original-zero-blocks", original)):
        try:
            require_reachable(bodies)
        except ValueError:
            rejected.append(label)
        else:
            raise ValueError("accepted actual original unreachable block: " + label)
    need(len(rejected) == 3 and len(positive) == 2
         and all(not row["unreachable"] for row in structural["current30_CFG"].values()),
         "both complete corrected functions pass and all three actual original dead-block restorations fail")
    return dict(corrected_two_complete_function_CFGs=positive, rejected_actual_source_variants=rejected,
        rejected_actual_source_count=3, complete_original30_CFG_bound=True,
        complete_final_source_CFG_still_required=True, native_executed=False)


def actual_compiler_AB(capture):
    directory = ROOT / "reports/nested_options_int32_public_ad_direct_layout_v1/compile49730913966"
    raw = capture(directory / "compiler-AB49742122858-official-job.log")
    facts = json.loads(capture(directory / "compiler-AB49742122858-facts.json"))
    need(facts["schema"] == "heptatorch.direct2461.CFG-AB.executed-evidence.v1"
         and facts["status"] == "PASS_ORIGINAL_COMPILER_EXACT_TWO_DEAD_BLOCK_AB_ONLY"
         and facts["run_id"] == 49742122858 and facts["job_id"] == 153233029926
         and facts["complete_official_job_log"] == identity(raw)
         and facts["official_JSON_record_count"] == 69 and facts["actual_compiler_processes"] == 5
         and not facts["whole_native_image_built"] and not facts["numerical_qualification"],
         "entire actual compiler-only AB evidence and original failure scope")
    records = []
    for line in raw.decode().splitlines():
        text = line.split(" ", 1)[1] if " " in line else ""
        if text.startswith("{"):
            try:
                value = json.loads(text)
            except json.JSONDecodeError:
                continue
            records.append(value)
    selected = [row for row in records if row.get("schema") == "heptatorch.direct2461.exact-compiler-CFG-AB.v1"]
    need(len(records) == 69 and len(selected) == 1
         and canonical(selected[0]) == canonical(facts["complete_actual_report"]),
         "all actual JSON records and complete AB report match retained official log")
    report = selected[0]
    need(report["status"] == "PASS_EXACT2461_COMPILER_TWO_UNREACHABLE_BLOCK_AB"
         and [row["exit_code"] for row in report["variants"]] == [2,2,2,0,0]
         and all(row["started"] and not row["timed_out"] and row["timeout_seconds"] == 120
                 and row["stdout_EOF"] and row["stderr_EOF"] and row["stderr"]["bytes"] == 0
                 and row["compiler"] == report["compiler"] for row in report["variants"])
         and report["compiler"] == dict(bytes=729088,
             sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
         and report["variants"][0]["input"] == dict(bytes=174343,
             sha256="f8b4484bed332568190d2cfc409a31173975ce7a02672b1b3317741b558b1f32")
         and report["variants"][3]["input"] == report["variants"][4]["input"] ==
             dict(bytes=174229, sha256="c402adb9931e913687fdb585e5fbd27e2a49df194b2fb0a1632d0d439d81a44b")
         and all(row["stdout"]["bytes"] == 0 for row in report["variants"][:3])
         and report["variants"][3]["stdout"] == report["variants"][4]["stdout"] ==
             dict(bytes=231912, sha256="066a289208aac656732f3160e23b22b9ddaa9790b232bd247b9c7713bf128275")
         and report["complete_original_archive_verified_twice"]
         and report["complete_unit_inverse_for_all_five_variants"]
         and report["all_original_reachable_HIA_bytes_unchanged"]
         and report["all_original_functions_checked_for_reachability"] == 2461
         and report["original_failure_preserved"] and not report["original_failure_reclassified_as_build_pass"]
         and not report["whole_image_built"] and not report["native_application_executed"]
         and not report["Torch_executed"] and not report["runtime_qualified"],
         "five original compiler processes establish only the exact dead-block cause")
    return dict(run_id=49742122858, job_id=153233029926, official_log=identity(raw),
        complete_actual_report=report, current_image_qualification_transferred=False)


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
    need(len(PINS) == 23, "four current, five parent, six bitwise, one parent workflow, one whole intermediate, four CFG and two actual AB inputs")
    need({p.name for p in (CURRENT / "nested_options_int32_public_ad_direct_layout_compare_bitwise_base_v1").glob("*.py")} == {"compose.py"},
         "one entire immutable intermediate constructor and no hidden receiver")
    workflow_proof = workflow_inverse(capture)
    parent_raw = capture(args.parent_report)
    previous = json.loads(parent_raw)
    need(previous["schema"] == "heptatorch.nested-options-int32-public-ad-direct-layout-compare.preflight.v1"
         and previous["status"] == "PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_SOURCE_AST_AND_INVERSES"
         and previous["own_python_source_count"] == 5 and previous["fixed_source_input_count"] == 16
         and previous["fixed_sibling_python_source_count"] == 10
         and (previous["final_functions"], previous["parent_functions"],
              previous["comparison_functions"], previous["common_functions"]) == (2465, 2461, 2444, 2440)
         and (previous["changed_common_functions"], previous["added_common_functions"],
              previous["unchanged_common_functions"]) == (10, 25, 2430)
         and previous["complete_original_helper_definition_count"] == 13
         and previous["complete_original1649_workflow_inverse"]["whole_original_workflow_inverse"]
         and previous["complete_original1649_workflow_inverse"]["current_assertion_count"] == 1975
         and previous["complete_original1649_workflow_inverse"]["exact_positive_edits"] == 28
         and previous["actual_builder_pointer_binding_count"] == 3
         and previous["current_builder_coordinator_proof_verified_before_cold"]
         and previous["obsolete_parent_builder_pointer_rejected_before_cold"]
         and previous["embedded_source_identity_count"] == 3
         and previous["all_embedded_source_bytes_and_SHA_verified_before_cold"],
         "whole corrected2465 gate and exact pointer/source/cold derivations retained")
    need(previous["original_source_control_count"] == 6 and previous["clone_source_control_count"] == 7
         and previous["comparison_source_control_count"] == 9 and previous["prior_unary_source_control_count"] == 7
         and previous["source_arithmetic_scalar_cases"] == 21561
         and previous["complete_pool_policy_count"] == 12
         and previous["complete_Owner_function_count"] == 10 and previous["complete_Owner_import_count"] == 19
         and previous["both_original_strict2440_patch_contracts_unmodified"]
         and previous["complete_both_parents_and_common_source_inverses_still_required"]
         and previous["complete_original_Owner_resource_and_unaffected_numerical_populations_preserved"]
         and previous["complete_original_comparison_final_predicate_block_preserved_by_inverse"]
         and previous["new_noncontiguous_direct_leaf_source_present"]
         and previous["new_noncontiguous_public_user_view_source_present"] is False
         and previous["original_four_nonC_direct_refusals_require_explicit_current_domain_successes"]
         and previous["original_frozen_refusal_sources_and_history_must_remain_unchanged"]
         and previous["current_first_gradient_Version_depends_on_actual_leaf_layout"]
         and previous["no_gradient_Version_reset_or_synthetic_Tensor_identity"]
         and previous["original_resource_limits_bytes"] == [20 << 20, 128 << 20]
         and previous["original_comparison_resource_limit_bytes"] == 24 << 20
         and previous["original_resource_comparisons_unchanged"]
         and previous["original4944_906_720_5436_full3104_and_current_direct_layout_same_image_gates_required"]
         and previous["full_I64_2566_15396_and_new_Int32_comparison_same_image_gates_required"]
         and previous["original_comparison_six_allocation_failures_and_six_recoveries_required"]
         and previous["same_Owner_new_direct_layout_AD_and_Int32_comparison_both_orders_required"]
         and previous["actual_final_planner_units_required_without_a_fixed_count"],
         "all complete2465 source controls, real Owner, direct-only domain and same-image/resource obligations")
    need(previous["source_only"] and previous["entire_receiving_source_not_yet_composed"]
         and not any(previous[name] for name in (
             "compiler_executed", "native_executed", "actual_Torch_executed", "mixed_operation_graphs_qualified",
             "typed_triangle_gradients_qualified", "public_reference_lifetimes_qualified", "Int32_autograd_qualified",
             "new_direct_layout_gradients_qualified", "Int32_comparison_numerical_populations_qualified",
             "old_image_evidence_transferred", "runtime_qualified", "full_pytorch_rewrite_complete")),
         "source gates cannot transfer old or future numerical qualifications")
    for path, fact in previous["complete_inputs"].items():
        capture(path, fact)
    parent_preflight = load(ROOT / "tests/nested_options_int32_public_ad_direct_layout_compare_v1/preflight.py",
                            "bitwise2468_complete_corrected2465_preflight")
    cfg_composer = load(DIRECTORY / "compose.py", "cfg2468_complete_final_source_preflight")
    cfg_static = cfg_composer.check_sources()
    composer = load(CURRENT / "nested_options_int32_public_ad_direct_layout_compare_bitwise_base_v1/compose.py",
                    "bitwise2468_complete_immutable_intermediate_preflight")
    static = composer.check_sources()
    need(cfg_static["schema"] == "heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.source-controls.v2"
         and cfg_static["status"] == "PASS_COMPLETE2468_BITWISE_CFG_SOURCE_CONTROLS"
         and canonical(cfg_static["complete_intermediate2468_source_controls"]) == canonical(static)
         and cfg_static["functions"] == 2468 and cfg_static["changed_parent_functions"] == list(cfg_composer.CHANGED)
         and len(cfg_composer.CHANGED) == 3 and len(cfg_composer.ADDED) == 3
         and cfg_static["complete_final2468_CFG_required"]
         and cfg_static["complete_regenerated2465_2443_2440_inverses_and_intermediate2468_inverse_required"]
         and cfg_static["corrected2465_source_reconstructed_for_independent_commuting_inverse_required"]
         and cfg_static["current_numerical_and_resource_contracts_unchanged"],
         "entire final structural source gate plus unchanged complete intermediate source gate")
    _, cfg_module = cfg_composer.components(capture)
    cfg_controls = exact_CFG_controls(cfg_module, cfg_static["complete_CFG_source_controls"])
    cfg_AB = actual_compiler_AB(capture)
    for path, fact in cfg_static["inputs"].items():
        capture(path, fact)
    need(static["schema"] ==
             "heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.source-controls.v1"
         and static["status"] == "PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_SOURCE_CONTROLS"
         and (static["functions"], static["parent_functions"], static["bitwise_functions"],
              static["common_functions"]) == (2468, 2465, 2443, 2440)
         and canonical(static["complete_original2465_source_controls"]) ==
             canonical(previous["complete_native_source_preflight"])
         and static["changed_parent_functions"] == list(composer.CHANGED)
         and static["added_functions"] == list(composer.ADDED)
         and static["disjoint_nine_plus_one_plus_one_changes_and_twenty_one_plus_four_plus_three_additions"]
         and static["strict_fixed2440_bitwise_patch_unmodified"]
         and static["complete_parent_bitwise_and_common_inverses_still_required"]
         and static["direct_only_noncontiguous_raw16_leaf_scope_preserved"]
         and static["new_public_noncontiguous_view_domain_not_enabled"]
         and static["complete_original_comparison_Bool_and_I64_bitwise_bodies_preserved"]
         and static["complete_original_clone_and_Owner10_19_policies_preserved"]
         and static["original20MiB_128MiB_24MiB_and_bitwise56MiB_limits_preserved"]
         and static["all_original_and_new_same_image_populations_required"]
         and static["source_only"]
         and not any(static[name] for name in (
             "native_built", "native_executed", "actual_Torch_executed", "runtime_qualified", "full_pytorch_rewrite_complete")),
         "complete bitwise source layer preserves every fixed parent field and all old bodies")
    bitwise = static["complete_original2443_bitwise_source_controls"]
    empty = bitwise["complete_previous_source_check"]
    layout = empty["complete_previous_source_check"]
    binary = layout["complete_prior_binary_source"]
    need(bitwise["rejected_source_control_count"] == 11
         and empty["rejected_source_control_count"] == layout["rejected_source_control_count"] == 12
         and binary["rejected_source_control_count"] == binary["prior_unary_source_control_count"] == 7,
         "all original bitwise11, empty12, layout12, binary7 and unary7 controls actually replayed")
    for path, fact in static["inputs"].items():
        capture(path, fact)
    builder = load(DIRECTORY / "derive.py", "bitwise2468_whole_builder_inverse")
    body, builder_proof = builder.derive()
    previous_builder = load(PARENT_DIRECTORY / "derive.py", "bitwise2468_complete_original2465_builder")
    old_body, old_builder_proof = previous_builder.derive()
    need(identity(old_body) == dict(bytes=47271,
             sha256="395ae38419fb69d3d669db9afd5f1a9ad4cbe9411710c7a3b229a5ddf05ddb8e")
         and canonical(old_builder_proof) == canonical(previous["complete_builder_derivation"])
         and identity(body) == dict(bytes=52319,
             sha256="33af453022599395419795e752496500450d922e813453cb201aa90b1f693458")
         and builder_proof["complete_original_source_inverse"] and len(builder_proof["edits"]) == 20
         and derive_bytes(old_body, builder_proof["edits"]) == body
         and canonical(builder_proof["previous_builder_derivation"]) == canonical(old_builder_proof)
         and builder_proof["all_original_source_process_stream_and_two_cold_build_predicates_preserved"]
         and builder_proof["complete_original2465_and_every_ancestor_source_and_admission_reexecuted"]
         and builder_proof["complete_original2465_bitwise2443_and_common2440_source_inverses_required"]
         and builder_proof["strict_fixed2440_bitwise_patch_unmodified"]
         and builder_proof["historical_intermediate_function_counts_explicitly_scoped"]
         and builder_proof["complete_original_reachable_direct_layout_comparison_and_full_Owner10_19_bodies_preserved"]
         and builder_proof["all_original_and_new_same_image_populations_and_explicit_domain_migrations_required"]
         and builder_proof["original20MiB_128MiB_24MiB_and_bitwise56MiB_limits_unchanged_required"]
         and builder_proof["complete_actual_planner_units_bound_without_a_fixed_count"]
         and builder_proof["full_original_I64_bitwise2559_7677_lifetime_rollback_and_resource_matrix_required"]
         and builder_proof["full_new_Int32_bitwise_actual_private_reference_and_physical_Owner_replay_required"]
         and not builder_proof["numerical_qualification_transferred"],
         "entire original47271-byte coordinator, full native source inverses and all fresh cold predicates")
    intermediate_builder = derive_bytes(old_body, builder_proof["edits"][:11])
    need(identity(intermediate_builder) == dict(bytes=50856,
             sha256="79be3729d570aa6cad376b18a47b2c25e5b1034c7188fb124711ee1a253067aa")
         and builder_proof["complete_intermediate2468_builder_inverse"]
         and builder_proof["complete_intermediate2468_builder_identity"] == identity(intermediate_builder)
         and builder_proof["complete_intermediate2468_builder_edit_count"] == 11
         and builder_proof["complete_CFG_builder_edit_count"] == 9
         and derive_bytes(intermediate_builder, builder_proof["edits"][11:]) == body
         and builder_proof["both_full_builder_body_inverses_verified"]
         and builder_proof["complete_two_dead_blocks_only_and_full2468_CFG_required"],
         "entire intermediate50856-byte builder and final52319-byte source/cold driver independently reversed")
    binding = load(HERE / "binding.py", "bitwise2468_complete_current_artifact_reader")
    inverse = binding.BINDING_DERIVATION
    need(identity(binding._derived) == dict(bytes=115314,
             sha256="e32189853c30281ab9a1898f1cb1bd76247af6a50f87cbe97a25a13051b58795")
         and identity(binding._original_bytes) == dict(bytes=88716,
             sha256="7c14d4b650ee31e21d67397b9425087c1ad66dda8aeea827f0c90787dd26d1db")
         and binding._inverse == binding._original_bytes
         and inverse["complete_original_source_inverse"] and len(inverse["explicit_edits"]) == 41
         and derive_bytes(binding._original_bytes, inverse["explicit_edits"]) == binding._derived
         and canonical(binding.INT32_PUBLIC_AD_DIRECT_LAYOUT_COMPARE_BINDING_DERIVATION) ==
             canonical(previous["complete_binding_derivation"])
         and inverse["all_original_source_artifact_process_inode_and_cold_pair_predicates_preserved"]
         and inverse["complete_original2465_and_every_ancestor_admission_reexecuted"]
         and inverse["complete_original2465_bitwise2443_and_common2440_source_inverses_required"]
         and inverse["complete_original_admission_equal_without_omitting_fields"]
         and inverse["strict_fixed2440_bitwise_patch_unmodified"]
         and inverse["historical_intermediate_function_counts_explicitly_scoped"]
         and inverse["current_actual_builder_pointer_to_complete2468_derive_required"]
         and inverse["complete_original_reachable_direct_layout_comparison_and_Owner10_19_bodies_preserved"]
         and inverse["entire_corrected88716_byte2465_reader_and_all13_helper_definitions_preserved"]
         and inverse["all_original_unaffected_populations_and_explicit_current_domain_migration_required"]
         and inverse["new_public_noncontiguous_view_domain_not_enabled"]
         and inverse["original_exact720_count3_and_three_release_populations_required"]
         and inverse["all_original_resource_limits_and_complete_Owner_rollback_preserved"]
         and inverse["original20MiB_128MiB_24MiB_and_bitwise56MiB_limits_unchanged_required"]
         and inverse["full_actual_planner_units_and_artifacts_bound_without_a_fixed_count"]
         and inverse["full_original_I64_bitwise2559_7677_lifetime_rollback_and_resource_matrix_required"]
         and inverse["full_new_Int32_bitwise_actual_private_reference_and_physical_Owner_replay_required"]
         and inverse["all_original2465_populations_on_this_exact_successor_image_required"]
         and not inverse["numerical_qualification_transferred"]
         and binding.PROFILES == {"nestedint32publicaddirectlayoutcomparebitwise_2468":
             {"functions": 2468, "prefix": "hianestedint32publicaddirectlayoutcomparebitwise"}},
         "entire corrected88716-byte artifact-first parent reader and all new source/cold predicates")
    need(identity(binding._intermediate) == dict(bytes=103791,
             sha256="ac1f042f55999ce66037537749c17e9945db8d04798264e454f69e40735deaf5")
         and binding._intermediate_inverse == binding._intermediate
         and derive_bytes(binding._original_bytes, inverse["explicit_edits"][:27]) == binding._intermediate
         and derive_bytes(binding._intermediate, inverse["explicit_edits"][27:]) == binding._derived
         and inverse["complete_intermediate2468_reader_inverse"]
         and inverse["complete_intermediate2468_reader_identity"] == identity(binding._intermediate)
         and inverse["complete_intermediate2468_reader_edits"] == 27 and inverse["complete_CFG_reader_edits"] == 14
         and inverse["complete_final_CFG_source_and_corrected2465_inverse_required"]
         and inverse["every_final_function_CFG_checked_before_partition"],
         "the whole103791-byte intermediate reader and all final115314 bytes have separate full inverses")
    pointers = {
        "bitwise2468": parent_preflight.actual_builder_pointer(
            binding._derived, DIRECTORY / "derive.py", body, builder_proof, capture),
        "union2465": parent_preflight.actual_builder_pointer(
            binding._original_bytes, PARENT_DIRECTORY / "derive.py", old_body, old_builder_proof, capture),
    }
    need(canonical(pointers["union2465"]) ==
             canonical(previous["complete_actual_builder_pointer_bindings"]["union2465"]),
         "complete unchanged actual parent builder source/proof/AST guard independently rerun")
    current_pointer = b'    builder_path = ROOT / "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/derive.py"\n'
    obsolete_pointer = b'    builder_path = ROOT / "tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_v1/derive.py"\n'
    need(binding._derived.count(current_pointer) == 1, "one actual current2468 builder pointer")
    rejected_pointer = False
    try:
        parent_preflight.actual_builder_pointer(
            binding._derived.replace(current_pointer, obsolete_pointer),
            DIRECTORY / "derive.py", body, builder_proof, capture)
    except (ValueError, AssertionError):
        rejected_pointer = True
    need(rejected_pointer, "the actual obsolete parent pointer is refused before either cold build")
    embedded = embedded_constructor_pins(binding._derived, capture)
    need(len(embedded) == 5 and all(embedded[path] == fact for path, fact in
             previous["complete_embedded_source_identities"].items()),
         "all five real embedded bytes/SHA pins include the three exact inherited identities")
    helpers = {}
    for label, old, new, names in (
        ("builder", old_body, body,
         ("dump", "main.save", "main.capture", "main.child_report", "main.run", "main.source", "main.stage")),
        ("binding", binding._original_bytes, binding._derived,
         ("need", "identity", "read", "load", "Inputs", "reader")),
    ):
        before, after = whole_definitions(old), whole_definitions(new)
        for name in names:
            need(name in before and name in after and before[name] == after[name],
                 "whole original source/process/artifact helper unchanged: " + label + "." + name)
            helpers[label + "." + name] = identity(before[name])
    need(len(helpers) == 13 and canonical(helpers) ==
             canonical(previous["complete_original_helper_definitions"]),
         "all thirteen original full helper definitions retained at every inherited layer")
    for label, raw in (("whole-current2468-builder", body), ("whole-current2468-reader", binding._derived)):
        tree = ast.parse(raw, filename=label)
        compile(tree, label, "exec", dont_inherit=True, optimize=0)
        expected_main = ast.parse('if __name__ == "__main__":\n    main()\n').body[0]
        need(ast.dump(tree.body[-1], include_attributes=False) ==
             ast.dump(expected_main, include_attributes=False), "complete current producer main guard")
    inherited_names = sorted({node.id for node in ast.walk(ast.parse(binding._derived))
                             if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)
                             and node.id.endswith("BINDING_DERIVATION")})
    need(len(inherited_names) == 20 and all(hasattr(binding, name) for name in inherited_names),
         "all twenty complete artifact reader derivations are defined")
    old_names = {node.id for node in ast.walk(ast.parse(binding._original_bytes)) if isinstance(node, ast.Name)}
    current_names = {node.id for node in ast.walk(ast.parse(binding._derived)) if isinstance(node, ast.Name)}
    new_names = sorted(name for name in current_names if name.startswith("bitwise2468_"))
    need(len(new_names) == 9 and not set(new_names) & old_names,
         "all nine actual new reader variables are disjoint from the entire original reader")
    cfg_names = sorted(name for name in current_names if name.startswith("cfg2468_"))
    intermediate_names = {node.id for node in ast.walk(ast.parse(binding._intermediate)) if isinstance(node, ast.Name)}
    need(len(cfg_names) == 7 and not set(cfg_names) & intermediate_names
         and not set(cfg_names) & old_names,
         "all seven actual CFG reader variables are disjoint from both whole prior admit scopes")
    launcher = launcher_controls(capture(DIRECTORY / "build.py"),
        capture(DIRECTORY / "derive.py"), capture(PARENT_DIRECTORY / "derive.py"))
    need(canonical(composer.check_sources()) == canonical(static)
         and canonical(cfg_composer.check_sources()) == canonical(cfg_static),
         "all complete intermediate and final native source proofs remain equal after imports and AST controls")
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "every complete source/preflight input unchanged")
    report = dict(
        schema="heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.preflight.v2",
        status="PASS_COMPLETE2468_BITWISE_CFG_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, fixed_source_input_count=23, fixed_parent_python_source_count=5,
        final_functions=2468, parent_functions=2465, bitwise_functions=2443, common_functions=2440,
        changed_parent_functions=3, added_functions=3, unchanged_parent_functions=2462,
        changed_bitwise_parent_functions=10, added_bitwise_parent_functions=25,
        unchanged_bitwise_parent_functions=2433,
        changed_common_functions=11, added_common_functions=28, unchanged_common_functions=2429,
        complete_original2465_preflight=previous, complete_original2465_preflight_identity=identity(parent_raw),
        complete_original1975_workflow_inverse=workflow_proof,
        complete_native_source_preflight=cfg_static, complete_intermediate2468_native_source_preflight=static,
        complete_CFG_source_controls=cfg_controls, complete_actual_compiler_AB=cfg_AB,
        complete_builder_derivation=builder_proof,
        complete_binding_derivation=inverse, complete_actual_launcher_controls=launcher,
        complete_actual_builder_pointer_bindings=pointers, actual_builder_pointer_binding_count=2,
        inherited_actual_builder_pointer_binding_count=3,
        current_builder_coordinator_proof_verified_before_cold=True,
        obsolete_parent_builder_pointer_rejected_before_cold=rejected_pointer,
        complete_embedded_source_identities=embedded, embedded_source_identity_count=5,
        all_embedded_source_bytes_and_SHA_verified_before_cold=True,
        complete_original_helper_definitions=helpers, complete_original_helper_definition_count=13,
        complete_defined_reader_derivation_names=inherited_names, new_reader_variable_names=new_names,
        new_CFG_reader_variable_names=cfg_names,
        complete_intermediate_builder_identity=identity(intermediate_builder),
        complete_intermediate_binding_identity=identity(binding._intermediate),
        both_full_builder_and_both_full_binding_source_inverses_verified=True,
        complete_final_CFG_and_independent_corrected2465_inverse_required=True,
        original_failed2461_and2465_builds_not_reclassified=True,
        actual_original_compiler_AB_processes=5, actual_original_compiler_AB_exit_codes=[2,2,2,0,0],
        actual_original_compiler_AB_does_not_qualify_current_image=True,
        original_same_layout_IEEE_body_preserved=True,
        dense_bound_operand_layout_IEEE_correction_not_in_this_image=True,
        original_rejected_source_controls=previous["original_rejected_source_controls"],
        clone_rejected_source_controls=previous["clone_rejected_source_controls"],
        comparison_rejected_source_controls=previous["comparison_rejected_source_controls"],
        complete_original_bitwise_source_controls=bitwise,
        original_source_control_count=6, clone_source_control_count=7, comparison_source_control_count=9,
        bitwise_source_control_count=11, prior_empty_source_control_count=12,
        prior_layout_source_control_count=12, prior_binary_source_control_count=7, prior_unary_source_control_count=7,
        source_arithmetic_scalar_cases=21561,
        complete_pool_policy_count=12, complete_Owner_function_count=10, complete_Owner_import_count=19,
        all_original_strict2440_patch_contracts_unmodified=True,
        complete_parent_bitwise_and_common_source_inverses_still_required=True,
        complete_original_Owner_resource_and_unaffected_numerical_populations_preserved=True,
        complete_original1975_source_cold_predicates_preserved_by_whole_inverse=True,
        new_noncontiguous_direct_leaf_source_present=True, new_noncontiguous_public_user_view_source_present=False,
        original_four_nonC_direct_refusals_require_explicit_current_domain_successes=True,
        original_frozen_refusal_sources_and_history_must_remain_unchanged=True,
        current_first_gradient_Version_depends_on_actual_leaf_layout=True,
        no_gradient_Version_reset_or_synthetic_Tensor_identity=True,
        original_resource_limits_bytes=[20 << 20, 128 << 20],
        original_comparison_resource_limit_bytes=24 << 20, original_bitwise_resource_limit_bytes=56 << 20,
        original_resource_comparisons_unchanged=True,
        original4944_906_720_5436_full3104_and_current_direct_layout_same_image_gates_required=True,
        full_I64_2566_15396_and_new_Int32_comparison_same_image_gates_required=True,
        full_I64_bitwise2559_7677_and_new_Int32_bitwise_same_image_gates_required=True,
        original_comparison_six_allocation_failures_and_six_recoveries_required=True,
        original_bitwise_three_allocation_failures_and_three_recoveries_required=True,
        same_Owner_new_direct_layout_AD_Int32_comparison_and_bitwise_both_orders_required=True,
        actual_final_planner_units_required_without_a_fixed_count=True,
        complete_inputs=inputs, entire_receiving_source_not_yet_composed=True,
        source_only=True, compiler_executed=False, native_executed=False, actual_Torch_executed=False,
        mixed_operation_graphs_qualified=False, typed_triangle_gradients_qualified=False,
        public_reference_lifetimes_qualified=False, Int32_autograd_qualified=False,
        new_direct_layout_gradients_qualified=False, Int32_comparison_numerical_populations_qualified=False,
        Int32_bitwise_numerical_populations_qualified=False,
        old_image_evidence_transferred=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in (
        "status", "own_python_source_count", "final_functions", "parent_functions",
        "bitwise_functions", "common_functions", "complete_original_helper_definition_count")},
        sort_keys=True))


if __name__ == "__main__":
    main()
