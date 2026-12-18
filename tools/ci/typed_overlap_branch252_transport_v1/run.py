#!/usr/bin/env python3
"""Read one existing Actions artifact, validate it, and preserve exact bounded parts."""
import argparse
import copy
import gzip
import hashlib
import json
import os
from pathlib import Path
import resource
import shutil
import signal
import stat
import subprocess
import sys
import time
import traceback

REPO = "TrillionniumFoundation/HeptaTorch"
ARTIFACT_ID = 17206034707
REFERENCE_RUN = 50251042279
REFERENCE_COMMIT = "38964dd5b1c2bb69e2bb860b7fa15644c9799719"
EXPECTED = dict(bytes=698953419,sha256="8e8078fa2c1fd34ef9eee30fc00710ce63df86cf43bf7019ff76f5d21bf8e946")
ARTIFACT_NAME = "heptatorch-branch252-fixed-torch-complete-originals-50251042279-1"
CHUNK = 128 * 1024 * 1024
READER = "tools/ci/typed_overlap_branch252_reference_v1/read_artifact.py"
DRIVER = "tools/ci/typed_overlap_branch252_transport_v1/run.py"
PACK = "tools/ci/package_evidence_v1.py"
INPUT_PATHS = {DRIVER,READER,PACK}
BLOCK = 1 << 20

def need(value,message):
    if not value:raise AssertionError(message)
def pin(path):
    p=Path(path);a=p.lstat()
    need(stat.S_ISREG(a.st_mode),"regular complete source "+str(p))
    with p.open("rb") as f:d=hashlib.file_digest(f,"sha256").hexdigest()
    b=p.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in
         ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole read")
    return dict(bytes=a.st_size,sha256=d)
def save(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    raw=(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with path.open("xb") as f:f.write(raw)
    need(path.read_bytes()==raw,"whole exact new JSON record")
def copy_exact(source,target):
    source=Path(source);target=Path(target)
    a=pin(source);target.parent.mkdir(parents=True,exist_ok=True)
    with source.open("rb") as f,target.open("xb") as g:shutil.copyfileobj(f,g,BLOCK)
    target.chmod(stat.S_IMODE(source.stat().st_mode))
    need(pin(source)==pin(target)==a,"all copied original bytes")
def check_meta(meta):
    need(meta["id"]==ARTIFACT_ID and meta["name"]==ARTIFACT_NAME
         and meta["size_in_bytes"]==EXPECTED["bytes"]
         and meta["digest"]=="sha256:"+EXPECTED["sha256"] and meta["expired"] is False,
         "exact original artifact metadata")
    run=meta["workflow_run"]
    need(run["id"]==REFERENCE_RUN and run["head_sha"]==REFERENCE_COMMIT,
         "exact original reference run and checkout")

def verify_join(index,parts_root,require_expected=True):
    digest=hashlib.sha256();offset=0
    need(index["chunk_limit"]>0 and index["parts"],"nonempty bounded part index")
    for number,row in enumerate(index["parts"]):
        name="original-artifact.zip.part-%02d.bin"%number
        need(row["number"]==number and row["file"]==name
             and row["directory"]=="part-%02d"%number and row["offset"]==offset,
             "exact part order and contiguous original offsets")
        p=parts_root/row["directory"]/row["file"]
        need(pin(p)==dict(bytes=row["bytes"],sha256=row["sha256"])
             and 0<row["bytes"]<=index["chunk_limit"],"whole bounded part")
        with p.open("rb") as f:
            while True:
                b=f.read(BLOCK)
                if not b:break
                digest.update(b)
        offset+=row["bytes"]
    actual=dict(bytes=offset,sha256=digest.hexdigest())
    need(actual==index["source"],"whole rejoined source identity")
    if require_expected:need(actual==index["expected_source"],"whole original expected artifact")
    return actual

def split_preserve(source,parts_root,expected,limit=CHUNK):
    need(not parts_root.exists(),"new complete part tree")
    parts_root.mkdir()
    before=pin(source);parts=[];offset=0;combined=hashlib.sha256()
    with source.open("rb") as f:
        while offset<before["bytes"]:
            number=len(parts);directory=parts_root/("part-%02d"%number);directory.mkdir()
            target=directory/("original-artifact.zip.part-%02d.bin"%number)
            size=min(limit,before["bytes"]-offset);left=size;digest=hashlib.sha256()
            with target.open("xb") as g:
                while left:
                    b=f.read(min(BLOCK,left));need(b,"complete source for bounded part")
                    g.write(b);digest.update(b);combined.update(b);left-=len(b)
            row=dict(number=number,directory=directory.name,file=target.name,
                     offset=offset,bytes=size,sha256=digest.hexdigest())
            need(pin(target)==dict(bytes=size,sha256=row["sha256"]),"whole created part")
            parts.append(row);offset+=size
        need(f.read()==b"","entire source EOF")
    need(pin(source)==before and dict(bytes=offset,sha256=combined.hexdigest())==before,
         "original source remained unchanged during splitting")
    index=dict(schema="heptatorch.branch252.original-artifact-parts.v1",chunk_limit=limit,
        source=before,expected_source=expected,source_matches_expected=before==expected,
        parts=parts,reference_run=REFERENCE_RUN,artifact_id=ARTIFACT_ID,
        numerical_execution_added=False)
    verify_join(index,parts_root,require_expected=before==expected)
    for row in parts:save(parts_root/row["directory"]/"complete-join-index.json",index)
    return index

def process(argv,directory,seconds,env=None,file_limit=None,address_limit=None):
    directory.mkdir(parents=True,exist_ok=False)
    stdout=directory/"stdout";stderr=directory/"stderr"
    def constrain():
        if file_limit is not None:resource.setrlimit(resource.RLIMIT_FSIZE,(file_limit,file_limit))
        if address_limit is not None:resource.setrlimit(resource.RLIMIT_AS,(address_limit,address_limit))
    request=dict(argv=argv,timeout_seconds=seconds,RLIMIT_FSIZE=file_limit,RLIMIT_AS=address_limit,
                 inherited_CPU_affinity=sorted(os.sched_getaffinity(0)),nice=os.getpriority(os.PRIO_PROCESS,0),
                 environment_values_recorded=False,Torch_HIA_executed=False)
    save(directory/"request.json",request)
    start=time.monotonic();timed_out=False;p=None;error=None
    with stdout.open("xb") as out,stderr.open("xb") as err:
        try:
            p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err,
                               env=env,start_new_session=True,preexec_fn=constrain)
            try:p.wait(timeout=seconds)
            except subprocess.TimeoutExpired:
                timed_out=True;os.killpg(p.pid,signal.SIGTERM)
                try:p.wait(timeout=10)
                except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=10)
        except BaseException:error=traceback.format_exc()
    result=dict(argv=argv,pid=p.pid if p else None,exit_code=p.returncode if p else None,
                timed_out=timed_out,elapsed_seconds=time.monotonic()-start,
                stdout=pin(stdout),stderr=pin(stderr),file_streams_closed_after_wait=True,error=error)
    save(directory/"terminal.json",result)
    need(p is not None and p.returncode==0 and not timed_out and error is None,
         "clean bounded ordinary file process "+directory.name)
    return result

def source_plan(repo,lock,lock_sha,evidence):
    need(pin(lock)["sha256"]==lock_sha,"whole fixed transport source lock")
    plan=json.loads(lock.read_bytes())
    need(plan["schema"]=="heptatorch.branch252.transport-inputs.v1"
         and set(plan["files"])==INPUT_PATHS and plan["original_artifact"]==EXPECTED
         and plan["original_artifact_id"]==ARTIFACT_ID,"closed exact source/artifact plan")
    before={}
    for rel,wanted in plan["files"].items():
        path=repo/rel;before[rel]=pin(path);need(before[rel]==wanted,"complete fixed source "+rel)
        compile(path.read_bytes(),rel,"exec",dont_inherit=True,optimize=0)
        copy_exact(path,evidence/"source"/rel)
    copy_exact(lock,evidence/"input-lock.json")
    return before

def controls(output):
    output.mkdir()
    raw=bytes((i*17+3)%256 for i in range(20023))
    source=output/"synthetic.zip";source.write_bytes(raw);expected=pin(source)
    index=split_preserve(source,output/"parts",expected,limit=8192)
    need(verify_join(index,output/"parts")==expected,"entire deterministic positive join")
    rejects=[]
    for name,mutate in [
        ("shifted-offset",lambda x:x["parts"][1].update(offset=x["parts"][1]["offset"]+1)),
        ("missing-part",lambda x:x["parts"].pop()),
        ("reversed-order",lambda x:x["parts"].reverse()),
        ("wrong-whole-SHA",lambda x:x["expected_source"].update(sha256="0"*64)),
        ("oversized-part",lambda x:x.update(chunk_limit=8191)),
    ]:
        altered=copy.deepcopy(index);mutate(altered)
        try:verify_join(altered,output/"parts")
        except BaseException as e:rejects.append(dict(id=name,error=str(e)))
        else:raise AssertionError("negative control accepted "+name)
    target=output/"parts"/index["parts"][0]["directory"]/index["parts"][0]["file"]
    original=target.read_bytes();changed=bytes([original[0]^1])+original[1:]
    target.write_bytes(changed)
    altered=copy.deepcopy(index)
    altered["parts"][0]["sha256"]=hashlib.sha256(changed).hexdigest()
    try:verify_join(altered,output/"parts")
    except BaseException as e:rejects.append(dict(id="changed-byte-with-updated-part-pin",error=str(e)))
    else:raise AssertionError("changed whole source accepted")
    target.write_bytes(original)
    need(verify_join(index,output/"parts")==expected,"restored positive whole join")
    valid=dict(id=ARTIFACT_ID,name=ARTIFACT_NAME,size_in_bytes=EXPECTED["bytes"],
               digest="sha256:"+EXPECTED["sha256"],expired=False,
               workflow_run=dict(id=REFERENCE_RUN,head_sha=REFERENCE_COMMIT))
    check_meta(valid)
    for name,mutate in [
        ("wrong-original-run",lambda x:x["workflow_run"].update(id=REFERENCE_RUN+1)),
        ("wrong-original-digest",lambda x:x.update(digest="sha256:"+"0"*64)),
        ("expired-original",lambda x:x.update(expired=True)),
    ]:
        altered=copy.deepcopy(valid);mutate(altered)
        try:check_meta(altered)
        except BaseException as e:rejects.append(dict(id=name,error=str(e)))
        else:raise AssertionError("bad artifact metadata accepted")
    result=dict(status="PASS_SMALL_FILE_TRANSPORT_CONTROLS_ONLY",synthetic=True,
                positive_join=True,positive_metadata=True,rejections=rejects,
                actual_reference_consumed=False,Torch_HIA_executed=False,source=index["source"])
    save(output/"report.json",result);return result

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"-I -S -B")
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository","input-lock","output"):ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--input-lock-sha256",required=True)
    ap.add_argument("--plan",action="store_true");ap.add_argument("--selftest",action="store_true")
    a=ap.parse_args();repo=a.repository.resolve(strict=True);out=a.output.absolute()
    need(not out.exists() and not out.is_relative_to(repo),"new independent transport root")
    out.mkdir(parents=True);evidence=out/"evidence";evidence.mkdir()
    result=dict(schema="heptatorch.branch252.existing-artifact-transport.v1",status="FAIL",
                original_reference_run=REFERENCE_RUN,original_reference_commit=REFERENCE_COMMIT,
                original_artifact_id=ARTIFACT_ID,original_artifact=EXPECTED,
                new_Torch_executed=False,new_HIA_native_executed=False,
                original_reference_restarted=False,candidate2962_qualified=False,
                processes=[],whole_original_artifact_verified=False)
    inputs={};archive=None;error=None
    try:
        inputs=source_plan(repo,a.input_lock,a.input_lock_sha256,evidence)
        if a.plan:
            result["status"]="PASS_TRANSPORT_SOURCE_PLAN_ONLY"
        elif a.selftest:
            result["controls"]=controls(out/"small-controls")
            result["status"]="PASS_TRANSPORT_SMALL_FILE_CONTROLS_ONLY"
        else:
            need(sys.platform=="linux" and shutil.disk_usage(out).free>=20*(1<<30),
                 "Linux and 20GiB original transport disk floor")
            run=os.environ.get("GITHUB_RUN_ID");attempt=os.environ.get("GITHUB_RUN_ATTEMPT")
            need(run and run.isdigit() and attempt=="1","one first-attempt transport workflow")
            need(os.environ.get("GH_TOKEN"),"standard repository-scoped Actions credential")
            cpu=min(os.sched_getaffinity(0));os.sched_setaffinity(0,{cpu});os.nice(10)
            gh=shutil.which("gh");need(gh is not None,"installed ordinary GitHub CLI")
            result["tools"]={str(Path(sys.executable).resolve()):pin(Path(sys.executable).resolve()),
                             str(Path(gh).resolve()):pin(Path(gh).resolve())}
            result["transport_run_id"]=run
            rate_stage=evidence/"processes"/"natural-rate"
            result["processes"].append(process([gh,"api","--method","GET","rate_limit"],
                                               rate_stage,30,file_limit=1<<20))
            quota=json.loads((rate_stage/"stdout").read_bytes())["resources"]["core"]
            need(quota["remaining"]>=6,"natural same-job API quota for the one transaction")
            result["natural_core_quota"]=quota
            job_stage=evidence/"processes"/"original-job"
            result["processes"].append(process([gh,"api","--method","GET",
                "repos/"+REPO+"/actions/jobs/154986201490"],job_stage,60,file_limit=1<<20))
            original_job=json.loads((job_stage/"stdout").read_bytes())
            need(original_job["id"]==154986201490 and original_job["run_id"]==REFERENCE_RUN
                 and original_job["status"]=="completed" and original_job["conclusion"]=="success",
                 "authoritative original completed job")
            log_stage=evidence/"processes"/"original-job-log"
            result["processes"].append(process([gh,"api","--allow-escape-sequences","--method","GET",
                "repos/"+REPO+"/actions/jobs/154986201490/logs"],log_stage,60,file_limit=4<<20))
            need((log_stage/"stdout").stat().st_size>0,"whole existing original job log")
            result["original_job_log"]=pin(log_stage/"stdout")
            metadata_stage=evidence/"processes"/"metadata"
            result["processes"].append(process([gh,"api","--method","GET",
                 "repos/"+REPO+"/actions/artifacts/"+str(ARTIFACT_ID)],metadata_stage,60,file_limit=1<<20))
            metadata=json.loads((metadata_stage/"stdout").read_bytes());check_meta(metadata)
            save(evidence/"original-artifact-metadata.json",metadata)
            download_stage=out/"download-process"
            result["processes"].append(process([gh,"api","--allow-escape-sequences","--method","GET",
                "repos/"+REPO+"/actions/artifacts/"+str(ARTIFACT_ID)+"/zip"],
                download_stage,600,file_limit=EXPECTED["bytes"]))
            archive=download_stage/"stdout"
            need(pin(archive)==EXPECTED,"whole original official ZIP bytes")
            result["whole_original_artifact_verified"]=True
            clean_env={k:v for k,v in os.environ.items() if k not in ("GH_TOKEN","GITHUB_TOKEN")}
            result["processes"].append(process([sys.executable,"-I","-S","-B",str(repo/READER),
                "--artifact",str(archive),"--expected-bytes",str(EXPECTED["bytes"]),
                "--expected-sha256",EXPECTED["sha256"],"--run-id",str(REFERENCE_RUN),
                "--output",str(evidence/"complete-readback")],
                evidence/"processes"/"complete-readback",600,env=clean_env,address_limit=2<<30))
            readback=json.loads((evidence/"complete-readback/report.json").read_bytes())
            need(readback["status"]=="PASS_COMPLETE_HOSTED252_ARCHIVE_READBACK"
                 and readback["reference"]["reference_full_reader_passed"] is True
                 and (readback["reference"]["cases"],readback["reference"]["backwards"])==(252,756),
                 "entire original archive and original pure252 API")
            result["complete_readback"]=pin(evidence/"complete-readback/report.json")
            original_report=evidence/"complete-readback/selected/execution/original-reference252-output/report.json"
            reference_pin=pin(original_report);gzip_path=evidence/"actual-reference252-report.json.gz"
            with original_report.open("rb") as f,gzip_path.open("xb") as raw:
                with gzip.GzipFile(filename="",fileobj=raw,mode="wb",mtime=0) as g:shutil.copyfileobj(f,g,BLOCK)
            with gzip.open(gzip_path,"rb") as f:
                need(hashlib.file_digest(f,"sha256").hexdigest()==reference_pin["sha256"],
                     "whole original reference gzip CRC/EOF and exact bytes")
            result["actual_reference_report"]=reference_pin
            result["actual_reference_gzip"]=pin(gzip_path)
            result["status"]="PASS_EXISTING_BRANCH252_ARTIFACT_AND_REFERENCE_TRANSPORT"
    except BaseException:
        error=traceback.format_exc();result["error"]=error
    finally:
        try:
            if not (a.plan or a.selftest):
                downloaded=out/"download-process"/"stdout"
                if downloaded.exists() and downloaded.stat().st_size:
                    index=split_preserve(downloaded,out/"parts",EXPECTED)
                    need(len(index["parts"])<=6,"all original bytes in at most six bounded parts")
                    save(evidence/"complete-join-index.json",index)
                    result["parts_index"]=pin(evidence/"complete-join-index.json")
                    result["parts_verified"]=True
                    result["parts"]=len(index["parts"])
                    result["part_source_matches_original"]=index["source_matches_expected"]
                    if not index["source_matches_expected"]:
                        error=error or "original ZIP unavailable or not exact"
                process_dir=out/"download-process"
                if process_dir.exists():
                    for name in ("request.json","terminal.json","stderr"):
                        if (process_dir/name).is_file():copy_exact(process_dir/name,evidence/"download-process"/name)
            need({name:pin(repo/name) for name in inputs}==inputs,"all fixed transport sources unchanged")
        except BaseException:
            result["preservation_error"]=traceback.format_exc()
            error=error or result["preservation_error"]
        if error:
            result["status"]="FAIL_EXISTING_ARTIFACT_TRANSPORT_PRESERVED"
            result["error"]=error
        save(evidence/"qualification.json",result)
        print(json.dumps({k:result.get(k) for k in
              ("status","actual_reference_report","actual_reference_gzip","parts","error","preservation_error")},
              sort_keys=True),flush=True)
    return 0 if result["status"].startswith("PASS") and not error else 1

if __name__=="__main__":raise SystemExit(main())
