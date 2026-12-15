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
PUBLISHER="a019b648da274e0e0073d43b95ff7683592b3570b8a0df172e4466027c30a30d"
PREFIX=Path("/home/qian-qi/heptatorch-1b03-index866-publication-v1")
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
def failure_authority(path,owner):
    doc=document(read(path));request=doc["request"];launch=tool(doc["launch_raw"]);job=launch["job"];state=tool(doc["status_raw"])
    need(doc["schema"]=="heptatorch.index866.coordinator-and-child-failure-authority.v1"
        and request["args"]==job["args"]==["-I","-S","-B","/home/qian-qi/heptatorch-1b03-index866-publication-coordinator.py"]
        and request["executable"]==job["executable"]=="/usr/bin/python3.12"
        and request["idempotency_key"]==job["idempotency_key"]=="heptatorch-1b03-index866-sequential-12mib-publication-v1"
        and request["host"]==job["host"]=="desktop" and job["id"]=="1a27afbed30-10ced-1e40b"
        and job["launch_state"]=="launched" and job["launch_error"] is None and launch["launch"]["ok"] is True
        and launch["local_record_pending"] is False,"exact original actual coordinator launch")
    need(state["job_id"]==job["id"] and state["state"]=="failed" and state["exit_code"]==1
        and state["output_complete"] is True and state["output_durable"] is True
        and state["terminal_publication_confirmed"] is True and state["timed_out"] is False
        and state["cancelled"] is False,"actual fully terminal failed original coordinator")
    offsets={"stdout":0,"stderr":0};streams={"stdout":bytearray(),"stderr":bytearray()};last={}
    for one in doc["pages_raw"]:
        page=tool(one);need(page["job_id"]==job["id"],"all original streams have original failed identity")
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
    cp=PREFIX/"coordinator-v1/phase-07"
    need(owner==PREFIX/"run-phase07" and identity(PREFIX/"coordinator-v1/producer.py")["sha256"]=="955df73b6aea256c5913a51dcd922a86e71c80e079dcd868fa41a324fbe78d5b",
        "exact frozen coordinator and its actual failed child")
    child=document(read(cp/"process.json"));intent=document(read(cp/"request.json"));started=document(read(cp/"started.json"))
    expected=["/usr/bin/python3.12","-I","-S","-B",str(PREFIX/"publisher.py"),"--repository","/home/qian-qi/heptatorch-1b03-run/repo",
        "--manifest",str(PREFIX/"phase-07.json"),"--output",str(owner),"--objects",str(PREFIX/"objects"),
        "--parent","d43f1151d0a4bb995f0d46274ea9c1a46dc43057","--branch","codex/hia-index866-full-raw-20261215",
        "--message","Publish Index866 complete original evidence phase 07 of20"]
    need(child["argv"]==intent["argv"]==started["argv"]==expected and child["pid"]==started["pid"]
        and started["request"]==identity(cp/"request.json") and child["exit_code"]==1
        and child["timed_out"] is False and child["complete_regular_file_streams"] is True
        and intent["expected_parent"]=="d43f1151d0a4bb995f0d46274ea9c1a46dc43057"
        and intent["manifest"]==identity(PREFIX/"phase-07.json") and intent["timeout_seconds"]==3300
        and intent["automatic_retry"] is False,"actual exact failed publisher child, never a native failure")
    for name in offsets:need(child[name]==identity(cp/name),"complete original failed child streams")
    coordinator=document(read(PREFIX/"coordinator-v1/report.json"))
    need(coordinator["status"]=="FAIL_OR_INDETERMINATE_SEQUENTIAL_PUBLICATION" and len(coordinator["phases"])==8
        and coordinator["phases"][-1]["process"]==child and coordinator["phases"][-1]["phase"]==7
        and all(r["phase"]==i and r["status"]=="PASS_EXACT_PHASE_AND_REMOTE_READBACK" for i,r in enumerate(coordinator["phases"][:7])),
        "seven completed original phases and one retained actual failed phase")
    controls=[cp/n for n in ("process.json","request.json","started.json","stdout","stderr")]
    controls.extend([PREFIX/"coordinator-v1/report.json",PREFIX/"coordinator-v1/producer.py"])
    return dict(job_id=job["id"],authority=identity(path),original_status="failed",original_exit_code=1,
        child_exit_code=1,child_process=identity(cp/"process.json"),control_files={str(p):identity(p) for p in controls},
        stdout=dict(bytes=len(streams["stdout"]),sha256=hashlib.sha256(streams["stdout"]).hexdigest()),
        stderr=dict(bytes=len(streams["stderr"]),sha256=hashlib.sha256(streams["stderr"]).hexdigest()))
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for n in ("repository","owner-output","authority","output"):ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated explicit recovery")
    os.umask(0o077);owner=a.owner_output.resolve(strict=True);repo=a.repository.resolve(strict=True);out=a.output.absolute()
    need(owner.is_relative_to(PREFIX) and out.is_relative_to(PREFIX) and not out.is_relative_to(owner),"separate explicit data recovery output")
    proof=failure_authority(a.authority,owner)
    old=owner
    manifest_path=PREFIX/"phase-07.json"
    watched=[a.authority,old/"prepared.json",old/"report.json",manifest_path,*map(Path,proof["control_files"])]
    prepared=document(read(old/"prepared.json"));failed=document(read(old/"report.json"));manifest=document(read(manifest_path))
    need(identity(old/"prepared.json")["sha256"]=="a0af25967f3f2f7ebff865164660aeb5b7c6bf4c3efc008c8f6ecdbd5f51b87d"
        and identity(old/"report.json")["sha256"]=="81c9a9219677db5284e2d3f6f4b2dd44e9f864d7db921dc78a8da9e2528d628a",
        "exact immutable failed report and originally prepared commit")
    need(prepared["status"]=="PREPARED_EXACT_FILES_COMMIT" and failed["status"]=="FAIL_OR_INDETERMINATE_PUBLICATION"
        and all(prepared[k]==failed[k] for k in ("commit","tree","parent","branch","files","staged","manifest","publisher"))
        and prepared["publisher"]["sha256"]==PUBLISHER
        and prepared["expected_remote"]==prepared["parent"]=="d43f1151d0a4bb995f0d46274ea9c1a46dc43057"
        and prepared["files"]==manifest["files"] and prepared["manifest"]==identity(manifest_path),
        "same exact originally prepared eighth part and complete input manifest")
    for step in failed["steps"]:
        for stream in ("stdout","stderr"):
            path=old/step[stream+"_file"]
            need(identity(path)==dict(bytes=step[stream+"_bytes"],sha256=step[stream+"_sha256"]),"complete original Git stream")
            watched.append(path)
    need(len(failed["steps"])==13 and failed["steps"][11]["argv"][0]=="push"
        and failed["steps"][11]["exit_code"]==1 and failed["steps"][12]["exit_code"]==0,
        "actual original failed push and its completed remote readback remain failed")
    need(read(old/"git-011.stderr").decode()=="error: RPC 失败。HTTP 408 curl 22 The requested URL returned error: 408\nsend-pack: unexpected disconnect while reading sideband packet\nfatal: 远端意外挂断了\n",
        "actual complete HTTP408 stderr, not an inferred transport error")
    pins={str(p):identity(p) for p in watched}
    branch=prepared["branch"];commit=prepared["commit"];tree=prepared["tree"]
    need(branch=="codex/hia-index866-full-raw-20261215"
        and commit=="340df0886d6e89ff7397907c50c8eedc585abb45"
        and tree=="f52ae72f030cfd4b7a34b459a76c710ba037d795",
        "only the exact original Index866 prepared commit")
    need(len(prepared["staged"])==len(prepared["files"])==1
        and prepared["staged"][0]["path"]=="evidence/common2019-index866-complete/transport12/complete.tar.xz.part-007"
        and sum(x["bytes"] for x in prepared["files"])==12582912,"same complete original12MiB part")
    for item in prepared["staged"]:
        raw=read(item["source"]);need(identity(item["source"])=={k:item[k] for k in ("bytes","sha256")}
            and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==item["git_blob_sha1"],
            "all original staged source bytes and Git blobs unchanged")
    out.mkdir(parents=True,exist_ok=False);(out/"objects").mkdir();(out/"git").mkdir()
    env=dict(os.environ)
    for k in ("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):env.pop(k,None)
    env.update(GIT_INDEX_FILE=str(out/"git-index"),GIT_OBJECT_DIRECTORY=str(out/"objects"),
        GIT_ALTERNATE_OBJECT_DIRECTORIES=str(PREFIX/"objects")+":"+str(repo/".git/objects"),GIT_TERMINAL_PROMPT="0")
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
    report=dict(schema="heptatorch.index866.prepared-publication-reconciliation.v1",status="RUNNING",
        source=identity(Path(__file__)),original_failure=proof,original_control_files=pins,
        original_prepared=str(old/"prepared.json"),original_owner_output=str(owner),parent=prepared["parent"],
        branch=branch,commit=commit,tree=tree,staged=prepared["staged"],publication_manifest=manifest,
        original_failure_not_rewritten=True,native_executed=False,application_qualification_claimed=False,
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
        need(before==prepared["parent"] or before==commit,"only original parent or exact original prepared commit may reconcile")
        if before==prepared["parent"]:
            pushed=git("push","--porcelain","--force-with-lease=refs/heads/"+branch+":"+prepared["parent"],"origin",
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
    print(json.dumps({k:report[k] for k in ("status","commit","tree","branch","remote_after","push_performed",
        "original_failure_not_rewritten","application_qualification_claimed")},sort_keys=True),flush=True)
if __name__=="__main__":main()
