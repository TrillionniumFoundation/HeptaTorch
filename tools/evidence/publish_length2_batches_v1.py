#!/usr/bin/env python3
"""Drain sealed native215 batches into bounded exact Git publications."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

SOURCE_SHA="59eba191ed693a64bb306f6d5376d237dc72fe231419f2ce8462110eb662ffff"
NATIVE_SHA="8e1dff4acd9e1d656237aa553c027f2e6996dd463607258bf3b292df04a639be"
OBS_SHA="208dfcdb9c87cd149151846b10c8fd3c57942334d20f2b99c1a1b44cb7806bff"
PUBLISHER_SHA="bb0c3e94a433529d33f759a6fcced1c5f9b985f72d8ce93451c57f07141c8a71"
SOURCE_COMMIT="e9d383f2d4f05c1c8b852bcf38f3f1444be0e267"
PREFIX="reports/zero_stride_length2_native_v1/actual-all29920"
BRANCH="codex/hia-length2-native215-raw-20261214"

def need(value,message):
    if not value:raise AssertionError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def identity(path):
    raw=Path(path).read_bytes()
    return dict(bytes=len(raw),sha256=sha(raw))

def save(path,value):
    with Path(path).open("x") as stream:json.dump(value,stream,sort_keys=True,indent=2);stream.write("\n")

def stable(path):
    a=path.stat();raw=path.read_bytes();b=path.stat()
    need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==
         (b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"stable complete checkpoint read")
    return raw

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parallel","evidence","publisher","repository","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--deadline-seconds",type=int,default=14400)
    args=parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated exact publication orchestrator")
    os.umask(0o077)
    root=args.parallel.resolve(strict=True);evidence=args.evidence.resolve(strict=True)
    publisher=args.publisher.resolve(strict=True);repository=args.repository.resolve(strict=True)
    need(identity(publisher)["sha256"]==PUBLISHER_SHA,"unchanged explicit private-index publisher")
    own=identity(Path(__file__).resolve())
    output=args.output.absolute();output.mkdir(parents=True,exist_ok=False)
    seen=set();parent=None;parts=[]
    for directory in sorted(evidence.glob("raw-part[0-9][0-9][0-9][0-9]")):
        part=int(directory.name[-4:])
        need(part==len(parts)+1,"consecutive previous publication parts")
        report=json.loads(stable(directory/"push/report.json"))
        metadata=json.loads(stable(directory/("part"+str(part).zfill(4)+".json")))
        need(report["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"
            and report["branch"]==BRANCH and report["remote_readback"]==report["commit"],
            "every prior part must actually be pushed and read back")
        need(metadata["part"]==part and metadata["source_sha256"]==SOURCE_SHA
            and metadata["native_sha256"]==NATIVE_SHA and metadata["full29920_qualification_complete"] is False,
            "exact earlier immutable partial evidence scope")
        if parent is not None:need(report["parent"]==parent,"entire exact publication commit chain")
        for row in metadata["selected"]:
            need(row["batch"] not in seen and 1<=row["batch"]<484,"all prior publication indices are unique")
            seen.add(row["batch"])
        parent=report["commit"]
        parts.append(dict(part=part,commit=parent,report=identity(directory/"push/report.json"),
            batches=len(metadata["selected"]),cases=metadata["selected_cases"]))
    need(parts and parent is not None,"the independently completed first raw publication is required")
    report=dict(schema="heptatorch.length2-boundary215.raw-publication-drain.v1",status="RUNNING",
        source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,source_commit=SOURCE_COMMIT,
        publisher=identity(publisher),orchestrator=own,branch=BRANCH,parts=parts,
        total_native_cases=29920,total_native_batches=484,additional_batches=483,
        full29920_qualification_complete=False,numerical_qualification_performed_by_publisher=False)
    began=time.monotonic();last_wait=0
    try:
        while len(seen)<483:
            need(time.monotonic()-began<args.deadline_seconds,"bounded continuous publication deadline")
            candidates=[];finished=[]
            for worker in range(8):
                work=root/("worker-"+str(worker));record=work/"record";outer=work/"report.json"
                if outer.exists():
                    state=json.loads(stable(outer))
                    need(state["status"]=="PASS_SUPERVISED_ASSIGNED_BOUNDARY215_NATIVE_AND_RAW_REPLAYS",
                        "a completed worker must be successful; no failure is hidden")
                    finished.append(worker)
                for cp in sorted((record/"checkpoints").glob("batch-*.json")):
                    try:raw=stable(cp);value=json.loads(raw)
                    except (AssertionError,ValueError):continue
                    index=value["batch"]["index"]
                    if index in seen:continue
                    need(value["status"]=="PASS_COMPLETE_BOUNDARY_BATCH_NATIVE_AND_PURE_REPLAY"
                        and 0<index<484 and (index-1)%8==worker,
                        "exact complete assigned native and pure replay batch")
                    need(value["source_sha256"]==SOURCE_SHA and value["native_sha256"]==NATIVE_SHA
                        and value["reference_observations"]["sha256"]==OBS_SHA
                        and value["parallel_assignment"]["workers"]==8
                        and value["parallel_assignment"]["worker_id"]==worker,
                        "one unchanged native image and actual reference")
                    candidates.append((index,worker,record,cp,raw,value))
            if len(candidates)<24 and len(finished)<8:
                if time.monotonic()-last_wait>=30:
                    print(json.dumps(dict(status="WAITING_FOR_NEXT_SEALED_RAW_GROUP",published_batches=len(seen),
                        currently_unpublished_complete_batches=len(candidates),finished_workers=finished),sort_keys=True),flush=True)
                    last_wait=time.monotonic()
                time.sleep(5);continue
            need(candidates,"all483 original additional batches must eventually exist")
            part=len(parts)+1;tag="part"+str(part).zfill(4)
            directory=evidence/("raw-"+tag);directory.mkdir(exist_ok=False)
            selected=[];files=[];total=0
            previous=evidence/("raw-part"+str(part-1).zfill(4))
            for filename in ("prepared.json","report.json"):
                source=previous/"push"/filename;pin=identity(source)
                files.append(dict(path=PREFIX+"/publication/receipts/part"+str(part-1).zfill(4)+"-"+filename,
                    source=str(source),**pin));total+=pin["bytes"]
            for index,worker,record,cp,raw,value in sorted(candidates):
                archive=value["archive"];size=archive["bytes"]+len(raw)
                if total+size>79000000:break
                total+=size
                selected.append(dict(batch=index,worker=worker,cases=len(value["batch"]["indices"]),
                    archive=archive,checkpoint_sha256=sha(raw)))
                files.append(dict(path=PREFIX+"/batches/"+value["batch"]["name"]+".tar.gz",
                    source=str(record/archive["file"]),bytes=archive["bytes"],
                    sha256=archive["sha256"],git_blob_sha1=archive["git_blob_sha1"]))
                files.append(dict(path=PREFIX+"/checkpoints/"+value["batch"]["name"]+".json",
                    source=str(cp),bytes=len(raw),sha256=sha(raw)))
            need(selected,"at least one whole bounded archive fits each publication")
            metadata=dict(schema="heptatorch.length2-boundary215.partial-raw-publication.v1",
                status="SEALED_BATCHES_WITH_FINAL_UNION_QUALIFICATION_SEPARATE",part=part,
                source_commit=SOURCE_COMMIT,source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,
                total_cases=29920,total_batches=484,selected=selected,selected_batches=len(selected),
                selected_cases=sum(x["cases"] for x in selected),full29920_qualification_complete=False,
                all_actual_raw_native_input_output_Owner_and_replay_files_retained=True,files=files)
            meta_path=directory/(tag+".json");save(meta_path,metadata)
            files=list(files)+[dict(path=PREFIX+"/publication/"+tag+".json",source=str(meta_path),**identity(meta_path))]
            manifest=directory/"input-manifest.json";save(manifest,dict(files=files))
            command=[sys.executable,"-I","-S","-B",str(publisher),"--repository",str(repository),
                "--manifest",str(manifest),"--output",str(directory/"push"),"--parent",parent,
                "--branch",BRANCH,"--message","Preserve complete native215 boundary raw evidence "+tag+" with exact remote lease"]
            need(identity(publisher)["sha256"]==PUBLISHER_SHA,"unchanged publisher immediately before execution")
            result=subprocess.run(command)
            need(result.returncode==0,"each bounded publication must actually complete")
            published=json.loads(stable(directory/"push/report.json"))
            need(published["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"
                and published["parent"]==parent and published["branch"]==BRANCH
                and published["remote_readback"]==published["commit"],
                "actual exact parent, commit and remote readback for every group")
            parent=published["commit"]
            for row in selected:
                need(row["batch"] not in seen,"no duplicate published original batch")
                seen.add(row["batch"])
            parts.append(dict(part=part,commit=parent,report=identity(directory/"push/report.json"),
                batches=len(selected),cases=metadata["selected_cases"]))
            print(json.dumps(dict(status="PUBLISHED_COMPLETE_RAW_GROUP",part=part,commit=parent,
                published_additional_batches=len(seen),total_additional_batches=483),sort_keys=True),flush=True)
        need(seen==set(range(1,484)),"every original additional batch preserved exactly once")
        need(identity(publisher)["sha256"]==PUBLISHER_SHA and identity(Path(__file__).resolve())==own,
            "all complete publication producer bytes unchanged")
        report.update(status="PUBLISHED_ALL483_ADDITIONAL_RAW_BATCHES_UNION_ACCEPTANCE_SEPARATE",
            published_additional_batches=len(seen),published_additional_cases=sum(x["cases"] for x in parts),
            branch_head=parent,all_original_additional_raw_archives_preserved=True)
        need(report["published_additional_cases"]==29856,"unchanged additional raw denominator plus independently accepted first64")
    except BaseException as error:
        report.update(status="FAIL_OR_INDETERMINATE_PUBLICATION",error_type=type(error).__name__,error=str(error));raise
    finally:save(output/"report.json",report)
    print(json.dumps({key:report[key] for key in ("status","published_additional_batches","published_additional_cases","branch_head","full29920_qualification_complete")},sort_keys=True),flush=True)

if __name__=="__main__":main()
