#!/usr/bin/env python3
"""Independent all-file readback of complete new597 reference and both current images."""
import argparse
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
import invocations as I
import observations as O
import population
import reference_preparation
import source_gate

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer-root","records","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--contract-sha256",required=True);a=p.parse_args()
    C.environment();records=a.records.absolute();out=a.output.absolute()
    C.need(records.resolve(strict=True)==records and not out.exists(),"whole original attempt and fresh pure readback output")
    out.mkdir(parents=True)
    forbidden=[]
    def audit(event,args):
        if event in {"subprocess.Popen","os.system","os.exec","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty"}:
            forbidden.append(event);raise RuntimeError("no process in complete current597 saved reader")
        if event.startswith(("socket.","ctypes.")):
            forbidden.append(event);raise RuntimeError("no network or FFI in complete current597 saved reader")
        if event=="import" and args and (args[0]=="torch" or args[0].startswith("torch.")):
            forbidden.append(event);raise RuntimeError("no Torch in complete current597 saved reader")
    sys.addaudithook(audit)
    result=dict(schema="heptatorch.main3908.original597.complete-current64-readback.v1",status="FAIL",
        native_executed=False,Torch_executed=False,sides={},historical_numeric_qualification_inherited=False,
        historical_reference_result_reused=False,historical_population_identity_recreated=False,
        full_PyTorch_complete=False)
    env=None
    try:
        env=C.load(a.producer_root,a.contract_sha256,active=True)
        raw=env["inputs"].bind(records/"attempt.json");attempt=C.decode(raw)
        C.need(attempt["schema"]=="heptatorch.main3908.original597.current64-attempt.v1"
               and attempt["status"]=="OBSERVED_COMPLETE_ORIGINAL597_ON_BOTH_CURRENT64_IMAGES"
               and attempt["source"]==C.SOURCE and attempt["contract_sha256"]==a.contract_sha256
               and attempt["native_executed"] is True and attempt["Torch_executed"] is True
               and attempt["current_image_rebuilt"] is False and attempt["host_expected_values_computed"] is False
               and attempt["historical_numeric_qualification_inherited"] is False
               and attempt["historical_reference_result_reused"] is False
               and attempt["historical_population_identity_recreated"] is False
               and attempt["all_complete_inputs_unchanged"] is True and attempt["failures"]==[],
               "entire successful new invocation without historical qualification transfer")
        source_gate.recorded_inputs(env,attempt["complete_inputs"])
        invocation,invocation_pin=I.read(env,records);paths=invocation["paths"]
        C.need(invocation_pin==attempt["invocation"],"same complete original invocation")
        source=source_gate.read(env,records/"source-check/report.json")
        source_process=I.receipt(env,records,"fresh-complete-source",I.source_argv(env,records),
                                 env["config"]["source_timeout_seconds"])
        C.need(C.canonical(attempt["source_phase"])==C.canonical(dict(process=source_process,complete_readback=source)),
               "fresh full597 SOURCE process and whole result precede every numerical phase")
        bound=C.binding(env,Path(paths["gate"]),Path(paths["base"]),Path(paths["upstream"]),invocation["context"])
        for suffix in ("before","after"):
            value=C.decode(env["inputs"].bind(records/("complete-current-build-"+suffix+".json")))
            C.need(C.canonical(value)==C.canonical(bound),"every complete cold/source/ELF/stack field unchanged")
        private=reference_preparation.read(env,Path(paths["reference_preparation"]))
        C.need(C.canonical(private)==C.canonical(C.decode(env["inputs"].bind(records/"complete-private-preparation.json"))),
               "complete actual independent fixed-wheel preparation, with all original receipts")
        ref_argv=I.reference_argv(env,records,private)
        ref_process=I.receipt(env,records,"fresh-fixed-Torch-reference",ref_argv,
                              env["config"]["reference_timeout_seconds"])
        ref=attempt["reference_phase"]
        C.need(ref["name"]=="fresh-fixed-Torch-reference" and ref["status"]=="OBSERVED"
               and ref["argv"]==ref_argv and ref["output"]=="reference"
               and ref["execution_status"]=="COMPLETE_FIXED_TORCH_RETURNED"
               and ref["timeout_seconds"]==env["config"]["reference_timeout_seconds"]
               and C.canonical(ref["process"])==C.canonical(ref_process)
               and C.canonical(ref)==C.canonical(C.decode(env["inputs"].bind(records/"saved-reference-phase.json"))),
               "exact separately supervised597 reference process")
        fixed=O.reference(env,records/"reference",records/"processes/fresh-fixed-Torch-reference",
                          ref_process["receipt"],ref_argv,env["config"]["reference_timeout_seconds"])
        C.need(fixed["identity"]==ref["report"] and fixed["population"]==ref["population"]
               and C.canonical(fixed["custody"])==
                   C.canonical(C.decode(env["inputs"].bind(records/"complete-new-reference-custody.json"))),
               "complete actual new reference and all eleven installed-wheel provenance predicates")
        loaded=O.modules(env);wanted_processes=[source_process,ref_process]
        C.need([row["side"] for row in attempt["native_phases"]]==["a","b"],"both independent current cold images")
        for row in attempt["native_phases"]:
            side=row["side"];name="current64-"+side;directory=records/("native-"+side)
            argv=I.native_argv(env,records,side)
            process=I.receipt(env,records,name,argv,env["config"]["native_side_timeout_seconds"])
            wanted_processes.append(process)
            C.need(row["name"]==name and row["output"]=="native-"+side and row["argv"]==argv
                   and row["timeout_seconds"]==env["config"]["native_side_timeout_seconds"]
                   and row["status"]=="OBSERVED" and row["execution_status"]=="COMPLETE_NATIVE_SIDE_RETURNED"
                   and C.canonical(row["process"])==C.canonical(process)
                   and C.canonical(row)==C.canonical(C.decode(env["inputs"].bind(records/("saved-native-"+side+".json")))),
                   "exact actual side process, normal exit, complete stdout/stderr EOF and all original failure predicates")
            child=C.decode(env["inputs"].bind(directory/"report.json",row["report"]))
            C.need(child["schema"]=="heptatorch.main3908.original597.current64-native-phase.v1"
                   and child["status"]=="OBSERVED_COMPLETE_ORIGINAL597_CURRENT64_SIDE"
                   and child["side"]==side and child["source"]==C.SOURCE
                   and child["invocation"]==invocation_pin and child["reference"]==fixed["identity"]
                   and child["population"]==fixed["population"] and child["native_executed"] is True
                   and child["native_execution_status"]=="ACTUAL_COMPLETE_SIDE_RETURNED"
                   and child["Torch_executed"] is False and child["current_image_rebuilt"] is False
                   and child["historical_numeric_qualification_inherited"] is False
                   and child["all_complete_inputs_unchanged"] is True
                   and C.canonical(child["source_process"])==C.canonical(source_process)
                   and child["complete_source_gate"]==source,
                   "entire side SOURCE, reference, image and process provenance")
            source_gate.recorded_inputs(env,child["complete_inputs"])
            for suffix in ("before","after"):
                value=C.decode(env["inputs"].bind(directory/("complete-current-build-"+suffix+".json")))
                C.need(C.canonical(value)==C.canonical(bound),"same complete admission inside each native worker")
            env["inputs"].bind(directory/"observations/report.json",child["complete_observation"])
            proof=O.read_side(env,bound,side,directory/"observations",fixed,loaded,out/side)
            C.need(proof["numerical_qualified"] is True and proof["completed_census"]==population.EXPECTED,
                   "all original cases and every full numerical/Owner/frame predicate required")
            result["sides"][side]=proof
        expected=[dict(row,process_entry_status="COMPLETE_SUPERVISOR_RETURNED") for row in wanted_processes]
        C.need(C.canonical(attempt["processes"])==C.canonical(expected),
               "all and only fresh SOURCE, fixed Torch and two current64 native worker processes")
        again=C.binding(env,Path(paths["gate"]),Path(paths["base"]),Path(paths["upstream"]),invocation["context"])
        C.need(C.canonical(again)==C.canonical(bound),"complete current admission through final original input recheck")
        env["inputs"].finish()
        C.need(not forbidden and "torch" not in sys.modules,"saved reader performed no native/Torch/network/FFI work")
        result.update(status="PASS_COMPLETE_ORIGINAL597_CURRENT64_READBACK",original_attempt=C.identity(raw),
            source=C.SOURCE,derived_population=fixed["population"],complete_new_reference=fixed["identity"],
            complete_source_binding=source,complete_current_image_admission=bound,
            cases_both_images=sum(row["completed_census"]["cases"] for row in result["sides"].values()),
            forward_calls_both_images=sum(row["completed_census"]["forward_calls"] for row in result["sides"].values()),
            backward_calls_both_images=sum(row["completed_census"]["backward_calls"] for row in result["sides"].values()),
            all_complete_inputs_unchanged=True,original_engine_and_comparator_unchanged=True)
    except BaseException as error:result["error"]=C.error(error)
    result["forbidden_attempts"]=forbidden
    if env is not None:result["complete_inputs"]=env["inputs"].rows
    C.save(out/"report.json",result)
    print(json.dumps({key:result.get(key) for key in
        ("status","cases_both_images","forward_calls_both_images","backward_calls_both_images","error")}),flush=True)
    return int(result["status"]!="PASS_COMPLETE_ORIGINAL597_CURRENT64_READBACK")

if __name__=="__main__":raise SystemExit(main())
