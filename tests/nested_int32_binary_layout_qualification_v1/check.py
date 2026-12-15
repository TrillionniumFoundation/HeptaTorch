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
DERIVE_SHA = "8fcedd3e565cf7858b6573193785b453aa05d3de2d78ad0d16ce3e2ae3a6acb3"
BINARY_EXECUTE_SHA = "58d1d6c5e1d8f22342a121d43584aee79fc194a1f47a943790dab64681ae53f3"
ORIGINAL_WORKFLOW_SHA = "fd930fa42078eb96d94ce3de8bc707c8c4939da42b6afecd8ec40e4d36618dcd"
WORKFLOW = ROOT / ".github/workflows/hia-int32-binary2378.yml"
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
    constructor = load(HERE / "derive.py","binary2378_complete_driver_deriver",DERIVE_SHA)
    original,derived,proof = constructor.derive()
    binary_path = ROOT / "tests/rankn_int32_binary_layout_v1/execute.py"
    binary = load(binary_path,"binary2378_whole_numerical_population_preflight",BINARY_EXECUTE_SHA)
    numerical = binary.source_check()
    source = load(ROOT / "tests/rankn_int32_binary_layout_v1/sources.py","binary2378_code_comparison")
    need(numerical["Python_sources"] == 20
         and numerical["complete_source_proof"]["complete_original_inverse_count"] == 15
         and len(numerical["source_controls_rejected"]) == 32
         and numerical["complete_source_proof"]["complete_receiving_inverse_count"] == 21
         and len(numerical["receiving_source_controls_rejected"]) == 42
         and len(numerical["complete_CLI_main_guards"]) == 15,
         "the complete twenty-source binary numerical preflight")
    left,right = codes(original,ROOT / proof["original_path"]),codes(derived,HERE / "run.py")
    comparable = {}
    for name in proof["unchanged_complete_functions"]:
        a,b = normalized(source.code_record(left[name])),normalized(source.code_record(right[name]))
        need(a == b,"all original nested supervision/private/custody code retained: "+name)
        comparable[name] = identity(json.dumps(a,sort_keys=True,separators=(",",":")).encode())
    current,current_proof = constructor.module(HERE / "run.py")
    previous = load(ROOT / proof["original_path"],"binary2378_original_coordinator",constructor.ORIGINAL_SHA)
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
    old_path = ROOT / ".github/workflows/hia-nested-options-int32-binary-layout.yml"
    old_raw,current_raw = old_path.read_bytes(),WORKFLOW.read_bytes()
    need(identity(old_raw)["sha256"] == ORIGINAL_WORKFLOW_SHA,"entire original2378 cold workflow")
    old_steps,current_steps = steps(old_raw.decode()),steps(current_raw.decode())
    preserved_steps = {}
    for name,block in list(old_steps.items())[:6]:
        expected = block.replace("hia-nested-options-int32-binary-layout","hia-int32-binary2378")
        need(current_steps[name] == expected,"complete original cold/source workflow step retained: "+name)
        preserved_steps[name] = identity(expected.encode())
    archive_lines = [line for line in old_raw.decode().splitlines()
                     if "tools/current_runtime/nested_options_logical_v1/archive_check.py" in line]
    need(len(archive_lines) == 1 and archive_lines[0].replace(
        "hia-nested-options-int32-binary-layout","hia-int32-binary2378") in current_raw.decode(),
        "complete original native archive byte-and-mode readback invocation retained")
    recovered = current_raw.decode()
    for name in ["Parse all twenty-four binary numerical and independent coordinator sources","Install the pinned reference and copy a complete private interpreter","Execute both complete original I64 and Int32 binary populations with all private custody","Recheck complete dependencies and every original binary process raw replay geometry receipt and cold build"]:
        block = current_steps[name]
        need(recovered.count(block) == 1,"one whole added numerical or private custody step")
        recovered = recovered.replace(block,"",1)
    for item in reversed([
    {
        "before": "hia-nested-options-int32-binary-layout",
        "after": "hia-int32-binary2378",
        "count": 31
    },
    {
        "before": "name: Complete private Int32 binary layout source and2378 cold-build candidate",
        "after": "name: Complete original I64 and Int32 binary populations after private32 stride repair",
        "count": 1
    },
    {
        "before": "  cold-build-and-complete-source-inverses:",
        "after": "  complete-binaries-and-custody:",
        "count": 1
    },
    {
        "before": "  workflow_dispatch: {}",
        "after": "      - tests/rankn_int32_binary_layout_v1/**\n      - tests/nested_int32_binary_layout_qualification_v1/**\n      - tests/rankn_int32_binary_v1/**\n      - tests/rankn_i64_default_binary/**\n  workflow_dispatch: {}",
        "count": 1
    },
    {
        "before": "for part in application toolchain linker32 linker16 evidence; do",
        "after": "for part in application toolchain linker32 linker16 installed-reference private-reference evidence; do",
        "count": 1
    },
    {
        "before": "--include workspace/.github/workflows/hia-int32-binary2378.yml",
        "after": "--include workspace/.github/workflows",
        "count": 1
    },
    {
        "before": "      - name: Upload the complete source and cold-build artifact",
        "after": "      - name: Upload the complete binary private source and cold-build evidence",
        "count": 1
    },
    {
        "before": "          printf 'Scope requires every prior step: all240 original source/cold assertions and complete frozen2375 ancestor retained; exactly three private Int32 layout HIA helpers plus one tensor callee correction; all original I64/F32/command/arithmetic/constructor/storage/Owner predicates unchanged; four whole-function inverses, twelve new source controls and all original binary/unary controls; data byte stride4 with geometry8 and explicit positive signed64 bound; two independent complete2378 cold builds and complete native/archive readback. This source/build run executes no tensor request or actual Torch reference. Both original full binary matrices, raw replays, geometry and huge-empty comparisons, actual56MiB failures/recoveries and all private-oracle custody still require this exact new image. C-byte-2pow64 remains a narrower native domain and the full binary contract is HOLD.\\n' >> \"$GITHUB_STEP_SUMMARY\"",
        "after": "          printf 'Numerical scope: both complete original I64 and Int32 binary populations,2559 pairs and7677 calls each, full raw/Owner replay,14 original geometry fixtures and12 actual huge-empty references, all166 actual native child processes, six real56MiB allocation failures and six recoveries, complete private oracle before/after and all final input/cold readback. All289 prior source/cold assertions and all original I64/F32 predicates remain. The complete binary contract stays HOLD: Int32 fixture C still has a narrower native domain, and original I64 geometry expectations remain unchanged. Prior failures remain failures. No other parent numerical population or full PyTorch qualification is transferred.\\n' >> \"$GITHUB_STEP_SUMMARY\"",
        "count": 1
    },
    {
        "before": "Private Int32 binary layout source and cold-build evidence: artifact %s, SHA-256 %s.",
        "after": "Complete2378 binary private source numerical and cold evidence: artifact %s, SHA-256 %s.",
        "count": 1
    }
]):
        before,after,count = item["before"],item["after"],item["count"]
        need(recovered.count(after) == count,"whole explicit workflow inverse context")
        recovered = recovered.replace(after,before)
    need(recovered.encode() == old_raw,"the entire complete2378 cold workflow is restored byte for byte")
    original_assertions = len(re.findall(r"(?m)^\s*assert\b",old_raw.decode()))
    need(original_assertions == 289,"all289 original source/cold assertions survive the full numerical workflow")
    paths = {HERE / name for name in (*sorted(OWN_PYTHON),"source-edits.json","README.md")}
    paths |= {ROOT / proof["original_path"],old_path,WORKFLOW}
    paths |= {Path(path) for path in numerical["complete_source_proof"]["complete_inputs"]}
    sources = {str(path.resolve(strict=True)):identity(path.read_bytes()) for path in sorted(paths)}
    need(constructor.derive() == (original,derived,proof)
         and all(identity(Path(path).read_bytes()) == fact for path,fact in sources.items()),
         "every original/derived coordinator and numerical source remains byte-identical")
    return dict(schema="heptatorch.binary2378.independent-source-preflight.v1",
        status="PASS_COMPLETE_BINARY2378_INDEPENDENT_SOURCE_PREFLIGHT",
        own_python_sources=sorted(OWN_PYTHON),own_python_source_count=4,
        numerical_python_source_count=20,total_new_python_source_count=24,
        driver_source_inverse=proof,complete_original_function_code_checks=comparable,
        actual_top_level_callable_checks=actual,source_controls_rejected=rejected,
        numerical_source_preflight=numerical,preserved_complete_cold_workflow_steps=preserved_steps,
        original_native_archive_readback_retained=True,sources=sources,
        complete_original_cold_workflow_inverse=True,original_cold_workflow_assertions=289,
        full_binary_compatibility_contract="HOLD",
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
