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
DERIVE_SHA = "814a5d9fc9941aa2cc86d9529db9c18f5b59a0ff5baef846c2b4ce8b56abd82d"
REDUCTION_EXECUTE_SHA = "3b0ff68b96ec1a32789abadd8b778ddbd30c9041b0254437ff18674de23c55df"
ORIGINAL_WORKFLOW_SHA = "a2cecb7e0fd67f41222e4f25b9148120c8f535286849f5606f8b7e92cf7ed664"
WORKFLOW = ROOT / ".github/workflows/hia-capacity-layout-int32-reduction2413.yml"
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
    constructor = load(HERE / "derive.py","reduction2413_complete_driver_deriver",DERIVE_SHA)
    original,derived,proof = constructor.derive()
    reduction_path = ROOT / "tests/capacity_layout_int32_reduction_v1/execute.py"
    reduction = load(reduction_path,"reduction2413_whole_numerical_population_preflight",REDUCTION_EXECUTE_SHA)
    numerical = reduction.source_check()
    source = load(ROOT / "tests/capacity_layout_int32_reduction_v1/sources.py","reduction2413_code_comparison")
    need(numerical["source_proof"]["complete_python_sources"] == 22
         and numerical["source_proof"]["complete_original_inverse_count"] == 11
         and numerical["negative_controls"] == 12
         and numerical["source_proof"]["complete_receiving_inverse_count"] == 24
         and numerical["receiving_negative_controls"] == 24,
         "the complete twenty-two-source reduction numerical preflight")
    left,right = codes(original,ROOT / proof["original_path"]),codes(derived,HERE / "run.py")
    comparable = {}
    for name in proof["unchanged_complete_functions"]:
        a,b = normalized(source.code_record(left[name])),normalized(source.code_record(right[name]))
        need(a == b,"all original nested supervision/private/custody code retained: "+name)
        comparable[name] = identity(json.dumps(a,sort_keys=True,separators=(",",":")).encode())
    current,current_proof = constructor.module(HERE / "run.py")
    previous = load(ROOT / proof["original_path"],"reduction2413_original_coordinator",constructor.ORIGINAL_SHA)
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
    old_path = ROOT / ".github/workflows/hia-nested-options-int32-public-ad-capacity-layout.yml"
    old_raw,current_raw = old_path.read_bytes(),WORKFLOW.read_bytes()
    need(identity(old_raw)["sha256"] == ORIGINAL_WORKFLOW_SHA,"entire original2413 cold workflow")
    old_steps,current_steps = steps(old_raw.decode()),steps(current_raw.decode())
    preserved_steps = {}
    for name,block in list(old_steps.items())[:6]:
        expected = block.replace("hia-nested-options-int32-public-ad-capacity-layout","hia-capacity-layout-int32-reduction2413")
        need(current_steps[name] == expected,"complete original cold/source workflow step retained: "+name)
        preserved_steps[name] = identity(expected.encode())
    archive_lines = [line for line in old_raw.decode().splitlines()
                     if "tools/current_runtime/nested_options_logical_v1/archive_check.py" in line]
    need(len(archive_lines) == 1 and archive_lines[0].replace(
        "hia-nested-options-int32-public-ad-capacity-layout","hia-capacity-layout-int32-reduction2413") in current_raw.decode(),
        "complete original native archive byte-and-mode readback invocation retained")
    recovered = current_raw.decode()
    for name in ["Parse all complete reduction numerical and independent coordinator sources","Install the pinned reference and copy a complete private interpreter","Execute all complete original I64 and Int32 reduction populations with all private custody","Recheck complete dependencies processes raw Owner evidence and both cold builds"]:
        block = current_steps[name]
        need(recovered.count(block) == 1, "one complete added numerical/custody workflow step")
        recovered = recovered.replace(block, "", 1)
    for item in reversed([
    {
        "before": "hia-nested-options-int32-public-ad-capacity-layout",
        "after": "hia-capacity-layout-int32-reduction2413",
        "count": 53
    },
    {
        "before": "name: Complete2413 capacity and private Int32 binary empty layout over both original full parents",
        "after": "name: Complete original Int64 and Int32 reductions on capacity and private-layout2413",
        "count": 1
    },
    {
        "before": "  cold-build-and-complete-source-inverses:",
        "after": "  complete-reductions-and-custody:",
        "count": 1
    },
    {
        "before": "  workflow_dispatch: {}",
        "after": "      - tests/capacity_layout_int32_reduction_v1/**\n      - tests/capacity_layout_int32_reduction_qualification_v1/**\n      - tests/rankn_int32_reduction_v1/**\n      - tests/nested_int32_reduction_qualification_v1/**\n      - tests/rankn_i64_reduce/**\n      - tests/rankn_i64_dim_reduce/**\n      - tests/rankn_i64_multi_reduce/**\n      - tests/rankn_int32_logical_v1/observer.py\n      - .github/workflows/hia-int32-reduction2400.yml\n      - .github/workflows/hia-nested-options-int32-public-ad-capacity-layout.yml\n  workflow_dispatch: {}",
        "count": 1
    },
    {
        "before": "for part in application toolchain linker32 linker16 evidence; do",
        "after": "for part in application toolchain linker32 linker16 installed-reference private-reference evidence; do",
        "count": 1
    },
    {
        "before": "          printf 'Scope requires every prior step: the complete original790-assertion capacity2409 workflow and all original receiving source, allocator, Owner10/19, training/AD/true225/Int32 ancestors; the complete original2379 and2378 preflights, their whole workflow and source inverses, all12 empty and12 private-layout controls plus original7 binary and7 unary controls; both entire receiving2409 and donor2379 source/admission reconstructions over identical fixed2375; exactly four full donor private helpers and one tensor layout callee, with all2408 other receiving native bodies unchanged; all dependency bodies and complete call/ABI/SSA audits; the full original capacity planner and20MiB requirement; complete original builder and artifact reader inverses, two fresh whole native builds and native/archive byte readback. No tensor or Torch execution occurs here. Every original capacity2409 population, full binary I64/Int32 populations, actual B/C empty boundary evidence, all allocation/rollback/recovery/resource controls and each full physical Owner replay must run on this exact2413 image. Earlier2379,2409 or2366 evidence and earlier partial successes do not qualify this image. Full PyTorch remains unqualified.\\n' >> \"$GITHUB_STEP_SUMMARY\"",
        "after": "          printf 'Complete current2413 reduction scope: all913 original capacity/private-layout source and cold assertions, complete2413 ancestry including original2400 reductions, two independent builds; all original I64 populations1263/5052,1334/108368,489/47694 and Int32 3086 inputs/325275 calls/2060 invalid axes/39 unsupported overloads; all676 native children, full Owner/raw replay, original56MiB resources with18 I64 and56 Int32 allocation failures and all recoveries; both complete private-reference gates, original process/cold custody, complete changed-source controls and final source/native recheck. No previous2400 or2413 result transfers qualification. Other operation populations and full PyTorch remain separately unqualified. Previous failures retain their original verdicts.\\n' >> \"$GITHUB_STEP_SUMMARY\"",
        "count": 1
    },
    {
        "before": "Complete2413 capacity and private binary layout source/cold evidence: artifact %s, SHA-256 %s.",
        "after": "Complete2413 reduction cold/private/numerical evidence: artifact %s, SHA-256 %s.",
        "count": 1
    }
]):
        before, after, count = item["before"], item["after"], item["count"]
        need(recovered.count(after) == count, "exact complete workflow inverse context")
        recovered = recovered.replace(after, before)
    need(recovered.encode() == old_raw, "whole original2413 cold workflow restored byte for byte")
    original_assertions = len(re.findall(r"(?m)^\s*assert\b", old_raw.decode()))
    need(original_assertions == 913, "all913 original complete-source/cold assertions preserved")
    frozen_path = ROOT / "tests/nested_int32_reduction_qualification_v1/check.py"
    frozen = load(frozen_path, "complete_frozen2400_reduction_coordinator_source",
                  "33a3ca2aa96526c81ed8a50aedc4ab75dca91f80efddf17a0f1fa5e6ff4f5fc0")
    frozen_proof = frozen.check()
    need(frozen_proof["status"] == "PASS_COMPLETE_REDUCTION2400_INDEPENDENT_SOURCE_PREFLIGHT"
         and frozen_proof["own_python_source_count"] == 4
         and frozen_proof["numerical_python_source_count"] == 22
         and frozen_proof["original_cold_workflow_assertions"] == 472,
         "the whole frozen2400 coordinator retains every original source/control condition")
    receiver = json.loads((HERE / "receiver-edits.json").read_bytes())
    need(receiver["schema"] == "heptatorch.reduction2413.complete-receiving-coordinator-inverses.v1"
         and receiver["original_ref"] == "a58b62352d88aa43ae66496a9782ca95fac8b203"
         and receiver["original_package"] == "tests/nested_int32_reduction_qualification_v1/"
         and receiver["derived_package"] == "tests/capacity_layout_int32_reduction_qualification_v1/"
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
    paths |= {ROOT / proof["original_path"],old_path,WORKFLOW}
    paths |= {Path(path) for path in frozen_proof["sources"]}
    paths |= {Path(path) for path in numerical["source_proof"]["complete_inputs"]}
    sources = {str(path.resolve(strict=True)):identity(path.read_bytes()) for path in sorted(paths)}
    need(constructor.derive() == (original,derived,proof)
         and all(identity(Path(path).read_bytes()) == fact for path,fact in sources.items()),
         "every original/derived coordinator and numerical source remains byte-identical")
    return dict(schema="heptatorch.reduction2413.independent-source-preflight.v1",
        status="PASS_COMPLETE_REDUCTION2413_INDEPENDENT_SOURCE_PREFLIGHT",
        own_python_sources=sorted(OWN_PYTHON),own_python_source_count=4,
        numerical_python_source_count=22,total_new_python_source_count=26,
        driver_source_inverse=proof,complete_original_function_code_checks=comparable,
        actual_top_level_callable_checks=actual,source_controls_rejected=rejected,
        numerical_source_preflight=numerical,preserved_complete_cold_workflow_steps=preserved_steps,
        original_native_archive_readback_retained=True,complete_original_workflow_inverse=True,
        original_cold_workflow_assertions=original_assertions,sources=sources,
        complete_frozen2400_coordinator_source_preflight=frozen_proof,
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
