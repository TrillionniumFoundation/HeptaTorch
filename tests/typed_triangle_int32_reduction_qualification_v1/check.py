#!/usr/bin/env python3
"""Preflight all reduction producers and the independent complete-custody coordinator."""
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
DERIVE_SHA = "509776948d3c9c139c2ad4d8c08b6c68a098a6b4cc6bc010d978e6a8595fa01c"
REDUCTION_EXECUTE_SHA = "b7306ef114ba4f8484c566649e0d2c82b317dd1de45f66202bf74ee6f472a37f"
ORIGINAL_WORKFLOW_SHA = "5f1da438c66fd95784dec3d9d2d62abb1905bc40a8931fcf7a09a4ec4372e205"
WORKFLOW = ROOT / ".github/workflows/hia-typed-triangle-int32-reduction2440.yml"
OWN_PYTHON = {"derive.py","run.py","check.py","verify.py"}


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, pin=None):
    raw = path.read_bytes()
    need(pin is None or identity(raw)["sha256"] == pin,"complete fixed source: "+str(path))
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw,"producer unchanged during import")
    return value


def normalized(value):
    if isinstance(value,dict):
        return {key:normalized(item) for key,item in value.items()
                if key not in ("co_firstlineno","co_linetable")}
    if isinstance(value,(tuple,list)):
        return [normalized(item) for item in value]
    return value


def codes(raw, filename):
    root = compile(raw,str(filename),"exec",dont_inherit=True,optimize=0)
    found = {}
    def visit(code):
        if code.co_name != "<module>":
            found[code.co_qualname.replace(".<locals>","")] = code
        for child in code.co_consts:
            if isinstance(child,types.CodeType):
                visit(child)
    visit(root)
    return found


def steps(text):
    matches = list(re.finditer(r"(?m)^      - name: (.+)\n",text))
    answer = {}
    for index,item in enumerate(matches):
        name = item.group(1)
        need(name not in answer,"unique original workflow step names")
        end = matches[index+1].start() if index+1 < len(matches) else len(text)
        answer[name] = text[item.start():end]
    return answer


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "host Python -I -S -B without optimization")
    need({path.name for path in HERE.glob("*.py")} == OWN_PYTHON,
         "all four complete independent coordinator Python files")
    for name in sorted(OWN_PYTHON):
        raw = (HERE / name).read_bytes()
        ast.parse(raw,filename=str(HERE / name))
        compile(raw,str(HERE / name),"exec",dont_inherit=True,optimize=0)
    constructor = load(HERE / "derive.py","reduction2440_complete_driver_deriver",DERIVE_SHA)
    original,derived,proof = constructor.derive()
    reduction_path = ROOT / "tests/typed_triangle_int32_reduction_v1/execute.py"
    reduction = load(reduction_path,"reduction2440_whole_numerical_population_preflight",REDUCTION_EXECUTE_SHA)
    numerical = reduction.source_check()
    source = load(ROOT / "tests/typed_triangle_int32_reduction_v1/sources.py","reduction2440_code_comparison")
    need(numerical["source_proof"]["complete_python_sources"] == 22
         and numerical["source_proof"]["complete_original_inverse_count"] == 11
         and numerical["negative_controls"] == 12
         and numerical["source_proof"]["complete_receiving_inverse_count"] == 24
         and numerical["receiving_negative_controls"] == 24
         and numerical["current_receiving_functions"] == 2440
         and numerical["I64_receiving_guard_controls"] == 2
         and not numerical["original_I64_main_executed_by_source_preflight"],
         "the complete twenty-two-source reduction numerical preflight")
    left,right = codes(original,ROOT / proof["original_path"]),codes(derived,HERE / "run.py")
    comparable = {}
    for name in proof["unchanged_complete_functions"]:
        a,b = normalized(source.code_record(left[name])),normalized(source.code_record(right[name]))
        need(a == b,"all original nested supervision/private/custody code retained: "+name)
        comparable[name] = identity(json.dumps(a,sort_keys=True,separators=(",",":")).encode())
    current,current_proof = constructor.module(HERE / "run.py")
    previous = load(ROOT / proof["original_path"],"reduction2440_original_coordinator",constructor.ORIGINAL_SHA)
    actual = {}
    for name in proof["unchanged_complete_functions"]:
        if "." in name:
            continue
        a = normalized(source.code_record(getattr(previous,name).__code__))
        b = normalized(source.code_record(getattr(current,name).__code__))
        need(a == b,"actual original top-level coordinator callable preserved: "+name)
        actual[name] = identity(json.dumps(a,sort_keys=True,separators=(",",":")).encode())
    need(current_proof == proof and len(comparable) == 9 and len(actual) == 5,
         "complete declared function and actual callable census")
    budget_code = right["main.reduction_stage"]
    need(budget_code.co_freevars == ("args","stage"),
         "host-budget wrapper uses only the original argument object and stage helper")
    budget_args = types.SimpleNamespace(timeout=5400)
    budget_records = []
    def make_cell(value):
        return (lambda:value).__closure__[0]
    def budget_probe(label,*arguments,**options):
        record = dict(label=label,timeout_seconds=budget_args.timeout,
                      arguments=list(arguments),options=options)
        budget_records.append(record)
        if options.get("raise_failure"):
            raise RuntimeError("expected-source-only-budget-probe-failure")
        return record
    budget_wrapper = types.FunctionType(budget_code,{"need":need},
        closure=(make_cell(budget_args),make_cell(budget_probe)))
    for label,expected_timeout in (("reference-int32-reduction",5400),
                                   ("native-int32-reduction",14400),
                                   ("native-int32-reduction-resources",5400)):
        result = budget_wrapper(label,"whole-command",marker="unchanged")
        need(result["timeout_seconds"] == expected_timeout
             and result["arguments"] == ["whole-command"]
             and result["options"] == dict(marker="unchanged")
             and budget_args.timeout == 5400,
             "host wrapper preserves arguments and restores the original default after success")
    try:
        budget_wrapper("native-int32-reduction",raise_failure=True)
    except RuntimeError as exc:
        need(str(exc) == "expected-source-only-budget-probe-failure"
             and budget_records[-1]["timeout_seconds"] == 14400
             and budget_args.timeout == 5400,
             "host wrapper propagates failure and restores the original default")
    else:
        raise AssertionError("host wrapper swallowed a stage failure")
    budget_args.timeout = 1
    try:
        budget_wrapper("native-int32-reduction")
    except AssertionError:
        need(budget_args.timeout == 1 and len(budget_records) == 4,
             "a changed original default is refused before any stage invocation")
    else:
        raise AssertionError("host wrapper accepted a changed original default")
    budget_args.timeout = 5400
    ledger = json.loads((HERE / "source-edits.json").read_bytes())
    rejected = []
    def reject(label,call):
        try:
            call()
        except (ValueError,AssertionError,KeyError,SyntaxError):
            rejected.append(label)
        else:
            raise AssertionError("changed complete source was admitted: "+label)
    reject("changed-original",lambda:constructor.apply(original+b"\n",ledger))
    reject("truncated-original",lambda:constructor.apply(original[:-1],ledger))
    changed = copy.deepcopy(ledger)
    changed["derived"]["sha256"] = "0"*64
    reject("changed-complete-target",lambda:constructor.apply(original,changed))
    changed = copy.deepcopy(ledger)
    changed["preserved_complete_functions"].remove("main.stage")
    reject("removed-original-stage-preservation",lambda:constructor.apply(original,changed))
    for index in range(len(ledger["edits"])):
        changed = copy.deepcopy(ledger)
        changed["edits"][index]["before"] += "\n# absent whole original context"
        reject("changed-whole-edit-"+str(index),lambda changed=changed:constructor.apply(original,changed))
    need(len(rejected) == 11 and len(set(rejected)) == 11,
         "all eleven complete independent-driver source controls rejected")
    old_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-acquire.yml"
    old_raw,current_raw = old_path.read_bytes(),WORKFLOW.read_bytes()
    need(identity(old_raw)["sha256"] == ORIGINAL_WORKFLOW_SHA,"entire original acquire2440 cold workflow")
    old_steps,current_steps = steps(old_raw.decode()),steps(current_raw.decode())
    preserved_steps = {}
    for name,block in list(old_steps.items())[:7]:
        expected = block.replace("hia-nested-options-int32-public-ad-acquire","hia-typed-triangle-int32-reduction2440")
        need(current_steps[name] == expected,"complete original cold/source workflow step retained: "+name)
        preserved_steps[name] = identity(expected.encode())
    archive_lines = [line for line in old_raw.decode().splitlines()
                     if "tools/current_runtime/nested_options_logical_v1/archive_check.py" in line]
    need(len(archive_lines) == 1 and archive_lines[0].replace(
        "hia-nested-options-int32-public-ad-acquire","hia-typed-triangle-int32-reduction2440") in current_raw.decode(),
        "complete original native archive byte-and-mode readback invocation retained")
    workflow_ledger_path = HERE / "workflow-edits.json"
    workflow_ledger = json.loads(workflow_ledger_path.read_bytes())
    need(workflow_ledger["schema"] == "heptatorch.reduction2440.complete-cold-workflow-inverse.v1"
         and workflow_ledger["original_path"] == str(old_path.relative_to(ROOT))
         and workflow_ledger["derived_path"] == str(WORKFLOW.relative_to(ROOT))
         and workflow_ledger["all1420_original_cold_assertions_preserved"]
         and workflow_ledger["all18_reduction_stages_and2_private_gates_required"]
         and workflow_ledger["host_job_budget_minutes"] == 360
         and workflow_ledger["native_request_timeouts_unchanged"],
         "explicit complete current workflow source and host-budget scope")
    workflow_inverse = source.verify_derivation(old_raw,current_raw,workflow_ledger)
    workflow_rejected = []
    for name,a,b in (("changed-original",old_raw+b"\n",current_raw),
                     ("changed-current",old_raw,current_raw+b"\n")):
        try:
            source.verify_derivation(a,b,workflow_ledger)
        except AssertionError:
            workflow_rejected.append(name)
        else:
            raise AssertionError("changed complete workflow admitted: "+name)
    need(len(workflow_rejected) == 2,"both complete workflow identities enforced")
    original_assertions = len(re.findall(r"(?m)^\s*assert\b", old_raw.decode()))
    need(original_assertions == 1420, "all1420 original complete-source/cold assertions preserved")
    frozen_path = ROOT / "tests/capacity_layout_int32_reduction_qualification_v1/check.py"
    frozen = load(frozen_path, "complete_frozen2413_reduction_coordinator_source",
                  "8cccdf365a56ddf356cde6c1015c56612b12fd38134368468149eba5ef931e41")
    frozen_proof = frozen.check()
    need(frozen_proof["status"] == "PASS_COMPLETE_REDUCTION2413_INDEPENDENT_SOURCE_PREFLIGHT"
         and frozen_proof["own_python_source_count"] == 4
         and frozen_proof["numerical_python_source_count"] == 22
         and frozen_proof["original_cold_workflow_assertions"] == 913
         and frozen_proof["complete_frozen2400_coordinator_source_preflight"]["original_cold_workflow_assertions"] == 472,
         "the whole frozen2413 and2400 coordinators retain every original source/control condition")
    receiver = json.loads((HERE / "receiver-edits.json").read_bytes())
    need(receiver["schema"] == "heptatorch.reduction2440.complete-receiving-coordinator-inverses.v1"
         and receiver["original_ref"] == "8816c3672d62c2e82fb4003282b48fc81e215145"
         and receiver["original_package"] == "tests/capacity_layout_int32_reduction_qualification_v1/"
         and receiver["derived_package"] == "tests/typed_triangle_int32_reduction_qualification_v1/"
         and set(receiver["files"]) == OWN_PYTHON | {"source-edits.json", "README.md"}
         and receiver["all_original18_and2_private_stages_preserved"]
         and receiver["all_original9_supervision_helpers_preserved"]
         and not receiver["numerical_qualification_transferred"],
         "six entire original coordinator files retained with explicit current-image substitutions")
    receiving, receiving_rejected = {}, []
    for name, item in receiver["files"].items():
        need(item["path"] == receiver["original_package"] + name, "complete original coordinator path")
        before, after = (ROOT / item["path"]).read_bytes(), (HERE / name).read_bytes()
        receiving[name] = source.verify_derivation(before, after, item)
        try:
            source.verify_derivation(before, after + b"\n# invalid receiving coordinator\n", item)
        except AssertionError:
            receiving_rejected.append(name)
        else:
            raise AssertionError("changed complete coordinator admitted: " + name)
    need(len(receiving) == len(receiving_rejected) == 6, "all six whole receiving controls")
    paths = {HERE / name for name in (*sorted(OWN_PYTHON),"source-edits.json","README.md","receiver-edits.json")}
    paths |= {ROOT / proof["original_path"],old_path,WORKFLOW,workflow_ledger_path}
    paths |= {Path(path) for path in frozen_proof["sources"]}
    paths |= {Path(path) for path in numerical["source_proof"]["complete_inputs"]}
    sources = {str(path.resolve(strict=True)):identity(path.read_bytes()) for path in sorted(paths)}
    need(constructor.derive() == (original,derived,proof)
         and all(identity(Path(path).read_bytes()) == fact for path,fact in sources.items()),
         "every original/derived coordinator and numerical source remains byte-identical")
    return dict(schema="heptatorch.reduction2440.independent-source-preflight.v1",
        status="PASS_COMPLETE_REDUCTION2440_INDEPENDENT_SOURCE_PREFLIGHT",
        own_python_sources=sorted(OWN_PYTHON),own_python_source_count=4,
        numerical_python_source_count=22,total_new_python_source_count=26,
        driver_source_inverse=proof,complete_original_function_code_checks=comparable,
        actual_top_level_callable_checks=actual,source_controls_rejected=rejected,
        host_budget_wrapper_code=identity(json.dumps(normalized(source.code_record(budget_code)),sort_keys=True,separators=(",",":")).encode()),
        host_budget_control_records=budget_records,host_budget_control_count=5,
        host_budget_controls_executed_native=False,
        numerical_source_preflight=numerical,preserved_complete_cold_workflow_steps=preserved_steps,
        original_native_archive_readback_retained=True,complete_original_workflow_inverse=True,
        original_cold_workflow_assertions=original_assertions,sources=sources,
        complete_frozen2400_coordinator_source_preflight=frozen_proof["complete_frozen2400_coordinator_source_preflight"],
        complete_frozen2413_coordinator_source_preflight=frozen_proof,
        complete_current_workflow_inverse=workflow_inverse,
        complete_workflow_counterexamples=workflow_rejected,
        complete_receiving_coordinator_inverses=receiving,
        complete_receiving_coordinator_inverse_count=6,
        complete_receiving_coordinator_counterexamples=receiving_rejected,
        other_parent_numerical_qualification_transferred=False,
        native_executed=False,actual_Torch_executed=False,full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    result = check()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({key:result[key] for key in
        ("status","own_python_source_count","numerical_python_source_count",
         "total_new_python_source_count","native_executed","actual_Torch_executed")},sort_keys=True))


if __name__ == "__main__":
    main()
