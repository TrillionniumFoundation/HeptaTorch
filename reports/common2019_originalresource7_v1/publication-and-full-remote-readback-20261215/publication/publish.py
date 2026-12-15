#!/usr/bin/env python3
"""Publish all verified resource7 archive bytes on an isolated new branch and index."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

BRANCH="codex/hia-common2019-originalresource7-raw-20261215"
PREFIX="reports/common2019_originalresource7_v1/desktop-complete-raw-20261215"
TASK=Path("/data/heptatorch-1b03-originalresource7-evidence-v1")
OUTPUT=Path("/data/heptatorch-1b03-originalresource7-publication-v1")
REPOSITORY=Path("/home/qian-qi/heptatorch-1b03-run/repo")
SHARED_HEAD="9417890f015a84467737e4565abf0b009487eeeb"
SHARED_INDEX="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128"

def need(value,message):
    if not value:raise ValueError(message)

def read(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary independent evidence file")
    raw=path.read_bytes();after=path.lstat()
    key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(key(before)==key(after) and len(raw)==before.st_size,"whole immutable evidence bytes")
    return raw

def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def identity(path):return ident(read(path))
def git_blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def save(path,value):
    with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(path):return json.loads(read(path))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent",required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"full assertions and isolated publisher")
    need(re.fullmatch("[0-9a-f]{40}",args.parent) is not None,"explicit whole source parent")
    OUTPUT.mkdir(exist_ok=False);(OUTPUT/"objects").mkdir();(OUTPUT/"git").mkdir();(OUTPUT/"parts").mkdir()
    watched={}
    def bind(path):
        raw=read(path);watched[str(path)]=ident(raw);return raw
    source=Path(__file__).resolve();bind(source)
    completed=json.loads(bind(TASK/"archive-report.json"))
    need(completed["status"]=="PASS_COMPLETE_ORIGINALRESOURCE7_ARCHIVE_READBACK"
         and completed["actual_original7_qualification"]=="PASS_FULL_ORIGINAL_RESOURCE7_ON_COMMON2019"
         and completed["case_count"]==completed["native_transports"]==7
         and completed["worker_sessions"]==completed["allocation_controls"]==3
         and completed["all_qualified_input_files_preserved"] is True
         and completed["first_failed_attempt_preserved"] is True,
         "actual complete original7, all3 allocation-limit recoveries and complete preserved failure archive")
    archive=TASK/"complete-originalresource7-sources-build-and-raw.tar.xz"
    archive_raw=bind(archive)
    need(ident(archive_raw)==completed["compressed_archive"],"every complete compressed archive byte")
    readback=json.loads(bind(TASK/"archive-readback.json"))
    need(readback["status"]=="PASS_COMPLETE_ARCHIVE_AND_PHYSICAL_INPUT_READBACK"
         and readback["complete_source_census_equal"] is True
         and readback["all_physical_member_bytes_reread"] is True and readback["all_tar_member_bytes_verified"] is True,
         "complete actual tar and physical input census readback")
    files=[];parts=[];step=6*1024*1024
    for index,start in enumerate(range(0,len(archive_raw),step)):
        raw=archive_raw[start:start+step];path=OUTPUT/"parts"/("part-%06d.xzpart"%index)
        with path.open("xb") as f:f.write(raw)
        need(read(path)==raw,"every archive fragment exact write/read")
        target=PREFIX+"/archive/"+path.name
        row=dict(path=target,offset=start,**ident(raw),git_blob_sha1=git_blob(raw))
        parts.append(row);files.append((target,path))
    need(sum(p["bytes"] for p in parts)==len(archive_raw) and len(parts)>0,"complete ordered archive coverage")
    parts_doc=dict(schema="heptatorch.originalresource7.complete-archive-parts.v1",archive=ident(archive_raw),
        archive_filename=archive.name,part_bytes=step,parts=parts,all_original7_cases=True,all3_allocation_limit_recoveries=True,
        first_pre_native_failed_attempt_included=True,source_and_full_selected2019_build_included=True,
        numeric_predicate_edits=[],full_pytorch_rewrite_complete=False)
    save(OUTPUT/"archive-parts.json",parts_doc);files.append((PREFIX+"/archive-parts.json",OUTPUT/"archive-parts.json"))
    for relative,path in [
        ("archive-manifest.json",TASK/"archive/manifest.json"),
        ("archive-report.json",TASK/"archive-report.json"),
        ("archive-readback.json",TASK/"archive-readback.json"),
        ("qualification.json",Path("/data/heptatorch-1b03-originalresource7-run-v2/qualification/report.json")),
        ("native7-full-report.json",Path("/data/heptatorch-1b03-originalresource7-run-v2/qualification/original/report.json")),
        ("native-process-authority.json",TASK/"control/resource7-v2-authority.json"),
        ("archive-verify.stdout",TASK/"archive-process/verify.stdout"),
        ("archive-verify.stderr",TASK/"archive-process/verify.stderr"),
        ("archive-verify-receipt.json",TASK/"archive-process/verify-receipt.json"),
        ("archive-preflight.json",TASK/"archive-process/preflight.json"),
    ]:
        bind(path);files.append((PREFIX+"/"+relative,path))
    need(all(identity(path)["bytes"]<90*1024*1024 for _,path in files),"every individual Git artifact within explicit byte budget")
    env=dict(os.environ)
    for key in ("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):
        env.pop(key,None)
    env.update(GIT_INDEX_FILE=str(OUTPUT/"index"),GIT_OBJECT_DIRECTORY=str(OUTPUT/"objects"),
        GIT_ALTERNATE_OBJECT_DIRECTORIES=str(REPOSITORY/".git/objects"),GIT_TERMINAL_PROMPT="0",
        GIT_AUTHOR_NAME="Codex",GIT_AUTHOR_EMAIL="codex@openai.com",GIT_COMMITTER_NAME="Codex",GIT_COMMITTER_EMAIL="codex@openai.com")
    operations=[]
    def git(*argv,stdin=None,check=True):
        stem=OUTPUT/"git"/("%03d"%len(operations))
        p=subprocess.run(["git","-c","maintenance.auto=false","-c","gc.auto=0","-C",str(REPOSITORY),*argv],
            input=stdin,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=1800)
        stem.with_suffix(".stdout").write_bytes(p.stdout);stem.with_suffix(".stderr").write_bytes(p.stderr)
        operations.append(dict(argv=list(argv),exit_code=p.returncode,stdout=identity(stem.with_suffix(".stdout")),stderr=identity(stem.with_suffix(".stderr"))))
        if check:need(p.returncode==0,"actual Git operation failed; all complete streams retained")
        return p
    def text(*argv):return git(*argv).stdout.decode().strip()
    def remote():
        raw=text("ls-remote","--heads","origin","refs/heads/"+BRANCH)
        if not raw:return None
        fields=raw.split();need(len(fields)==2 and fields[1]=="refs/heads/"+BRANCH,"exact own remote branch")
        return fields[0]
    index=REPOSITORY/".git/index"
    index_before=identity(index)
    report=dict(schema="heptatorch.originalresource7.complete-raw-publication.v1",
        status="FAIL_OR_INDETERMINATE_PUBLICATION",parent=args.parent,branch=BRANCH,prefix=PREFIX,operations=operations,
        native_executed_by_publisher=False,full_pytorch_rewrite_complete=False)
    try:
        need(text("rev-parse","HEAD")==SHARED_HEAD and index_before["sha256"]==SHARED_INDEX,"exact shared checkout remains frozen")
        need(remote() is None,"only the new explicit resource7 raw branch may be created")
        git("fetch","--no-write-fetch-head","--filter=blob:none","--no-tags","origin",args.parent)
        need(text("rev-parse",args.parent+"^{commit}")==args.parent,"exact retained whole source parent")
        need(text("ls-tree","-r",args.parent,"--",PREFIX)=="","new isolated evidence subtree")
        git("read-tree",args.parent)
        staged=[]
        for target,path in files:
            raw=bind(path);oid=text("hash-object","-w",str(path))
            need(oid==git_blob(raw),"complete physical bytes equal exact Git blob")
            git("update-index","--add","--cacheinfo","100644",oid,target)
            staged.append(dict(path=target,source=str(path),**ident(raw),git_blob_sha1=oid))
        tree=text("write-tree","--missing-ok")
        expected={x["path"]:x["git_blob_sha1"] for x in staged}
        actual={}
        for line in text("ls-tree","-r",tree,"--",PREFIX).splitlines():
            metadata,path=line.split("\t",1);mode,kind,oid=metadata.split()
            need(mode=="100644" and kind=="blob" and path not in actual,"whole ordinary unique published subtree")
            actual[path]=oid
        need(actual==expected,"all and only every intended complete raw blob staged")
        commit=git("commit-tree",tree,"-p",args.parent,stdin=b"Preserve all original resource7 native raw evidence, full selected build and retained pre-native failure\n").stdout.decode().strip()
        for item in staged:
            need(git("cat-file","blob",item["git_blob_sha1"]).stdout==read(Path(item["source"])),"complete staged Git object reread")
        need(text("rev-parse","HEAD")==SHARED_HEAD and identity(index)==index_before,"shared worktree and full index unchanged before push")
        report.update(status="PREPARED_COMPLETE_RAW_COMMIT",commit=commit,tree=tree,staged=staged,archive=ident(archive_raw))
        save(OUTPUT/"prepared.json",report)
        pushed=git("push","--porcelain","--force-with-lease=refs/heads/"+BRANCH+":","origin",commit+":refs/heads/"+BRANCH,check=False)
        need(remote()==commit,"actual exact complete raw commit published and remote head read back")
        for path,pin in watched.items():need(identity(Path(path))==pin,"all full source and evidence bytes unchanged after push")
        need(text("rev-parse","HEAD")==SHARED_HEAD and identity(index)==index_before,"entire shared checkout unchanged after publication")
        report.update(status="PASS_COMPLETE_ORIGINALRESOURCE7_RAW_OBJECTS_PUBLISHED",
            remote_readback=commit,push_exit_code=pushed.returncode,all_archive_parts_published=True,
            all_staged_object_bytes_reread=True,shared_head_after=SHARED_HEAD,shared_index_after=index_before,
            complete_original7_evidence_preserved=True,full_remote_blob_download_readback_pending=True)
    except BaseException as error:
        import traceback
        report.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        raise
    finally:save(OUTPUT/"report.json",report)
    print(json.dumps({key:report[key] for key in ("status","commit","tree","branch","remote_readback",
        "all_archive_parts_published","complete_original7_evidence_preserved","shared_head_after",
        "full_remote_blob_download_readback_pending")},sort_keys=True))
if __name__=="__main__":main()
