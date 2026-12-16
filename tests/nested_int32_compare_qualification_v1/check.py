#!/usr/bin/env python3
"""Check all comparison sources and the whole original process/private/cold coordinator."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DERIVE_SHA = "d28c7cf797001e565f0132a743caf649232e67daeff95cf8d8abcc6cb9257315"
EXECUTE_SHA = "a7fbaa4abde1482c9bf22c663a5ad546bccdd62ff74b509c3dd2ba7109d1dcab"
OLD_WORKFLOW = ROOT / ".github/workflows/hia-nested-options-int32-compare.yml"
OLD_WORKFLOW_SHA = "5fe3d23b7034f3d5ff1bd91608902d3eaf1eff316323ac60f6664f48c96d3bad"
WORKFLOW = ROOT / ".github/workflows/hia-int32-compare2444.yml"
PRIVATE_WORKFLOW = ROOT / ".github/workflows/hia-int32-unary2371.yml"
PRIVATE_WORKFLOW_SHA = "4bca55d1c9e3b8297c647cc306f726685accddc00a419afc37516a46142ceb16"
OWN_PYTHON = {"derive.py", "run.py", "check.py", "verify.py"}


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def load(path, name, pin=None):
    raw = path.read_bytes()
    need(pin is None or identity(raw)["sha256"] == pin, "complete fixed source: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw, "whole source unchanged during import")
    return value


def steps(text):
    matches = list(re.finditer(r"(?m)^      - name: (.+)\n", text))
    result = {}
    for index, item in enumerate(matches):
        name = item.group(1)
        need(name not in result, "unique complete workflow step names")
        end = matches[index+1].start() if index+1 < len(matches) else len(text)
        result[name] = text[item.start():end]
    return result


def workflow_inverse(source):
    ledger_path = HERE / "workflow-edits.json"
    ledger = json.loads(ledger_path.read_bytes())
    before, after = OLD_WORKFLOW.read_bytes(), WORKFLOW.read_bytes()
    need(ledger["schema"] == "heptatorch.compare2444.complete-workflow-inverse.v1"
         and ledger["original_path"] == OLD_WORKFLOW.relative_to(ROOT).as_posix()
         and ledger["current_path"] == WORKFLOW.relative_to(ROOT).as_posix()
         and identity(before) == ledger["original"]
         and identity(before)["sha256"] == OLD_WORKFLOW_SHA
         and identity(after) == ledger["current"]
         and source.transform(before, ledger["edits"]) == after,
         "all and only explicit workflow changes restore the entire227820-byte cold parent")
    old_steps, current_steps = steps(before.decode()), steps(after.decode())
    retained = {}
    for name, block in list(old_steps.items())[:8]:
        need(current_steps[name] == block, "entire original cold/source step unchanged: " + name)
        retained[name] = identity(block.encode())
    private = ledger["complete_private_install_step_from_original_unary2371"]
    private_raw = PRIVATE_WORKFLOW.read_bytes()
    private_name = "Install the pinned reference and copy a complete private interpreter"
    old_private = steps(private_raw.decode())[private_name].encode()
    new_private = current_steps[private_name].encode()
    need(private["original_path"] == PRIVATE_WORKFLOW.relative_to(ROOT).as_posix()
         and identity(private_raw) == private["original"]
         and identity(private_raw)["sha256"] == PRIVATE_WORKFLOW_SHA
         and identity(old_private) == private["step_original"]
         and identity(new_private) == private["step_current"]
         and source.transform(old_private, private["edits"]) == new_private,
         "the complete previously executed private-install step changes only its temporary root")
    archive_lines = [line for line in before.decode().splitlines()
                     if "tools/current_runtime/nested_options_logical_v1/archive_check.py" in line]
    need(len(archive_lines) == 1 and archive_lines[0] in after.decode(),
         "complete original native member bytes and executable modes readback preserved")
    need(after.count(b"assert ") >= before.count(b"assert ") == 1575,
         "all1575 original source/cold assertions remain")
    need(set(old_steps) - set(current_steps) <=
         {"Upload the complete source and cold-build artifact"},
         "every other original named source/cold/archive/artifact stage remains")
    return dict(original=identity(before), current=identity(after), ledger=identity(ledger_path.read_bytes()),
        complete_original_workflow_inverse=True, complete_original_cold_steps=retained,
        original_assertions=1575, actual_assertions=after.count(b"assert "),
        complete_original_native_archive_readback_retained=True,
        complete_original_private_install_step_inverse=private)


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "host Python -I -S -B without optimization")
    need({path.name for path in HERE.glob("*.py")} == OWN_PYTHON,
         "all four complete qualification Python files")
    for name in sorted(OWN_PYTHON):
        raw = (HERE / name).read_bytes()
        ast.parse(raw, filename=str(HERE / name))
        compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
    constructor = load(HERE / "derive.py", "compare2444_complete_driver_deriver", DERIVE_SHA)
    original, derived, proof = constructor.derive()
    comparison_path = ROOT / "tests/rankn_int32_compare_v1/execute.py"
    comparison = load(comparison_path, "compare2444_complete_population_source", EXECUTE_SHA)
    numerical = comparison.source_check()
    source = load(ROOT / "tests/rankn_int32_compare_v1/sources.py", "comparison_complete_source_tools")
    need(numerical["complete_live_module_count"] == 26
         and numerical["complete_source_proof"]["complete_original_inverse_count"] == 24
         and numerical["source_entry_population_control_count"] == 7,
         "all26 numerical sources,24 complete inverses and seven entry/population controls")
    current, current_proof = constructor.module(HERE / "run.py")
    need(current_proof == proof, "the actual whole coordinator equals its admitted derivation")
    predicates = load(source.PREDICATES, "comparison_complete_typed_CodeTypes", source.PREDICATES_SHA)
    filename = str(ROOT / proof["original_path"]) + ":independent-comparison2444"
    compiled = compile(derived, filename, "exec", dont_inherit=True, optimize=0)
    expected = {value.co_name:value for value in compiled.co_consts if isinstance(value, types.CodeType)}
    actual = {}
    for name in ("need", "load", "dump", "file_identity", "private_census", "main"):
        function = getattr(current, name)
        need(predicates.code_value(function.__code__) == predicates.code_value(expected[name]),
             "all19 fields and typed constants of the entire actual coordinator callable: " + name)
        actual[name] = predicates.code_identity(function.__code__)
    need(len(proof["unchanged_complete_functions"]) == 9 and len(actual) == 6,
         "nine whole original custody functions and all six actual top-level callables")
    ledger = json.loads((HERE / "source-edits.json").read_bytes())
    rejected = []
    def reject(label, action):
        try:
            action()
        except (AssertionError, ValueError, KeyError, SyntaxError):
            rejected.append(label)
        else:
            raise AssertionError("admitted altered complete coordinator: " + label)
    reject("changed-original", lambda:constructor.apply(original+b"\n", ledger))
    reject("truncated-original", lambda:constructor.apply(original[:-1], ledger))
    changed = copy.deepcopy(ledger)
    changed["derived"]["sha256"] = "0"*64
    reject("changed-complete-target", lambda:constructor.apply(original, changed))
    changed = copy.deepcopy(ledger)
    changed["preserved_complete_functions"].remove("main.stage")
    reject("removed-original-stage-preservation", lambda:constructor.apply(original, changed))
    for index in range(len(ledger["edits"])):
        changed = copy.deepcopy(ledger)
        changed["edits"][index]["before"] += "\n# absent complete original context"
        reject("changed-whole-edit-"+str(index),
               lambda changed=changed:constructor.apply(original, changed))
    need(len(rejected) == 11, "all eleven original complete-driver corruption controls")
    run_raw = (HERE / "run.py").read_bytes()
    launch = ast.parse(run_raw)
    guards = [node for node in launch.body if isinstance(node, ast.Assert)]
    need(len(guards) == 2, "complete actual launcher identity and stable-read guards")
    guard = compile(ast.fix_missing_locations(ast.Module(body=[guards[0]], type_ignores=[])),
                    "<actual-comparison-launcher-identity-guard>", "exec", dont_inherit=True, optimize=0)
    derive_raw = (HERE / "derive.py").read_bytes()
    exec(guard, {"hashlib":hashlib, "raw":derive_raw})
    reject("actual-launcher-changed-derive", lambda:exec(guard, {"hashlib":hashlib, "raw":derive_raw+b"\n"}))
    reject("actual-launcher-truncated-derive", lambda:exec(guard, {"hashlib":hashlib, "raw":derive_raw[:-1]}))
    need(len(rejected) == len(set(rejected)) == 13, "all eleven old and two actual-launcher controls")
    workflow = workflow_inverse(source)
    paths = {HERE / name for name in (*sorted(OWN_PYTHON), "source-edits.json", "workflow-edits.json", "README.md")}
    paths |= {ROOT / proof["original_path"], OLD_WORKFLOW, PRIVATE_WORKFLOW, WORKFLOW, comparison_path}
    paths |= {Path(path) for path in numerical["complete_source_proof"]["complete_inputs"]}
    paths |= {Path(path) for path in numerical["complete_native_source_inputs"]}
    for relative, pin in current.PINNED.items():
        path = ROOT / relative
        need(identity(path.read_bytes())["sha256"] == pin,
             "every untouched original whole-driver fixed dependency")
        paths.add(path)
    sources = {str(path.resolve(strict=True)):identity(path.read_bytes()) for path in sorted(paths)}
    need(constructor.derive() == (original, derived, proof)
         and all(identity(Path(path).read_bytes()) == fact for path, fact in sources.items()),
         "all complete source bytes unchanged through whole-source and live-code checks")
    return dict(schema="heptatorch.compare2444.independent-source-preflight.v1",
        status="PASS_COMPLETE_COMPARISON2444_INDEPENDENT_SOURCE_PREFLIGHT",
        own_python_sources=sorted(OWN_PYTHON), own_python_source_count=4,
        numerical_python_source_count=26, total_new_python_source_count=30,
        driver_source_inverse=proof, actual_whole_callable_checks=actual,
        entire_original_functions=proof["unchanged_complete_functions"],
        source_controls_rejected=rejected, source_control_count=13,
        original_driver_source_control_count=11, actual_launcher_negative_controls=2,
        numerical_source_preflight=numerical, complete_workflow_inverse=workflow,
        complete_current_launcher_positive_checked=True,
        sources=sources, other_parent_numerical_qualification_transferred=False,
        native_executed=False, actual_Torch_executed=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+"\n")
    print(json.dumps({key:result[key] for key in (
        "status", "own_python_source_count", "numerical_python_source_count",
        "total_new_python_source_count", "source_control_count", "native_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
