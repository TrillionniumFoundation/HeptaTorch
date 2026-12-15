#!/usr/bin/env python3
"""Publish every immutable recovery batch on one independent raw evidence branch."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tarfile
import time

PUBLISHER_SHA="79ce6f9fca6573225f68156454d7c17cc021002b4fb28efdb3eff5889fe51866"
SOURCE_SHA="59eba191ed693a64bb306f6d5376d237dc72fe231419f2ce8462110eb662ffff"
NATIVE_SHA="8e1dff4acd9e1d656237aa553c027f2e6996dd463607258bf3b292df04a639be"
OBSERVATIONS_SHA="208dfcdb9c87cd149151846b10c8fd3c57942334d20f2b99c1a1b44cb7806bff"
MAX_PART=75000000
RESERVE=10*1024**3+8*(256*1024**2+80000000)

def need(value,message):
    if not value:raise AssertionError(message)
def read(path):
    p=Path(path);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary explicit immutable evidence file")
    raw=p.read_bytes();b=p.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),
        "whole evidence input physically stable during read")
    return raw
def identity(path):
    raw=read(path);return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def document(raw):
    def pairs(items):
        out={}
        for k,v in items:
            need(k not in out,"no duplicate evidence JSON key");out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def save(path,value):
    p=Path(path)
    with p.open("x") as f:
        json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n");f.flush();os.fsync(f.fileno())
def specification(index):
    start=(index//22)*1360+(index%22)*64
    count=min(64,1360-(index%22)*64)
    return dict(index=index,name="batch-"+str(index).zfill(6),indices=list(range(start,start+count)))

def verified_batch(record,index):
    expected=specification(index);name=expected["name"];cp_path=record/"checkpoints"/(name+".json")
    raw=read(cp_path);need(raw.endswith(b"\n"),"complete immutable checkpoint EOF")
    cp=document(raw);batch=cp["batch"];archive=cp["archive"]
    need(cp["schema"]=="heptatorch.boundary215.recovery-checkpoint.v1"
        and cp["status"]=="PASS_COMPLETE_NATIVE_BATCH_UNDER_NEW_RECOVERY_REPLAY"
        and all(batch[k]==v for k,v in expected.items())
        and cp["source_sha256"]==SOURCE_SHA and cp["native_sha256"]==NATIVE_SHA
        and cp["reference_observations"]==dict(bytes=182408746,sha256=OBSERVATIONS_SHA)
        and cp["original_worker_failure_preserved"] is True and cp["pure_replay_spawned_children"]==0,
        "exact complete native/replay batch checkpoint identity")
    count=len(batch["indices"])
    need(cp["frames"]==15*count and cp["owner_observations"]==52*count
        and cp["ordered_events"]==67*count,"unchanged complete original batch denominator")
    need(archive["file"]=="sealed/"+name+".tar.gz"
        and archive["manifest"]=="manifests/"+name+".json"
        and archive["every_member_reopened_and_verified"] is True,"exact complete batch archive")
    archive_path=record/archive["file"];manifest_path=record/archive["manifest"]
    archive_raw=read(archive_path);digest=hashlib.sha256(archive_raw).hexdigest()
    blob=hashlib.sha1(b"blob "+str(len(archive_raw)).encode()+b"\0"+archive_raw).hexdigest()
    need(len(archive_raw)==archive["bytes"] and digest==archive["sha256"] and blob==archive["git_blob_sha1"]
        and identity(manifest_path)==archive["manifest_identity"],"whole actual compressed archive and manifest bytes")
    manifest=document(read(manifest_path));files=manifest["files"]
    need(manifest["schema"]=="heptatorch.boundary215.recovery-archive-files.v1"
        and manifest["original_file_metadata_retained_without_fabricating_old_worker_success"] is True
        and set(manifest["original_native_files"]).issubset(files),"whole exact recovery archive schema")
    pins=dict(files);m=identity(manifest_path);m["mode"]=stat.S_IMODE(manifest_path.stat().st_mode)
    pins[archive["manifest"]]=m
    need(archive["files"]==len(pins) and archive["uncompressed_bytes"]==sum(p["bytes"] for p in pins.values()),
        "every complete archive member in the explicit population")
    for name in pins:need(not Path(name).is_absolute() and ".." not in Path(name).parts and str(Path(name))==name,"confined explicit archive member")
    seen=set()
    with tarfile.open(fileobj=io.BytesIO(archive_raw),mode="r:gz") as tar:
        for member in tar:
            need(member.isfile() and member.name in pins and member.name not in seen,"all and only unique whole regular members")
            data=tar.extractfile(member).read();pin=pins[member.name]
            need(len(data)==member.size==pin["bytes"] and hashlib.sha256(data).hexdigest()==pin["sha256"]
                and member.mode==pin["mode"],"entire independently decompressed native/Owner/report/reference archive member")
            seen.add(member.name)
    need(seen==set(pins) and read(cp_path)==raw,"entire archive and immutable checkpoint remain complete")
    return dict(batch=index,cases=count,mode=cp["mode"],capture_origin=cp.get("capture_origin"),
        archive_source=str(archive_path),archive_bytes=len(archive_raw),archive_sha256=digest,archive_git_blob_sha1=blob,
        checkpoint_source=str(cp_path),checkpoint_identity=identity(cp_path),batch_report_identity=cp["batch_report_identity"],
        every_archive_member_reopened_and_verified=True,worker_qualification_claimed=False)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("repository","record","output","publisher"):
        parser.add_argument("--"+name,type=Path,required=True)
    for name in ("parent","branch"):parser.add_argument("--"+name,required=True)
    parser.add_argument("--worker-id",type=int,required=True)
    args=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated explicit publication")
    need(0<=args.worker_id<8,"one unchanged eight-worker assignment")
    os.umask(0o077)
    record=args.record.resolve(strict=True);publisher=args.publisher.resolve(strict=True)
    need(identity(publisher)["sha256"]==PUBLISHER_SHA,"whole fixed private-data Git publisher source")
    output=args.output.absolute()
    need(output.is_relative_to(Path("/data/heptatorch-1b03-sum2-publication-v2")),"all publication state and objects on data")
    output.mkdir(parents=True,exist_ok=False);objects=output/"objects"
    expected=[i for i in range(1,484) if (i-1)%8==args.worker_id]
    parent=args.parent;published=[];parts=[];pending={};began=time.monotonic();last_wait=0
    report=dict(schema="heptatorch.boundary215.independent-complete-raw-publication.v1",
        status="RUNNING",worker=args.worker_id,record=str(record),branch=args.branch,parent=args.parent,
        source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,expected_batches=expected,
        driver=identity(Path(__file__).resolve()),publisher=identity(publisher),parts=parts,
        full29920_qualification_claimed_by_publication=False,worker_qualification_claimed=False,
        no_raw_evidence_deleted=True)
    try:
        while len(published)<len(expected):
            need(time.monotonic()-began<172800,"bounded complete raw publication interval")
            free=shutil.disk_usage(output).free;control=shutil.disk_usage(args.repository).free
            if free<RESERVE or control<1024**3:
                if time.monotonic()-last_wait>=30:
                    print(json.dumps(dict(status="WAITING_FOR_PRIVATE_PUBLICATION_SPACE",free_bytes=free,
                        required_bytes=RESERVE,control_bytes=control),sort_keys=True),flush=True);last_wait=time.monotonic()
                time.sleep(5);continue
            for index in expected:
                if index in published or index in pending:continue
                p=record/"checkpoints"/(specification(index)["name"]+".json")
                if not p.exists():continue
                try:pending[index]=verified_batch(record,index)
                except (json.JSONDecodeError,FileNotFoundError):continue
            selected=[];size=0
            for index,item in sorted(pending.items()):
                extra=item["archive_bytes"]+item["checkpoint_identity"]["bytes"]
                if selected and size+extra>MAX_PART:break
                need(extra<MAX_PART,"single complete batch fits bounded part")
                selected.append(item);size+=extra
            all_present=len(published)+len(pending)==len(expected)
            if not selected or (size<MAX_PART-5000000 and not all_present):
                if time.monotonic()-last_wait>=30:
                    print(json.dumps(dict(status="WAITING_FOR_COMPLETE_IMMUTABLE_BATCH_ARCHIVES",worker=args.worker_id,
                        published_batches=len(published),ready_batches=len(pending),expected_batches=len(expected)),
                        sort_keys=True),flush=True);last_wait=time.monotonic()
                time.sleep(10);continue
            number=len(parts)+1;part_dir=output/("part-"+str(number).zfill(4));part_dir.mkdir()
            prefix="reports/zero_stride_length2_native_v1/actual-recovered29920/worker-"+str(args.worker_id)
            meta=dict(schema="heptatorch.boundary215.raw-publication-part.v1",worker=args.worker_id,
                part=number,parent=parent,branch=args.branch,batches=selected,cases=sum(x["cases"] for x in selected),
                actual_whole_native_archive_members_verified=True,worker_qualification_claimed=False,
                full29920_qualification_claimed_by_publication=False)
            metadata=part_dir/"part.json";save(metadata,meta)
            files=[]
            for item in selected:
                name=specification(item["batch"])["name"]
                files.append(dict(path=prefix+"/batches/"+name+".tar.gz",source=item["archive_source"],
                    bytes=item["archive_bytes"],sha256=item["archive_sha256"],git_blob_sha1=item["archive_git_blob_sha1"]))
                files.append(dict(path=prefix+"/checkpoints/"+name+".json",source=item["checkpoint_source"],**item["checkpoint_identity"]))
            files.append(dict(path=prefix+"/publication/part-"+str(number).zfill(4)+".json",source=str(metadata),**identity(metadata)))
            manifest=part_dir/"input-manifest.json";save(manifest,dict(files=files))
            need(sum(x["bytes"] for x in files)<=80000000,"whole explicit publication at most80MB")
            command=[sys.executable,"-I","-S","-B",str(publisher),"--repository",str(args.repository.resolve(strict=True)),
                "--manifest",str(manifest),"--output",str(part_dir/"push"),"--objects",str(objects),
                "--parent",parent,"--branch",args.branch,"--message",
                "Preserve complete recovered boundary215 raw batches for worker "+str(args.worker_id)+" part "+str(number)]
            if number==1:command.append("--create-branch")
            command_path=part_dir/"command.json";save(command_path,dict(argv=command,timeout_seconds=7200))
            with (part_dir/"publisher.stdout").open("xb") as stdout,(part_dir/"publisher.stderr").open("xb") as stderr:
                child=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True)
                try:code=child.wait(timeout=7200)
                except subprocess.TimeoutExpired:
                    import signal
                    os.killpg(child.pid,signal.SIGTERM)
                    try:child.wait(timeout=10)
                    except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);child.wait()
                    raise
                stdout.flush();os.fsync(stdout.fileno());stderr.flush();os.fsync(stderr.fileno())
            child_receipt=dict(argv=command,exit_code=code,stdout=identity(part_dir/"publisher.stdout"),
                stderr=identity(part_dir/"publisher.stderr"),stdout_EOF=True,stderr_EOF=True)
            save(part_dir/"publisher-process.json",child_receipt)
            need(code==0 and child_receipt["stderr"]["bytes"]==0,"actual clean complete Git publisher process")
            pushed=document(read(part_dir/"push/report.json"))
            need(pushed["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"
                and pushed["parent"]==parent and pushed["branch"]==args.branch
                and pushed["remote_readback"]==pushed["commit"]
                and pushed["private_object_directory"]==str(objects)
                and pushed["shared_worktree_not_modified"] is True
                and pushed["full29920_qualification_claimed_by_publisher"] is False,
                "actual exact privately indexed/object-stored commit, lease and remote readback")
            need(identity(publisher)["sha256"]==PUBLISHER_SHA,"whole publisher source unchanged")
            record_part=dict(part=number,commit=pushed["commit"],tree=pushed["tree"],parent=parent,
                batches=[x["batch"] for x in selected],cases=meta["cases"],files=files,
                input_manifest=identity(manifest),publisher_report=identity(part_dir/"push/report.json"),
                publisher_process=identity(part_dir/"publisher-process.json"))
            save(part_dir/"accepted.json",record_part);parts.append(record_part);parent=pushed["commit"]
            for item in selected:
                index=item["batch"];published.append(index);pending.pop(index)
            print(json.dumps(dict(status="PUBLISHED_VERIFIED_COMPLETE_RAW_PART",worker=args.worker_id,
                part=number,commit=parent,batches=len(selected),cases=meta["cases"],
                total_published_batches=len(published),expected_batches=len(expected)),sort_keys=True),flush=True)
        need(sorted(published)==expected,"all and only original assigned batches published exactly once")
        need(identity(Path(__file__).resolve())==report["driver"],"whole publication coordinator source unchanged")
        report.update(status="PASS_ALL_ASSIGNED_COMPLETE_RAW_BATCHES_PUBLISHED_AND_READ_BACK",
            final_commit=parent,published_batches=sorted(published),published_cases=sum(len(specification(i)["indices"]) for i in expected),
            published_parts=len(parts),published_files=sum(len(p["files"]) for p in parts))
    except BaseException as error:
        report.update(status="FAIL_OR_INDETERMINATE_PUBLICATION",error_type=type(error).__name__,error=str(error),
            published_batches=sorted(published),last_confirmed_commit=parent);raise
    finally:save(output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","worker","final_commit","published_cases","published_parts",
        "published_files","full29920_qualification_claimed_by_publication")},sort_keys=True),flush=True)
if __name__=="__main__":main()
