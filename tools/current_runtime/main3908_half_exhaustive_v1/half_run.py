#!/usr/bin/env python3
"""One unchanged full Half family on an explicitly admitted current cold image."""
import argparse
import json
from pathlib import Path
import sys
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
import private_reference as private

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer-root","gate-root","base","upstream","context","parent-source","predecessor-build","output"):
        ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--family",choices=("tanh","sigmoid","exp"),required=True)
    ap.add_argument("--side",choices=("a","b"),required=True)
    ap.add_argument("--contract-sha256",required=True);a=ap.parse_args()
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.main3908.complete-half-family-attempt.v1",status="FAIL",
        family=a.family,side=a.side,source=C.SOURCE,native_executed=False,Torch_executed=False,
        historical72_refusals_qualify_current_image=False,original_AD597_qualified=False)
    env=state=None
    try:
        env=C.load(a.producer_root,a.contract_sha256,active=True,torch=True)
        inputs=env["inputs"];context=C.decode(inputs.bind(a.context))
        C.need(context["schema"]=="heptatorch.half-current.outer-context.v1","fixed complete outer workflow context")
        inputs.bind(a.parent_source,C.PARENT858)
        inputs.bind(a.predecessor_build/"runtime.hepta",C.PREDECESSOR861)
        bound=C.binding(env,a.gate_root,a.base,a.upstream,context["context"])
        C.save(out/"complete-current-build-before.json",bound)
        source_admission,current_admission=C.current_provider(env,bound)
        state=private.begin(env,out,__file__)
        observer=C.module(env,HERE/("half_"+a.family+".py"),"half_current_complete_"+a.family+"_observer")
        actual=SimpleNamespace(build=Path(bound["images"][a.side]["path"]).parent,
            second_build=Path(bound["images"]["b" if a.side=="a" else "a"]["path"]).parent,
            parent_source=a.parent_source,predecessor_build=a.predecessor_build,
            install_report=env["producer"]/"build/pytorch-install.json",
            output=out/"observation",minimal=False)
        result.update(native_executed=True,Torch_executed=True)
        observed=observer.run(actual,source_admission,current_admission)
        C.save(actual.output/"result.json",observed)
        C.need(observed["oracle_checks"]==state["provenance"]["checks"],"same original eleven checks in the complete Half observer")
        private.finish(state)
        again=C.binding(env,a.gate_root,a.base,a.upstream,context["context"])
        C.need(C.canonical(again)==C.canonical(bound),"complete current A/B proof unchanged through every full Half case")
        C.save(out/"complete-current-build-after.json",again);inputs.finish()
        result.update(status="OBSERVED_COMPLETE_ORIGINAL_HALF_FAMILY",result=C.identity((actual.output/"result.json").read_bytes()),
            current_native=bound["images"][a.side],old_predecessor_source=C.PREDECESSOR861,
            old_predecessor_native=observed["historical_predecessor_native_sha256"],
            legacy_refusals=72,all_inputs_unchanged=True,complete_inputs=inputs.rows)
    except BaseException as error:
        result["error"]=C.error(error)
        if env is not None:result["complete_inputs"]=env["inputs"].rows
    C.save(out/"report.json",result)
    print(json.dumps({k:result.get(k) for k in ("status","family","side","error")}),flush=True)
    return int(result["status"]!="OBSERVED_COMPLETE_ORIGINAL_HALF_FAMILY")

if __name__=="__main__":raise SystemExit(main())
