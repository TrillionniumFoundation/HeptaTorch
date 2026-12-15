#!/usr/bin/env python3
"""Reconcile the same corrected original76 prepared archive commit, preserving its failed publication."""
import hashlib,json,os,stat,subprocess,sys
from pathlib import Path
HEAD="9417890f015a84467737e4565abf0b009487eeeb"
INDEX="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128"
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

def main():
    os.umask(0o077)
    payload=document(sys.stdin.read())
    owner=Path("/data/heptatorch-1b03-sum2-publication-v2/original76-gradfn")
    old=owner/"push";repo=Path("/home/qian-qi/heptatorch-1b03-run/repo")
    out=owner/"reconcile-push-01";out.mkdir(exist_ok=False);(out/"objects").mkdir();(out/"git").mkdir()
    for fd,name in((1,"coordinator.stdout"),(2,"coordinator.stderr")):
        d=os.open(str(out/name),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.dup2(d,fd);os.close(d)
    save(out/"source-request.json",payload)
    authority=tool(payload["status"]);launch=tool(payload["launch"]);streams=tool(payload["streams"]);request=payload["request"]
    need(authority["job_id"]==launch["job"]["id"]==streams["job_id"]=="1a2791c0990-10ced-1cf58","exact failed original H identity")
    need(authority["state"]=="failed" and authority["exit_code"]==1 and authority["output_complete"] and authority["output_durable"]
         and authority["terminal_publication_confirmed"] and not authority["timed_out"] and not authority["cancelled"],"complete terminal original failure")
    need(request["args"]==launch["job"]["args"] and request["host"]==launch["job"]["host"]=="desktop"
         and request["executable"]==launch["job"]["executable"]=="/usr/bin/python3.12"
         and request["idempotency_key"]==launch["job"]["idempotency_key"] and launch["launch"]["ok"] and not launch["local_record_pending"],"full exact original launch")
    for c in("stdout","stderr"):
        s=streams[c];data=bytes.fromhex(s["bytes_hex"]);expected=0 if c=="stdout" else 835
        need(s["eof"] and s["offset"]==0 and s["next_offset"]==s["size"]==len(data)==expected
            and data==s["text"].encode() and authority["log_bytes"][c]==dict(seen=expected,stored=expected)
            and authority["log_synced"][c] and not authority["log_truncated"][c] and authority["log_errors"][c] is None,
            "all actual top-level original H stream bytes complete and durable")
    need(streams["stdout"]["text"]=="" and "AssertionError: remote readback must equal the exact prepared commit" in streams["stderr"]["text"],
        "preserve the actual original835-byte remote-readback failure")
    watched=[old/"prepared.json",old/"report.json",old/"git-index",owner/"manifest.json",owner/"commit_original76_gradfn_exact_files_v1.py"]
    pins={str(p):identity(p)for p in watched}
    need(pins[str(old/"report.json")]==dict(bytes=10602,sha256="bdefd7c954cc3ecae2e749fcf43879fe769cf40cbf7a354280c779808d71ddfd"),"exact observed complete original failure report")
    prepared=document(read(old/"prepared.json"));failed=document(read(old/"report.json"));manifest=document(read(owner/"manifest.json"))
    need(prepared["status"]=="PREPARED_EXACT_FILES_COMMIT" and failed["status"]=="FAIL_OR_INDETERMINATE_PUBLICATION"
        and all(prepared[k]==failed[k]for k in("commit","tree","parent","branch","files","staged","manifest","publisher")),"preserved original failed prepared commit")
    need(request["args"][:4]==["-I","-S","-B",str(owner/"commit_original76_gradfn_exact_files_v1.py")]
        and request["args"][request["args"].index("--output")+1]==str(old)
        and launch["job"]["launch_state"]=="launched" and launch["job"]["launch_error"] is None
        and launch["job"]["env_keys"]==[] and launch["job"]["cwd"] is None,
        "actual direct H publisher without invented supervisor or child files")
    need(prepared["commit"]=="50c647cf28144cb90dbbed4fb90eef1dc0524f5b" and prepared["parent"]=="4080e7d0516c8b5d5fbaa394b267f5e0b16ae045"
        and prepared["branch"]=="codex/hia-common2019-original76-gradfn-raw-20261215" and prepared["expected_remote"] is None,"only exact authorized original publication")
    need(prepared["files"]==manifest["files"] and prepared["manifest"]==identity(owner/"manifest.json")
        and prepared["publisher"]==identity(owner/"commit_original76_gradfn_exact_files_v1.py")
        and prepared["publisher"]["sha256"]=="a8ea877d696f5224c61513664349006428ec94bad935807b0c6052181d2e24b1","all original immutable publisher inputs")
    need(len(prepared["files"])==3 and sum(x["bytes"]for x in prepared["files"])<=80000000
        and {x["path"] for x in prepared["files"]}=={"evidence/common2019-original76-gradfn-complete/"+n for n in ("complete.tar.xz","files.json","archive-receipt.json")},"same exact three bounded original artifacts")
    for item in prepared["staged"]:
        raw=read(item["source"]);need(len(raw)==item["bytes"] and hashlib.sha256(raw).hexdigest()==item["sha256"]
            and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==item["git_blob_sha1"]
            and item["path"].startswith("evidence/common2019-original76-gradfn-complete/"),"same complete source artifact and explicit Git path")
    branch=prepared["branch"];commit=prepared["commit"];tree=prepared["tree"]
    env=dict(os.environ)
    for k in("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):env.pop(k,None)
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
    need(index["sha256"]==INDEX and text("rev-parse","HEAD")==HEAD,"unchanged original941 HEAD and exact shared index")
    report=dict(schema="heptatorch.common2019.original76.prepared-publication-reconciliation.v1",status="RUNNING",original_failure_authority=payload,
        original_control_files=pins,original_prepared=str(old/"prepared.json"),parent=prepared["parent"],branch=branch,commit=commit,tree=tree,
        staged=prepared["staged"],original_failure_not_rewritten=True,native_executed=False,native_qualification_claimed=False,
        shared_head_before=HEAD,shared_index_before=index,steps=steps)
    try:
        need(text("rev-parse",commit+"^{tree}")==tree,"same exact prepared Git tree")
        commit_text=git("cat-file","-p",commit).stdout.decode()
        need([s[7:]for s in commit_text.split("\n\n",1)[0].splitlines()if s.startswith("parent ")]==[prepared["parent"]],"same exact original parent")
        for item in prepared["staged"]:
            line=text("ls-tree",commit,"--",item["path"])
            need(line=="100644 blob "+item["git_blob_sha1"]+"\t"+item["path"],"every complete original path and blob")
        before=remote();report["remote_before"]=before
        need(before is None or before==commit,"only absent original branch or exact prepared commit may reconcile")
        if before is None:
            pushed=git("push","--porcelain","--force-with-lease=refs/heads/"+branch+":","origin",commit+":refs/heads/"+branch,check=False)
            report.update(push_exit_code=pushed.returncode,push_performed=True)
        else:report.update(push_performed=False,push_exit_code=None)
        after=remote();report["remote_after"]=after
        need(after==commit,"exact prepared commit must exist remotely after reconciliation")
        for p,pin in pins.items():need(identity(p)==pin,"every preserved original failure file unchanged")
        for item in prepared["staged"]:need(identity(item["source"])=={k:item[k]for k in("bytes","sha256")},"all original archive bytes unchanged")
        need(text("rev-parse","HEAD")==HEAD and identity(true_index)==index,"exact shared HEAD and index unchanged after push")
        report.update(status="PASS_EXACT_ORIGINAL_PREPARED_COMMIT_RECONCILED_AND_READ_BACK",shared_head_after=HEAD,shared_index_after=index,shared_worktree_not_modified=True)
    except BaseException as e:report.update(status="FAIL_OR_INDETERMINATE_PREPARED_RECONCILIATION",error_type=type(e).__name__,error=str(e));raise
    finally:save(out/"report.json",report)
if __name__=="__main__":main()
