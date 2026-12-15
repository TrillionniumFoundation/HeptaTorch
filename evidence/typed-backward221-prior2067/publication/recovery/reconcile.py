#!/usr/bin/env python3
"""Reconcile the exact prepared221 prior2067 native archive; retain complete original failure and Git streams."""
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
    owner=Path("/data/heptatorch-1b03-backward221-prior2067-publication-v1")
    old=owner/"publication-01";repo=Path("/home/qian-qi/heptatorch-1b03-run/repo")
    out=owner/"reconcile-push-02";out.mkdir(exist_ok=False);(out/"objects").mkdir();(out/"git").mkdir()
    for fd,name in((1,"coordinator.stdout"),(2,"coordinator.stderr")):
        d=os.open(str(out/name),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.dup2(d,fd);os.close(d)
    save(out/"source-request.json",payload)
    authority=tool(payload["status"]);launch=tool(payload["launch"]);streams=tool(payload["streams"]);request=payload["request"]
    need(authority["job_id"]==launch["job"]["id"]==streams["job_id"]=="1a278fc5e05-10ced-1ce32","exact failed original H identity")
    need(authority["state"]=="failed" and authority["exit_code"]==1 and authority["output_complete"] and authority["output_durable"]
         and authority["terminal_publication_confirmed"] and not authority["timed_out"] and not authority["cancelled"],"complete terminal original failure")
    need(request["args"]==launch["job"]["args"] and request["host"]==launch["job"]["host"]=="desktop"
         and request["executable"]==launch["job"]["executable"]=="/usr/bin/python3.12"
         and request["idempotency_key"]==launch["job"]["idempotency_key"] and launch["launch"]["ok"] and not launch["local_record_pending"],"full exact original launch")
    for c in("stdout","stderr"):
        s=streams[c];need(s["eof"] and s["offset"]==s["next_offset"]==s["size"]==0 and s["bytes_hex"]=="" and s["text"]==""
            and authority["log_bytes"][c]==dict(seen=0,stored=0) and authority["log_synced"][c]
            and not authority["log_truncated"][c] and authority["log_errors"][c] is None,"all original H streams fully empty and durable")
    watched=[old/"prepared.json",old/"report.json",owner/"manifest.json",owner/"process/runner.json",owner/"process/runner.stdout",owner/"process/runner.stderr",owner/"process/coordinator.stdout",owner/"process/coordinator.stderr",owner/"source/commit_prior2067_exact_files_data_v1.py",old/"git-step-0025.stderr"]
    watched.extend(sorted(old.glob("git-step-*.stdout")));watched.extend(sorted(old.glob("git-step-*.stderr")))
    pins={str(p):identity(p)for p in watched}
    prepared=document(read(old/"prepared.json"));failed=document(read(old/"report.json"));manifest=document(read(owner/"manifest.json"));child=document(read(owner/"process/runner.json"))
    need(prepared["status"]=="PREPARED_EXACT_FILES_COMMIT" and failed["status"]=="FAIL_OR_INDETERMINATE_PUBLICATION"
        and all(prepared[k]==failed[k]for k in("commit","tree","parent","branch","files","staged","manifest","publisher")),"preserved original failed prepared commit")
    need(child["started"] and child["exit_code"]==1 and child["stdout_EOF"] and child["stderr_EOF"] and not child["forced_cleanup"]
        and not child["cleanup_errors"] and not child["running_descendants_after_cleanup"],"complete original child failure and cleanup")
    for c in("stdout","stderr"):need(identity(owner/("process/runner."+c))==dict(bytes=child[c+"_bytes"],sha256=child[c+"_sha256"]),"full original child stream")
    need(prepared["commit"]=="40670c4973a1c115fe698bebdc68647675cb944b" and prepared["parent"]=="37d1a9b8f3ac38d4bcbe1750f166b31fd2801e02"
        and prepared["branch"]=="codex/hia-backward221-prior2067-20261214" and prepared["expected_remote"] is None,"only exact authorized original publication")
    need(prepared["files"]==manifest["files"] and prepared["manifest"]==identity(owner/"manifest.json")
        and prepared["publisher"]==identity(owner/"source/commit_prior2067_exact_files_data_v1.py")
        and prepared["publisher"]["sha256"]=="f2ca3eaebd6529b6530d7f42af2787c9b8f59479a46a70c57022eea665c34711","all original immutable publisher inputs")
    need(len(prepared["files"])==8 and sum(x["bytes"]for x in prepared["files"])<=80000000,"same complete eight bounded artifacts")
    for item in prepared["staged"]:
        raw=read(item["source"]);need(len(raw)==item["bytes"] and hashlib.sha256(raw).hexdigest()==item["sha256"]
            and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==item["git_blob_sha1"]
            and item["path"].startswith("evidence/typed-backward221-prior2067/"),"same complete source artifact and explicit Git path")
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
    report=dict(schema="heptatorch.backward221.prepared-publication-reconciliation.v1",status="RUNNING",original_failure_authority=payload,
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
