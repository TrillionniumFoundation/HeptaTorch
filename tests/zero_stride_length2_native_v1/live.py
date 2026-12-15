#!/usr/bin/env python3
"""Execute and immediately replay every fixed native batch, sealing complete bytes."""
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
import support as B
import gate


def seal(record,batch,files,extras):
    members=dict(files)
    for path in extras:members[str(path.relative_to(record))]=B.file_record(path)
    manifest=record/"manifests"/(batch["name"]+".json")
    B.save(manifest,members)
    archive=record/"sealed"/(batch["name"]+".tar.gz")
    temporary=archive.with_suffix(".gz.partial")
    with temporary.open("xb") as stream:
        with gzip.GzipFile(fileobj=stream,mode="wb",mtime=0,compresslevel=6) as compressed:
            with tarfile.open(fileobj=compressed,mode="w|") as tar:
                for relative,pin in list(sorted(members.items()))+[(str(manifest.relative_to(record)),B.file_record(manifest))]:
                    path=record/relative;raw=B.read(path)
                    B.need(B.file_record(path)==pin and len(raw)==pin["bytes"] and B.sha(raw)==pin["sha256"],"every entire sealed file equals its actual census")
                    info=tarfile.TarInfo(relative);info.size=len(raw);info.mode=pin["mode"];info.mtime=0
                    tar.addfile(info,io.BytesIO(raw))
        stream.flush();os.fsync(stream.fileno())
    os.rename(temporary,archive)
    raw=B.read(archive)
    return dict(file=str(archive.relative_to(record)),**B.identity(archive),
        git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
        files=len(members),uncompressed_bytes=sum(x["bytes"] for x in members.values()),
        manifest=str(manifest.relative_to(record)),manifest_identity=B.identity(manifest))


def verify_checkpoint(record,batch,producer,reference):
    path=record/"checkpoints"/(batch["name"]+".json")
    checkpoint=B.document(B.read(path))
    B.need(checkpoint["status"]=="PASS_COMPLETE_BOUNDARY_BATCH_NATIVE_AND_PURE_REPLAY"
        and checkpoint["batch"]==batch and checkpoint["producer_files"]==producer
        and checkpoint["reference_observations"]==reference["observations"]
        and checkpoint["source_sha256"]==B.SOURCE_SHA and checkpoint["native_sha256"]==B.NATIVE_SHA,
        "exact existing immutable batch checkpoint")
    archive=checkpoint["archive"]
    B.need(B.identity(record/archive["file"])=={k:archive[k] for k in ("bytes","sha256")}
        and B.identity(record/archive["manifest"])==archive["manifest_identity"]
        and B.identity(record/checkpoint["batch_report"])==checkpoint["batch_report_identity"],
        "complete sealed existing batch archive and report")
    return checkpoint


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("producer","repository","binary","build-report","reference","record"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--phase",choices=("first","remaining"),required=True)
    args=parser.parse_args()
    B.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated complete boundary native/replay process")
    os.umask(0o077)
    producer=args.producer.resolve(strict=True);record=args.record.absolute()
    if args.phase=="first":
        record.mkdir(parents=True,exist_ok=False)
        for name in ("reports","inputs","manifests","sealed","checkpoints"):(record/name).mkdir()
    else:B.need(record.is_dir(),"resume the existing first-batch record")
    c=B.context(producer/"core",producer/"profile.py",producer/"inherited")
    fw=c.framework;reader=c.raw_reader
    own=B.own_inventory();scope_inventory=c.inventory()
    source_inventory={"boundary/"+k:v for k,v in own.items()}
    source_inventory.update(scope_inventory);source_inventory["model.py"]=B.identity(producer/"model.py")
    source_inventory["supervisor.py"]=B.identity(producer/"supervisor.py")
    binary=args.binary.resolve(strict=True);current=None
    report=dict(schema="heptatorch.length2-boundary215.native-phase.v1",status="RUNNING",phase=args.phase,
        source_sha256=B.SOURCE_SHA,native_sha256=B.NATIVE_SHA,functions=1999,
        producer_files=source_inventory,total_cases=29920,total_batches=484,
        native_executed=False,automatic_backward=False,full_pytorch_rewrite_complete=False,
        checkpoints=[],source_schema_admitted=False)
    phase_path=record/("phase-first.json" if args.phase=="first" else "report.json")
    try:
        build=c.bind_build(args.repository,args.build_report,binary)
        lines,reference,specs=B.bind_reference(args.reference,producer/"model.py")
        plan=B.batches(specs)
        for index,raw in enumerate(lines):B.need(gate.recipe(raw,fw)["index"]==index,"every boundary constructor and output schema before native execution")
        report.update(build=build,reference=reference,source_schema_admitted=True,
            schema_cases=29920,planned_case=dict(frames=15,owner_observations=52,ordered_events=67,
                snapshots=13,late_VJP_rollbacks=1,exported_gradients=1,tensors_created=4,tensors_released=4))
        checkpoints=[]
        for batch in plan:
            checkpoint_path=record/"checkpoints"/(batch["name"]+".json")
            if checkpoint_path.exists():
                B.need(args.phase=="remaining","first phase begins with no previous acceptance")
                checkpoints.append(verify_checkpoint(record,batch,source_inventory,reference))
                continue
            if args.phase=="first" and batch["index"]!=0:break
            B.need(batch["index"]==len(checkpoints),"contiguous fixed batch sequence with no skips")
            rows=[gate.recipe(lines[index],fw) for index in batch["indices"]]
            input_path=record/"inputs"/(batch["name"]+".jsonl")
            with input_path.open("xb") as stream:
                for index in batch["indices"]:stream.write(lines[index])
            began=time.monotonic()
            current=fw.native.CapturedRun(fw.wire,fw.observe,binary,record/batch["name"])
            report["native_executed"]=True
            final=gate.execute_batch(current,rows,fw,batch);current.finish()
            native_seconds=time.monotonic()-began
            files={str(p.relative_to(record)):B.file_record(p)
                for p in sorted((record/batch["name"]).rglob("*")) if p.is_file()}
            child=dict(name=batch["name"],path=batch["name"],geometry_index=batch["index"],
                frames=len(current.frames),owner_observations=len(current.owners),owner_objects=len(current.owner_objects),
                exit_code=current.session.poll(),native_sha256=current.session.binary_sha256,
                rollback_bytes=current.rollback_bytes,readonly_bytes=current.readonly_bytes,
                files={name:files[batch["name"]+"/"+name] for name in sorted(reader.PRINCIPAL)},final=final)
            B.need(child["exit_code"]==0 and child["native_sha256"]==B.NATIVE_SHA,"actual complete native terminal identity")
            current=None
            B.need(reader.E.file_census(record/batch["name"])=={str(Path(name).relative_to(batch["name"])) for name in files},"all actual child raw files")
            reader.E.FILES.clear()
            replay_start=time.monotonic()
            session=reader.ReplaySession(record,child,files,B.NATIVE_SHA)
            replay=fw.native.CapturedRun(fw.wire,fw.observe,None,record/batch["name"],session=session,persist=False)
            replay_final=gate.execute_batch(replay,rows,fw,batch);replay.finish()
            B.need(session.check_reconstruction(replay,replay_final,batch["index"])==child,"every native frame, Owner object and complete numerical result reconstructed")
            B.need({str(Path(x).relative_to(record)) for x in reader.E.FILES}==set(files),"all and only whole batch raw files consumed")
            for name,pin in files.items():
                reader.E.compare_file_record(reader.E.FILES[str(record/name)],pin)
                reader.E.read(record/name,pin["sha256"])
                B.need(B.file_record(record/name)==pin,"all complete physical batch files unchanged after replay")
            B.need(B.read(input_path)==b"".join(lines[index] for index in batch["indices"]),"every actual raw reference line unchanged")
            report_path=record/"reports"/(batch["name"]+".json")
            batch_report=dict(schema="heptatorch.length2-boundary215.complete-batch.v1",
                status="PASS_COMPLETE_BOUNDARY_BATCH_NATIVE_AND_PURE_REPLAY",batch=batch,child=child,files=files,
                actual_reference_lines=B.identity(input_path),native_seconds=native_seconds,
                pure_replay_seconds=time.monotonic()-replay_start,
                original_capture_and_ReplaySession_unmodified=True,all_original_Owner_release_predicates_used=True,
                all_raw_files_consumed=True,actual_gradient_words_compared=True,
                native_input_storage_bytes_and_versions_unchanged=True,
                native_noAD_seed_and_export_metadata_checked_separately=True,
                native_batch_executed=True,pure_replay_spawned_children=0)
            B.save(report_path,batch_report)
            archive=seal(record,batch,files,[input_path,report_path])
            checkpoint=dict(status=batch_report["status"],batch=batch,
                source_sha256=B.SOURCE_SHA,native_sha256=B.NATIVE_SHA,producer_files=source_inventory,
                reference_observations=reference["observations"],batch_report=str(report_path.relative_to(record)),
                batch_report_identity=B.identity(report_path),archive=archive,
                actual_counts=final["actual_counts"],frames=child["frames"],
                owner_observations=child["owner_observations"],owner_objects=child["owner_objects"],
                native_seconds=native_seconds,pure_replay_seconds=batch_report["pure_replay_seconds"])
            B.save(checkpoint_path,checkpoint);checkpoints.append(checkpoint)
            progress=dict(batch=batch["index"],completed_batches=len(checkpoints),
                completed_cases=sum(len(x["batch"]["indices"]) for x in checkpoints),
                native_seconds=native_seconds,pure_replay_seconds=checkpoint["pure_replay_seconds"],
                archive_bytes=archive["bytes"],archive_sha256=archive["sha256"],total_cases=29920,
                status="BATCH_SEALED_COMPLETE_NATIVE_AND_PURE_REPLAY")
            with (record/"progress.jsonl").open("a") as stream:
                stream.write(json.dumps(progress,sort_keys=True)+"\n");stream.flush();os.fsync(stream.fileno())
            print(json.dumps(progress,sort_keys=True),flush=True)
        B.need(c.bind_build(args.repository,args.build_report,binary)==build,"entire image, ancestry, source and114 artifacts unchanged")
        _,after_reference,after_specs=B.bind_reference(args.reference,producer/"model.py")
        B.need(after_reference==reference and after_specs==specs,"whole actual reference custody and all observation/model bytes unchanged")
        B.need(c.inventory()==scope_inventory and B.own_inventory()==own
            and B.identity(producer/"model.py")==source_inventory["model.py"]
            and B.identity(producer/"supervisor.py")==source_inventory["supervisor.py"],"all original and newly executed producers unchanged")
        totals=collections.Counter()
        for checkpoint in checkpoints:totals.update(checkpoint["actual_counts"])
        completed=sum(len(x["batch"]["indices"]) for x in checkpoints)
        expected_cases=64 if args.phase=="first" else 29920
        expected_batches=1 if args.phase=="first" else 484
        B.need(completed==expected_cases and len(checkpoints)==expected_batches,"exact phase and unchanged total denominator")
        B.need(sum(x["frames"] for x in checkpoints)==15*completed
            and sum(x["owner_observations"] for x in checkpoints)==52*completed
            and totals["snapshots"]==13*completed and totals["late_vjp_rollbacks"]==completed
            and totals["tensors_created"]==totals["tensors_released"]==4*completed,
            "every complete frame, Owner, snapshot, rollback and reclamation denominator")
        report.update(status="PASS_FIXED_FIRST64_NATIVE_REPLAY_BATCH_ONLY" if args.phase=="first" else "PASS_ALL_29920_BOUNDARY215_NATIVE_AND_COMPLETE_RAW_REPLAYS",
            checkpoints=checkpoints,completed_cases=completed,completed_batches=len(checkpoints),actual_counts=dict(totals),
            frames=sum(x["frames"] for x in checkpoints),owner_observations=sum(x["owner_observations"] for x in checkpoints),
            full_build_bound_before_and_after=True,complete_private_reference_bound_before_and_after=True,
            full29920_qualification_complete=args.phase=="remaining",all_completed_batches_sealed=True,
            all_completed_batches_pure_replayed=True,original24_not_modified=True,
            exhaustive_all_inputs_or_all_geometries_proof=False)
        B.need("torch" not in sys.modules,"native and pure replay phases import no Torch")
    except BaseException as error:
        report.update(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        if current is not None:
            try:
                if current.failure() is None:
                    os.kill(current.session.pid,signal.SIGKILL)
                    deadline=time.monotonic()+5
                    while current.session.poll() is None and time.monotonic()<deadline:time.sleep(.01)
                report["failed_child_exit_code"]=current.session.poll()
            except BaseException:report["cleanup_error"]=traceback.format_exc()
        raise
    finally:B.save(phase_path,report)
    print(json.dumps({key:report[key] for key in ("status","phase","completed_cases","completed_batches","frames","owner_observations","full29920_qualification_complete")},sort_keys=True),flush=True)


if __name__=="__main__":main()
