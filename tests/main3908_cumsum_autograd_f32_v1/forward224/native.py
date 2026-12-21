#!/usr/bin/env python3
"""Execute the unchanged complete cumsum224 engine on one admitted current64 image."""
import argparse
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
import invocations as I
import observations as O
import reference_preparation
import source_gate

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer-root","attempt-root"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--contract-sha256",required=True)
    p.add_argument("--side",choices=("a","b"),required=True);a=p.parse_args()
    C.environment();records=a.attempt_root.absolute();out=records/("native-"+a.side)
    out.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.main3908.public-cumsum224.current64-native-phase.v1",status="FAIL",
        side=a.side,source=C.SOURCE,native_executed=False,native_execution_status="NOT_ENTERED",
        Torch_executed=False,current_image_rebuilt=False,historical_numeric_qualification_inherited=False)
    env=None
    try:
        env=C.load(a.producer_root,a.contract_sha256,active=True)
        invocation,invocation_pin=I.read(env,records);paths=invocation["paths"]
        source_process=I.receipt(env,records,"fresh-complete-source",I.source_argv(env,records),
                                 env["config"]["source_timeout_seconds"])
        gate=source_gate.read(env,records/"source-check/report.json")
        private=reference_preparation.read(env,Path(paths["reference_preparation"]))
        ref_argv=I.reference_argv(env,records,private)
        ref_process=I.receipt(env,records,"fresh-fixed-Torch-reference",ref_argv,
                              env["config"]["reference_timeout_seconds"])
        fixed=O.reference(env,records/"reference",records/"processes/fresh-fixed-Torch-reference",
                          ref_process["receipt"],ref_argv,env["config"]["reference_timeout_seconds"])
        bound=C.binding(env,Path(paths["gate"]),Path(paths["base"]),Path(paths["upstream"]),invocation["context"])
        C.save(out/"complete-current-build-before.json",bound)
        result.update(invocation=invocation_pin,complete_source_gate=gate,source_process=source_process,
            reference=fixed["identity"],population=fixed["population"],
            native_executed=None,native_execution_status="ENTERED_OUTCOME_PENDING")
        observed=O.run_side(env,bound,a.side,out/"observations",fixed,O.modules(env))
        result.update(native_executed=observed["native_executed"],
            native_execution_status="ACTUAL_COMPLETE_SIDE_RETURNED",
            complete_observation=C.identity(env["inputs"].bind(out/"observations/report.json")),
            original_observation_status=observed["status"])
        after=C.binding(env,Path(paths["gate"]),Path(paths["base"]),Path(paths["upstream"]),invocation["context"])
        C.need(C.canonical(after)==C.canonical(bound),"all actual source/tool/ELF/stack/Owner identities unchanged")
        C.save(out/"complete-current-build-after.json",after)
        env["inputs"].finish()
        C.need(observed["status"]=="PASS_ALL_CUMSUM224_CURRENT64_CASES"
               and observed["cases"]==224 and observed["failures"]==[],"all public-cumsum224 required on this current image")
        result.update(status="OBSERVED_COMPLETE_CUMSUM224_CURRENT64_SIDE",all_complete_inputs_unchanged=True)
    except BaseException as error:result["error"]=C.error(error)
    if env is not None:result["complete_inputs"]=env["inputs"].rows
    C.save(out/"report.json",result)
    print(json.dumps({key:result.get(key) for key in
        ("status","side","native_executed","native_execution_status","original_observation_status","error")}),flush=True)
    return int(result["status"]!="OBSERVED_COMPLETE_CUMSUM224_CURRENT64_SIDE")

if __name__=="__main__":raise SystemExit(main())
