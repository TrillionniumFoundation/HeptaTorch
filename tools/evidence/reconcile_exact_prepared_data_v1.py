#!/usr/bin/env python3
"""Reconcile one already-prepared failed raw publication without rewriting its evidence."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys

HEAD="9417890f015a84467737e4565abf0b009487eeeb"
INDEX="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128"
PUBLISHER="79ce6f9fca6573225f68156454d7c17cc021002b4fb28efdb3eff5889fe51866"
DRIVER="7d00e3f46e7908b95452800b2824bfaf7e074d112aacd64d4b22b9147d271ef1"
PREFIX=Path("/data/heptatorch-1b03-sum2-publication-v2")
def need(v,m):
    if not v:raise AssertionError(m)
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary original evidence file")
    raw=p.read_bytes();b=p.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"whole stable original evidence")
    return raw
def identity(p):
    raw=read(p);return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def document(raw):
    def pairs(items):
        out={}
        for k,v in items:need(k not in out,"no duplicate JSON keys");out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def save(p,value):
    with Path(p).open("x") as f:
        json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n");f.flush();os.fsync(f.fileno())
def tool(raw):return document(raw["content"][0]["text"])
def failure_authority(path,owner,i):
    doc=document(read(path));request=doc["request"];launch=tool(doc["launch_raw"]);job=launch["job"];state=tool(doc["status_raw"])
    need(doc["schema"]=="heptatorch.boundary215.publisher-failure-authority.v1"
        and request["args"]==job["args"] and request["executable"]==job["executable"]=="/usr/bin/python3.12"
        and request["idempotency_key"]==job["idempotency_key"] and request["host"]==job["host"]=="desktop"
        and job["launch_state"]=="launched" and job["launch_error"] is None and launch["launch"]["ok"] is True
        and launch["local_record_pending"] is False,"exact original actual publisher launch")
    args=request["args"];need(args[:4]==["-I","-S","-B",str(PREFIX/"source/publish_recovered_length2_worker_v1.py")]
        and args[args.index("--output")+1]==str(owner) and args[args.index("--worker-id")+1]==str(i),
        "exact failed owner output and worker")
    need(state["job_id"]==job["id"] and state["state"]=="failed" and state["exit_code"]==1
        and state["output_complete"] is True and state["output_durable"] is True
        and state["terminal_publication_confirmed"] is True and state["timed_out"] is False
        and state["cancelled"] is False,"actual fully terminal failed original publisher")
    offsets={"stdout":0,"stderr":0};streams={"stdout":bytearray(),"stderr":bytearray()};last={}
    for raw in doc["pages_raw"]:
        page=tool(raw);need(page["job_id"]==job["id"],"all original streams have original failed identity")
        for name in offsets:
            item=page[name];data=bytes.fromhex(item["bytes_hex"])
            need(data==item["text"].encode() and item["offset"]==offsets[name]
                and item["next_offset"]==offsets[name]+len(data),"complete lossless original failed stream")
            streams[name].extend(data);offsets[name]=item["next_offset"];last[name]=item
    for name in offsets:
        need(last[name]["eof"] is True and last[name]["size"]==offsets[name]
            and state["log_bytes"][name]==dict(seen=offsets[name],stored=offsets[name])
            and state["log_synced"][name] is True and state["log_truncated"][name] is False
            and state["log_errors"][name] is None,"whole durable original failure logs remain failed")
    return dict(job_id=job["id"],authority=identity(path),original_status="failed",original_exit_code=1,
        stdout=dict(bytes=len(streams["stdout"]),sha256=hashlib.sha256(streams["stdout"]).hexdigest()),
        stderr=dict(bytes=len(streams["stderr"]),sha256=hashlib.sha256(streams["stderr"]).hexdigest()))
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for n in ("repository","owner-output","authority","output"):ap.add_argument("--"+n,type=Path,required=True)
    ap.add_argument("--worker-id",type=int,required=True);a=ap.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated explicit recovery")
    os.umask(0o077);owner=a.owner_output.resolve(strict=True);repo=a.repository.resolve(strict=True);out=a.output.absolute()
    need(owner.is_relative_to(PREFIX) and out.is_relative_to(PREFIX) and not out.is_relative_to(owner),"separate explicit data recovery output")
    need(0<=a.worker_id<8,"fixed original worker")
    proof=failure_authority(a.authority,owner,a.worker_id)
    part=owner/"part-0001";old=part/"push"
    watched=[a.authority,owner/"report.json",part/"part.json",part/"input-manifest.json",part/"command.json",
        part/"publisher-process.json",part/"publisher.stdout",part/"publisher.stderr",old/"prepared.json",old/"report.json"]
    pins={str(p):identity(p) for p in watched}
    outer=document(read(owner/"report.json"));prepared=document(read(old/"prepared.json"));failed=document(read(old/"report.json"))
    meta=document(read(part/"part.json"));manifest=document(read(part/"input-manifest.json"));child=document(read(part/"publisher-process.json"))
    need(outer["status"]=="FAIL_OR_INDETERMINATE_PUBLICATION" and outer["worker"]==a.worker_id
        and outer["driver"]["sha256"]==DRIVER and outer["publisher"]["sha256"]==PUBLISHER
        and outer["published_batches"]==[] and outer["parts"]==[],
        "failed first-part original coordinator is preserved")
    need(child["exit_code"]==1 and child["stdout_EOF"] is True and child["stderr_EOF"] is True
        and child["stdout"]==identity(part/"publisher.stdout") and child["stderr"]==identity(part/"publisher.stderr"),
        "actual original child failed with complete streams")
    need(prepared["status"]=="PREPARED_EXACT_FILES_COMMIT" and failed["status"]=="FAIL_OR_INDETERMINATE_PUBLICATION"
        and all(prepared[k]==failed[k] for k in ("commit","tree","parent","branch","files","staged","manifest","publisher"))
        and prepared["publisher"]["sha256"]==PUBLISHER
        and prepared["expected_remote"] is None and prepared["parent"]==outer["parent"]==meta["parent"]
        and prepared["branch"]==outer["branch"]==meta["branch"]
        and prepared["files"]==manifest["files"] and prepared["manifest"]==identity(part/"input-manifest.json"),
        "same exact originally prepared first-part commit and immutable inputs")
    branch=prepared["branch"];commit=prepared["commit"];tree=prepared["tree"]
    need(branch=="codex/hia-length2-native215-recovered-raw-w"+str(a.worker_id)+"-20261214",
        "only the exact authorized independent original raw branch")
    need(meta["worker"]==a.worker_id and meta["part"]==1 and len(meta["batches"])>0,"same original complete batch population")
    need(sum(x["bytes"] for x in prepared["files"])<=80000000,"same bounded original part")
    for item in prepared["staged"]:
        raw=read(item["source"]);need(identity(item["source"])=={k:item[k] for k in ("bytes","sha256")}
            and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==item["git_blob_sha1"],
            "all original staged source bytes and Git blobs unchanged")
    out.mkdir(parents=True,exist_ok=False);(out/"objects").mkdir();(out/"git").mkdir()
    env=dict(os.environ)
    for k in ("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):env.pop(k,None)
    env.update(GIT_INDEX_FILE=str(out/"git-index"),GIT_OBJECT_DIRECTORY=str(out/"objects"),
        GIT_ALTERNATE_OBJECT_DIRECTORIES=str(owner/"objects")+":"+str(repo/".git/objects"),GIT_TERMINAL_PROMPT="0")
    steps=[]
    def git(*args,check=True):
        number=len(steps);base=out/"git"/str(number).zfill(3)
        argv=["git","-c","maintenance.auto=false","-c","gc.auto=0","-C",str(repo),*args]
        try:r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=1800)
        except subprocess.TimeoutExpired as e:
            stdout=e.stdout or b"";stderr=e.stderr or b""
            base.with_suffix(".stdout").write_bytes(stdout);base.with_suffix(".stderr").write_bytes(stderr)
            steps.append(dict(argv=argv,timeout_seconds=1800,timed_out=True,exit_code=None,
                stdout=identity(base.with_suffix(".stdout")),stderr=identity(base.with_suffix(".stderr")),streams_complete=False));raise
        base.with_suffix(".stdout").write_bytes(r.stdout);base.with_suffix(".stderr").write_bytes(r.stderr)
        steps.append(dict(argv=argv,timeout_seconds=1800,timed_out=False,exit_code=r.returncode,
            stdout=identity(base.with_suffix(".stdout")),stderr=identity(base.with_suffix(".stderr")),streams_complete=True))
        if check:need(r.returncode==0,"explicit Git operation failed; complete raw streams preserved")
        return r
    def text(*args):return git(*args).stdout.decode().strip()
    def remote():
        raw=text("ls-remote","--heads","origin","refs/heads/"+branch)
        if not raw:return None
        words=raw.split();need(len(words)==2 and words[1]=="refs/heads/"+branch,"exact original branch readback");return words[0]
    true_index=repo/".git/index";index=identity(true_index)
    need(index["sha256"]==INDEX and text("rev-parse","HEAD")==HEAD,"whole original shared checkout remains unchanged")
    report=dict(schema="heptatorch.boundary215.prepared-publication-reconciliation.v1",status="RUNNING",
        worker_id=a.worker_id,source=identity(Path(__file__)),original_failure=proof,original_control_files=pins,
        original_prepared=str(old/"prepared.json"),original_owner_output=str(owner),parent=prepared["parent"],
        branch=branch,commit=commit,tree=tree,staged=prepared["staged"],batch_metadata=meta,
        original_failure_not_rewritten=True,native_executed=False,full29920_qualification_claimed=False,
        shared_head_before=HEAD,shared_index_before=index,steps=steps)
    try:
        need(text("rev-parse",commit+"^{tree}")==tree,"same exact prepared Git tree")
        commit_text=git("cat-file","-p",commit).stdout.decode()
        need([s[7:] for s in commit_text.split("\n\n",1)[0].splitlines() if s.startswith("parent ")]==[prepared["parent"]],
            "same exact original single parent")
        for item in prepared["staged"]:
            line=text("ls-tree",commit,"--",item["path"])
            need(line=="100644 blob "+item["git_blob_sha1"]+"\t"+item["path"],"every original prepared path and complete blob")
        before=remote();report["remote_before"]=before
        need(before is None or before==commit,"only absent original branch or exact original prepared commit may reconcile")
        if before is None:
            pushed=git("push","--porcelain","--force-with-lease=refs/heads/"+branch+":","origin",
                commit+":refs/heads/"+branch,check=False)
            report["push_exit_code"]=pushed.returncode;report["push_performed"]=True
        else:report.update(push_performed=False,push_exit_code=None)
        after=remote();report["remote_after"]=after
        need(after==commit,"exact prepared commit must actually exist remotely after reconciliation")
        for p,pin in pins.items():need(identity(p)==pin,"all failed original evidence remains unchanged")
        for item in prepared["staged"]:need(identity(item["source"])=={k:item[k] for k in ("bytes","sha256")},"all original complete archive source bytes unchanged")
        need(text("rev-parse","HEAD")==HEAD and identity(true_index)==index,"shared complete original HEAD and index unchanged")
        report.update(status="PASS_EXACT_ORIGINAL_PREPARED_COMMIT_RECONCILED_AND_READ_BACK",
            shared_head_after=HEAD,shared_index_after=index,shared_worktree_not_modified=True)
    except BaseException as e:report.update(status="FAIL_OR_INDETERMINATE_PREPARED_RECONCILIATION",error_type=type(e).__name__,error=str(e));raise
    finally:save(out/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","worker_id","commit","tree","branch","remote_after","push_performed",
        "original_failure_not_rewritten","full29920_qualification_claimed")},sort_keys=True),flush=True)
if __name__=="__main__":main()
