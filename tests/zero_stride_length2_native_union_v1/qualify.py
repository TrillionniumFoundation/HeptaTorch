#!/usr/bin/env python3
"""Qualify the exact union of first64 and all independent complete worker runs."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
FILES=("README.md","qualify.py")
SUPPORT_SHA="068b5f842b2294710b7728db23fcb1e6999c5681f9dc302d65bb1262a4367397"
DRIVER_PINS={
 "README.md":"b88ab43221ccb3c0a8ec952215e33598192be67fe6413f0fd16407c62615c6f5",
 "run.py":"66abba6fc487a5c1a44cad01a5975db275b226e556b69c3b2121b457741f7f08",
 "worker.py":"d2afd8bbf106486199b211d9ecf5a4dba54e9fbb6f26395d54e0452f56a96c0a",
}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("first","parallel","driver","repository","binary","build-report","reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--workers",type=int,required=True)
    args=parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):
        raise AssertionError("isolated no-site complete union qualification")
    first=args.first.resolve(strict=True);producer=first/"producer"
    path=producer/"boundary/support.py";raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SUPPORT_SHA:raise AssertionError("whole unchanged original boundary support")
    B=types.ModuleType("boundary215_union_frozen_support");B.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),B.__dict__)
    own={name:B.identity(HERE/name) for name in FILES}
    B.need({str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file()}==set(FILES),"complete union reader population")
    driver=args.driver.resolve(strict=True)
    B.need({str(p.relative_to(driver)) for p in driver.rglob("*") if p.is_file()}==set(DRIVER_PINS),"complete frozen parallel driver population")
    for name,pin in DRIVER_PINS.items():B.need(B.identity(driver/name)["sha256"]==pin,"whole published parallel driver")
    W=B.load(driver/"worker.py","boundary215_union_parallel_reader",DRIVER_PINS["worker.py"])
    parallel_files=W.inventory();frozen=W.verify_frozen(producer)
    _,admission=W.adapt(B.read(producer/"boundary/live.py"))
    admission.update(driver_files=parallel_files,frozen_boundary_files=frozen)
    W.assignment(0,args.workers)
    outer_inventory=B.document(B.read(first/"producer-manifest.json"))
    B.need({str(p.relative_to(producer)) for p in producer.rglob("*") if p.is_file()}==set(outer_inventory)
        and {name:B.identity(producer/name) for name in outer_inventory}==outer_inventory,"all exact shared original producers")
    c=B.context(producer/"core",producer/"profile.py",producer/"inherited")
    scope_inventory=c.inventory()
    inner_inventory={"boundary/"+name:pin for name,pin in frozen.items()}
    inner_inventory.update(scope_inventory)
    inner_inventory.update({name:B.identity(producer/name) for name in ("model.py","supervisor.py")})
    repository=args.repository.resolve(strict=True);binary=args.binary.resolve(strict=True)
    build_path=args.build_report.resolve(strict=True);reference_path=args.reference.resolve(strict=True)
    output=args.output.absolute();output.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.length2-boundary215.complete-parallel-union.v1",status="RUNNING",
        total_cases=29920,total_batches=484,workers=args.workers,reader_files=own,
        parallel_adapter=admission,producer_files=inner_inventory,source_sha256=B.SOURCE_SHA,
        native_sha256=B.NATIVE_SHA,functions=1999,native_spawned_by_union_reader=0,
        torch_imported_by_union_reader=False,full29920_qualification_complete=False,
        full_pytorch_rewrite_complete=False,automatic_backward=False,
        exhaustive_all_inputs_or_all_geometries_proof=False)
    try:
        build=c.bind_build(repository,build_path,binary)
        lines,reference,specs=B.bind_reference(reference_path,producer/"model.py")
        plan=B.batches(specs);seen_batches={};seen_cases=set();totals=collections.Counter()
        process_records=[];archive_records=[];all_frames=all_owners=all_events=0
        groups=[(None,first,plan[:1])]
        groups.extend((i,args.parallel.resolve(strict=True)/("worker-"+str(i)),
            [batch for batch in plan if batch["index"]>0 and (batch["index"]-1)%args.workers==i])
            for i in range(args.workers))
        first_identity=B.identity(first/"first.json")
        for worker,root,assigned in groups:
            is_first=worker is None;record=root/"record"
            outer_path=root/("first.json" if is_first else "report.json")
            phase_path=record/("phase-first.json" if is_first else "report.json")
            process=root/"processes/first" if is_first else root/"process"
            outer=B.document(B.read(outer_path));phase=B.document(B.read(phase_path))
            receipt=B.document(B.read(process/"runner.json"))
            expected_outer="PASS_SUPERVISED_FIRST64_BOUNDARY_BATCH_ONLY" if is_first else "PASS_SUPERVISED_ASSIGNED_BOUNDARY215_NATIVE_AND_RAW_REPLAYS"
            expected_phase="PASS_FIXED_FIRST64_NATIVE_REPLAY_BATCH_ONLY" if is_first else "PASS_ASSIGNED_BOUNDARY215_NATIVE_AND_COMPLETE_RAW_REPLAYS"
            B.need(outer["status"]==expected_outer and phase["status"]==expected_phase
                and outer["full29920_qualification_complete"] is False and phase["full29920_qualification_complete"] is False,
                "each actual accepted complete subset retains its honest scope")
            B.need(outer["producer_files"]==outer_inventory and phase["producer_files"]==inner_inventory
                and outer["source_sha256"]==phase["source_sha256"]==B.SOURCE_SHA
                and outer["native_sha256"]==phase["native_sha256"]==B.NATIVE_SHA,
                "all subsets use one complete exact source and native image")
            B.need(phase["build"]==build and phase["reference"]==reference
                and phase["full_build_bound_before_and_after"] is True
                and phase["complete_private_reference_bound_before_and_after"] is True
                and phase["all_completed_batches_sealed"] is True
                and phase["all_completed_batches_pure_replayed"] is True,
                "every worker preserves full before/after source, build, reference, sealing and replay admission")
            B.need(outer["phase_report"]==B.identity(phase_path)
                and outer["process_receipt"]==B.identity(process/"runner.json")
                and outer["complete_process_tree_and_streams"] is True,"complete phase and supervisor receipt binding")
            expected=[str(Path(sys.executable).resolve()),"-I","-S","-B",
                str(producer/"boundary/live.py") if is_first else str(driver/"worker.py"),
                "--producer",str(producer),"--repository",str(repository),"--binary",str(binary),
                "--build-report",str(build_path),"--reference",str(reference_path),"--record",str(record)]
            expected.extend(["--phase","first"] if is_first else ["--worker-id",str(worker),"--workers",str(args.workers)])
            B.need(receipt["argv"]==expected and receipt["timeout_seconds"]==(7200 if is_first else 172800)
                and receipt["started"] is True and receipt["exit_code"]==0
                and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
                and not receipt.get("execution_error") and not receipt["cleanup_errors"]
                and not receipt["running_descendants_after_cleanup"] and not receipt["terminated_process_groups"],
                "exact full worker command and clean whole process-tree completion")
            for stream in ("stdout","stderr"):
                B.need(B.identity(process/("runner."+stream))==dict(bytes=receipt[stream+"_bytes"],sha256=receipt[stream+"_sha256"]),"every complete successful worker stream")
            B.need(receipt["stderr_bytes"]==0,"successful workers have empty complete stderr")
            if not is_first:
                assignment=W.assignment(worker,args.workers)
                B.need(outer["parallel_assignment"]==phase["parallel_assignment"]==assignment
                    and outer["parallel_adapter"]==phase["parallel_adapter"]==admission
                    and outer["first_report"]==first_identity,"exact worker assignment, reversible adapter and actual first64 dependency")
            checkpoints=phase["checkpoints"]
            B.need(len(checkpoints)==len(assigned) and [x["batch"] for x in checkpoints]==assigned,
                "exact assigned batch order, population and unchanged case indices")
            phase_totals=collections.Counter();phase_frames=phase_owners=0
            for batch,checkpoint in zip(assigned,checkpoints):
                index=batch["index"];name=batch["name"];count=len(batch["indices"])
                B.need(index not in seen_batches and not seen_cases.intersection(batch["indices"]),"no repeated batch or case")
                cp_path=record/"checkpoints"/(name+".json")
                B.need(B.document(B.read(cp_path))==checkpoint and checkpoint["status"]=="PASS_COMPLETE_BOUNDARY_BATCH_NATIVE_AND_PURE_REPLAY"
                    and checkpoint["producer_files"]==inner_inventory and checkpoint["reference_observations"]==reference["observations"]
                    and checkpoint["source_sha256"]==B.SOURCE_SHA and checkpoint["native_sha256"]==B.NATIVE_SHA,"whole actual immutable batch checkpoint")
                if not is_first:B.need(checkpoint["parallel_assignment"]==assignment and checkpoint["parallel_adapter"]==admission,"all batch provenance binds the exact executed adapter")
                batch_path=record/checkpoint["batch_report"]
                B.need(checkpoint["batch_report"]=="reports/"+name+".json"
                    and B.identity(batch_path)==checkpoint["batch_report_identity"],"whole actual batch report")
                batch_report=B.document(B.read(batch_path));child=batch_report["child"];final=child["final"]
                B.need(batch_report["status"]==checkpoint["status"] and batch_report["batch"]==batch
                    and batch_report["native_batch_executed"] is True and batch_report["pure_replay_spawned_children"]==0
                    and all(batch_report[key] is True for key in ("original_capture_and_ReplaySession_unmodified",
                        "all_original_Owner_release_predicates_used","all_raw_files_consumed","actual_gradient_words_compared",
                        "native_input_storage_bytes_and_versions_unchanged","native_noAD_seed_and_export_metadata_checked_separately")),
                    "every immutable original native, numerical, Owner and pure replay predicate was required")
                B.need(child["name"]==child["path"]==name and child["geometry_index"]==index
                    and child["exit_code"]==0 and child["native_sha256"]==B.NATIVE_SHA
                    and final["batch_index"]==index and final["case_indices"]==batch["indices"]
                    and final["all_cases_passed"] is True and [x["index"] for x in final["cases"]]==batch["indices"],
                    "all actual native cases and terminal identities in exact original order")
                input_path=record/"inputs"/(name+".jsonl")
                B.need(B.read(input_path)==b"".join(lines[i] for i in batch["indices"])
                    and B.identity(input_path)==batch_report["actual_reference_lines"],"complete unchanged actual reference rows for this exact native batch")
                case_totals=collections.Counter()
                for case in final["cases"]:
                    i=case["index"];row=B.document(lines[i]);case_totals.update(case["counts"])
                    B.need(case["reference_raw_identity"]==dict(bytes=len(lines[i]),sha256=B.sha(lines[i]))
                        and case["actual_gradient_sha256"]==B.sha(bytes.fromhex(row["outputs"]["gradient"]["logical_raw"]))
                        and case["frames"]==15 and case["owners"]==52 and case["events"]==67
                        and case["full_reference_words_and_input_preservation"] is True
                        and case["complete_Owner_rollback_and_reclamation"] is True,
                        "every original reference word, frame, Owner, rollback and reclamation case remains present")
                B.need(dict(case_totals)==final["actual_counts"]==checkpoint["actual_counts"]
                    and final["frames"]==child["frames"]==checkpoint["frames"]==15*count
                    and final["owner_observations"]==child["owner_observations"]==checkpoint["owner_observations"]==52*count
                    and final["ordered_events"]==67*count,"all per-case and per-batch numerical denominators")
                archive=checkpoint["archive"]
                B.need(archive["file"]=="sealed/"+name+".tar.gz" and archive["manifest"]=="manifests/"+name+".json","exact fixed archive and manifest paths")
                archive_raw=B.read(record/archive["file"])
                B.need(len(archive_raw)==archive["bytes"] and B.sha(archive_raw)==archive["sha256"]
                    and hashlib.sha1(b"blob "+str(len(archive_raw)).encode()+b"\0"+archive_raw).hexdigest()==archive["git_blob_sha1"]
                    and B.identity(record/archive["manifest"])==archive["manifest_identity"],"whole actual sealed archive bytes and Git object identity")
                members=B.document(B.read(record/archive["manifest"]));files=batch_report["files"]
                B.need(set(members)==set(files)|{"inputs/"+name+".jsonl","reports/"+name+".json"}
                    and all(members[k]==v for k,v in files.items()) and len(members)==archive["files"]
                    and sum(v["bytes"] for v in members.values())==archive["uncompressed_bytes"],"all and only complete original raw/input/report manifest members")
                B.need(all(not Path(k).is_absolute() and ".." not in Path(k).parts for k in members),"all sealed member paths are local and explicit")
                archive_records.append(dict(batch=index,worker=worker,record=str(record),checkpoint=B.identity(cp_path),
                    archive=archive,batch_report=checkpoint["batch_report_identity"],cases=count))
                seen_batches[index]=batch;seen_cases.update(batch["indices"])
                phase_totals.update(case_totals);phase_frames+=15*count;phase_owners+=52*count;all_events+=67*count
            completed=sum(len(x["indices"]) for x in assigned)
            B.need(outer["completed_cases"]==phase["completed_cases"]==completed
                and outer["completed_batches"]==phase["completed_batches"]==len(assigned)
                and outer["actual_counts"]==phase["actual_counts"]==dict(phase_totals)
                and outer["frames"]==phase["frames"]==phase_frames
                and outer["owner_observations"]==phase["owner_observations"]==phase_owners,
                "every full outer/inner worker denominator equals all actual captured cases")
            totals.update(phase_totals);all_frames+=phase_frames;all_owners+=phase_owners
            process_records.append(dict(worker=worker,root=str(root),outer=B.identity(outer_path),
                phase=B.identity(phase_path),receipt=B.identity(process/"runner.json"),
                stdout=B.identity(process/"runner.stdout"),stderr=B.identity(process/"runner.stderr"),
                completed_cases=completed,completed_batches=len(assigned),actual_clean_exit_code=receipt["exit_code"]))
        B.need(sorted(seen_batches)==list(range(484)) and sorted(seen_cases)==list(range(29920))
            and [seen_batches[i] for i in range(484)]==plan,"all 484 original batches and all29920 original cases exactly once")
        expected_counts=dict(snapshots=388960,AD_base_snapshots=134640,AD_view_snapshots=134640,
            noAD_snapshots=119680,readonly_query_packets=149600,committed_views=29920,
            exported_gradients=29920,domain_refusals=0,late_vjp_rollbacks=29920,
            base_first_orders=14960,view_first_orders=14960,tensors_created=119680,tensors_released=119680)
        B.need(dict(totals)==expected_counts and all_frames==448800 and all_owners==1555840 and all_events==2004640,
            "complete 29920-case matrix frame/Owner/event/snapshot/numerical/release denominators")
        B.need(c.bind_build(repository,build_path,binary)==build,"complete image and source ancestry unchanged after whole union verification")
        _,after_reference,after_specs=B.bind_reference(reference_path,producer/"model.py")
        B.need(after_reference==reference and after_specs==specs and c.inventory()==scope_inventory
            and W.inventory()==parallel_files and W.verify_frozen(producer)==frozen
            and {name:B.identity(producer/name) for name in outer_inventory}==outer_inventory
            and {name:B.identity(HERE/name) for name in FILES}==own,"all complete reference, original and adapter source bytes unchanged")
        B.need("torch" not in sys.modules,"whole union verification imports no Torch")
        report.update(status="PASS_ALL_29920_BOUNDARY215_NATIVE_AND_COMPLETE_RAW_REPLAYS",
            completed_cases=29920,completed_batches=484,process_records=process_records,
            archives=sorted(archive_records,key=lambda x:x["batch"]),actual_counts=dict(totals),
            frames=all_frames,owner_observations=all_owners,ordered_events=all_events,build=build,reference=reference,
            full29920_qualification_complete=True,original24_not_modified=True,
            every_worker_complete_before_and_after_custody=True,full_union_build_and_reference_bound_before_and_after=True,
            every_sealed_archive_rehashed_completely=True,every_actual_case_gradient_digest_matches_whole_fresh_reference=True,
            all_original_Owner_capture_replay_predicates_unmodified=True,native_executed_by_accepted_workers=True)
    except BaseException as error:
        report.update(status="FAIL",error_type=type(error).__name__,error=str(error));raise
    finally:B.save(output/"report.json",report)
    print(json.dumps({key:report[key] for key in ("status","completed_cases","completed_batches","frames","owner_observations","ordered_events","actual_counts","full29920_qualification_complete")},sort_keys=True),flush=True)


if __name__=="__main__":main()
