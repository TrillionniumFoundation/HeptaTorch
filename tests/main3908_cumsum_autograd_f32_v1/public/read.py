#!/usr/bin/env python3
"""Pure complete public AD qualification from the saved real frames and fixed Torch."""
import argparse
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
import gates
import invocations as I
import population
import private_reference
import reference_preparation
import transcript

def worker(env,records,side,row,expected_prerequisites,invocation_pin,context,preparation_id):
    raw=env["inputs"].bind(records/side/"report.json",row["report"]);r=C.decode(raw)
    C.need(r["schema"]=="heptatorch.cumsum-ad-f32.public-worker.v1"
           and r["status"]=="OBSERVED_COMPLETE_PUBLIC_CUMSUM_AD_WORKER"
           and r["side"]==side and r["source"]==C.SOURCE and r["contract"]==env["contract"]
           and r["invocation"]==invocation_pin and r["context"]==context
           and C.canonical(r["prerequisites"])==C.canonical(expected_prerequisites)
           and r["complete_original_private_preparation"]==preparation_id
           and r["historical_AD_qualification_transferred"] is False
           and r["cleanup_errors"]==[] and "failure" not in r,
           "complete actual worker and all unchanged prerequisite identities")
    specs=population.cases();census=population.validate(specs)
    C.need(C.canonical(r["census"])==C.canonical(census)
           and len(r["cases"])==len(specs),"entire fixed new public population")
    C.need(r["native_execution"]==("NOT_ENTERED" if side=="reference" else "COMPLETE_PUBLIC_CASES_RETURNED")
           and r["Torch_execution"]==("COMPLETE_ORIGINAL_REFERENCE_RETURNED" if side=="reference" else "NOT_ENTERED"),
           "native worker and independent reference execution domains stay separate")
    cases=[]
    for expected,saved in zip(specs,r["cases"]):
        C.need(saved["index"]==expected["index"] and saved["name"]==expected["name"]
               and saved["status"]=="OBSERVED","complete ordered case roster")
        raw_case=env["inputs"].bind(records/side/("case-%03d.json"%expected["index"]),saved["identity"])
        case=C.decode(raw_case)
        C.need(case["schema"]=="heptatorch.cumsum-ad-f32.public-case.v1"
               and case["status"]=="OBSERVED" and case["source"]==C.SOURCE and case["side"]==side
               and C.canonical(case["spec"])==C.canonical(expected)
               and case["complete_observed"]["status"]=="PASS_OBSERVED_COMPLETE_CUMSUM_AD_ACTIONS",
               "each entire original spec and completed observation")
        if side=="reference":
            C.need(case["first_frame"] is None and case["last_frame"] is None
                   and case["complete_snapshots"]==[],"independent Torch has no native transcript")
        cases.append(case)
    C.recorded_inputs(env,r["complete_inputs"])
    return r,cases,C.identity(raw)

def controls(env,worker,main,foreign,last_case_frame):
    names=env["config"]["host_control_names"]
    rows=worker["host_controls"];extent=worker["host_control_frames"]
    C.need(len(rows)==len(names) and [r["name"] for r in rows]==names
           and worker["host_control_cleanup_errors"]==[] and "host_control_failure" not in worker,
           "all complete actual host refusals and cleanup")
    C.need(extent["main_first"]==last_case_frame
           and extent["foreign_first"]==1
           and extent["main_last"]<=len(main["rows"]) and extent["foreign_last"]<=len(foreign["rows"]),
           "exact host-control frame boundaries before each original Owner EOF")
    errors=["TypeError","TypeError","OverflowError","OverflowError","RuntimeError","ValueError"]
    for name,kind,row in zip(names,errors,rows):
        C.need(row["name"]==name and row["status"]=="OBSERVED_EXACT_HOST_REFUSAL"
               and type(row["first_frame"]) is type(row["last_frame"]) is int
               and extent["main_first"]<=row["first_frame"]==row["last_frame"]<=extent["main_last"]
               and row["native_requests"]==0 and row["exception"]["type"]==kind
               and type(row["exception"]["message"]) is str
               and type(row["exception"]["traceback"]) is str and row["exception"]["traceback"],
               "real typed host error, complete traceback, and zero extra native frames")
    cmds=[cmd for frame in main["rows"][extent["main_first"]:extent["main_last"]]
          for cmd in frame["commands"]]
    others=[cmd for frame in foreign["rows"][extent["foreign_first"]:extent["foreign_last"]]
            for cmd in frame["commands"]]
    C.need(sum(c[0]==1 for c in cmds)==2 and sum(c[0]==193 for c in cmds)==1
           and all(c[0] in (1,13,41,193) for c in cmds)
           and sum(c[0]==1 for c in others)==1 and all(c[0] in (1,13,41) for c in others),
           "all and only actual source/closed/source-result and foreign-Owner setup")
    return dict(complete_refusals=rows,complete_frame_extent=extent)

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository","records","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--contract-sha256",required=True);a=p.parse_args()
    forbidden=[]
    def audit(event,args):
        bad=(event in ("subprocess.Popen","os.system","os.posix_spawn","os.fork","ctypes.dlopen","ctypes.dlsym")
             or event.startswith("socket.")
             or event=="import" and args and (args[0]=="torch" or args[0].startswith("torch.")))
        if bad:
            forbidden.append(dict(event=event,arguments=repr(args)))
            raise RuntimeError("pure saved readback refuses execution: "+event)
    sys.addaudithook(audit)
    out=a.output.absolute();C.need(out.resolve()==out and not out.exists(),"fresh pure readback")
    out.mkdir(parents=True)
    result=dict(schema="heptatorch.cumsum-ad-f32.public-complete-readback.v1",status="FAIL",
        native_executed_by_reader=False,Torch_executed_by_reader=False,numerical_qualified=False,
        historical_AD_qualification_inherited=False,sides={},forbidden_attempts=forbidden)
    env=None
    try:
        env=C.load(a.repository,a.contract_sha256);records=a.records.absolute()
        invocation,invocation_pin,prerequisites=gates.prerequisites(env,records)
        paths=invocation["paths"];context=invocation["context"];bound=prerequisites["complete_build"]
        env["installed_root"]=prerequisites["complete_installation"]["package_root"]
        prep=reference_preparation.read(env,Path(paths["reference_preparation"]))
        prep_raw=env["inputs"].bind(records/"complete-private-preparation.json")
        C.need(C.canonical(prep)==C.canonical(C.decode(prep_raw)),"whole unchanged original six-process preparation")
        prep_id=C.identity(prep_raw)
        raw=env["inputs"].bind(records/"attempt.json");attempt=C.decode(raw)
        C.need(attempt["schema"]=="heptatorch.cumsum-ad-f32.public-attempt.v1"
               and attempt["status"]=="OBSERVED_COMPLETE_PUBLIC_CUMSUM_AD_ATTEMPT"
               and attempt["source"]==C.SOURCE and attempt["contract_sha256"]==env["contract_sha256"]
               and attempt["invocation"]==invocation_pin and attempt["context"]==context
               and attempt["census"]==population.validate(population.cases())
               and attempt["historical_AD_qualification_inherited"] is False
               and attempt["native_execution"]=="COMPLETE_BOTH_PUBLIC_OWNERS_RETURNED"
               and attempt["Torch_execution"]=="COMPLETE_INDEPENDENT_FIXED_TORCH_RETURNED"
               and "failure" not in attempt,"entire independently supervised attempt with no hidden failure")
        expected=gates.identities(prerequisites)
        C.need(C.canonical(attempt["prerequisites"])==C.canonical(expected),"whole prerequisite join")
        source_process=I.receipt(env,records,"source",I.source_argv(env,records),env["config"]["source_timeout_seconds"])
        C.need(C.canonical(source_process)==C.canonical(attempt["complete_source_process"]),
               "fresh actual isolated SOURCE process precedes every numerical worker")
        wanted=[dict(source_process,status="COMPLETE_ORIGINAL_SUPERVISOR_RETURNED")]
        C.need([r["side"] for r in attempt["workers"]]==["reference","a","b"],"exact independent reference then both images")
        workers={};cases={};processes={}
        for row in attempt["workers"]:
            side=row["side"];name="worker-"+side;argv=I.worker_argv(env,records,side,prep)
            timeout=env["config"]["reference_timeout_seconds" if side=="reference" else "native_side_timeout_seconds"]
            process=I.receipt(env,records,name,argv,timeout)
            C.need(row["name"]==name and row["argv"]==argv and row["timeout_seconds"]==timeout
                   and row["status"]=="COMPLETE_WORKER_RETURNED"
                   and C.canonical(row["process"])==C.canonical(process)
                   and C.canonical(row)==C.canonical(C.decode(env["inputs"].bind(records/("saved-worker-"+side+".json")))),
                   "every complete original process, argv, EOF, timeout and stored worker identity")
            r,values,pin=worker(env,records,side,row,expected,invocation_pin,context,prep_id)
            workers[side]=r;cases[side]=values;processes[side]=process
            wanted.append(dict(process,status="COMPLETE_ORIGINAL_SUPERVISOR_RETURNED"))
        C.need(C.canonical(attempt["processes"])==C.canonical(wanted),
               "all four original processes in exact order, with no omitted or extra child")
        reference_process=processes["reference"]
        result["complete_independent_reference_custody"]=private_reference.read(env,records/"reference",
            records/"processes/worker-reference",reference_process["receipt"],
            reference_process["intent"]["argv"],env["config"]["reference_timeout_seconds"])
        result["source"]=C.SOURCE;result["contract"]=env["contract"];result["original_attempt"]=C.identity(raw)
        for side in ("a","b"):
            pid=processes[side]["receipt"]["pid"]
            main_frames=transcript.read(env,records/side/"runtime",side,bound,pid)
            foreign_frames=transcript.read(env,records/side/"foreign-Owner-control",side,bound,pid)
            C.need(main_frames["complete_runtime"]["child_pid"]!=foreign_frames["complete_runtime"]["child_pid"],
                   "foreign Owner is a distinct actual live child")
            C.need(main_frames["rows"] and foreign_frames["rows"]
                   and main_frames["rows"][0]["commands"]==main_frames["rows"][0]["records"]==[]
                   and foreign_frames["rows"][0]["commands"]==foreign_frames["rows"][0]["records"]==[],
                   "original Runtime constructor performs one complete empty Owner handshake")
            compared=[];last=1
            for actual,reference in zip(cases[side],cases["reference"]):
                C.need(actual["first_frame"]==last,"all case frame intervals are contiguous")
                compared.append(transcript.case(actual,reference,main_frames["rows"]))
                last=actual["last_frame"]
            extra=controls(env,workers[side],main_frames,foreign_frames,last)
            C.need(sum(r["actual_cumsum_calls"] for r in compared)==32
                   and sum(r["actual_backward_calls"] for r in compared)==87
                   and main_frames["opcode_counts"].get(193)==33
                   and main_frames["opcode_counts"].get(57)==87
                   and foreign_frames["opcode_counts"].get(193,0)==0,
                   "entire current population plus the distinct public Owner setup; no sampled numerical count")
            result["sides"][side]=dict(cases=compared,actual_host_controls=extra,
                complete_main_Owner=main_frames["proof"],complete_foreign_Owner=foreign_frames["proof"])
        for suffix in ("before","after"):
            C.need(C.canonical(C.decode(env["inputs"].bind(records/("complete-build-"+suffix+".json"))))==
                   C.canonical(bound),"entire same source/tool/ELF/stack admission before and after real execution")
        for name,initial in (("resource_before",True),("resource_after",False)):
            r=attempt[name];disk=(22 if initial else 2)*(1<<30);memory=(3 if initial else 2)*(1<<30)
            C.need(r["disk_floor"]==disk and r["memory_floor"]==memory
                   and type(r["disk_free"]) is type(r["memory_available"]) is int
                   and r["disk_free"]>=disk and r["memory_available"]>=memory,
                   "unchanged original resource predicates")
        C.recorded_inputs(env,attempt["complete_inputs"]);env["inputs"].finish()
        C.need(not forbidden and "torch" not in sys.modules,"pure readback used no native/Torch/network/FFI execution")
        result.update(status="PASS_COMPLETE_PUBLIC_CUMSUM_AD_F32_CURRENT64",numerical_qualified=True,
            cases_per_side=30,case_cumsum_calls_both_sides=64,backward_calls_both_sides=174,
            whole_original224_per_side=224,complete_original224=prerequisites["complete_original224"],
            complete_candidate_admission_identity=C.identity(C.canonical(bound).encode()),
            all_complete_inputs_unchanged=True)
    except BaseException as e:result["failure"]=C.error(e)
    if env is not None:
        result["complete_inputs"]=dict(env["inputs"].rows)
        C.bounded_save(env,out/"report.json",result)
    else:C.save(out/"report.json",result)
    print(result["status"],flush=True)
    return 0 if result["numerical_qualified"] else 1

if __name__=="__main__":raise SystemExit(main())
