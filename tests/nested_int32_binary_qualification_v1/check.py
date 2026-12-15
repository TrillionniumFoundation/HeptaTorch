#!/usr/bin/env python3
"""Preflight all binary producers and the independent complete-custody coordinator."""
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
DERIVE_SHA = "346d6022035fc52b228972dc9f5081d8f278916afa37a3fcbf54e2b762e2788d"
BINARY_EXECUTE_SHA = "a44e201271e89ae9c384ec6275d4b825d8049917610bad6267cde43183dc35c5"
ORIGINAL_WORKFLOW_SHA = "617e1ac2cfdefc8d018e18b4ce261329753df499bce7208029a81aed23fb9d7c"
WORKFLOW = ROOT / ".github/workflows/hia-int32-binary2375.yml"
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
    constructor = load(HERE / "derive.py","binary2375_complete_driver_deriver",DERIVE_SHA)
    original,derived,proof = constructor.derive()
    binary_path = ROOT / "tests/rankn_int32_binary_v1/execute.py"
    binary = load(binary_path,"binary2375_whole_numerical_population_preflight",BINARY_EXECUTE_SHA)
    numerical = binary.source_check()
    source = load(ROOT / "tests/rankn_int32_binary_v1/sources.py","binary2375_code_comparison")
    need(numerical["Python_sources"] == 20
         and numerical["complete_source_proof"]["complete_original_inverse_count"] == 15
         and len(numerical["source_controls_rejected"]) == 32,
         "the complete twenty-source binary numerical preflight")
    left,right = codes(original,ROOT / proof["original_path"]),codes(derived,HERE / "run.py")
    comparable = {}
    for name in proof["unchanged_complete_functions"]:
        a,b = normalized(source.code_record(left[name])),normalized(source.code_record(right[name]))
        need(a == b,"all original nested supervision/private/custody code retained: "+name)
        comparable[name] = identity(json.dumps(a,sort_keys=True,separators=(",",":")).encode())
    current,current_proof = constructor.module(HERE / "run.py")
    previous = load(ROOT / proof["original_path"],"binary2375_original_coordinator",constructor.ORIGINAL_SHA)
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
    old_path = ROOT / ".github/workflows/hia-nested-options-int32-binary.yml"
    old_raw,current_raw = old_path.read_bytes(),WORKFLOW.read_bytes()
    need(identity(old_raw)["sha256"] == ORIGINAL_WORKFLOW_SHA,"entire original2375 cold workflow")
    old_steps,current_steps = steps(old_raw.decode()),steps(current_raw.decode())
    preserved_steps = {}
    for name,block in list(old_steps.items())[:6]:
        expected = block.replace("hia-nested-options-int32-binary","hia-int32-binary2375")
        need(current_steps[name] == expected,"complete original cold/source workflow step retained: "+name)
        preserved_steps[name] = identity(expected.encode())
    archive_lines = [line for line in old_raw.decode().splitlines()
                     if "tools/current_runtime/nested_options_logical_v1/archive_check.py" in line]
    need(len(archive_lines) == 1 and archive_lines[0].replace(
        "hia-nested-options-int32-binary","hia-int32-binary2375") in current_raw.decode(),
        "complete original native archive byte-and-mode readback invocation retained")
    paths = {HERE / name for name in (*sorted(OWN_PYTHON),"source-edits.json","README.md")}
    paths |= {ROOT / proof["original_path"],old_path,WORKFLOW}
    paths |= {Path(path) for path in numerical["complete_source_proof"]["complete_inputs"]}
    sources = {str(path.resolve(strict=True)):identity(path.read_bytes()) for path in sorted(paths)}
    need(constructor.derive() == (original,derived,proof)
         and all(identity(Path(path).read_bytes()) == fact for path,fact in sources.items()),
         "every original/derived coordinator and numerical source remains byte-identical")
    return dict(schema="heptatorch.binary2375.independent-source-preflight.v1",
        status="PASS_COMPLETE_BINARY2375_INDEPENDENT_SOURCE_PREFLIGHT",
        own_python_sources=sorted(OWN_PYTHON),own_python_source_count=4,
        numerical_python_source_count=20,total_new_python_source_count=24,
        driver_source_inverse=proof,complete_original_function_code_checks=comparable,
        actual_top_level_callable_checks=actual,source_controls_rejected=rejected,
        numerical_source_preflight=numerical,preserved_complete_cold_workflow_steps=preserved_steps,
        original_native_archive_readback_retained=True,sources=sources,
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
