#!/usr/bin/env python3
"""Stage exact producers and supervise the first batch or the remaining full matrix."""
import argparse
import json
import os
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import support as B


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("repository","binary","build-report","inherited","reference","model","supervisor","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--phase",choices=("first","remaining"),required=True)
    args=parser.parse_args()
    B.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
        "isolated no-site boundary supervisor")
    os.umask(0o077)
    repository=args.repository.resolve(strict=True);output=args.output.absolute()
    c=B.context(repository/"tests/original24_successor_scope_v1",
        repository/"tests/typed_view_vjp_zero_stride_v1/profile.py",args.inherited)
    sources=c.source_paths()
    sources.update({"boundary/"+name:HERE/name for name in B.FILES})
    sources.update({"model.py":args.model.resolve(strict=True),"supervisor.py":args.supervisor.resolve(strict=True)})
    B.need(B.identity(sources["model.py"])["sha256"]==B.MODEL_SHA
        and B.identity(sources["supervisor.py"])["sha256"]==B.SUPERVISOR_SHA,"complete independent model and original process supervisor")
    inventory={name:B.identity(path) for name,path in sources.items()}
    producer=output/"producer"
    if args.phase=="first":
        output.mkdir(parents=True,exist_ok=False)
        for name,path in sources.items():
            target=producer/name;target.parent.mkdir(parents=True,exist_ok=True)
            with target.open("xb") as stream:stream.write(B.read(path))
            target.chmod(0o644)
        B.save(output/"producer-manifest.json",inventory)
    else:
        B.need(B.document(B.read(output/"producer-manifest.json"))==inventory,"resume identical original and boundary producers")
        first=B.document(B.read(output/"first.json"))
        B.need(first["status"]=="PASS_SUPERVISED_FIRST64_BOUNDARY_BATCH_ONLY"
            and first["full29920_qualification_complete"] is False,"only the actual completed first batch is inherited")
    B.need({str(p.relative_to(producer)) for p in producer.rglob("*") if p.is_file()}==set(inventory)
        and {name:B.identity(producer/name) for name in inventory}==inventory,"all exact staged producer bytes")
    process=B.load(producer/"supervisor.py","boundary215_original_process_supervisor",B.SUPERVISOR_SHA)
    path=output/"processes"/args.phase;path.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.length2-boundary215.supervised.v1",status="RUNNING",phase=args.phase,
        producer_files=inventory,total_cases=29920,total_batches=484,
        source_sha256=B.SOURCE_SHA,native_sha256=B.NATIVE_SHA,full29920_qualification_complete=False,
        full_pytorch_rewrite_complete=False)
    destination=output/("first.json" if args.phase=="first" else "report.json")
    try:
        command=[sys.executable,"-I","-S","-B",str(producer/"boundary/live.py"),
            "--producer",str(producer),"--repository",str(repository),
            "--binary",str(args.binary.resolve(strict=True)),"--build-report",str(args.build_report.resolve(strict=True)),
            "--reference",str(args.reference.resolve(strict=True)),"--record",str(output/"record"),"--phase",args.phase]
        receipt=process.execute(command,path,7200 if args.phase=="first" else 172800,cwd=repository,mirror_stderr=False)
        report["process_receipt"]=B.identity(path/"runner.json")
        B.need(receipt["started"] is True and receipt["exit_code"]==0 and receipt["stdout_EOF"] is True
            and receipt["stderr_EOF"] is True and not receipt.get("timed_out") and not receipt.get("execution_error")
            and receipt["forced_cleanup"] is False and not receipt["cleanup_errors"]
            and not receipt["running_descendants_after_cleanup"],"whole clean supervised native and replay phase")
        for stream in ("stdout","stderr"):
            B.need(B.identity(path/("runner."+stream))==dict(bytes=receipt[stream+"_bytes"],sha256=receipt[stream+"_sha256"]),"entire actual supervised streams")
        B.need(receipt["stderr_bytes"]==0,"empty successful phase stderr")
        phase_path=output/"record"/("phase-first.json" if args.phase=="first" else "report.json")
        phase=B.document(B.read(phase_path))
        expected="PASS_FIXED_FIRST64_NATIVE_REPLAY_BATCH_ONLY" if args.phase=="first" else "PASS_ALL_29920_BOUNDARY215_NATIVE_AND_COMPLETE_RAW_REPLAYS"
        B.need(phase["status"]==expected and phase["full_build_bound_before_and_after"] is True
            and phase["complete_private_reference_bound_before_and_after"] is True
            and phase["all_completed_batches_sealed"] is True and phase["all_completed_batches_pure_replayed"] is True,
            "actual complete numerical, Owner, replay and sealed-evidence phase")
        B.need({name:B.identity(path) for name,path in sources.items()}==inventory
            and {name:B.identity(producer/name) for name in inventory}==inventory,"all live and staged source bytes unchanged")
        report.update(status="PASS_SUPERVISED_FIRST64_BOUNDARY_BATCH_ONLY" if args.phase=="first" else "PASS_SUPERVISED_ALL_29920_BOUNDARY215_NATIVE_AND_RAW_REPLAYS",
            phase_report=B.identity(phase_path),completed_cases=phase["completed_cases"],completed_batches=phase["completed_batches"],
            frames=phase["frames"],owner_observations=phase["owner_observations"],actual_counts=phase["actual_counts"],
            full29920_qualification_complete=args.phase=="remaining",complete_process_tree_and_streams=True,
            original24_not_modified=True,native_executed=True,automatic_backward=False,
            exhaustive_all_inputs_or_all_geometries_proof=False)
    except BaseException as error:
        report.update(status="FAIL",error_type=type(error).__name__,error=str(error));raise
    finally:B.save(destination,report)
    print(json.dumps({key:report[key] for key in ("status","completed_cases","completed_batches","frames","owner_observations","full29920_qualification_complete")},sort_keys=True),flush=True)


if __name__=="__main__":main()
