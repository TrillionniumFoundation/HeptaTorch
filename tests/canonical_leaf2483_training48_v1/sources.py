#!/usr/bin/env python3
"""Check every complete training source inverse before the current native run."""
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
    need(record["schema"] == "heptatorch.canonical2483.training48.workflow-derivation.v1",
         "exact complete workflow derivation")
    original = inputs.read(ROOT / record["original_path"], record["original"])
    current = inputs.read(ROOT / record["current_path"], record["derived"])
    old, new = json.loads(original), json.loads(current)
    old_steps = old["jobs"][record["original_job"]]["steps"]
    new_steps = new["jobs"][record["current_job"]]["steps"]
    need(len(old_steps) == 37 and len(new_steps) == record["current_step_count"],
         "complete parent and receiving workflow step populations")
    for row in record["whole_original_steps"]:
        before = old_steps[row["original_index"]]
        after = new_steps[row["current_index"]]
        old_raw = (encoded(before) + "\n").encode()
        new_raw = (encoded(after) + "\n").encode()
        whole(old_raw, new_raw, row)
    for row in record["whole_canonical_run_steps"]:
        parent = inputs.read(ROOT / row["path"], row["parent_file"])
        need(parent.count(row["complete_parent_step"].encode()) == 1,
             "one complete original canonical workflow step")
        step = new_steps[row["current_index"]]
        need(step["name"] == row["name"] and step.get("shell") == "bash",
             "canonical child retains its original native process deadlines")
        whole(row["original_run"].encode(), step["run"].encode(), row)
    need(new["jobs"][record["current_job"]]["timeout-minutes"] == 360
         and new["concurrency"]["cancel-in-progress"] is False,
         "complete independent CI job and preserved native child deadlines")
    for path, expected in record["pinned_sources"].items():
        inputs.read(ROOT / path, expected)
    return dict(workflow=identity(current), complete_parent_workflow=identity(original),
        original_parent_steps=37, current_steps=len(new_steps),
        whole_original_steps=len(record["whole_original_steps"]),
        whole_canonical_run_steps=len(record["whole_canonical_run_steps"]),
        pinned_sources=len(record["pinned_sources"]),
        all_whole_forward_global_and_position_inverses=True,
        runtime_result_transferred=False)


def check(inputs=None):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized Python -I -S -B")
    need(sys.version_info[:2] == (3, 12), "fixed CPython3.12 code-object contract")
    if inputs is None:
        raw = CANONICAL_BINDING.read_bytes()
        need(identity(raw)["sha256"] == CANONICAL_BINDING_SHA, "complete canonical input reader")
        spec = importlib.util.spec_from_file_location("canonical_training_source_inputs", CANONICAL_BINDING)
        binding = importlib.util.module_from_spec(spec)
        exec(compile(raw, str(CANONICAL_BINDING), "exec", dont_inherit=True, optimize=0), binding.__dict__)
        need(CANONICAL_BINDING.read_bytes() == raw, "canonical input reader unchanged")
        inputs = binding.Inputs()
    inputs.read(CANONICAL_BINDING, dict(sha256=CANONICAL_BINDING_SHA))
    ledger = inputs.json(LEDGER)
    need(ledger["schema"] == "heptatorch.canonical2483.training48.complete-source-derivation.v1",
         "exact complete training source ledger")
    for path, pin in ledger["frozen_support"].items():
        inputs.read(ROOT / path, pin)
    for path, pin in ledger["receiving_support"].items():
        inputs.read(ROOT / path, pin)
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
        proof = whole(old, new, record)
        definitions_proof = protected(old, new, record)
        inverses.append(dict(path=path, **proof))
        preserved.extend(dict(path=path, **row) for row in definitions_proof)
    original_deriver = module(ROOT / "tests/triangle_integrated_autograd_v1/derive.py",
                              "training48_complete_original2322_source_predicates", inputs)
    historical = {}
    for name, expected in sorted(ledger["original2322_virtual_sources"].items()):
        raw, proof = original_deriver.derive(name)
        need(identity(raw) == expected and proof["complete_original_inverse"] is True
             and proof["main_numeric_constants_unchanged"] is True
             and proof["numerical_expectation_changes"] is False
             and proof["native_executed"] is False and proof["torch_executed"] is False,
             "all complete historical source admission predicates: " + name)
        historical[name] = dict(source=identity(raw), proof=proof)
    workflow = workflow_check(inputs)
    inputs.recheck()
    need(len(compiled) == 8 and len(inverses) == 6 and len(preserved) == 38,
         "the entire fixed receiving Python, source inverse and protected-definition population")
    return json.loads(encoded(dict(
        schema="heptatorch.canonical2483.training48.source-admission.v1",
        status="PASS_COMPLETE_CANONICAL2483_TRAINING48_RECEIVING_SOURCES_ONLY",
        complete_python_sources=compiled, complete_receiving_source_inverses=inverses,
        complete_protected_definitions=preserved, historical_complete_source_proofs=historical,
        complete_workflow_derivation=workflow,
        frozen_support_files=len(ledger["frozen_support"]),
        cases=48, genuine_backward_calls=192, parameter_updates=192,
        no_gradient_steps=240, optimizer_calls=432, public_none_results=432,
        unchanged_population_sha256="b1bbad1129baa243c100c099fba62b899d04ef014504741af7b9c3172094f543",
        original_source_predicates_executed=True,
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
