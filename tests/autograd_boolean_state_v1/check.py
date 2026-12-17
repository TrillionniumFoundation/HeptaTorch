#!/usr/bin/env python3
"""Admit every complete new source and regenerate the entire result-free input stream."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[2]
CORE=ROOT/"tools/current_runtime/autograd_boolean_state_v1"
BASE=ROOT/"tools/current_runtime/public_dtype_sysv_v1/build.py"
BASE_SHA="c439f8354c0c2f94f2b3d32d0f7d8590ca5047c5ee5806db47861840c8adf19f"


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
    support=base.module(ROOT/"tests/autograd_boolean_state_v1/native_support.py","grad_source_support",inputs)
    contract=support.admit(inputs)
    cases=base.module(ROOT/"tests/autograd_boolean_state_v1/cases.py","grad_source_input_matrix",inputs)
    request,population=cases.encoded()
    support.need(cases.identity(request)==contract["request_identity"]
                 and population["groups"]==contract["request_groups"],
                 "every complete input byte agrees with the independent authoring encoding")
    source=inputs.read(CORE/"exports.hepta").decode("ascii")
    exports=re.findall(r"^exports\(([^)]*)\)$",source,re.M)
    functions=re.findall(r"^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\) -> \(u64\)",source,re.M)
    support.need(len(exports)==1 and exports[0].split(",")==list(cases.SYMBOLS)
                 and [name for name,_ in functions]==list(cases.SYMBOLS)
                 and [0 if not fields else len(fields.split(",")) for _,fields in functions]==[0,2,3,3,2],
                 "all five complete HIA exports and actual declared arities")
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
    support.need(len(ssa_census)==5,"complete five-function global SSA census")
    header=inputs.read(CORE/"heptatorch_autograd_boolean_state.h").decode("ascii")
    prototypes=re.findall(r"^uint64_t ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\);$",header,re.M)
    support.need([name for name,_ in prototypes]==list(cases.SYMBOLS)
                 and [0 if fields=="void" else len(fields.split(",")) for _,fields in prototypes]==[0,2,3,3,2],
                 "the complete external C ABI matches each HIA declaration")
    result=dict(schema="heptatorch.autograd-boolean-state.complete-source-preflight.v1",
        status="PASS_COMPLETE_AUTOGRAD_BOOLEAN_STATE_SOURCE_AND_INPUTS_ONLY",
        source=cases.identity(source.encode("ascii")),header=cases.identity(header.encode("ascii")),
        requests=cases.identity(request),population=population,complete_sources=len(contract["sources"]),
        all_complete_inputs=inputs.recheck(),global_ssa_census=ssa_census,native_or_Torch_executed=False,public_acceptance="HOLD")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    base.dump(args.output,result)
    print(json.dumps({key:result[key] for key in ("status","source","requests","population",
                     "complete_sources","native_or_Torch_executed","public_acceptance")},sort_keys=True),flush=True)


if __name__=="__main__":
    main()
