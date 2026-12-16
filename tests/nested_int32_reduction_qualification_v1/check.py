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
DERIVE_SHA = "e7fd775de57ef1ce675c7ea257f0235c80af9e4044d9506fed22701f2cb345e2"
REDUCTION_EXECUTE_SHA = "6f551b5b290e5d6dc7ca19239307981ce8d90409439ec636939a266dc4b9ccaf"
ORIGINAL_WORKFLOW_SHA = "a5fe52549e0bbe44668e61f213fb7c9422380cc4897203ef2c4bf26420a12989"
WORKFLOW = ROOT / ".github/workflows/hia-int32-reduction2400.yml"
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
    constructor = load(HERE / "derive.py","reduction2400_complete_driver_deriver",DERIVE_SHA)
    original,derived,proof = constructor.derive()
    reduction_path = ROOT / "tests/rankn_int32_reduction_v1/execute.py"
    reduction = load(reduction_path,"reduction2400_whole_numerical_population_preflight",REDUCTION_EXECUTE_SHA)
    numerical = reduction.source_check()
    source = load(ROOT / "tests/rankn_int32_reduction_v1/sources.py","reduction2400_code_comparison")
    need(numerical["source_proof"]["complete_python_sources"] == 22
         and numerical["source_proof"]["complete_original_inverse_count"] == 11
         and numerical["negative_controls"] == 12,
         "the complete twenty-two-source reduction numerical preflight")
    left,right = codes(original,ROOT / proof["original_path"]),codes(derived,HERE / "run.py")
    comparable = {}
    for name in proof["unchanged_complete_functions"]:
        a,b = normalized(source.code_record(left[name])),normalized(source.code_record(right[name]))
        need(a == b,"all original nested supervision/private/custody code retained: "+name)
        comparable[name] = identity(json.dumps(a,sort_keys=True,separators=(",",":")).encode())
    current,current_proof = constructor.module(HERE / "run.py")
    previous = load(ROOT / proof["original_path"],"reduction2400_original_coordinator",constructor.ORIGINAL_SHA)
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
    old_path = ROOT / ".github/workflows/hia-nested-options-int32-triangle-reduction.yml"
    old_raw,current_raw = old_path.read_bytes(),WORKFLOW.read_bytes()
    need(identity(old_raw)["sha256"] == ORIGINAL_WORKFLOW_SHA,"entire original2400 cold workflow")
    old_steps,current_steps = steps(old_raw.decode()),steps(current_raw.decode())
    preserved_steps = {}
    for name,block in list(old_steps.items())[:6]:
        expected = block.replace("hia-nested-options-int32-triangle-reduction","hia-int32-reduction2400")
        need(current_steps[name] == expected,"complete original cold/source workflow step retained: "+name)
        preserved_steps[name] = identity(expected.encode())
    archive_lines = [line for line in old_raw.decode().splitlines()
                     if "tools/current_runtime/nested_options_logical_v1/archive_check.py" in line]
    need(len(archive_lines) == 1 and archive_lines[0].replace(
        "hia-nested-options-int32-triangle-reduction","hia-int32-reduction2400") in current_raw.decode(),
        "complete original native archive byte-and-mode readback invocation retained")
    recovered = current_raw.decode()
    for name in ["Parse all complete reduction numerical and independent coordinator sources","Install the pinned reference and copy a complete private interpreter","Execute all complete original I64 and Int32 reduction populations with all private custody","Recheck complete dependencies processes raw Owner evidence and both cold builds"]:
        block = current_steps[name]
        need(recovered.count(block) == 1, "one complete added numerical/custody workflow step")
        recovered = recovered.replace(block, "", 1)
    recovered = recovered.replace("hia-int32-reduction2400", "hia-nested-options-int32-triangle-reduction")
    for before, after in [["name: Complete native Int32 reduction, tril/triu, binary and original triangular AD source and cold-build candidate","name: Complete original I64 and Int32 reductions with actual Torch Owner replay resource and private custody"],["  cold-build-and-complete-source-inverses:","  complete-reductions-and-custody:"],["  workflow_dispatch: {}","      - tests/rankn_int32_reduction_v1/**\n      - tests/nested_int32_reduction_qualification_v1/**\n      - tests/rankn_i64_reduce/**\n      - tests/rankn_i64_dim_reduce/**\n      - tests/rankn_i64_multi_reduce/**\n      - tests/rankn_int32_logical_v1/observer.py\n  workflow_dispatch: {}"],["for part in application toolchain linker32 linker16 evidence; do","for part in application toolchain linker32 linker16 installed-reference private-reference evidence; do"],["          printf 'Scope requires every prior step: complete2388 triangle and independent2396 reduction siblings over exact2384; whole2388/2396/2384 inverses and every prior2375/2380/common2371 ancestor; all prior source controls and12 reduction controls; complete old I64 implementations, defaults, signed32 extension and explicit32 wrapping; full parent60016 collision scans; unchanged raw storage, geometry, ownership and all inherited operation bodies; complete original builders and artifact readers; two independent2400 cold builds and full native/archive readback. No tensor or Torch execution occurs here. All original I64 reduction populations1263/5052,1334/108368,489/47694 and full new Int32 dtype/geometry matrices, complete raw replays and original56MiB resource gates, old4944/resource12, new Int32 triangle population, binary5118, AD906, parent86 and training regressions remain required on this image. Prior observed failures remain failures until their unchanged or explicitly justified full successor gates pass. Full PyTorch remains unqualified.\\n' >> \"$GITHUB_STEP_SUMMARY\"","          printf 'Numerical scope: all complete original I64 reduction populations1263/5052,1334/108368,489/47694 plus Int32 3086 inputs/325275 regular calls/2060 invalid axes/39 actual unsupported overloads on one fresh complete2400 image. All original 56MiB resource predicates, full Owner and raw replay, 676 actual native children, complete private oracle before/after, all original source/cold assertions and both native archive bytes/modes must pass. This is a finite reduction qualification; other triangle, binary, AD, training and parent86 populations still require execution on this image. Previous failures remain recorded. Full PyTorch remains unqualified.\\n' >> \"$GITHUB_STEP_SUMMARY\""],["          printf 'Combined binary and triangular AD source and cold-build evidence: artifact %s, SHA-256 %s.\\n' \"$artifact_id\" \"$artifact_digest\" >> \"$GITHUB_STEP_SUMMARY\"","          printf 'Complete2400 reduction source cold private and numerical evidence: artifact %s, SHA-256 %s.\\n' \"$artifact_id\" \"$artifact_digest\" >> \"$GITHUB_STEP_SUMMARY\""]]:
        need(recovered.count(after) == 1, "exact complete workflow inverse context")
        recovered = recovered.replace(after, before, 1)
    need(recovered.encode() == old_raw, "whole original 2400 cold workflow restored byte for byte")
    original_assertions = len(re.findall(r"(?m)^\s*assert\b", old_raw.decode()))
    need(original_assertions == 472, "all 472 original complete-source/cold assertions preserved")
    paths = {HERE / name for name in (*sorted(OWN_PYTHON),"source-edits.json","README.md")}
    paths |= {ROOT / proof["original_path"],old_path,WORKFLOW}
    paths |= {Path(path) for path in numerical["source_proof"]["complete_inputs"]}
    sources = {str(path.resolve(strict=True)):identity(path.read_bytes()) for path in sorted(paths)}
    need(constructor.derive() == (original,derived,proof)
         and all(identity(Path(path).read_bytes()) == fact for path,fact in sources.items()),
         "every original/derived coordinator and numerical source remains byte-identical")
    return dict(schema="heptatorch.reduction2400.independent-source-preflight.v1",
        status="PASS_COMPLETE_REDUCTION2400_INDEPENDENT_SOURCE_PREFLIGHT",
        own_python_sources=sorted(OWN_PYTHON),own_python_source_count=4,
        numerical_python_source_count=22,total_new_python_source_count=26,
        driver_source_inverse=proof,complete_original_function_code_checks=comparable,
        actual_top_level_callable_checks=actual,source_controls_rejected=rejected,
        numerical_source_preflight=numerical,preserved_complete_cold_workflow_steps=preserved_steps,
        original_native_archive_readback_retained=True,complete_original_workflow_inverse=True,
        original_cold_workflow_assertions=original_assertions,sources=sources,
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
