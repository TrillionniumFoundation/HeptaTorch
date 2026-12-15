#!/usr/bin/env python3
"""Supervise one new recovery worker without rewriting any failed original attempt."""
import argparse
import json
import os
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding as R
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    names=("first","parallel-driver","admission","old-record","repository","binary","build-report",
           "reference","incident","quiescence","control-filesystem","prior-driver","previous-record","previous-incident","output")
    for name in names:parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--worker-id",type=int,required=True)
    args=parser.parse_args()
    R.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated complete recovery supervisor")
    os.umask(0o077)
    c=R.context(args.first/"producer",args.parallel_driver,args.admission,args.prior_driver);B=c.B
    sources=R.inventory(c);history=R.bind_history(c,args.incident,args.quiescence,args)
    first=B.document(B.read(args.first/"first.json"))
    B.need(first["status"]=="PASS_SUPERVISED_FIRST64_BOUNDARY_BATCH_ONLY"
        and first["completed_cases"]==64 and first["completed_batches"]==1
        and first["full29920_qualification_complete"] is False,"independent actual first64 qualification remains required")
    output=args.output.absolute();output.mkdir(parents=True,exist_ok=False)
    B.need(output.resolve().is_relative_to(Path("/data")),"all new recovery output is on the data filesystem")
    process_dir=output/"process";process_dir.mkdir()
    process=B.load(c.producer/"supervisor.py","recovery_original_process_supervisor",B.SUPERVISOR_SHA)
    report=dict(schema="heptatorch.boundary215.recovery-supervised.v1",status="RUNNING",
        worker_id=args.worker_id,workers=8,source_sha256=B.SOURCE_SHA,native_sha256=B.NATIVE_SHA,
        producer_inventory=sources,history=history,first_report=B.identity(args.first/"first.json"),
        old_worker_success_claimed=False,full29920_qualification_complete=False,full_pytorch_rewrite_complete=False)
    try:
        command=[sys.executable,"-I","-S","-B",str(HERE/"live.py")]
        for name in names:
            if name!="output":command.extend(["--"+name,str(getattr(args,name.replace("-","_")).resolve(strict=True))])
        command.extend(["--record",str(output/"record"),"--worker-id",str(args.worker_id)])
        receipt=process.execute(command,process_dir,172800,cwd=args.repository.resolve(strict=True),mirror_stderr=False)
        report["process_receipt"]=B.identity(process_dir/"runner.json")
        B.need(receipt["started"] is True and receipt["exit_code"]==0
            and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
            and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
            and not receipt.get("execution_error") and not receipt["cleanup_errors"]
            and not receipt["running_descendants_after_cleanup"] and not receipt["terminated_process_groups"],
            "actual complete successful new recovery process tree")
        for stream in ("stdout","stderr"):
            B.need(B.identity(process_dir/("runner."+stream))==dict(bytes=receipt[stream+"_bytes"],sha256=receipt[stream+"_sha256"]),"entire actual new recovery stream hashes")
        B.need(receipt["stderr_bytes"]==0,"empty successful new recovery stderr")
        phase_path=output/"record/report.json";phase=B.document(B.read(phase_path))
        B.need(phase["status"]=="PASS_ALL_ASSIGNED_BATCHES_WITH_EXPLICIT_RECOVERY_AND_COMPLETE_REPLAYS"
            and phase["worker_id"]==args.worker_id and phase["workers"]==8
            and phase["producer_inventory"]==sources and phase["history"]==history
            and phase["full_fresh_build_and_reference_bound_before_and_after"] is True
            and phase["all_complete_original_and_fresh_batches_pure_replayed"] is True
            and phase["all_new_archives_every_member_verified"] is True
            and phase["old_failure_and_unknown_reports_not_modified"] is True
            and phase["full29920_qualification_complete"] is False,
            "whole explicit new recovery scope and fresh custody")
        B.need(R.inventory(c)==sources and R.bind_history(c,args.incident,args.quiescence,args)==history,
            "all complete source and historical incident inputs unchanged")
        report.update(status="PASS_SUPERVISED_ASSIGNED_NATIVE215_RECOVERY_AND_ALL_RAW_REPLAYS",
            phase_report=B.identity(phase_path),completed_cases=phase["completed_cases"],completed_batches=phase["completed_batches"],
            recovered_original_cases=phase["recovered_original_cases"],fresh_native_cases=phase["fresh_native_cases"],
            frames=phase["frames"],owner_observations=phase["owner_observations"],ordered_events=phase["ordered_events"],
            actual_counts=phase["actual_counts"],complete_process_tree_and_streams=True,
            all_original_numerical_Owner_predicates_retained=True,old_failed_workers_not_requalified=True,
            original24_not_modified=True,automatic_backward=False,exhaustive_all_inputs_or_all_geometries_proof=False)
    except BaseException as error:
        report.update(status="FAIL_NEW_RECOVERY_SUPERVISION",error_type=type(error).__name__,error=str(error));raise
    finally:B.save(output/"report.json",report)
    print(json.dumps({key:report[key] for key in ("status","worker_id","completed_cases","completed_batches",
        "recovered_original_cases","fresh_native_cases","frames","owner_observations","full29920_qualification_complete")},sort_keys=True),flush=True)
if __name__=="__main__":main()
