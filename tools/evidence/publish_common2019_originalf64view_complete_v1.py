#!/usr/bin/env python3
"""Publish every verified original F64 no-AD and typed-successor archive byte using an isolated index."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

BRANCH="codex/hia-common2019-originalf64view-raw-20261215"
PREFIX="reports/common2019_originalf64view_v1/desktop-complete-raw-20261215"
TASK=Path("/home/qian-qi/heptatorch-1b03-f64-evidence-v1")
OUTPUT=TASK/"raw-publication-v1"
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
def identity(path):
    before=path.lstat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary single-link complete evidence")
    h=hashlib.sha256();size=0
    with path.open("rb")as f:
        for block in iter(lambda:f.read(1024*1024),b""):h.update(block);size+=len(block)
    after=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(key(before)==key(after)and size==before.st_size,"every complete streamed input byte stays stable")
    return dict(bytes=size,sha256=h.hexdigest())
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
    completed=json.loads(bind(TASK/"archive-report-v1.json"))
    need(completed["status"]=="PASS_COMPLETE_F64_NOAD_ARCHIVE_READBACK"
         and completed["actual_successor_qualification"]=="PASS_CURRENT2019_F64_NOAD_WITH_TWO_EXPLICIT_TYPED_CONTROLS"
         and completed["tensor_cases"]==1124 and completed["physical_sessions"]==1175
         and completed["actual_Torch_acceptances"]==852 and completed["actual_Torch_geometry_errors"]==272
         and completed["original_successful_sessions_reused"]==1174 and completed["fresh_complete_successor_sessions"]==1
         and completed["new_reference_cases"]==2 and completed["actual_allocation_refusals"]==3
         and completed["original_protocol_controls"]==19 and completed["unchanged_original_protocol_expectations"]==17
         and completed["explicit_typed_successor_dtypes"]==[5,6]and completed["no_AD_only"]and completed["rank_capacity"]==4
         and completed["all_qualified_input_files_preserved"] is True and completed["all_prior_failures_preserved"] is True,
         "whole actual original1124/1175 scope, exact two typed successors and complete retained failure archive")
    archive=TASK/"complete-originalf64view-sources-build-reference-and-raw.tar.xz"
    archive_pin=identity(archive);watched[str(archive)]=archive_pin
    need(archive_pin==completed["compressed_archive"],"every complete compressed archive byte")
    readback=json.loads(bind(TASK/"archive-readback-v1.json"))
    need(readback["status"]=="PASS_COMPLETE_ARCHIVE_AND_PHYSICAL_INPUT_READBACK"
         and readback["complete_source_census_equal"] is True
         and readback["all_physical_member_bytes_reread"] is True and readback["all_tar_member_bytes_verified"] is True,
         "complete actual tar and physical input census readback")
    files=[];parts=[];step=6*1024*1024
    with archive.open("rb")as source:
        for index,start in enumerate(range(0,archive_pin["bytes"],step)):
            raw=source.read(min(step,archive_pin["bytes"]-start));path=OUTPUT/"parts"/("part-%06d.xzpart"%index)
            need(len(raw)==min(step,archive_pin["bytes"]-start),"entire contiguous archive fragment")
            with path.open("xb")as f:f.write(raw)
            need(read(path)==raw,"every archive fragment exact write/read")
            target=PREFIX+"/archive/"+path.name
            row=dict(path=target,offset=start,**ident(raw),git_blob_sha1=git_blob(raw))
            parts.append(row);files.append((target,path))
        need(source.read(1)==b"","actual complete archive EOF")
    need(sum(p["bytes"]for p in parts)==archive_pin["bytes"]and len(parts)>0 and identity(archive)==archive_pin,"complete ordered archive coverage and unchanged whole archive")
    parts_doc=dict(schema="heptatorch.originalf64view.complete-archive-parts.v1",archive=archive_pin,
        archive_filename=archive.name,part_bytes=step,parts=parts,tensor_cases=1124,physical_sessions=1175,
        original_successful_sessions_reused=1174,fresh_complete_successor_sessions=1,new_typed_reference_cases=2,
        original19_controls_preserved_as17_unchanged_plus2_explicit_typed_successors=True,no_AD_only=True,
        all3_allocation_limit_recoveries=True,all_prior_failed_attempts_included=True,
        source_full_private_reference_and_selected2019_build_included=True,
        original1124_numeric_predicate_edits=[],full_pytorch_rewrite_complete=False)
    save(OUTPUT/"archive-parts.json",parts_doc);files.append((PREFIX+"/archive-parts.json",OUTPUT/"archive-parts.json"))
    for relative,path in [
        ("archive-manifest.json",TASK/"archive-v1/manifest.json"),
        ("archive-report.json",TASK/"archive-report-v1.json"),
        ("archive-readback.json",TASK/"archive-readback-v1.json"),
        ("qualification.json",TASK/"typed-controls-run-v2/report.json"),
        ("complete1175-physical-replay.json",TASK/"typed-controls-run-v2/complete1175-physical-replay.json"),
        ("combined-native-observations.json",TASK/"typed-controls-run-v2/combined-native-observations.json"),
        ("original-failed-full1175-report.json",Path("/data/heptatorch-1b03-originalf64view-run-v3/original/report.json")),
        ("native-process-authority.json",TASK/"control/typed-v2-authority.sdk.json"),
        ("archive-verify.stdout",TASK/"archive-process-v1/verify.stdout"),
        ("archive-verify.stderr",TASK/"archive-process-v1/verify.stderr"),
        ("archive-verify-receipt.json",TASK/"archive-process-v1/verify-receipt.json"),
        ("archive-preflight.json",TASK/"archive-process-v1/preflight.json"),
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
    report=dict(schema="heptatorch.originalf64view.complete-raw-publication.v1",
        status="FAIL_OR_INDETERMINATE_PUBLICATION",parent=args.parent,branch=BRANCH,prefix=PREFIX,operations=operations,
        native_executed_by_publisher=False,full_pytorch_rewrite_complete=False)
    try:
        need(text("rev-parse","HEAD")==SHARED_HEAD and index_before["sha256"]==SHARED_INDEX,"exact shared checkout remains frozen")
        need(remote() is None,"only the new explicit F64 no-AD raw branch may be created")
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
        commit=git("commit-tree",tree,"-p",args.parent,stdin=b"Preserve full original F64 no-AD and exact typed-successor raw evidence, private reference, selected build and all failures\n").stdout.decode().strip()
        for item in staged:
            need(git("cat-file","blob",item["git_blob_sha1"]).stdout==read(Path(item["source"])),"complete staged Git object reread")
        need(text("rev-parse","HEAD")==SHARED_HEAD and identity(index)==index_before,"shared worktree and full index unchanged before push")
        report.update(status="PREPARED_COMPLETE_RAW_COMMIT",commit=commit,tree=tree,staged=staged,archive=archive_pin)
        save(OUTPUT/"prepared.json",report)
        pushed=git("push","--porcelain","--force-with-lease=refs/heads/"+BRANCH+":","origin",commit+":refs/heads/"+BRANCH,check=False)
        need(remote()==commit,"actual exact complete raw commit published and remote head read back")
        for path,pin in watched.items():need(identity(Path(path))==pin,"all full source and evidence bytes unchanged after push")
        need(text("rev-parse","HEAD")==SHARED_HEAD and identity(index)==index_before,"entire shared checkout unchanged after publication")
        report.update(status="PASS_COMPLETE_ORIGINALF64VIEW_RAW_OBJECTS_PUBLISHED",
            remote_readback=commit,push_exit_code=pushed.returncode,all_archive_parts_published=True,
            all_staged_object_bytes_reread=True,shared_head_after=SHARED_HEAD,shared_index_after=index_before,
            complete_original1124_and1175_evidence_preserved=True,full_remote_blob_download_readback_pending=True)
    except BaseException as error:
        import traceback
        report.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        raise
    finally:save(OUTPUT/"report.json",report)
    print(json.dumps({key:report[key] for key in ("status","commit","tree","branch","remote_readback",
        "all_archive_parts_published","complete_original1124_and1175_evidence_preserved","shared_head_after",
        "full_remote_blob_download_readback_pending")},sort_keys=True))
if __name__=="__main__":main()
