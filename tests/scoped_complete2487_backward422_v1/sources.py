#!/usr/bin/env python3
"""Check the complete guarded2487 receiver and every unchanged original backward422 source predicate."""
import argparse
import ast
import contextlib
import hashlib
import json
from pathlib import Path
import re
import stat
import struct
import sys
import types
import importlib.util

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL_GUARD = "tests/legacy_autograd_session_backward422_v1/sources.py"
ORIGINAL_GUARD_PIN = dict(bytes=37507, sha256="885913782eef1f782c92a4dd40ac37254e4e12f26883084ea2f2f9049959319b")
ORIGINAL_WORKFLOW = ".github/workflows/hia-legacy-autograd-session-backward422.yml"
WORKFLOW = ".github/workflows/hia-scoped-complete2487-backward422.yml"
CORE = "tools/current_runtime/scoped_complete2487_v1/"
CURRENT = dict(bytes=7744000, sha256="b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304")
PARENT = dict(bytes=7743997, sha256="a1ecae31e33faca0edbc76ae2b54387c36ba1f007e372f7ab8aabd20e299cffc")
BASE = dict(bytes=7743169, sha256="2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552")
ORIGINAL_NATIVE = dict(bytes=9396224, sha256="acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd")
REQUIRED_PYTHON = frozenset("tests/scoped_complete2487_backward422_v1/" + name for name in (
    "native_binding.py", "binding.py", "finite284.py", "family94.py", "native44.py",
    "native44_replay.py", "prepare.py", "qualify.py", "sources.py"))
RECEIVED_FILES = REQUIRED_PYTHON | frozenset("tests/scoped_complete2487_backward422_v1/" + name for name in (
    "finite284-inputs.json", "family94-inputs.json", "native44-inputs.json",
    "download-source.json", "reference-origin.json"))

def need(ok, message):
    if not ok:
        raise AssertionError("complete canonical2483 backward422 sources: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def load(path, raw):
    path = Path(path).resolve(strict=True)
    name = "canonical422_source_" + hashlib.sha256(str(path).encode()).hexdigest()[:20]
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


original_raw = (ROOT / ORIGINAL_GUARD).read_bytes()
need(identity(original_raw) == ORIGINAL_GUARD_PIN, "whole immutable original backward422 source checker")
ORIGINAL = load(ROOT / ORIGINAL_GUARD, original_raw)
need((ROOT / ORIGINAL_GUARD).read_bytes() == original_raw, "original checker unchanged through import")
transform = ORIGINAL.transform
code_record = ORIGINAL.code_record
live_code = ORIGINAL.live_code
steps = ORIGINAL.steps

def definition(raw, qualified):
    names = qualified.split(".")
    need(all(name.isidentifier() for name in names), "complete qualified lexical definition")
    nodes = ast.parse(raw).body
    selected = None
    for index, name in enumerate(names):
        matches = []
        def visit(node):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if node.name == name:
                    matches.append(node)
                return
            for child in ast.iter_child_nodes(node):
                visit(child)
        for node in nodes:
            visit(node)
        need(len(matches) == 1, "one entire declared source definition: " + qualified)
        selected = matches[0]
        if index + 1 < len(names):
            nodes = selected.body
    return b"".join(raw.splitlines(keepends=True)[selected.lineno - 1:selected.end_lineno])


def whole(original, current, item):
    need(identity(original) == item["original"] and identity(current) == item["derived"],
         "both complete source identities")
    emitted, positions = transform(original, item["edits"])
    need(emitted == current and positions == item["positions"],
         "all and only the declared whole-source edits at their original sequential positions")
    protected = {}
    for name, pin in item["protected_definitions"].items():
        before, after = definition(original, name), definition(current, name)
        need(before == after and identity(before) == pin,
             "complete original function or class retained: " + name)
        protected[name] = pin
    return dict(original=item["original"], current=item["derived"],
                edits=len(item["edits"]), positions=len(positions),
                whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
                protected_complete_definitions=protected)


def source_admission_repair(read, ledger):
    path = "tests/legacy_autograd_session_backward422_v1/sources.py"
    item = ledger["source_admission_repair"]
    prior = item["original_source"].encode()
    current = read(ROOT / path)
    expected = dict(bytes=30527, sha256="a2aa46764fcfcba92f2a627dca4b499b6b2d59e2423fec71299bf2cb4701cb68")
    need(item["path"] == item["current_path"] == path and item["original"] == expected
         and identity(prior) == expected
         and item["original_git_blob"] == "4a2ed746a9844f494ae84c6b519f6faa683090a6",
         "complete exact source-admission parent from the failed run")
    inverse = whole(prior, current, item)
    need(definition(current, "whole") == ORIGINAL.definition(original_raw, "whole")
         and ORIGINAL.definition is ORIGINAL.whole.__globals__["definition"]
         and definition is whole.__globals__["definition"] and definition is not ORIGINAL.definition,
         "whole original inverse validator has a local lexical resolver without changing the parent module")
    rows = [
        ("direct", "main.execute", b"def main():\n    def execute():\n        return 7\n",
         b"    def execute():\n        return 7\n"),
        ("try_body", "main.execute",
         b"def main():\n    try:\n        def execute():\n            return 7\n    except Exception:\n        pass\n",
         b"        def execute():\n            return 7\n"),
        ("except_body", "main.execute",
         b"def main():\n    try:\n        pass\n    except Exception:\n        def execute():\n            return 7\n",
         b"        def execute():\n            return 7\n"),
        ("finally_body", "main.execute",
         b"def main():\n    try:\n        pass\n    finally:\n        def execute():\n            return 7\n",
         b"        def execute():\n            return 7\n"),
        ("nested_controls", "main.execute",
         b"def main():\n    if True:\n        for value in values:\n            with resource:\n                def execute():\n                    return 7\n",
         b"                def execute():\n                    return 7\n"),
        ("match_case", "main.execute",
         b"def main():\n    match value:\n        case 1:\n            def execute():\n                return 7\n",
         b"            def execute():\n                return 7\n"),
        ("async_function", "main.execute",
         b"def main():\n    async def execute():\n        return 7\n",
         b"    async def execute():\n        return 7\n"),
        ("qualified_class_method", "main.Holder.execute",
         b"def main():\n    class Holder:\n        def execute(self):\n            return 7\n",
         b"        def execute(self):\n            return 7\n"),
        ("other_scope_excluded", "main.execute",
         b"def main():\n    def other():\n        def execute():\n            return 8\n    def execute():\n        return 7\n",
         b"    def execute():\n        return 7\n"),
        ("missing", "main.execute", b"def main():\n    pass\n", None),
        ("ambiguous_control_branches", "main.execute",
         b"def main():\n    if condition:\n        def execute():\n            return 7\n    else:\n        def execute():\n            return 8\n", None),
        ("function_scope_boundary", "main.execute",
         b"def main():\n    def other():\n        def execute():\n            return 7\n", None),
        ("class_scope_boundary", "main.execute",
         b"def main():\n    class Holder:\n        def execute(self):\n            return 7\n", None),
    ]
    controls = {}
    for name, qualified, raw, expected_body in rows:
        if expected_body is None:
            try:
                definition(raw, qualified)
            except AssertionError:
                rejected = True
            else:
                rejected = False
            need(rejected, "missing or ambiguous lexical source definition rejected: " + name)
        else:
            need(definition(raw, qualified) == expected_body,
                 "complete exact source body across control containers: " + name)
        controls[name] = dict(source=identity(raw), qualified=qualified,
            rejected=expected_body is None,
            complete_body=None if expected_body is None else identity(expected_body))
    need(len(controls) == 13 and sum(row["rejected"] for row in controls.values()) == 4,
         "complete lexical source-control population")
    return dict(schema="heptatorch.legacy-session2487.backward422.source-admission-repair.v1",
        original_failed_run=49951763808, original_failed_job=153965142542,
        original_run_conclusion="failure", original_failure_reclassified=False,
        whole_source_inverse=inverse, whole_original_inverse_function_retained=True,
        original_checker_module_unchanged=True, complete_ordinary_source_controls=controls,
        source_controls=13, source_controls_rejected=4,
        compiler_executed=False, native_executed=False, actual_Torch_executed=False)


def module(path, name, inputs):
    raw = inputs.read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(inputs.read(path) == raw, "module unchanged during whole loading")
    return value


def infrastructure(read, ledger):
    results, callables = {}, {}
    wanted = {CORE + "compose.py", CORE + "build.py", "tests/scoped_complete2487_v1/admission.py"}
    need(set(ledger["native_infrastructure_inverses"]) == wanted,
         "all three complete published constructor, builder and paired cold-reader inverses")
    for path, item in ledger["native_infrastructure_inverses"].items():
        original = read(ROOT / item["path"], item["original"])
        current = read(ROOT / path, item["derived"])
        need(item["current_path"] == path and item["original_source"].encode() == original,
             "the exact whole published infrastructure parent is retained")
        proof = whole(original, current, item)
        old_nodes = {node.name for node in ast.parse(original).body
                     if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
        new_nodes = {node.name for node in ast.parse(current).body
                     if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
        removed = set(item["removed_definitions"])
        added = set(item["allowed_added_definitions"])
        need(len(removed) == len(item["removed_definitions"])
             and removed == ({"wrap"} if path == CORE + "compose.py" else set())
             and removed == old_nodes - new_nodes
             and removed <= set(item["allowed_changed_functions"])
             and len(added) == len(item["allowed_added_definitions"])
             and added == new_nodes - old_nodes
             and new_nodes == (old_nodes - removed) | added
             and added.isdisjoint(old_nodes)
             and set(item["protected_definitions"]) == old_nodes - set(item["allowed_changed_functions"]),
             "only the exact fixed constructor wrap removal and declared actual added complete helpers")
        nested = {}
        for name, pin in item["nested_protected_definitions"].items():
            before, after = definition(original, name), definition(current, name)
            need(before == after and identity(before) == pin,
                 "entire unchanged nested builder or input-reader definition: " + name)
            nested[name] = pin
        value = load(ROOT / path, current)
        callables[path] = live_code(value, current, ROOT / path)
        results[path] = dict(whole_source_inverse=proof, complete_nested_definitions=nested)
    return results, callables


def source_build(inputs, original_proof):
    paired = module(ROOT / "tests/scoped_complete2487_v1/admission.py",
                    "backward422_complete_guarded_paired_source_reader", inputs)
    canonical = paired.canonical_parent_source(paired.common.Inputs())
    legacy = paired.complete_legacy_parent_source(paired.common.Inputs())
    base = inputs.read(ROOT / "reports/scoped_complete2487_v1/original2487.hepta", BASE)
    parent, candidate, core = paired.COMPOSER.compose(base, "2487")
    need(parent == inputs.read(ROOT / "reports/scoped_complete2487_v1/parent2487.hepta", PARENT)
         and candidate == inputs.read(ROOT / "reports/scoped_complete2487_v1/candidate2487.hepta", CURRENT)
         and core["schema"] == "heptatorch.scoped-complete2487.paired-source.v1"
         and core["status"] == "SOURCE_ONLY_COMPLETE2487_SCOPED_SESSION_FAMILIES_AND_POSITIVE64_DERIVED"
         and core["functions"] == core["original_parent_functions"] == 2487
         and core["base_parent"] == BASE
         and core["original_source"] == PARENT and core["source"] == CURRENT
         and core["unchanged_function_count"] == 2482
         and len(core["changed_scope_functions"]) == 5 and len(core["changed_gateway_functions"]) == 3
         and core["complete_prior_legacy_source_admission"] == original_proof["complete_HIA_source_proof"]
         and core["complete_prior_legacy_source_admission"] == legacy["complete_original_constructor_proof"]
         and core["complete_original_canonical2440_source_admission"] == canonical["complete_original_constructor_proof"],
         "every complete base, guarded parent and candidate source and both full historical source admissions")
    paired.BUILDER.historical_scoped_source_proof(core["complete_prior_scoped2444_source_admission"])
    paired.BUILDER.historical_legacy_source_proof(core["complete_prior_legacy_source_admission"])
    need(all(core[key] is True for key in (
             "complete_gateway_source_inverse", "complete_historical_gateway_derivation",
             "legacy_version1_only", "explicit_v2_v3_routes_unchanged", "original_call_graph_unchanged",
             "existing_entry_unchanged", "complete_original3104_inputs_unchanged",
             "old88_parent_depth9_refusals_preserved", "successor_depth65_refusals_require_actual_qualification",
             "original_empty_scoped_view_refusal_preserved", "legacy218_depth8_unchanged",
             "whole_forward", "whole_position_inverse", "whole_global_inverse"))
         and all(core[key] is False for key in (
             "nested_wrapper_added", "Owner_layout_changed", "Owner_header_fields_added",
             "function_arity_changed", "command_format_or_version_changed",
             "expected_status_or_raw_response_rewritten", "compiler_executed", "native_executed",
             "Torch_executed", "old_qualification_transferred", "runtime_qualified",
             "full_pytorch_rewrite_complete")),
         "every current ABI, original numerical routing, complete whole-source inverse and honest source-only predicate")
    for label, expected, unchanged, changed in (
            ("parent", PARENT, 2484, 3), ("candidate", CURRENT, 2479, 8)):
        row = core["complete_profiles"][label]
        need(row["functions"] == row["complete_original_functions"] == 2487
             and row["original"] == BASE and row["current"] == expected
             and row["complete_unchanged_functions"] == unchanged and len(row["changed_functions"]) == changed
             and row["appended_functions"] == [] and len(row["complete_original_aliases"]) == 3
             and row["complete_typed_SSA"] == core["complete_typed_SSA"][label]
             and len(row["complete_typed_SSA"]) == 9
             and all(row[key] is True for key in (
                 "whole_forward", "whole_position_inverse", "whole_global_inverse",
                 "complete_original_call_sequence_unchanged", "existing_entry_unchanged"))
             and row["undeclared_native_dependencies_added"] is row["nested_wrapper_added"] is False,
             "whole current profiles and all nine complete typed native bodies")
    graph = core["complete_current_scope_graph"]
    partition = core["complete_partition"]
    need(len(graph["dependencies"]) == graph["dependencies_count"] == 235
         and len(graph["reverse_callers"]) == graph["reverse_callers_count"] == 512
         and graph["complete_original_call_sequence_unchanged"] is graph["legacy218_depth8_unchanged"] is True
         and partition["base_to_parent_changed_groups"] == [0, 35, 40]
         and partition["parent_to_candidate_changed_groups"] == [2, 13]
         and partition["pair_unchanged_units"] == 42
         and partition["complete_partition_membership_unchanged"] is True
         and partition["grouping_limits"] == dict(assignments=3600, blocks=1000, functions=65),
         "complete current source dependency graph and exact changed partitions")
    for label in ("base", "parent", "candidate"):
        row = partition[label]
        need(row["total_units"] == len(row["units"]) == 44
             and [row[key] for key in (
                 "maximum_group_assignments", "maximum_group_blocks", "maximum_group_functions")] == [3597, 995, 65]
             and row["compiler_executed"] is row["objects_produced"] is row["runtime_qualified"] is False,
             "entire original portable source admission and all44 whole unit partitions")
    return core, canonical, legacy


def workflow(read, expected_pins):
    ledger = json.loads(read(HERE / "workflow-edits.json"))
    need(ledger["schema"] == "heptatorch.scoped-complete2487.backward422.workflow-source-inverse.v1"
         and ledger["path"] == ORIGINAL_WORKFLOW and ledger["current_path"] == WORKFLOW,
         "exact complete original backward422 workflow and independent guarded receiver")
    original = read(ROOT / ORIGINAL_WORKFLOW, ledger["original"])
    current = read(ROOT / WORKFLOW, ledger["derived"])
    need(ledger["original_source"].encode() == original, "whole original workflow retained")
    emitted, positions = transform(original, ledger["edits"])
    need(emitted == current and positions == ledger["positions"],
         "whole workflow forward, all positioned inverses and complete global inverse")
    old_steps, current_steps = steps(original), steps(current)
    need(len(old_steps) == 20 and len(current_steps) == 21
         and current.count(b"timeout-minutes: 360") == original.count(b"timeout-minutes: 360") == 1
         and len(ledger["whole_original_steps"]) == 20,
         "all twenty original ordered stages and one additive complete source gate")
    mapped = []
    for item, (name, before) in zip(ledger["whole_original_steps"], old_steps.items()):
        need(item["original_name"] == name and item["current_name"] in current_steps
             and item["original_source"].encode() == before,
             "whole original stage and its declared receiving stage")
        after = current_steps[item["current_name"]]
        need(identity(before) == item["original"] and identity(after) == item["derived"],
             "both whole stage identities")
        reconstructed, stage_positions = transform(before, item["edits"])
        need(reconstructed == after and stage_positions == item["positions"],
             "every complete original stage has a full forward and two exact inverse reconstructions")
        mapped.append(item["current_name"])
    order = list(current_steps)
    need([order.index(name) for name in mapped] == sorted(order.index(name) for name in mapped)
         and [name for name in current_steps if name not in mapped] ==
             ["Bind every complete guarded2487 backward source and all receiving inverses"],
         "all original stage ordering and exactly one added source-only gate")
    numerical = (
        "Recover all original79 sources and all23 complete historical actual-reference files",
        "Execute all original finite284 cases with every unchanged numerical and Owner predicate",
        "Execute all original family94 gates and both additional empty refusal sessions",
        "Execute all original native44 lifetimes and the complete original semantic replay",
        "Independently reread every original422 result Owner frame and semantic replay")
    for name in numerical:
        expected = old_steps[name].replace(b"hia-legacy-autograd-session-backward422",
                                          b"hia-scoped-complete2487-backward422")
        expected = expected.replace(b"tests/legacy_autograd_session_backward422_v1/",
                                    b"tests/scoped_complete2487_backward422_v1/")
        expected = expected.replace(b'$root/legacy-application', b'$root/candidate')
        need(expected == current_steps[name],
             "entire unchanged original numerical or preparation step apart from explicit source and image paths")
    pairs = re.findall(r"^\s*([0-9a-f]{64}) ([^\s]+)\s*$", current.decode(), re.M)
    actual_pins = {path: digest for digest, path in pairs}
    need(len(actual_pins) == len(pairs) == len(expected_pins)
         and actual_pins == {path: fact["sha256"] for path, fact in expected_pins.items()}
         and ledger["new_complete_source_pins"] == actual_pins,
         "one complete literal pin for every frozen and current receiving source")
    checkout = current_steps["Check out every complete original and current backward source"].decode()
    sparse = checkout.split("          sparse-checkout: |\n", 1)[1]
    roots = [line.strip() for line in sparse.splitlines()
             if line.startswith("            ") and line.strip()]
    old_admission = current_steps["Bind every complete additive legacy-session source and all source inverses"].decode()
    need(old_admission.count("git sparse-checkout add reports/legacy_autograd_session_v1") == 1,
         "the entire prior source gate retains its original extra checkout")
    roots.append("reports/legacy_autograd_session_v1")
    new_admission = current_steps["Bind every complete guarded2487 backward source and all receiving inverses"].decode()
    need(new_admission.count("git sparse-checkout add reports/scoped_complete2487_v1 reports/scoped_legacy_session_v1 reports/scoped_view_positive_depth64_v1 reports/public_leaf_canonical_handle_v1") == 1,
         "all complete new shared source parents and both guarded aggregates are checked out")
    roots.extend(("reports/scoped_complete2487_v1", "reports/scoped_legacy_session_v1",
                  "reports/scoped_view_positive_depth64_v1", "reports/public_leaf_canonical_handle_v1"))
    archive = current_steps["Preserve complete original inputs actual streams all physical records and partial failures"].decode()
    retained = re.findall(r"--include workspace/([^\s]+)", archive)
    required_paths = set(expected_pins) | {WORKFLOW, (HERE / "workflow-edits.json").relative_to(ROOT).as_posix()}
    covered = lambda path, locations: any(path == root or path.startswith(root + "/") for root in locations)
    need(all(covered(path, roots) and covered(path, retained) for path in required_paths)
         and "for part in ancestry2483 parent candidate toolchain linker32 linker16 prepared evidence;" in archive,
         "every old source, all four new colds, complete source ledgers and all raw numerical records are archived")
    need(ledger["all_original_backward_numerical_Owner_version_error_resource_and_reference_gates_retained"] is True
         and ledger["original_child_timeout_seconds"] == 1800 and ledger["original_family_workers"] == 2
         and ledger["ancestry_source_timeout_seconds"] == 7200
         and ledger["parent_candidate_stage_deadlines_seconds"] == [600, 600, 7200, 7200]
         and ledger["parent_cold_images"] == ledger["candidate_cold_images"] == 2
         and ledger["complete_native_tool_processes"] == 180 and ledger["complete_objects"] == 176
         and ledger["job_timeout_minutes"] == 360
         and ledger["old_numerical_qualification_transferred"] is False,
         "complete original populations and process/resource limits remain required on the new source")
    need(current.count(b"--timeout 1800") == 3 and current.count(b"--workers 2") == 1
         and current.count(b'tests/scoped_complete2487_backward422_v1/finite284.py --application') == 1
         and current.count(b'tests/scoped_complete2487_backward422_v1/family94.py --application') == 1
         and current.count(b'tests/scoped_complete2487_backward422_v1/native44.py --application') == 1
         and b'--reference-root "$root/prepared/references/fresh30"' in current
         and b'--reference-root "$root/prepared/references"' in current
         and b'--finite284 "$root/evidence/finite284"' in current
         and b'--family94 "$root/evidence/family94"' in current
         and b'--native44 "$root/evidence/native44"' in current
         and b'--case ' not in current
         and current.count(b"continue-on-error: true") == original.count(b"continue-on-error: true") == 2,
         "every complete original population and final pure reader executes with the original CLI deadlines")
    need(current.count(b"tools/current_runtime/scoped_complete2487_v1/build.py --profile 2487 --side parent") == 1
         and current.count(b"tools/current_runtime/scoped_complete2487_v1/build.py --profile 2487 --side candidate") == 1
         and current.count(b'--parent "$GITHUB_WORKSPACE/reports/scoped_complete2487_v1/original2487.hepta"') == 2,
         "both complete guarded cold sides derive independently from the exact same whole frozen legacy source")
    return dict(original=ledger["original"], current=ledger["derived"],
        whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
        edits=len(ledger["edits"]), positions=len(positions), original_steps=20, current_steps=21,
        whole_original_steps=20, unchanged_numerical_stage_bodies=len(numerical),
        complete_literal_pins=len(actual_pins), checkout_and_archive_paths=len(required_paths),
        parent_cold_images=2, candidate_cold_images=2, complete_native_tool_processes=180,
        complete_objects=176, original_child_timeout_seconds=1800, original_family_workers=2,
        ancestry_source_timeout_seconds=7200, candidate_stage_deadlines_seconds=[600,600,7200,7200],
        job_timeout_minutes=360, historical_qualification_transferred=False)


def check(inputs=None):
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.dont_write_bytecode and sys.version_info[:2] == (3,12),
         "the original isolated unoptimized CPython3.12 source contract")
    need((ROOT / ORIGINAL_GUARD).read_bytes() == original_raw,
         "whole original checker unchanged before its complete source gate")
    original_proof = ORIGINAL.check(inputs)
    need(original_proof["status"] == "PASS_COMPLETE_LEGACY_SESSION2487_BACKWARD422_RECEIVING_SOURCES_ONLY"
         and original_proof["complete_python_sources"] == 10
         and original_proof["complete_receiving_inverse_count"] == 14
         and original_proof["original_primary_cases"] == 422
         and original_proof["expected_actual_native_sessions"] == 424
         and original_proof["original_source_files"] == 79
         and original_proof["historical_reference_files"] == 23
         and original_proof["all19_CodeType_fields_checked"] is True
         and original_proof["original_isolation_and_refusal_expectations_unchanged"] is True
         and original_proof["old_numerical_qualification_transferred"] is False,
         "the whole actual legacy backward422 source gate and every prior predicate run first")
    records, blobs = {}, {}
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        need(path.is_relative_to(ROOT) and not path.is_symlink(), "complete ordinary repository source")
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode), "whole regular source")
        raw = path.read_bytes()
        after = path.lstat()
        fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, key) == getattr(after, key) for key in fields), "stable complete source read")
        fact = identity(raw)
        if isinstance(expected, str):
            expected = dict(sha256=expected)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "entire fixed source identity: " + str(path.relative_to(ROOT)))
        relative = path.relative_to(ROOT).as_posix()
        need(records.setdefault(relative, fact) == fact, "whole repeated source identity unchanged")
        blobs[relative] = raw
        if path.suffix == ".py":
            ast.parse(raw, filename=str(path))
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        if inputs is not None:
            inputs.read(path, fact)
        return raw
    ledger_raw = read(HERE / "source-edits.json")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.scoped-complete2487.backward422.receiving-source-inverses.v1"
         and set(ledger["files"]) == RECEIVED_FILES and len(RECEIVED_FILES) == 14
         and set(ledger["required_python"]) == REQUIRED_PYTHON and len(REQUIRED_PYTHON) == 9
         and set(ledger["support"]) == {(HERE / "README.md").relative_to(ROOT).as_posix()}
         and ledger["source_base_commit"] == "c508a4b0001e68063d2eb0ab2eee8d16f8ffe8cb"
         and ledger["old_numerical_qualification_transferred"] is False,
         "all fourteen complete receiving files and nine actual Python modules have explicit full inverses")
    for path, fact in ledger["frozen_support"].items():
        read(ROOT / path, fact)
    need(set(original_proof["files"]) <= set(ledger["frozen_support"])
         and all(ledger["frozen_support"][path] == fact for path,fact in original_proof["files"].items()),
         "all complete old source-checker inputs remain individually pinned")
    need({path.relative_to(ROOT).as_posix() for path in HERE.glob("*.py")} == REQUIRED_PYTHON,
         "the exact complete receiving Python census")
    inverses = {}
    for path, item in ledger["files"].items():
        old = read(ROOT / item["path"], item["original"])
        current = read(ROOT / path, item["derived"])
        need(item["current_path"] == path and item["original_source"].encode() == old,
             "each whole actual parent source and complete current receiving file")
        inverses[path] = whole(old, current, item)
        if path.endswith(".py"):
            old_defs = {node.name for node in ast.parse(old).body
                        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
            new_defs = {node.name for node in ast.parse(current).body
                        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
            need(new_defs == old_defs | set(item["added_functions"])
                 and set(item["added_functions"]).isdisjoint(old_defs)
                 and set(item["protected_definitions"]) == old_defs - set(item["allowed_changed_functions"]),
                 "all unchanged original definitions and only declared complete receiving changes")
    for path, pin in ledger["support"].items():
        read(ROOT / path, pin)
    document = ledger["documentation_inverse"]
    old_document = read(ROOT / document["path"], document["original"])
    current_document = read(ROOT / document["current_path"], document["derived"])
    need(document["original_source"].encode() == old_document, "whole historical documentation retained")
    document_proof = whole(old_document, current_document, document)
    infrastructure_proof, infrastructure_callables = infrastructure(read, ledger)
    modules, callables = {}, {}
    for path in sorted(REQUIRED_PYTHON):
        raw = read(ROOT / path)
        value = load(ROOT / path, raw)
        modules[path] = value
        callables[path] = live_code(value, raw, ROOT / path)
    local = lambda name: modules[(HERE / name).relative_to(ROOT).as_posix()]
    binding, native_binding, prepare = local("binding.py"), local("native_binding.py"), local("prepare.py")
    adapter = types.SimpleNamespace(read=read)
    core, canonical_parent, legacy_parent = source_build(adapter, original_proof)
    builder = load(ROOT / (CORE + "build.py"), read(ROOT / (CORE + "build.py")))
    need(binding.SOURCE == native_binding.CURRENT == builder.CURRENT == CURRENT
         and binding.PARENT_SOURCE == native_binding.PAIRED_PARENT == builder.PARENT == PARENT
         and native_binding.BASE_SOURCE == builder.BASE_PARENT == BASE
         and binding.ORIGINAL_NATIVE == native_binding.ORIGINAL_NATIVE == ORIGINAL_NATIVE
         and native_binding.FUNCTIONS == 2487
         and native_binding.PROFILE == builder.PROFILE == "scoped-complete2487-v1"
         and native_binding.PREFIX == builder.PREFIX == "scope_complete2487"
         and binding.CANONICAL == (HERE / "native_binding.py").relative_to(ROOT).as_posix()
         and binding.CANONICAL_PIN == identity(read(ROOT / binding.CANONICAL))
         and native_binding.PAIRED_ADMISSION == "tests/scoped_complete2487_v1/admission.py"
         and binding.PHYSICAL_PIN == ledger["frozen_support"][binding.PHYSICAL]
         and binding.NATIVE_IDENTITY_BINDING == "complete-guarded2487-parent-and-candidate-four-cold-admission"
         and "NATIVE" not in binding.__dict__,
         "the actual guarded four-cold APIs and complete current source identities without a predicted native hash")
    for value in (native_binding, builder):
        for path, pin in value.PINS.items():
            need(identity(read(ROOT / path, pin)) == pin, "every entire fixed actual loader dependency")
    originals, references, locks = prepare.inventories()
    old_prepare_path = ROOT / "tests/legacy_autograd_session_backward422_v1/prepare.py"
    old_prepare = load(old_prepare_path, read(old_prepare_path))
    old_originals, old_references, _ = old_prepare.inventories()
    need(originals == old_originals and references == old_references
         and len(originals) == 79 and len(references) == 23
         and ledger["original_input_files"] == originals
         and ledger["historical_actual_reference_files"] == references,
         "all complete original79 numerical sources and all23 historical actual reference files")
    lock_proofs = {}
    for name in prepare.LOCKS:
        path = HERE / (name + "-inputs.json")
        previous_path = ROOT / "tests/legacy_autograd_session_backward422_v1" / path.name
        previous, current = json.loads(read(previous_path)), json.loads(read(path))
        unchanged = set(previous) - {"schema", "source_sha256", "native_identity_binding", "qualification_sources"}
        expected = dict(previous["qualification_sources"])
        for relative in (binding.CANONICAL, (HERE / "binding.py").relative_to(ROOT).as_posix()):
            expected[relative] = identity(read(ROOT / relative))
        need(set(current) == set(previous)
             and all(current[key] == previous[key] for key in unchanged)
             and current["schema"] == previous["schema"].replace("legacy-session2487", "scoped-complete2487")
             and current["source_sha256"] == CURRENT["sha256"] and current["native_sha256"] is None
             and current["native_identity_binding"] == binding.NATIVE_IDENTITY_BINDING
             and current["original_native_identity"] == ORIGINAL_NATIVE
             and current["qualification_sources"] == expected,
             "only declared receiving identity metadata changes; every original numerical input and error stays equal")
        lock_proofs[name] = dict(original=identity(read(previous_path)), current=identity(read(path)),
            complete_unchanged_fields=sorted(unchanged), original_source_files=len(current["original_sources"]),
            original_actual_reference_files=len(current.get("actual_reference_files", {})),
            actual_native_identity_not_predicted=True)
    old_family_path = ROOT / "tests/legacy_autograd_session_backward422_v1/family94.py"
    old_family = load(old_family_path, read(old_family_path))
    need(local("family94.py").GATES == old_family.GATES
         and [row[4] for row in old_family.GATES.values()] == [12,52,8,6,16],
         "all original family interfaces, exact status predicates and complete populations")
    for name in ("finite284.py", "family94.py", "native44.py"):
        need(read(HERE / name).count(b'parser.add_argument("--timeout", type=int, default=1800)') == 1,
             "each original native-child1800-second deadline remains unchanged")
    need(read(HERE / "family94.py").count(b'parser.add_argument("--workers", type=int, default=2)') == 1,
         "the complete original two-worker family scheduler")
    old_replay_path = ROOT / "tests/legacy_autograd_session_backward422_v1/native44_replay.py"
    old_replay = load(old_replay_path, read(old_replay_path))
    replay_path = ROOT / "tools/ci/typed_view_chain218_2077_add_v1/native/replay.py"
    old_derived, old_replay_proof = old_replay.derive(replay_path)
    derived, replay_proof = local("native44_replay.py").derive(replay_path)
    need(derived == old_derived and replay_proof == old_replay_proof,
         "every byte of the entire original native44 semantic replay and its complete inverse")
    _, downloader_source, downloader_proof = prepare.downloader()
    _, old_downloader_source, old_downloader_proof = old_prepare.downloader()
    need(downloader_source == old_downloader_source and downloader_proof == old_downloader_proof
         and prepare.historical_origin() == old_prepare.historical_origin(),
         "complete original private/historical source preparation and all original download/reference provenance")
    old_final = read(ROOT / "tests/legacy_autograd_session_backward422_v1/qualify.py")
    need(definition(old_final, "native44_rollback_extent")
         == definition(read(HERE / "qualify.py"), "native44_rollback_extent")
         and read(HERE / "qualify.py").count(b'["rollback_bytes"] == 20096480') == 1,
         "all full failed-frame Owner bytes are rederived and the original exact20,096,480-byte aggregate stays required")
    expected_pins = dict(ledger["frozen_support"])
    expected_pins.update({path: item["derived"] for path,item in ledger["files"].items()})
    expected_pins.update(ledger["support"])
    expected_pins[(HERE / "source-edits.json").relative_to(ROOT).as_posix()] = identity(ledger_raw)
    workflow_proof = workflow(read, expected_pins)
    for path, fact in list(records.items()):
        need(identity((ROOT / path).read_bytes()) == fact, "every complete source unchanged after source admission")
    need("torch" not in sys.modules, "source admission imports no actual reference runtime")
    return json.loads(encoded(dict(
        schema="heptatorch.scoped-complete2487.backward422.complete-receiving-source-proof.v1",
        status="PASS_COMPLETE_SCOPED2487_BACKWARD422_RECEIVING_SOURCES_ONLY",
        source=CURRENT, source_sha256=CURRENT["sha256"], parent_source=PARENT, base_source=BASE,
        expected_native_sha256=None, native_identity_binding=binding.NATIVE_IDENTITY_BINDING,
        functions=2487, cold_units=44, parent_cold_images=2, candidate_cold_images=2,
        complete_objects=176, complete_native_tool_processes=180,
        complete_python_sources=9, complete_receiving_inverse_count=14,
        complete_original_source_proof=original_proof, complete_source_inverses=inverses,
        complete_native_infrastructure_inverses=infrastructure_proof,
        complete_native_infrastructure_CodeTypes=infrastructure_callables,
        complete_documentation_inverse=document_proof,
        complete_HIA_source_proof=core, complete_canonical2440_source_admission=canonical_parent,
        complete_legacy2487_source_admission=legacy_parent,
        actual_complete_callable_CodeTypes=callables, all19_CodeType_fields_checked=True,
        complete_original_input_locks=lock_proofs, original_source_files=79, historical_reference_files=23,
        original_primary_cases=422, original_extra_empty_refusal_sessions=2,
        expected_actual_native_sessions=424, original_child_timeout_seconds=1800, original_family_workers=2,
        complete_original_native44_replay_inverse=replay_proof,
        complete_original_download_source_inverse=downloader_proof,
        complete_workflow_source_inverse=workflow_proof, files=records, all_source_inputs_unchanged=True,
        original_numerical_recipes_and_expected_values_unchanged=True,
        original_isolation_and_refusal_expectations_unchanged=True,
        original_OPEN_obligations_unchanged=True, original_failed_run=49930625347,
        original_failure_reclassified=False, compiler_executed=False, native_executed=False,
        actual_Torch_executed=False, current_cold_image_admitted=False,
        numerical_qualification_granted=False, new_explicit_routes_regression_qualified=False,
        general_autograd_qualified=False, full_pytorch_rewrite_complete=False,
        old_numerical_qualification_transferred=False)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in ("status", "complete_python_sources",
        "complete_receiving_inverse_count", "original_source_files", "historical_reference_files",
        "original_primary_cases", "native_executed", "actual_Torch_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
