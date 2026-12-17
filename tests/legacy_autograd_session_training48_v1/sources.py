#!/usr/bin/env python3
"""Check complete original training predicates and the repaired four-cold receiving source inverses."""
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
ORIGINAL_GUARD = ROOT / "tests/canonical_leaf2483_training48_v1/sources.py"
ORIGINAL_GUARD_PIN = dict(bytes=15421, sha256="8c7cf2f582e3063138a4508edc4b0804bfc2db0d0691d1c16caede1d6d09e910")
ORIGINAL_WORKFLOW = ".github/workflows/hia-canonical-leaf2483-training48.yml"
CURRENT_WORKFLOW = ".github/workflows/hia-legacy-autograd-session-training48.yml"
CURRENT_PROFILE = "legacy-autograd-session2487-v1"
CURRENT_SOURCE = dict(bytes=7743169, sha256="2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552")
PARENT_SOURCE = dict(bytes=7734059, sha256="43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284")
CORE = "tools/current_runtime/legacy_autograd_session_v1/"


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
    need(record["schema"] == "heptatorch.legacy-session2487.training48.workflow-derivation.v1"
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
    need(len(old_steps) == 23 and len(new_steps) == 27
         and record["current_step_count"] == 27
         and [row["original_index"] for row in record["whole_original_steps"]] == list(range(23))
         and len({row["current_index"] for row in record["whole_original_steps"]}) == 23,
         "every original training step is retained in the new ordered twenty-seven-step workflow")
    current_indexes = []
    for row in record["whole_original_steps"]:
        before = old_steps[row["original_index"]]
        after = new_steps[row["current_index"]]
        need(before["name"] == after["name"] == row["name"],
             "every complete original execution stage retains its name and place in the ordered route")
        whole((encoded(before) + "\n").encode(), (encoded(after) + "\n").encode(), row)
        current_indexes.append(row["current_index"])
    need(current_indexes == sorted(current_indexes), "all twenty-three original stages retain order")
    added = [step["name"] for index, step in enumerate(new_steps) if index not in current_indexes]
    need(added == [
        "Bind every complete repaired training source and original four-cold infrastructure",
        "Build the repaired legacy-session2487 candidate twice beside the original cold pair",
        "Admit all four complete cold images for both unchanged training routes",
        "Rebind all four cold images and complete training sources after both routes"],
        "only four declared source/construction/admission stages are added")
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
        original_parent_steps=23, current_steps=27, whole_original_steps=23,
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
    need(original_proof["status"] == "PASS_COMPLETE_CANONICAL2483_TRAINING48_RECEIVING_SOURCES_ONLY"
         and len(original_proof["complete_python_sources"]) == 8
         and len(original_proof["complete_receiving_source_inverses"]) == 6
         and len(original_proof["complete_protected_definitions"]) == 38
         and original_proof["cases"] == 48 and original_proof["genuine_backward_calls"] == 192
         and original_proof["parameter_updates"] == 192 and original_proof["no_gradient_steps"] == 240
         and original_proof["optimizer_calls"] == original_proof["public_none_results"] == 432
         and original_proof["original_source_predicates_executed"] is True
         and original_proof["original_numeric_runtime_qualification_transferred"] is False,
         "the entire immutable original training source gate runs before the receiving source gate")
    ledger = inputs.json(LEDGER)
    need(ledger["schema"] == "heptatorch.legacy-session2487.training48.complete-source-derivation.v1"
         and ledger["current_profile"] == CURRENT_PROFILE
         and ledger["old_numeric_qualification_transferred"] is False,
         "exact complete repaired training source ledger")
    for path, pin in ledger["frozen_support"].items():
        inputs.read(ROOT / path, pin)
    for path, pin in ledger["receiving_support"].items():
        inputs.read(ROOT / path, pin)
    required = {str(path.relative_to(ROOT)) for directory in
                (HERE, HERE.parent / "legacy_autograd_session_training_public48_v1")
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
        infrastructure_preserved.extend(dict(path=path, **row) for row in protected(old, new, record))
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
    constructor = module(ROOT / (CORE + "compose.py"), "legacy_training_complete_hia_constructor", inputs)
    parent = inputs.read(ROOT / "reports/legacy_autograd_session_v1/original2483.hepta", PARENT_SOURCE)
    candidate, core = constructor.compose(parent)
    need(candidate == inputs.read(ROOT / "reports/legacy_autograd_session_v1/candidate2487.hepta", CURRENT_SOURCE)
         and core["status"] == "PASS_COMPLETE_LEGACY_SESSION_SOURCE_ONLY"
         and core["profile"] == CURRENT_PROFILE and core["functions"] == 2487
         and core["original_source"] == PARENT_SOURCE and core["source"] == CURRENT_SOURCE
         and core["unchanged_function_count"] == len(core["complete_unchanged_functions"]) == 2480
         and len(core["complete_original_body_aliases"]) == 3
         and core["full_forward"] and core["full_position_inverse"] and core["full_global_inverse"]
         and core["new_version_and_explicit_mixed_routes_excluded"] is True
         and core["original_failure_reclassified"] is False
         and core["numeric_and_current_dispatch_bodies_changed"] is False
         and core["allocator_and_Owner_transaction_bodies_changed"] is False
         and core["native_executed"] is False and core["Torch_executed"] is False,
         "the complete repaired source preserves all original current numerical and explicit-version bodies")
    build = module(HERE / "build_binding.py", "legacy_training_receiving_four_cold_binding", inputs)
    builder = module(ROOT / (CORE + "build.py"), "legacy_training_whole_published_cold_builder", inputs)
    native_reader = module(ROOT / "tests/legacy_autograd_session_backward422_v1/native_binding.py",
                           "legacy_training_whole_published_four_cold_reader", inputs)
    need(build.SOURCE == builder.CURRENT == native_reader.CURRENT == CURRENT_SOURCE
         and build.PARENT_SOURCE == builder.PARENT == native_reader.ORIGINAL_CANONICAL == PARENT_SOURCE
         and build.BINDING == ROOT / "tests/legacy_autograd_session_backward422_v1/native_binding.py"
         and build.BINDING_SHA == identity(inputs.read(build.BINDING))["sha256"]
         and build.NATIVE_IDENTITY_BINDING == "complete-original-and-repaired-two-cold-admission"
         and "NATIVE" not in build.__dict__
         and native_reader.FUNCTIONS == 2487
         and native_reader.PROFILE == builder.PROFILE == CURRENT_PROFILE
         and native_reader.PREFIX == builder.PREFIX == "hialegacysession",
         "complete shared four-cold interfaces and no hard-coded repaired ELF identity")
    for implementation in (builder, native_reader):
        for path, pin in implementation.PINS.items():
            need(identity(inputs.read(ROOT / path, pin)) == pin,
                 "every complete shared native infrastructure dependency is bound")
    cases = module(ROOT / "tests/triangle_owned_training_v1/cases.py",
                   "legacy_training_complete_original48_recipe", inputs)
    recipes = cases.cases()
    need(len(recipes) == 48 and cases.digest(recipes) ==
         "b1bbad1129baa243c100c099fba62b899d04ef014504741af7b9c3172094f543",
         "all original48 complete raw inputs and all original seed/optimizer recipes")
    workflow = workflow_check(inputs)
    inputs.recheck()
    need(len(compiled) == 8 and len(inverses) == 8 and len(preserved) == 52
         and len(infrastructure) == 2 and len(infrastructure_preserved) == 19,
         "complete fixed current sources, whole inverses and every preserved source/code body")
    return json.loads(encoded(dict(
        schema="heptatorch.legacy-session2487.training48.source-admission.v1",
        status="PASS_COMPLETE_LEGACY_SESSION2487_TRAINING48_RECEIVING_SOURCES_ONLY",
        complete_python_sources=compiled, complete_receiving_source_inverses=inverses,
        complete_protected_definitions=preserved,
        complete_original_training_source_admission=original_proof,
        complete_native_infrastructure_inverses=infrastructure,
        complete_native_infrastructure_protected_definitions=infrastructure_preserved,
        complete_legacy_session_source_admission=core,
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
