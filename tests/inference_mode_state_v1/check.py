#!/usr/bin/env python3
"""Admit every original/new source, both complete inverse chains and all result-free InferenceMode inputs."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[2]
CORE=ROOT/"tools/current_runtime/inference_mode_state_v1"
BASE=ROOT/"tools/current_runtime/public_dtype_sysv_v1/build.py"
BASE_SHA="c439f8354c0c2f94f2b3d32d0f7d8590ca5047c5ee5806db47861840c8adf19f"


def workflow(inputs, contract, whole_inverse):
    original_path=ROOT/".github/workflows/hia-autograd-boolean-state.yml"
    current_path=ROOT/".github/workflows/hia-inference-mode-state.yml"
    ledger_path=ROOT/"tests/inference_mode_state_v1/workflow-edits.json"
    original=inputs.read(original_path,contract["sources"][original_path.relative_to(ROOT).as_posix()])
    current=inputs.read(current_path)
    ledger=json.loads(inputs.read(ledger_path))
    if ledger["schema"]!="heptatorch.inference-mode-state.whole-workflow-inverse.v1":
        raise ValueError("complete current workflow inverse schema")
    row=ledger["workflow"]
    if row["original_path"]!=original_path.relative_to(ROOT).as_posix() or row["current_path"]!=current_path.relative_to(ROOT).as_posix():
        raise ValueError("exact whole original/current workflow paths")
    proof=whole_inverse(row,original,current)
    def steps(raw):
        text=raw.decode("utf-8")
        matches=list(re.finditer(r"^      - name: (.+)$",text,re.M))
        result={}
        for index,match in enumerate(matches):
            if match.group(1) in result:
                raise ValueError("unique actual whole workflow step name")
            end=matches[index+1].start() if index+1<len(matches) else len(text)
            result[match.group(1)]=text[match.start():end]
        return result
    before,after=steps(original),steps(current)
    if len(before)!=19 or len(after)!=19:
        raise ValueError("all nineteen original workflow stages remain present")
    protected=[
        "Check out every exact new source and complete frozen reference dependency",
        "Check out the complete fixed stock SysV compiler and original native linker sources",
        "Bind all exact source identities and parse every direct Python entry",
        "Bind every new shared source and whole original scalar gate before native execution",
        "Authenticate the entire original30186 ZIP and re-evaluate its complete frozen pure qualifier",
        "First fresh stock native compiler chain and real HIA-linked C11 and C++17 callers",
        "Second independent cold compiler chain and all13456 actual foreign calls again",
        "Re-read every native byte and original raw reference after both cold C and C++ executions",
        "Compile both complete HIA shared linkers and load their outputs through real C and C++ symbols",
        "Read all shared bytes and actual loader lifetimes and repeat the whole original parent gate",
        "Prepare and verify every private Python support file, locked dependency and original wheel member",
        "Upload all complete native and original-reference evidence",
        "Retry a failed artifact upload once"]
    protected_proof=[]
    for name in protected:
        expected=before[name].replace("hia-autograd-boolean-state","hia-inference-mode-state")
        if after.get(name)!=expected:
            raise ValueError("complete inherited workflow stage changed: "+name)
        protected_proof.append(dict(name=name,original=dict(bytes=len(before[name].encode()),
            sha256=hashlib.sha256(before[name].encode()).hexdigest()),current=dict(
            bytes=len(after[name].encode()),sha256=hashlib.sha256(after[name].encode()).hexdigest())))
    admission=after["Admit the complete original Boolean and new InferenceMode source and private reference closure"]
    assignments=re.findall(r"^          inference_native_pins = (.+)$",admission,re.M)
    if len(assignments)!=1:
        raise ValueError("one complete actual current source pin dictionary inside its selected stage")
    pins=json.loads(assignments[0])
    expected=dict(contract["sources"])
    for path in (CORE/"native-contract.json",CORE/"native-contract-edits.json"):
        raw=inputs.read(path)
        expected[path.relative_to(ROOT).as_posix()]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    if pins!=expected or ledger["complete_source_pins"]!=pins:
        raise ValueError("the actual workflow binds every whole current and inherited source")
    for name,pin in pins.items():
        inputs.read(ROOT/name,pin)
        if "'/"+name+"'" not in admission:
            raise ValueError("every pinned source is included in the actual sparse checkout: "+name)
    if "timeout-minutes: 90" not in current.decode() or "cancel-in-progress: false" not in current.decode():
        raise ValueError("original whole job and cancellation budgets remain unchanged")
    contract_row=json.loads(inputs.read(CORE/"native-contract-edits.json"))
    if contract_row["original_path"]!="tools/current_runtime/autograd_boolean_state_v1/native-contract.json" or contract_row["current_path"]!="tools/current_runtime/inference_mode_state_v1/native-contract.json":
        raise ValueError("complete actual native contract parent/current paths")
    contract_proof=whole_inverse(contract_row,
        inputs.read(ROOT/contract_row["original_path"],contract_row["original"]),
        inputs.read(ROOT/contract_row["current_path"],contract_row["current"]))
    return dict(complete_workflow_inverse=proof,complete_native_contract_inverse=contract_proof,
        original_stages=19,current_stages=19,preserved_complete_stages=protected_proof,
        complete_pins=len(pins),original_job_minutes=90,original_all_per_process_limits_preserved=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    raw=BASE.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=BASE_SHA:
        raise ValueError("entire original source-input reader")
    spec=importlib.util.spec_from_file_location("grad_source_original_builder",BASE)
    base=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(BASE),"exec",dont_inherit=True,optimize=0),base.__dict__)
    inputs=base.Inputs()
    inputs.read(BASE,dict(sha256=BASE_SHA))
    support=base.module(ROOT/"tests/inference_mode_state_v1/native_support.py","grad_source_support",inputs)
    contract=support.admit(inputs)
    cases=base.module(ROOT/"tests/inference_mode_state_v1/cases.py","grad_source_input_matrix",inputs)
    request,population=cases.encoded()
    support.need(cases.identity(request)==contract["request_identity"]
                 and population["groups"]==contract["request_groups"],
                 "every complete input byte agrees with the independent authoring encoding")
    source_raw,source_admission=support.source_binding(inputs,contract)
    source=source_raw.decode("ascii")
    reference_sources=base.module(ROOT/"tests/inference_mode_state_v1/reference_sources.py",
        "inference_whole_reference_source_gate",inputs,
        contract["sources"]["tests/inference_mode_state_v1/reference_sources.py"])
    reference_proof=reference_sources.check(inputs)
    support.need(reference_proof["status"]=="PASS_COMPLETE_INFERENCE_MODE_REFERENCE_SOURCE_AND_INVERSES_ONLY"
                 and reference_proof["source_inverse_files"]==9
                 and reference_proof["source_edits"]==46
                 and reference_proof["protected_complete_bodies"]==21
                 and reference_proof["actual_processes"]==0,
                 "the complete reference source/inverse and unchanged original reference gate execute here")
    core_ledger_path=CORE/"source-edits.json"
    core_ledger=json.loads(inputs.read(core_ledger_path,
        contract["sources"][core_ledger_path.relative_to(ROOT).as_posix()]))
    support.need(core_ledger["schema"]=="heptatorch.inference-mode-state.complete-source-edits.v1"
                 and core_ledger["whole_files"]==5 and core_ledger["literal_edits"]==11
                 and len(core_ledger["files"])==5
                 and core_ledger["Python_HIA_C10_native_executed"] is False,
                 "all five complete core source inverses remain source-only")
    core_inverses=[]
    for row in core_ledger["files"].values():
        core_inverses.append(reference_sources.whole_inverse(row,
            inputs.read(ROOT/row["original_path"],row["original"]),
            inputs.read(ROOT/row["current_path"],row["current"])))
    ledger_path=CORE/"native-source-edits.json"
    ledger_raw=inputs.read(ledger_path,contract["sources"][ledger_path.relative_to(ROOT).as_posix()])
    ledger=json.loads(ledger_raw)
    support.need(ledger["schema"]=="heptatorch.inference-mode-state.native-source-inverses.v1"
                 and ledger["actual_native_execution_performed"] is False
                 and len(ledger["records"])==7
                 and {row["current_path"] for row in ledger["records"]}=={
                     "tools/current_runtime/inference_mode_state_v1/build.py",
                     "tests/inference_mode_state_v1/native_support.py",
                     "tests/inference_mode_state_v1/controls.py",
                     "tests/inference_mode_state_v1/readback.py",
                     "tests/inference_mode_state_v1/check.py",
                     "tests/inference_mode_state_v1/caller.c",
                     "tests/inference_mode_state_v1/reference_sources.py"},
                 "all seven complete native/source-gate/caller adaptations are retained")
    inverses=[]
    for row in ledger["records"]:
        original=inputs.read(ROOT/row["original_path"],row["original"])
        current=inputs.read(ROOT/row["current_path"],row["current"])
        inverses.append(reference_sources.whole_inverse(row,original,current))
    workflow_proof=workflow(inputs,contract,reference_sources.whole_inverse)
    controls=base.module(ROOT/"tests/inference_mode_state_v1/controls.py",
        "inference_actual41_control_source_gate",inputs,
        contract["sources"]["tests/inference_mode_state_v1/controls.py"])
    control_body,control_proof=controls.derive()
    support.need(control_proof["original_controls"]==41
                 and control_proof["actual_export_count"]==9
                 and control_proof["whole_inverse"] is True
                 and control_proof["whole_global_inverse"] is True
                 and control_proof["complete_original_control_inverse"]["original_controls"]==41,
                 "all original malformed object controls are retained with exact nine-export metadata")
    caller=inputs.read(ROOT/"tests/inference_mode_state_v1/caller.c")
    original_caller=inputs.read(ROOT/"tests/autograd_boolean_state_v1/caller.c")
    anchor=b"static unsigned evaluate("
    first_start=original_caller.index(anchor)
    first_end=original_caller.index(b"\nint main(",first_start+len(anchor))+1
    last_start=caller.index(anchor)
    last_end=caller.index(b"\nstatic void inference_enter(",last_start+len(anchor))+1
    support.need(original_caller[first_start:first_end]==caller[last_start:last_end],
                 "the complete original five-export evaluator is byte-identical in the actual C/C++ source")
    exports=re.findall(r"^exports\(([^)]*)\)$",source,re.M)
    functions=re.findall(r"^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\) -> \(u64\)",source,re.M)
    support.need(len(exports)==1 and exports[0].split(",")==list(cases.SYMBOLS)
                 and [name for name,_ in functions]==list(cases.SYMBOLS)
                 and [0 if not fields else len(fields.split(",")) for _,fields in functions]==[0,2,3,3,2,3,3,2,1],
                 "all nine complete HIA exports and actual declared arities")
    ssa_census=[]
    for part in re.split(r"(?=^fn )",source,flags=re.M)[1:]:
        signature=re.match(r"fn (\w+)\(([^)]*)\) -> \(u64\) effects\(trap\) entry\((\w+)\)",part)
        support.need(signature is not None,"complete source signature for global SSA census")
        name,parameters,entry=signature.groups()
        declared=set()
        def add(identifier):
            support.need(identifier not in declared,"function-global SSA definition uniqueness: "+name+"."+identifier)
            declared.add(identifier)
        for parameter in parameters.split(","):
            if parameter:
                add(parameter.split(":")[0])
        for line in part.splitlines():
            block=re.match(r"block (\w+)\(([^)]*)\)$",line)
            if block is not None:
                if block.group(1)==entry:
                    support.need(block.group(2)==parameters,"exact function and entry parameter names")
                else:
                    for parameter in block.group(2).split(","):
                        if parameter:
                            add(parameter.split(":")[0])
            assignment=re.match(r"  (\w+):(u64|bool) = ",line)
            if assignment is not None:
                add(assignment.group(1))
        ssa_census.append(dict(function=name,definitions=sorted(declared)))
    support.need(len(ssa_census)==9,"complete nine-function global SSA census")
    header=inputs.read(CORE/"heptatorch_inference_mode_state.h").decode("ascii")
    prototypes=re.findall(r"^uint64_t ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\);$",header,re.M)
    support.need([name for name,_ in prototypes]==list(cases.SYMBOLS)
                 and [0 if fields=="void" else len(fields.split(",")) for _,fields in prototypes]==[0,2,3,3,2,3,3,2,1],
                 "the complete external C ABI matches each HIA declaration")
    result=dict(schema="heptatorch.inference-mode-state.complete-source-preflight.v1",
        status="PASS_COMPLETE_INFERENCE_MODE_STATE_SOURCE_AND_INPUTS_ONLY",
        source=cases.identity(source.encode("ascii")),header=cases.identity(header.encode("ascii")),
        requests=cases.identity(request),population=population,complete_sources=len(contract["sources"]),
        complete_source_admission=source_admission,complete_reference_source_check=reference_proof,
        complete_native_source_inverses=inverses,complete_core_source_inverses=core_inverses,
        complete_workflow_source_proof=workflow_proof,complete_original41_control_inverse=control_proof,
        complete_unchanged_original_evaluator=cases.identity(caller[last_start:last_end]),
        all_complete_inputs=inputs.recheck(),global_ssa_census=ssa_census,native_or_Torch_executed=False,public_acceptance="HOLD")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    base.dump(args.output,result)
    print(json.dumps({key:result[key] for key in ("status","source","requests","population",
                     "complete_sources","native_or_Torch_executed","public_acceptance")},sort_keys=True),flush=True)


if __name__=="__main__":
    main()
