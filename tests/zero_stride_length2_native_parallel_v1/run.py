#!/usr/bin/env python3
"""Supervise one independent exact partition of the remaining 483 batches."""
import argparse
import json
import os
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import worker as W


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("first","repository","binary","build-report","reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--worker-id",type=int,required=True)
    parser.add_argument("--workers",type=int,required=True)
    args=parser.parse_args()
    W.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated no-site complete worker supervision")
    os.umask(0o077)
    first=args.first.resolve(strict=True);producer=first/"producer"
    own=W.inventory();frozen=W.verify_frozen(producer)
    B=types.ModuleType("boundary215_parallel_frozen_support");B.__file__=str(producer/"boundary/support.py")
    exec(compile(W.read(B.__file__),B.__file__,"exec",dont_inherit=True,optimize=0),B.__dict__)
    first_report=B.document(B.read(first/"first.json"))
    B.need(first_report["status"]=="PASS_SUPERVISED_FIRST64_BOUNDARY_BATCH_ONLY"
        and first_report["completed_cases"]==64 and first_report["completed_batches"]==1
        and first_report["full29920_qualification_complete"] is False,"actual supervised first64 checkpoint is required")
    inventory=B.document(B.read(first/"producer-manifest.json"))
    def verify():
        B.need({str(p.relative_to(producer)) for p in producer.rglob("*") if p.is_file()}==set(inventory)
            and {name:B.identity(producer/name) for name in inventory}==inventory,"complete shared read-only original producer population and bytes")
        B.need(W.inventory()==own and W.verify_frozen(producer)==frozen,"complete independent adapter and frozen boundary sources")
    verify()
    source,admission=W.adapt(W.read(producer/"boundary/live.py"))
    admission.update(driver_files=own,frozen_boundary_files=frozen)
    assignment=W.assignment(args.worker_id,args.workers)
    repository=args.repository.resolve(strict=True);output=args.output.absolute();output.mkdir(parents=True,exist_ok=False)
    process_dir=output/"process";process_dir.mkdir()
    process=B.load(producer/"supervisor.py","boundary215_original_process_supervisor",B.SUPERVISOR_SHA)
    report=dict(schema="heptatorch.length2-boundary215.parallel-supervised.v1",status="RUNNING",
        producer_files=inventory,parallel_adapter=admission,parallel_assignment=assignment,
        first_report=B.identity(first/"first.json"),total_cases=29920,total_batches=484,
        source_sha256=B.SOURCE_SHA,native_sha256=B.NATIVE_SHA,
        full29920_qualification_complete=False,full_pytorch_rewrite_complete=False)
    try:
        command=[sys.executable,"-I","-S","-B",str(HERE/"worker.py"),
            "--producer",str(producer),"--repository",str(repository),
            "--binary",str(args.binary.resolve(strict=True)),"--build-report",str(args.build_report.resolve(strict=True)),
            "--reference",str(args.reference.resolve(strict=True)),"--record",str(output/"record"),
            "--worker-id",str(args.worker_id),"--workers",str(args.workers)]
        receipt=process.execute(command,process_dir,172800,cwd=repository,mirror_stderr=False)
        report["process_receipt"]=B.identity(process_dir/"runner.json")
        B.need(receipt["started"] is True and receipt["exit_code"]==0
            and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
            and not receipt.get("timed_out") and not receipt.get("execution_error")
            and receipt["forced_cleanup"] is False and not receipt["cleanup_errors"]
            and not receipt["running_descendants_after_cleanup"],"whole clean supervised assigned native and replay phase")
        for stream in ("stdout","stderr"):
            B.need(B.identity(process_dir/("runner."+stream))==dict(bytes=receipt[stream+"_bytes"],sha256=receipt[stream+"_sha256"]),"complete actual worker streams")
        B.need(receipt["stderr_bytes"]==0,"empty successful worker stderr")
        phase_path=output/"record/report.json";phase=B.document(B.read(phase_path))
        B.need(phase["status"]=="PASS_ASSIGNED_BOUNDARY215_NATIVE_AND_COMPLETE_RAW_REPLAYS"
            and phase["parallel_assignment"]==assignment and phase["parallel_adapter"]==admission
            and phase["full_build_bound_before_and_after"] is True
            and phase["complete_private_reference_bound_before_and_after"] is True
            and phase["all_completed_batches_sealed"] is True and phase["all_completed_batches_pure_replayed"] is True
            and phase["full29920_qualification_complete"] is False,"entire assigned numerical, Owner, replay, source and reference qualification")
        verify()
        report.update(status="PASS_SUPERVISED_ASSIGNED_BOUNDARY215_NATIVE_AND_RAW_REPLAYS",
            phase_report=B.identity(phase_path),completed_cases=phase["completed_cases"],completed_batches=phase["completed_batches"],
            frames=phase["frames"],owner_observations=phase["owner_observations"],actual_counts=phase["actual_counts"],
            complete_process_tree_and_streams=True,native_executed=True,automatic_backward=False,
            original24_not_modified=True,exhaustive_all_inputs_or_all_geometries_proof=False)
    except BaseException as error:
        report.update(status="FAIL",error_type=type(error).__name__,error=str(error));raise
    finally:B.save(output/"report.json",report)
    print(json.dumps({key:report[key] for key in ("status","parallel_assignment","completed_cases","completed_batches","frames","owner_observations","full29920_qualification_complete")},sort_keys=True),flush=True)


if __name__=="__main__":main()
