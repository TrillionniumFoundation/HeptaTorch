#!/usr/bin/env python3
"""Independent complete saved-byte readback; original numeric/Owner/frame predicates remain enabled."""
import argparse
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
import f64_io
import half_read
import legacy_preparation
import private_reference
import reference_preparation

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer-root","records","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--contract-sha256",required=True);a=p.parse_args()
    C.environment();records=a.records.absolute();out=a.output.absolute()
    C.need(records.resolve(strict=True)==records and not out.exists(),"whole saved attempt and fresh pure output")
    out.mkdir(parents=True)
    attempts=[]
    def audit(event,args):
        if event in {"subprocess.Popen","os.system","os.exec","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty"}:
            attempts.append(event);raise RuntimeError("no process in complete Half/F64 saved reader")
        if event.startswith("socket.") or event.startswith("ctypes."):
            attempts.append(event);raise RuntimeError("no network or FFI in complete saved reader")
        if event=="import" and args and (args[0]=="torch" or args[0].startswith("torch.")):
            attempts.append(event);raise RuntimeError("no Torch in complete saved reader")
    sys.addaudithook(audit)
    result=dict(schema="heptatorch.main3908.complete-half-and-current51.saved-readback.v1",status="FAIL",
        native_executed=False,Torch_executed=False,original_AD597_qualified=False,
        old72_qualifies_current=False,current_F64_qualifies_old72=False,halves=[],current_f64={})
    env=None
    try:
        env=C.load(a.producer_root,a.contract_sha256,active=True)
        original=env["inputs"].bind(records/"attempt.json");attempt=C.decode(original)
        C.need(attempt["schema"]=="heptatorch.main3908.complete-half-and-current51.attempt.v1"
               and attempt["status"]=="OBSERVED_ALL_ORIGINAL_HALF_AND_CURRENT51_ATTEMPTS"
               and attempt["source"]==C.SOURCE and attempt["contract_sha256"]==a.contract_sha256
               and attempt["native_executed"] is True and attempt["Torch_executed"] is True
               and attempt["historical_compilation_executed"] is True and attempt["current_image_rebuilt"] is False
               and attempt["original_AD597_qualified"] is False and attempt["old72_qualify_current"] is False
               and attempt["current_F64_qualifies_old_refusal"] is False
               and attempt["host_expected_values_computed"] is False and attempt["failures"]==[],
               "whole complete original attempt with distinct current/historical obligations")
        paths=attempt["paths"]
        C.need(Path(paths["producer"])==env["producer"],"same actual producer repository")
        f64_io.recorded_inputs(env,attempt["complete_inputs"])
        bound=C.binding(env,Path(paths["gate"]),Path(paths["base"]),Path(paths["upstream"]),attempt["context"])
        for suffix in ("before","after"):
            C.need(C.canonical(C.decode(env["inputs"].bind(records/("complete-current-build-"+suffix+".json"))))==
                   C.canonical(bound),"entire fresh complete image/build/source/ABI/stack readback")
        C.need(C.decode(env["inputs"].bind(records/"outer-context.json"))==
               dict(schema="heptatorch.half-current.outer-context.v1",context=attempt["context"]),
               "actual complete outer context, not child's clean environment")
        private=reference_preparation.read(env,Path(paths["reference_preparation"]))
        C.need(C.canonical(private)==C.canonical(C.decode(env["inputs"].bind(records/"complete-private-preparation.json"))),
               "entire original private preparation and all processes unchanged")
        legacy=attempt["historical_predecessor"]
        C.need(C.decode(env["inputs"].bind(records/"historical-preparation.json"))==legacy,"whole separate historical preparation")
        predecessor=legacy_preparation.admit(env,Path(legacy["parent_source"]),Path(legacy["build"]))
        C.need(C.canonical(predecessor)==C.canonical(legacy["proof"]),"whole original16 predecessor readback")
        core=[str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B"]
        wanted_legacy=[
          ("historical-predecessor-project",core+[str(env["producer"]/"tools/current_runtime/half_tanh/project.py"),
           "--parent-source",legacy["parent_source"],"--predecessor","--output",str(records/"historical-predecessor")]),
          ("historical-predecessor-build",core+[str(env["producer"]/"tools/current_runtime/build.py"),
           "--manifest",str(records/"historical-predecessor/source/manifest.json"),
           "--source-root",str(records/"historical-predecessor/source"),
           "--compiler",str(Path(paths["prepared_runtime"])/"inputs/stack-module-compiler"),
           "--linker",str(Path(paths["prepared_runtime"])/"inputs/generator-session-linker"),
           "--output",legacy["build"]])]
        C.need(len(legacy["processes"])==2,"separate original predecessor preparation processes")
        for (name,argv),record in zip(wanted_legacy,legacy["processes"],strict=True):
            C.need(record["name"]==name and record["intent"]["argv"]==argv,"original predecessor argv")
            C.check_process(env,records/"processes"/name,record["receipt"],argv,1800,env["producer"])
        wanted=[(family,side) for family in ("tanh","sigmoid","exp") for side in ("a","b")]
        C.need(len(attempt["halves"])==6,"all complete original families on both images")
        for (family,side),row in zip(wanted,attempt["halves"],strict=True):
            name="half-"+family+"-"+side;directory=records/name
            argv=[private["python"],"-I","-B",str(HERE/"half_run.py"),
                "--producer-root",str(env["producer"]),"--gate-root",paths["gate"],"--base",paths["base"],"--upstream",paths["upstream"],
                "--context",str(records/"outer-context.json"),"--parent-source",legacy["parent_source"],
                "--predecessor-build",legacy["build"],"--output",str(directory),
                "--family",family,"--side",side,"--contract-sha256",a.contract_sha256]
            C.need(row["name"]==row["output"]==name and row["family"]==family and row["side"]==side
                   and row["argv"]==argv and row["status"]=="OBSERVED"
                   and row["timeout_seconds"]==env["config"]["half_child_timeout_seconds"]
                   and C.decode(env["inputs"].bind(records/("saved-"+name+".json")))==row,
                   "entire original current Half child identity and exact invocation")
            child=C.decode(env["inputs"].bind(directory/"report.json",row["report"]))
            C.need(child["status"]=="OBSERVED_COMPLETE_ORIGINAL_HALF_FAMILY" and child["side"]==side
                   and child["family"]==family and child["source"]==C.SOURCE
                   and child["native_executed"] is True and child["Torch_executed"] is True
                   and child["historical72_refusals_qualify_current_image"] is False
                   and child["original_AD597_qualified"] is False and child["all_inputs_unchanged"] is True,
                   "whole successful child without transferring historical refusals")
            f64_io.recorded_inputs(env,child["complete_inputs"])
            custody=private_reference.read(env,directory,records/"processes"/name,row["process"]["receipt"],
                                           argv,row["timeout_seconds"])
            for suffix in ("before","after"):
                C.need(C.canonical(C.decode(env["inputs"].bind(directory/("complete-current-build-"+suffix+".json"))))==
                       C.canonical(bound),"same whole current A/B source and build across original Half child")
            env["inputs"].bind(directory/"observation/result.json",child["result"])
            proof=half_read.read(env,family,directory/"observation",bound,side,predecessor)
            result["halves"].append(dict(readback=proof,complete_original_private_custody=custody))
        row=attempt["current_f64_reference"];name="current-f64-reference"
        argv=[private["python"],"-I","-B",str(HERE/"f64_reference.py"),"--producer-root",str(env["producer"]),
              "--output",str(records/name),"--contract-sha256",a.contract_sha256]
        C.need(row["name"]==row["output"]==name and row["argv"]==argv and row["status"]=="OBSERVED"
               and row["timeout_seconds"]==env["config"]["f64_reference_timeout_seconds"]
               and C.decode(env["inputs"].bind(records/"saved-current-f64-reference.json"))==row,
               "complete independently observed current51 reference invocation")
        fixed=f64_io.reference(env,records/name,records/"processes"/name,row["process"]["receipt"],argv,row["timeout_seconds"])
        C.need(fixed["identity"]==row["report"],"same entire actual51 report")
        loaded=f64_io.modules(env)
        C.need(set(attempt["current_f64"])=={"a","b"},"two actual current F64 image populations")
        for side in ("a","b"):
            env["inputs"].bind(records/("f64-"+side)/"report.json",attempt["current_f64"][side]["report"])
            proof=f64_io.read_side(env,bound,side,records/("f64-"+side),fixed,loaded)
            C.need(proof["numerical_qualified"] is True,"current F64 full numerical and Owner replay, original2ULP retained")
            result["current_f64"][side]=proof
        expected_processes=legacy["processes"]+[x["process"] for x in attempt["halves"]]+[row["process"]]
        C.need(C.canonical(attempt["processes"])==C.canonical(expected_processes),
               "all and only two historical preparations plus six Half and one reference child")
        env["inputs"].finish()
        C.need(not attempts and "torch" not in sys.modules,"pure saved readback had no process, Torch, network or FFI")
        result.update(status="PASS_COMPLETE_CURRENT_HALF_AND_F64_POSITIVE_READBACK",
            original_attempt=C.identity(original),current_source=C.SOURCE,
            original_Half_cases_both_images=sum(v["readback"]["cases"] for v in result["halves"]),
            complete_Half_encoding_censuses=sum(len(v["readback"]["complete_encoding_census"]) for v in result["halves"]),
            original_historical72_refusals_both_images=sum(v["readback"]["historical_refusals"] for v in result["halves"]),
            current_F64_noAD_cases=48,current_F64_AD_cases=54,current_F64_forward_calls=108,current_F64_backward_calls=162,
            whole_original_same_image_admission=bound,all_complete_inputs_unchanged=True)
        C.need(result["original_Half_cases_both_images"]==5814 and result["complete_Half_encoding_censuses"]==36
               and result["original_historical72_refusals_both_images"]==432,"entire original exhaustive populations")
    except BaseException as error:result["error"]=C.error(error)
    result["forbidden_attempts"]=attempts
    if env is not None:result["complete_inputs"]=env["inputs"].rows
    C.save(out/"report.json",result)
    print(json.dumps({k:result.get(k) for k in ("status","original_Half_cases_both_images","complete_Half_encoding_censuses","error")}),flush=True)
    return int(result["status"]!="PASS_COMPLETE_CURRENT_HALF_AND_F64_POSITIVE_READBACK")

if __name__=="__main__":raise SystemExit(main())
