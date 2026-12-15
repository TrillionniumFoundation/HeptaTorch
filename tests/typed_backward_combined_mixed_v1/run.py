#!/usr/bin/env python3
"""Supervise same-image automatic/VJP integration and complete pure physical replay."""
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import shared as S

SUPERVISOR_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("original220","original-package","reader","binary","build-report","reference","supervisor","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    S.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "isolated complete same-image integration coordinator")
    for name in ("original220","original_package","reader","binary","build_report","reference","supervisor"):
        setattr(args,name,getattr(args,name).resolve(strict=True))
    S.need(S.identity(args.supervisor)["sha256"]==SUPERVISOR_SHA,
           "whole frozen process-tree supervisor")
    supervisor=S.load(args.supervisor,"mixed2043_original_process_supervisor")
    producer=S.inventory(args.original220,args.reader)
    out=args.output.resolve()
    S.need(not out.is_relative_to(HERE) and not out.is_relative_to(args.original220),
           "new observations outside all original and current producer directories")
    out.mkdir(parents=True,exist_ok=False)
    paths={"mixed/"+n:HERE/n for n in S.LOCAL_FILES}
    paths.update({"original/"+n:args.original220/n for n in S.ORIGINAL_FILES})
    paths["build_binding.py"]=args.reader
    S.need(set(paths)==set(producer),"all and only complete execution producers")
    for name,path in paths.items():
        target=out/"producer"/name
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as stream:
            stream.write(S.read(path))
    S.need({n:S.identity(out/"producer"/n) for n in producer}==producer,
           "every complete actual staged execution source")
    staged=out/"producer"
    records=[]
    report=dict(schema="heptatorch.combined2043.mixed6-supervised.v1",status="RUNNING",
        producer_files=producer,supervisor=S.identity(args.supervisor),processes=records,
        integration_cases=6,original_reference_cases=136,
        full_original136_gate_executed=False,full_original24_matrix_executed=False,
        this_is_an_additional_integration_gate=True,full_pytorch_rewrite_complete=False)
    common=["--original220",str(staged/"original"),"--original-package",str(args.original_package),
            "--reader",str(staged/"build_binding.py")]
    def execute(label,arguments):
        destination=out/"processes"/label
        destination.mkdir(parents=True)
        result=supervisor.execute([sys.executable,"-I","-S","-B",str(staged/"mixed/worker.py"),*common,*arguments],
                                  destination,3600,cwd=args.supervisor.parents[1])
        records.append(dict(stage=label,receipt=str(destination/"runner.json"),
            receipt_identity=S.identity(destination/"runner.json")))
        S.need(result["started"] and result["exit_code"]==0 and result["stdout_EOF"] and result["stderr_EOF"]
               and not result.get("timed_out") and not result.get("execution_error")
               and not result["forced_cleanup"] and not result["cleanup_errors"]
               and not result["running_descendants_after_cleanup"],
               (label,"entire clean supervised execution"))
        for channel in ("stdout","stderr"):
            S.need(S.identity(destination/("runner."+channel))==
                   dict(bytes=result[channel+"_bytes"],sha256=result[channel+"_sha256"]),
                   "entire actual supervised stream")
    try:
        execute("native-mixed6",["--mode","native","--binary",str(args.binary),
            "--build-report",str(args.build_report),"--reference",str(args.reference),"--output",str(out/"native")])
        execute("replay-mixed6",["--mode","replay","--record",str(out/"native"),"--output",str(out/"replay.json")])
        native=json.loads(S.read(out/"native/report.json"))
        replay=json.loads(S.read(out/"replay.json"))
        S.need(native["status"]=="PASS_COMPLETE2043_MIXED6_NATIVE"
               and replay["status"]=="PASS_COMPLETE2043_MIXED6_PHYSICAL_REPLAY"
               and replay["native_record"]==S.identity(out/"native/report.json"),
               "both entire actual native and pure physical replay succeeded")
        keys=("mixed_counts","frames","owner_observations","ordered_events","integration_cases","explicit_output_fields")
        S.need(all(native[k]==replay[k] for k in keys),"all integration math/Owner/event denominators agree")
        S.need(S.inventory(args.original220,args.reader)==producer==
               {n:S.identity(staged/n) for n in producer}
               and S.identity(args.supervisor)==report["supervisor"],
               "all original/staged producer sources and full process supervisor remain unchanged")
        report.update(status="PASS_SUPERVISED2043_AUTOMATIC_AND_ALL_FIVE_EXPLICIT_INTEGRATION",
            source_sha256=S.SOURCE_SHA,native_sha256=S.NATIVE_SHA,native_executed=True,
            native_report=S.identity(out/"native/report.json"),replay_report=S.identity(out/"replay.json"),
            all_complete_native_and_physical_replay_predicates_passed=True,
            complete_build_and_fresh_reference_bound_before_and_after=True,
            **{k:native[k] for k in keys})
    except BaseException as error:
        report.update(status="FAIL",error_type=type(error).__name__,error=str(error))
        raise
    finally:
        S.dump(out/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","source_sha256","native_sha256",
        "mixed_counts","frames","owner_observations","ordered_events")},sort_keys=True),flush=True)

if __name__=="__main__":
    main()
