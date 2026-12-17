#!/usr/bin/env python3
"""Check every original training predicate and the complete guarded2487 four-cold receiver."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CANONICAL_BINDING = ROOT / "tests/canonical_leaf2483_binary_v1/binding.py"
CANONICAL_BINDING_SHA = "36f4d4bae55fb1b29609e6b2f64f2941c01ed5b91064f68d3dc039797dc9af89"
LEDGER = HERE / "source-edits.json"
WORKFLOW_LEDGER = HERE / "workflow-edits.json"
ORIGINAL_GUARD = ROOT / "tests/legacy_autograd_session_training48_v1/sources.py"
ORIGINAL_GUARD_PIN = dict(bytes=26343, sha256="7191ae734139f6bcc1c426db13f296b7fa4197af5a5ba2454e505032b0c5d1d4")
ORIGINAL_WORKFLOW = ".github/workflows/hia-legacy-autograd-session-training48.yml"
CURRENT_WORKFLOW = ".github/workflows/hia-scoped-complete2487-training48.yml"
CURRENT_PROFILE = "scoped-complete2487-v1"
CURRENT_SOURCE = dict(bytes=7744000, sha256="b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304")
PARENT_SOURCE = dict(bytes=7743997, sha256="a1ecae31e33faca0edbc76ae2b54387c36ba1f007e372f7ab8aabd20e299cffc")
BASE_SOURCE = dict(bytes=7743169, sha256="2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552")
CORE = "tools/current_runtime/scoped_complete2487_v1/"


def need(value, message):
    if not value:
        raise ValueError("complete training48 source admission: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def module(path, name, inputs):
    raw = inputs.read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(inputs.read(path) == raw, "module unchanged during whole loading")
    return value


def positions(source, fragment):
    need(fragment != "", "nonempty exact source fragment")
    result = []
    start = 0
    while True:
        start = source.find(fragment, start)
        if start < 0:
            return result
        result.append(start)
        start += len(fragment)


def whole(original, current, record):
    need(identity(original) == record["original"] and identity(current) == record["derived"],
         "both complete source identities")
    text = original.decode()
    need(text.isascii() and current.decode().isascii(), "ASCII character journal equals exact byte offsets")
    stages = []
    for edit in record["edits"]:
        before, after, count = edit["before"], edit["after"], edit["count"]
        need(before and after and before != after and type(count) is int and count > 0,
             "nonempty explicit edit")
        found = positions(text, before)
        need(len(found) == count and found == edit["positions_before"]
             and identity(text.encode()) == edit["input"], "complete stage before and every old position")
        result = text.replace(before, after)
        new_positions = [position + index * (len(after) - len(before))
                         for index, position in enumerate(found)]
        need(positions(result, after) == new_positions == edit["positions_after"]
             and identity(result.encode()) == edit["output"], "complete stage after and every new position")
        stages.append((text, result, edit))
        text = result
    need(text.encode() == current, "whole forward result equals the complete receiving file")
    inverse = current.decode()
    for previous, derived, edit in reversed(stages):
        need(inverse == derived and len(positions(inverse, edit["after"])) == edit["count"],
             "whole global inverse starts at the exact complete stage")
        inverse = inverse.replace(edit["after"], edit["before"])
        need(inverse == previous, "every whole global inverse stage")
    need(inverse.encode() == original, "complete global inverse recovers every original byte")
    inverse = current.decode()
    for previous, derived, edit in reversed(stages):
        need(inverse == derived, "complete positional inverse stage")
        for position in reversed(edit["positions_after"]):
            need(inverse[position:position + len(edit["after"])] == edit["after"],
                 "exact positional inverse fragment")
            inverse = inverse[:position] + edit["before"] + inverse[position + len(edit["after"]):]
        need(inverse == previous, "every whole positional inverse stage")
    need(inverse.encode() == original, "complete position inverse recovers every original byte")
    return dict(original=identity(original), derived=identity(current), edits=len(record["edits"]),
                positions=sum(edit["count"] for edit in record["edits"]),
                complete_forward=True, complete_global_inverse=True, complete_position_inverse=True)


def definitions(raw):
    text = raw.decode()
    lines = text.splitlines(keepends=True)
    result = {}
    for node in ast.parse(text).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            need(node.name not in result, "unique top-level definition")
            start = min([node.lineno, *[item.lineno for item in node.decorator_list]])
            body = "".join(lines[start - 1:node.end_lineno]).encode()
            result[node.name] = (body, node)
    return result


def constant(value, filename, anchor):
    kind = type(value)
    if kind is types.CodeType:
        return dict(type="code", value=code_fields(value, filename, anchor))
    if kind is float:
        return dict(type="float", ieee=struct.pack(">d", value).hex())
    if kind is complex:
        return dict(type="complex", ieee=struct.pack(">dd", value.real, value.imag).hex())
    if kind is bytes:
        return dict(type="bytes", value=value.hex())
    if kind is tuple:
        return dict(type="tuple", value=[constant(item, filename, anchor) for item in value])
    if kind is frozenset:
        return dict(type="frozenset", value=sorted(
            [constant(item, filename, anchor) for item in value], key=encoded))
    if value is Ellipsis:
        return dict(type="ellipsis")
    need(value is None or kind in (bool, int, str), "complete compiler constant type")
    return dict(type=kind.__name__, value=value)


def code_fields(code, filename, anchor):
    need(code.co_filename == filename, "entire code object belongs to the exactly compiled source")
    fields = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
              "co_stacksize", "co_flags", "co_code", "co_consts", "co_names",
              "co_varnames", "co_filename", "co_name", "co_qualname", "co_firstlineno",
              "co_linetable", "co_lnotab", "co_exceptiontable", "co_freevars", "co_cellvars")
    result = {}
    for field in fields:
        value = getattr(code, field)
        if field == "co_filename":
            value = "<the-declared-source-file>"
        elif field == "co_firstlineno":
            value -= anchor
        result[field] = constant(value, filename, anchor)
    return result


def protected(original, current, record):
    old_defs, new_defs = definitions(original), definitions(current)
    need(set(old_defs) == set(new_defs), "all original top-level definitions are present")
    allowed = set(record["allowed_changed_functions"])
    required = set(old_defs) - allowed
    need(required == set(record["protected_definitions"]), "complete unchanged-definition census")
    old_name, new_name = record["path"], record["current_path"]
    old_code = compile(original, old_name, "exec", dont_inherit=True, optimize=0)
    new_code = compile(current, new_name, "exec", dont_inherit=True, optimize=0)
    result = []
    for name in sorted(required):
        old, old_node = old_defs[name]
        new, new_node = new_defs[name]
        need(old == new and identity(old) == record["protected_definitions"][name],
             "whole protected source definition: " + name)
        left = [value for value in old_code.co_consts
                if type(value) is types.CodeType and value.co_name == name]
        right = [value for value in new_code.co_consts
                 if type(value) is types.CodeType and value.co_name == name]
        need(len(left) == len(right) == 1, "one complete top-level code object: " + name)
        before = code_fields(left[0], old_name, old_node.lineno)
        after = code_fields(right[0], new_name, new_node.lineno)
        need(before == after, "all nineteen code fields and nested constants preserved: " + name)
        result.append(dict(name=name, **identity(old), complete_body_unchanged=True,
            all19_code_fields_unchanged_with_declared_file_and_whole_definition_line_shift=True,
            exact_old_first_line=old_node.lineno, exact_current_first_line=new_node.lineno))
    return result


def workflow_check(inputs):
    record = inputs.json(WORKFLOW_LEDGER)
    need(record["schema"] == "heptatorch.scoped-complete2487.training48.workflow-derivation.v1"
         and record["original_path"] == ORIGINAL_WORKFLOW
         and record["current_path"] == CURRENT_WORKFLOW,
         "exact complete original and repaired training workflow derivation")
    original = inputs.read(ROOT / record["original_path"], record["original"])
    current = inputs.read(ROOT / record["current_path"], record["derived"])
    need(record["original_source"].encode() == original,
         "complete immutable original workflow bytes retained by the inverse")
    complete = whole(original, current, record)
    old, new = json.loads(original), json.loads(current)
    old_job = old["jobs"][record["original_job"]]
    new_job = new["jobs"][record["current_job"]]
    old_steps, new_steps = old_job["steps"], new_job["steps"]
    need(len(old_steps) == 27 and len(new_steps) == 28
         and record["current_step_count"] == 28
         and [row["original_index"] for row in record["whole_original_steps"]] == list(range(27))
         and len({row["current_index"] for row in record["whole_original_steps"]}) == 27,
         "every complete original training step has a declared whole receiving inverse in the ordered twenty-eight-step workflow")
    current_indexes = []
    for row in record["whole_original_steps"]:
        before = old_steps[row["original_index"]]
        after = new_steps[row["current_index"]]
        need(before["name"] == row["original_name"] and after["name"] == row["current_name"],
             "both exact stage names and full declared receiving changes are bound")
        whole((encoded(before) + "\n").encode(), (encoded(after) + "\n").encode(), row)
        current_indexes.append(row["current_index"])
    need(current_indexes == sorted(current_indexes), "all twenty-seven original stage positions retain order")
    added = [step["name"] for index, step in enumerate(new_steps) if index not in current_indexes]
    need(added == ["Bind complete guarded2487 training sources and paired source ancestry"],
         "only the additional complete guarded source gate is added")
    need(record["all_original_numerical_and_private_stage_bodies_retained"] is True
         and record["old_cold_receiving_stages_replaced_by_complete_guarded_pair"] is True,
         "explicit receiving-only cold changes and full unchanged numerical/private gates")
    need(old_job["timeout-minutes"] == new_job["timeout-minutes"] == 360
         and old_job["defaults"] == new_job["defaults"]
         and old_job["env"] == new_job["env"]
         and old_job["runs-on"] == new_job["runs-on"]
         and new["permissions"] == old["permissions"] == {"contents": "read"}
         and new["concurrency"]["cancel-in-progress"] is False,
         "whole original six-hour job, stage supervision and fixed single-thread reference environment")
    ledger_raw = inputs.read(LEDGER)
    ledger = json.loads(ledger_raw)
    expected = dict(ledger["frozen_support"])
    expected.update(ledger["receiving_support"])
    expected.update({path: row["derived"] for path, row in ledger["files"].items()})
    expected[LEDGER.relative_to(ROOT).as_posix()] = identity(ledger_raw)
    need(record["pinned_sources"] == expected,
         "all current and immutable source pins are present exactly, without a checker/ledger hash cycle")
    literal = {}
    for step in new_steps:
        for line in step.get("run", "").splitlines():
            fields = line.split()
            if len(fields) == 2 and len(fields[0]) == 64 and all(c in "0123456789abcdef" for c in fields[0]):
                need(fields[1] not in literal, "one literal workflow source pin for each complete source")
                literal[fields[1]] = fields[0]
    need(literal == {path: pin["sha256"] for path, pin in expected.items()},
         "every complete expected source has exactly one literal executable preflight pin")
    for path, expected_pin in expected.items():
        inputs.read(ROOT / path, expected_pin)
    need(record["original_stage_resource_limits_unchanged"] is True
         and record["original_numerical_qualification_transferred"] is False
         and record["new_native_identity_predicted"] is False
         and record["fresh_original_colds"] == record["fresh_repaired_colds"] == 2,
         "unchanged resource gates, fresh same-run four-cold construction and no transferred runtime result")
    return dict(workflow=identity(current), complete_parent_workflow=identity(original),
        original_parent_steps=27, current_steps=28, whole_original_steps=27,
        complete_workflow_inverse=complete, all_original_step_inverses=True,
        pinned_sources=len(expected), fresh_cold_images=4,
        original_stage_resource_limits_unchanged=True, new_native_identity_predicted=False,
        runtime_result_transferred=False)


def check(inputs=None):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized Python -I -S -B")
    need(sys.version_info[:2] == (3, 12), "fixed CPython3.12 code-object contract")
    if inputs is None:
        raw = CANONICAL_BINDING.read_bytes()
        need(identity(raw)["sha256"] == CANONICAL_BINDING_SHA, "complete canonical input reader")
        spec = importlib.util.spec_from_file_location("legacy_training_source_inputs", CANONICAL_BINDING)
        binding = importlib.util.module_from_spec(spec)
        exec(compile(raw, str(CANONICAL_BINDING), "exec", dont_inherit=True, optimize=0), binding.__dict__)
        need(CANONICAL_BINDING.read_bytes() == raw, "canonical input reader unchanged")
        inputs = binding.Inputs()
    inputs.read(CANONICAL_BINDING, dict(sha256=CANONICAL_BINDING_SHA))
    inputs.read(ORIGINAL_GUARD, ORIGINAL_GUARD_PIN)
    original_guard = module(ORIGINAL_GUARD, "legacy_training_whole_original_source_guard", inputs)
    original_proof = original_guard.check(inputs)
    need(original_proof["status"] == "PASS_COMPLETE_LEGACY_SESSION2487_TRAINING48_RECEIVING_SOURCES_ONLY"
         and len(original_proof["complete_python_sources"]) == 8
         and len(original_proof["complete_receiving_source_inverses"]) == 8
         and len(original_proof["complete_protected_definitions"]) == 52
         and original_proof["cases"] == 48 and original_proof["genuine_backward_calls"] == 192
         and original_proof["parameter_updates"] == 192 and original_proof["no_gradient_steps"] == 240
         and original_proof["optimizer_calls"] == original_proof["public_none_results"] == 432
         and original_proof["original_source_predicates_executed"] is True
         and original_proof["original_numeric_runtime_qualification_transferred"] is False,
         "the entire immutable original training source gate runs before the receiving source gate")
    ledger = inputs.json(LEDGER)
    need(ledger["schema"] == "heptatorch.scoped-complete2487.training48.complete-source-derivation.v1"
         and ledger["current_profile"] == CURRENT_PROFILE
         and ledger["old_numeric_qualification_transferred"] is False,
         "exact complete repaired training source ledger")
    for path, pin in ledger["frozen_support"].items():
        inputs.read(ROOT / path, pin)
    for path, pin in ledger["receiving_support"].items():
        inputs.read(ROOT / path, pin)
    documentation = ledger["documentation_inverse"]
    old_document = inputs.read(ROOT / documentation["path"], documentation["original"])
    current_document = inputs.read(ROOT / documentation["current_path"], documentation["derived"])
    need(documentation["original_source"].encode() == old_document,
         "complete original documentation retained with explicit historical scope")
    documentation_proof = whole(old_document, current_document, documentation)
    required = {str(path.relative_to(ROOT)) for directory in
                (HERE, HERE.parent / "scoped_complete2487_training_public48_v1")
                for path in directory.glob("*.py")}
    need(required == set(ledger["required_python"]) and len(required) == 8,
         "every current internal/public Python source is in the complete declared population")
    compiled = []
    for path in ledger["required_python"]:
        raw = inputs.read(ROOT / path)
        compile(raw, path, "exec", dont_inherit=True, optimize=0)
        compiled.append(dict(path=path, **identity(raw)))
    inverses, preserved = [], []
    for path, record in sorted(ledger["files"].items()):
        need(path == record["current_path"], "declared whole receiving source")
        old = inputs.read(ROOT / record["path"], record["original"])
        new = inputs.read(ROOT / path, record["derived"])
        need(record["original_source"].encode() == old, "complete immutable receiving parent source")
        proof = whole(old, new, record)
        definitions_proof = protected(old, new, record)
        inverses.append(dict(path=path, **proof))
        preserved.extend(dict(path=path, **row) for row in definitions_proof)
    infrastructure, infrastructure_preserved = [], []
    for path, record in sorted(ledger["native_infrastructure_inverses"].items()):
        old = inputs.read(ROOT / record["path"], record["original"])
        new = inputs.read(ROOT / path, record["derived"])
        need(path == record["current_path"] and record["original_source"].encode() == old,
             "whole unchanged published native infrastructure and explicit complete parent")
        infrastructure.append(dict(path=path, **whole(old, new, record)))
        old_defs, new_defs = definitions(old), definitions(new)
        removed = set(record["removed_definitions"])
        added = set(record["allowed_added_definitions"])
        need(len(removed) == len(record["removed_definitions"])
             and removed == ({"wrap"} if path == CORE + "compose.py" else set())
             and removed == set(old_defs) - set(new_defs)
             and removed <= set(record["allowed_changed_functions"])
             and len(added) == len(record["allowed_added_definitions"])
             and added == set(new_defs) - set(old_defs)
             and set(new_defs) == (set(old_defs) - removed) | added
             and added.isdisjoint(old_defs),
             "only the exact fixed constructor wrap removal and declared actual added complete helpers")
        required_names = set(old_defs) - set(record["allowed_changed_functions"])
        need(required_names == set(record["protected_definitions"]),
             "complete current infrastructure preserved-definition census")
        old_code = compile(old, record["path"], "exec", dont_inherit=True, optimize=0)
        new_code = compile(new, path, "exec", dont_inherit=True, optimize=0)
        for name in sorted(required_names):
            before, old_node = old_defs[name]
            after, new_node = new_defs[name]
            need(before == after and identity(before) == record["protected_definitions"][name],
                 "whole original infrastructure function body: " + name)
            left = [value for value in old_code.co_consts
                    if type(value) is types.CodeType and value.co_name == name]
            right = [value for value in new_code.co_consts
                     if type(value) is types.CodeType and value.co_name == name]
            need(len(left) == len(right) == 1
                 and code_fields(left[0], record["path"], old_node.lineno) ==
                     code_fields(right[0], path, new_node.lineno),
                 "all nineteen actual infrastructure code fields and nested constants")
            infrastructure_preserved.append(dict(path=path, name=name, **identity(before),
                complete_body_unchanged=True, all19_code_fields_unchanged=True))
        trees, codes = [], []
        for raw, filename in ((old, record["path"]), (new, path)):
            lines = raw.decode().splitlines(keepends=True)
            nodes = {}
            def walk(container, prefix=()):
                for node in container:
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        name = ".".join((*prefix, node.name))
                        need(name not in nodes, "one complete qualified original definition")
                        start = min([node.lineno, *[item.lineno for item in node.decorator_list]])
                        nodes[name] = ("".join(lines[start - 1:node.end_lineno]).encode(), node)
                        walk(node.body, (*prefix, node.name))
                    else:
                        for _, child in ast.iter_fields(node):
                            if isinstance(child, list):
                                walk([item for item in child if isinstance(item, ast.AST)], prefix)
                            elif isinstance(child, ast.AST):
                                walk([child], prefix)
            walk(ast.parse(raw).body)
            trees.append(nodes)
            table = {}
            def collect(code):
                table.setdefault(code.co_qualname.replace(".<locals>.", "."), []).append(code)
                for item in code.co_consts:
                    if type(item) is types.CodeType:
                        collect(item)
            collect(compile(raw, filename, "exec", dont_inherit=True, optimize=0))
            codes.append(table)
        for name, pin in record["nested_protected_definitions"].items():
            before, old_node = trees[0][name]
            after, new_node = trees[1][name]
            need(before == after and identity(before) == pin
                 and len(codes[0][name]) == len(codes[1][name]) == 1,
                 "complete original nested builder or input-reader body: " + name)
            need(code_fields(codes[0][name][0], record["path"], old_node.lineno) ==
                 code_fields(codes[1][name][0], path, new_node.lineno),
                 "all nineteen nested native infrastructure code fields: " + name)
            infrastructure_preserved.append(dict(path=path, name=name, **pin,
                complete_body_unchanged=True, all19_code_fields_unchanged=True))
    paired = module(ROOT / "tests/scoped_complete2487_v1/admission.py",
                    "training_complete_guarded_paired_source_reader", inputs)
    canonical = paired.canonical_parent_source(paired.common.Inputs())
    legacy = paired.complete_legacy_parent_source(paired.common.Inputs())
    base = inputs.read(ROOT / "reports/scoped_complete2487_v1/original2487.hepta", BASE_SOURCE)
    parent, candidate, core = paired.COMPOSER.compose(base, "2487")
    need(parent == inputs.read(ROOT / "reports/scoped_complete2487_v1/parent2487.hepta", PARENT_SOURCE)
         and candidate == inputs.read(ROOT / "reports/scoped_complete2487_v1/candidate2487.hepta", CURRENT_SOURCE)
         and core["schema"] == "heptatorch.scoped-complete2487.paired-source.v1"
         and core["status"] == "SOURCE_ONLY_COMPLETE2487_SCOPED_SESSION_FAMILIES_AND_POSITIVE64_DERIVED"
         and core["functions"] == core["original_parent_functions"] == 2487
         and core["base_parent"] == BASE_SOURCE
         and core["original_source"] == PARENT_SOURCE and core["source"] == CURRENT_SOURCE
         and core["unchanged_function_count"] == 2482
         and len(core["changed_scope_functions"]) == 5 and len(core["changed_gateway_functions"]) == 3
         and core["complete_prior_legacy_source_admission"] == original_proof["complete_legacy_session_source_admission"]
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
            ("parent", PARENT_SOURCE, 2484, 3), ("candidate", CURRENT_SOURCE, 2479, 8)):
        row = core["complete_profiles"][label]
        need(row["functions"] == row["complete_original_functions"] == 2487
             and row["original"] == BASE_SOURCE and row["current"] == expected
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
    build = module(HERE / "build_binding.py", "training_current_guarded_four_cold_binding", inputs)
    builder = paired.BUILDER
    need(build.SOURCE == builder.CURRENT == CURRENT_SOURCE
         and build.PARENT_SOURCE == builder.PARENT == PARENT_SOURCE
         and build.BASE_SOURCE == builder.BASE_PARENT == BASE_SOURCE
         and build.BINDING == ROOT / "tests/scoped_complete2487_v1/admission.py"
         and build.BINDING_SHA == identity(inputs.read(build.BINDING))["sha256"]
         and build.NATIVE_IDENTITY_BINDING == "complete-guarded2487-parent-and-candidate-four-cold-admission"
         and "NATIVE" not in build.__dict__ and "ORIGINAL_NATIVE" not in build.__dict__
         and builder.PROFILE == CURRENT_PROFILE and builder.PREFIX == "scope_complete2487",
         "complete shared paired interfaces and no predicted current or parent ELF identity")
    for path, pin in builder.PINS.items():
        need(identity(inputs.read(ROOT / path, pin)) == pin,
             "every full current builder and native source dependency is bound")
    cases = module(ROOT / "tests/triangle_owned_training_v1/cases.py",
                   "legacy_training_complete_original48_recipe", inputs)
    recipes = cases.cases()
    need(len(recipes) == 48 and cases.digest(recipes) ==
         "b1bbad1129baa243c100c099fba62b899d04ef014504741af7b9c3172094f543",
         "all original48 complete raw inputs and all original seed/optimizer recipes")
    workflow = workflow_check(inputs)
    inputs.recheck()
    need(len(compiled) == 8 and len(inverses) == 8 and len(preserved) == ledger["counts"]["protected_definitions"]
         and len(infrastructure) == 4
         and len(infrastructure_preserved) == ledger["counts"]["native_infrastructure_protected_definitions"],
         "complete fixed current sources, whole inverses and every preserved source/code body")
    return json.loads(encoded(dict(
        schema="heptatorch.scoped-complete2487.training48.source-admission.v1",
        status="PASS_COMPLETE_SCOPED2487_TRAINING48_RECEIVING_SOURCES_ONLY",
        complete_python_sources=compiled, complete_receiving_source_inverses=inverses,
        complete_protected_definitions=preserved,
        complete_original_training_source_admission=original_proof,
        complete_native_infrastructure_inverses=infrastructure,
        complete_native_infrastructure_protected_definitions=infrastructure_preserved,
        complete_legacy_session_source_admission=original_proof["complete_legacy_session_source_admission"],
        complete_guarded2487_source_admission=core,
        complete_canonical2440_source_admission=canonical,
        complete_legacy2487_base_source_admission=legacy,
        historical_complete_source_proofs=original_proof["historical_complete_source_proofs"],
        complete_workflow_derivation=workflow,
        frozen_support_files=len(ledger["frozen_support"]),
        cases=48, genuine_backward_calls=192, parameter_updates=192,
        no_gradient_steps=240, optimizer_calls=432, public_none_results=432,
        unchanged_population_sha256="b1bbad1129baa243c100c099fba62b899d04ef014504741af7b9c3172094f543",
        original_source_predicates_executed=True, fresh_native_cold_images_required=4,
        new_native_identity_predicted=False,
        original_numeric_runtime_qualification_transferred=False,
        native_executed=False, actual_Torch_executed=False,
        public_acceptance_promoted=False, full_pytorch_rewrite_complete=False)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(encoded(dict(status=result["status"], complete_python_sources=len(result["complete_python_sources"]),
        complete_receiving_source_inverses=len(result["complete_receiving_source_inverses"]),
        complete_protected_definitions=len(result["complete_protected_definitions"]),
        cases=result["cases"], backward_calls=result["genuine_backward_calls"],
        optimizer_calls=result["optimizer_calls"], native_executed=False, actual_Torch_executed=False)))


if __name__ == "__main__":
    main()
