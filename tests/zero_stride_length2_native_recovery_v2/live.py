#!/usr/bin/env python3
"""Recover complete original batches and execute only missing exact batch indices."""
import argparse
import collections
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import signal
import sys
import tarfile
import time
import traceback
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding as R

def replay_complete(c,raw_root,child,files,rows,batch):
    B=c.B;reader=c.C.raw_reader;fw=c.C.framework
    before={name:B.file_record(raw_root/name) for name in files}
    for name,pin in files.items():
        reader.E.validate_file_record(pin)
        B.need({k:before[name][k] for k in ("bytes","sha256","mode")}=={k:pin[k] for k in ("bytes","sha256","mode")},"every original complete native file byte, mode and schema")
    reader.E.FILES.clear();began=time.monotonic()
    session=reader.ReplaySession(raw_root,child,files,B.NATIVE_SHA)
    run=fw.native.CapturedRun(fw.wire,fw.observe,None,raw_root/batch["name"],session=session,persist=False)
    final=c.G.execute_batch(run,rows,fw,batch);run.finish()
    B.need(session.check_reconstruction(run,final,batch["index"])==child,"whole unchanged original native/Owner/release reconstruction")
    B.need({str(Path(name).relative_to(raw_root)) for name in reader.E.FILES}==set(files),"all and only complete original batch raw files consumed")
    for name,pin in files.items():
        reader.E.compare_file_record(reader.E.FILES[str(raw_root/name)],pin)
        reader.E.read(raw_root/name,pin["sha256"])
        B.need(B.file_record(raw_root/name)==before[name],"every complete current physical raw file unchanged throughout recovery replay")
    return final,before,time.monotonic()-began

def fresh_native(c,binary,record,rows,batch):
    B=c.B;fw=c.C.framework;reader=c.C.raw_reader;began=time.monotonic()
    run=fw.native.CapturedRun(fw.wire,fw.observe,binary,record/batch["name"])
    try:
        final=c.G.execute_batch(run,rows,fw,batch);run.finish()
    except BaseException:
        try:
            if run.failure() is None:
                os.kill(run.session.pid,signal.SIGKILL)
                deadline=time.monotonic()+5
                while run.session.poll() is None and time.monotonic()<deadline:time.sleep(.01)
        except BaseException:pass
        raise
    files={str(p.relative_to(record)):B.file_record(p)
        for p in sorted((record/batch["name"]).rglob("*")) if p.is_file()}
    child=dict(name=batch["name"],path=batch["name"],geometry_index=batch["index"],
        frames=len(run.frames),owner_observations=len(run.owners),owner_objects=len(run.owner_objects),
        exit_code=run.session.poll(),native_sha256=run.session.binary_sha256,
        rollback_bytes=run.rollback_bytes,readonly_bytes=run.readonly_bytes,
        files={name:files[batch["name"]+"/"+name] for name in sorted(reader.PRINCIPAL)},final=final)
    B.need(set(child)==reader.PROCESS_FIELDS and child["exit_code"]==0 and child["native_sha256"]==B.NATIVE_SHA,
        "actual successful complete fresh native child")
    return child,files,time.monotonic()-began

def seal(c,record,batch,raw_root,files,extras):
    B=c.B
    sources={name:raw_root/name for name in files}
    for path in extras:
        name=str(path.relative_to(record));B.need(name not in sources,"unique complete archive member");sources[name]=path
    pins={name:B.file_record(path) for name,path in sources.items()}
    for name,pin in files.items():
        B.need({k:pins[name][k] for k in ("bytes","sha256","mode")}=={k:pin[k] for k in ("bytes","sha256","mode")},
            "sealed bytes exactly preserve every original captured native file")
    manifest=record/"manifests"/(batch["name"]+".json")
    B.save(manifest,dict(schema="heptatorch.boundary215.recovery-archive-files.v1",files=pins,
        original_native_files=files,original_native_record=str(raw_root),
        original_file_metadata_retained_without_fabricating_old_worker_success=True))
    sources[str(manifest.relative_to(record))]=manifest
    archive=record/"sealed"/(batch["name"]+".tar.gz");temporary=archive.with_suffix(".gz.partial")
    with temporary.open("xb") as stream:
        with gzip.GzipFile(fileobj=stream,mode="wb",mtime=0,compresslevel=6) as compressed:
            with tarfile.open(fileobj=compressed,mode="w|") as tar:
                for name,path in sorted(sources.items()):
                    raw=B.read(path);pin=B.file_record(path)
                    if name in pins:B.need(pin==pins[name],"every full archived source remains physically unchanged")
                    info=tarfile.TarInfo(name);info.size=len(raw);info.mode=pin["mode"];info.mtime=0
                    tar.addfile(info,io.BytesIO(raw))
        stream.flush();os.fsync(stream.fileno())
    os.rename(temporary,archive)
    archive_raw=B.read(archive)
    expected={name:B.file_record(path) for name,path in sources.items()}
    seen=set()
    with tarfile.open(archive,"r:gz") as tar:
        for member in tar.getmembers():
            B.need(member.isfile() and member.name in expected and member.name not in seen,"all and only regular unique whole archive members")
            raw=tar.extractfile(member).read();pin=expected[member.name]
            B.need(len(raw)==pin["bytes"] and B.sha(raw)==pin["sha256"] and member.mode==pin["mode"],"every complete archived member independently reread and verified")
            seen.add(member.name)
    B.need(seen==set(expected),"all full raw inputs, outputs, Owners, reports and manifest preserved")
    return dict(file=str(archive.relative_to(record)),bytes=len(archive_raw),sha256=B.sha(archive_raw),
        git_blob_sha1=hashlib.sha1(b"blob "+str(len(archive_raw)).encode()+b"\0"+archive_raw).hexdigest(),
        files=len(expected),uncompressed_bytes=sum(x["bytes"] for x in expected.values()),
        manifest=str(manifest.relative_to(record)),manifest_identity=B.identity(manifest),
        every_member_reopened_and_verified=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("first","parallel-driver","admission","old-record","repository","binary","build-report","reference","incident","quiescence","control-filesystem","prior-driver","previous-record","previous-incident","record"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--worker-id",type=int,required=True)
    args=parser.parse_args()
    R.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated complete recovery execution")
    R.need(args.worker_id in (0,1),"only the two actual interrupted recovery worker assignments")
    os.umask(0o077)
    record=args.record.absolute();record.mkdir(parents=True,exist_ok=False)
    for name in ("inputs","reports","manifests","sealed","checkpoints","decisions"):(record/name).mkdir()
    c=R.context(args.first/"producer",args.parallel_driver,args.admission,args.prior_driver);B=c.B;fw=c.C.framework
    producer_inventory=R.inventory(c);history=R.bind_history(c,args.incident,args.quiescence,args)
    old_record=args.old_record.resolve(strict=True);binary=args.binary.resolve(strict=True)
    report=dict(schema="heptatorch.boundary215.recovery-worker.v1",status="RUNNING",worker_id=args.worker_id,workers=8,
        total_cases=29920,total_batches=484,source_sha256=B.SOURCE_SHA,native_sha256=B.NATIVE_SHA,
        original_worker_record=str(old_record),producer_inventory=producer_inventory,history=history,
        old_failed_worker_is_not_marked_successful=True,full29920_qualification_complete=False,
        automatic_backward=False,full_pytorch_rewrite_complete=False,checkpoints=[])
    checkpoints=[];recovered=fresh=0;recovered_parallel=recovered_prior=0
    try:
        initial_capacity=R.capacity(record,args.control_filesystem)
        build=c.C.bind_build(args.repository,args.build_report,binary)
        lines,reference,specs=B.bind_reference(args.reference,c.producer/"model.py")
        plan=[batch for batch in B.batches(specs) if batch["index"]>0 and (batch["index"]-1)%8==args.worker_id]
        for index,raw in enumerate(lines):B.need(c.G.recipe(raw,fw)["index"]==index,"all29920 literal schemas before any native recovery")
        before=dict(status="PASS_COMPLETE_FRESH_BEFORE_BINDING",build=build,reference=reference,
            producer_inventory=producer_inventory,history=history,capacity=initial_capacity,
            all29920_literal_schemas_checked=True,assigned_batches=plan)
        B.save(record/"before-admission.json",before)
        report["before_admission"]=B.identity(record/"before-admission.json")
        for batch in plan:
            capacity=R.capacity(record,args.control_filesystem)
            B.need(batch["index"]==plan[len(checkpoints)]["index"],"exact original assigned batch sequence")
            rows=[c.G.recipe(lines[index],fw) for index in batch["indices"]]
            decision=c.A.admit(old_record,batch,boundary=B,replay=c.C.raw_reader,
                producer_files=c.producer_files,parallel_admission=c.parallel_admission,reference_lines=lines)
            if decision["kind"]=="FRESH_NATIVE_REQUIRED":
                old_decision=decision
                decision=c.V.admit(c,args.previous_record,batch,lines,build,reference,history)
                decision["original_parallel_admission"]=old_decision
            decision_path=record/"decisions"/(batch["name"]+".json");B.save(decision_path,decision)
            input_path=record/"inputs"/(batch["name"]+".jsonl")
            with input_path.open("xb") as stream:
                for index in batch["indices"]:stream.write(lines[index])
                stream.flush();os.fsync(stream.fileno())
            if decision["kind"]=="REPLAY_EXISTING_COMPLETE_NATIVE_BATCH":
                mode="old-complete-replayed";raw_root=Path(decision["original_record"]).resolve(strict=True)
                child=decision["child"];files=decision["files"];native_seconds=None
                recovered+=len(batch["indices"])
                origin=decision.get("capture_origin","original-parallel")
                if origin=="interrupted-recovery-v1-fresh-native":recovered_prior+=len(batch["indices"])
                else:
                    B.need(origin=="original-parallel","exact complete prior capture origin")
                    recovered_parallel+=len(batch["indices"])
            else:
                B.need(decision["kind"]=="FRESH_NATIVE_REQUIRED","explicit complete admission or exact fresh rerun")
                mode="fresh-native";raw_root=record;origin="current-recovery-v2-fresh-native"
                child,files,native_seconds=fresh_native(c,binary,record,rows,batch)
                fresh+=len(batch["indices"])
            final,current_files,replay_seconds=replay_complete(c,raw_root,child,files,rows,batch)
            B.need(B.read(input_path)==b"".join(lines[index] for index in batch["indices"]),"all actual fixed reference rows preserved")
            path=record/"reports"/(batch["name"]+".json")
            batch_report=dict(schema="heptatorch.boundary215.recovered-complete-batch.v1",
                status="PASS_COMPLETE_NATIVE_BATCH_UNDER_NEW_RECOVERY_REPLAY",batch=batch,mode=mode,capture_origin=origin,
                child=child,files=files,evidence_root=str(raw_root),current_physical_files=current_files,
                source_sha256=B.SOURCE_SHA,native_sha256=B.NATIVE_SHA,
                actual_reference_lines=B.identity(input_path),before_admission=report["before_admission"],
                recovery_admission=B.identity(decision_path),native_seconds=native_seconds,pure_replay_seconds=replay_seconds,
                original_capture_and_ReplaySession_unmodified=True,original_boundary_gate_unmodified=True,
                all_original_Owner_release_predicates_used=True,all_raw_files_consumed=True,
                actual_gradient_words_compared=True,native_input_storage_bytes_and_versions_unchanged=True,
                exact_original_request_response_EOF_and_native_exit_revalidated=True,
                old_worker_success_claimed=False,new_native_process_executed=mode=="fresh-native",
                pure_replay_spawned_children=0,capacity_admission=capacity)
            B.save(path,batch_report)
            archive=seal(c,record,batch,raw_root,files,[input_path,path,decision_path])
            checkpoint=dict(schema="heptatorch.boundary215.recovery-checkpoint.v1",status=batch_report["status"],
                batch=batch,mode=mode,capture_origin=origin,source_sha256=B.SOURCE_SHA,native_sha256=B.NATIVE_SHA,
                producer_inventory=producer_inventory,reference_observations=reference["observations"],
                batch_report=str(path.relative_to(record)),batch_report_identity=B.identity(path),
                archive=archive,actual_counts=final["actual_counts"],frames=child["frames"],
                owner_observations=child["owner_observations"],ordered_events=final["ordered_events"],
                original_worker_failure_preserved=True,pure_replay_spawned_children=0)
            checkpoint_path=record/"checkpoints"/(batch["name"]+".json")
            B.save(checkpoint_path,checkpoint);checkpoints.append(checkpoint)
            created=list((record/batch["name"]).rglob("*")) if mode=="fresh-native" else []
            created.extend([input_path,path,decision_path,checkpoint_path,record/archive["manifest"],record/archive["file"]])
            allocated=sum(p.stat().st_blocks*512 for p in created if p.is_file())
            B.need(allocated<=R.BATCH_BUDGET,"actual new batch allocation stays inside its conservative storage margin")
            progress=dict(status="RECOVERY_BATCH_COMPLETE_NATIVE_AND_FULL_PURE_REPLAY",worker_id=args.worker_id,
                batch=batch["index"],mode=mode,completed_batches=len(checkpoints),
                completed_cases=recovered+fresh,recovered_original_cases=recovered,fresh_native_cases=fresh,
                total_cases=29920,archive_bytes=archive["bytes"],archive_sha256=archive["sha256"],new_allocated_bytes=allocated)
            with (record/"progress.jsonl").open("a") as stream:
                stream.write(json.dumps(progress,sort_keys=True)+"\n");stream.flush();os.fsync(stream.fileno())
            print(json.dumps(progress,sort_keys=True),flush=True)
        after_build=c.C.bind_build(args.repository,args.build_report,binary)
        _,after_reference,after_specs=B.bind_reference(args.reference,c.producer/"model.py")
        B.need(after_build==build and after_reference==reference and after_specs==specs,"entire fresh before/after native source/build and private reference binding")
        B.need(R.inventory(c)==producer_inventory and R.bind_history(c,args.incident,args.quiescence,args)==history,
            "all original producers, recovery sources and historical failure evidence unchanged")
        B.save(record/"after-admission.json",dict(status="PASS_COMPLETE_FRESH_AFTER_BINDING",
            build=after_build,reference=after_reference,producer_inventory=producer_inventory,history=history))
        totals=collections.Counter()
        for checkpoint in checkpoints:totals.update(checkpoint["actual_counts"])
        completed=recovered+fresh
        B.need(completed==sum(len(x["indices"]) for x in plan) and len(checkpoints)==len(plan)
            and [x["batch"] for x in checkpoints]==plan,"all original assigned cases and batches exactly once")
        B.need(sum(x["frames"] for x in checkpoints)==15*completed
            and sum(x["owner_observations"] for x in checkpoints)==52*completed
            and sum(x["ordered_events"] for x in checkpoints)==67*completed
            and totals["snapshots"]==13*completed and totals["late_vjp_rollbacks"]==completed
            and totals["exported_gradients"]==completed and totals["domain_refusals"]==0
            and totals["tensors_created"]==totals["tensors_released"]==4*completed,"whole original numerical/Owner/release denominators")
        B.need("torch" not in sys.modules,"no Torch import in native or pure recovery")
        report.update(status="PASS_ALL_ASSIGNED_BATCHES_WITH_EXPLICIT_RECOVERY_AND_COMPLETE_REPLAYS",
            checkpoints=checkpoints,completed_cases=completed,completed_batches=len(checkpoints),
            recovered_original_cases=recovered,fresh_native_cases=fresh,actual_counts=dict(totals),
            recovered_original_parallel_cases=recovered_parallel,recovered_interrupted_recovery_cases=recovered_prior,
            frames=sum(x["frames"] for x in checkpoints),owner_observations=sum(x["owner_observations"] for x in checkpoints),
            ordered_events=sum(x["ordered_events"] for x in checkpoints),build=build,reference=reference,
            after_admission=B.identity(record/"after-admission.json"),
            full_fresh_build_and_reference_bound_before_and_after=True,
            all_complete_original_and_fresh_batches_pure_replayed=True,all_new_archives_every_member_verified=True,
            old_failure_and_unknown_reports_not_modified=True,original24_not_modified=True,
            exhaustive_all_inputs_or_all_geometries_proof=False)
    except BaseException as error:
        report.update(status="FAIL_RECOVERY_WORKER",error_type=type(error).__name__,error=str(error),
            traceback=traceback.format_exc(),checkpoints=checkpoints);raise
    finally:B.save(record/"report.json",report)
    print(json.dumps({key:report[key] for key in ("status","worker_id","completed_cases","completed_batches",
        "recovered_original_cases","fresh_native_cases","frames","owner_observations","full29920_qualification_complete")},sort_keys=True),flush=True)
if __name__=="__main__":main()
