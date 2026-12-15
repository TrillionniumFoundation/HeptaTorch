#!/usr/bin/env python3
"""Publish the entire verified original public-F64 logical192 archive through exact bounded Git batches."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

BRANCH="codex/hia-common2019-public-f64-logical192-raw-20261215"
PREFIX="reports/common2019_public_f64_logical192_v1/desktop-complete-raw-20261215"
TASK=Path("/home/qian-qi/heptatorch-1b03-public192-evidence-v1")
OUTPUT=TASK/"raw-publication-v2"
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
    completed=json.loads(bind(TASK/"archive-report-v2.json"))
    need(completed["status"]=="PASS_COMPLETE_ORIGINAL_PUBLIC192_ARCHIVE_READBACK"
         and completed["required_original35_group"]=="public_f64_logical192"
         and completed["tensor_cases"]==192 and completed["native_sessions"]==196
         and completed["packet_controls"]==18 and completed["allocation_controls"]==2
         and completed["native_boundary_controls"]==2
         and completed["all_qualified_input_files_preserved"] is True
         and completed["all_prior_failures_preserved"] is True
         and completed["original_all196_reexecuted"] is True
         and completed["extra_f64_noAD1124_counted_as_this_original_group"] is False
         and completed["linear_overlap_index_whole_original_packer_inverse_exact"] is True
         and completed["original8_transport_controls_reapplied"] is True
         and completed["prior_quadratic_archive_cancelled_exit_code"]==-15
         and completed["previous_archive_failure_or_cancellation_relabelled"] is False
         and completed["all_previous_archive_partial_files_preserved"] is True,
         "whole actual original192/196 execution and retained preparation failure")
    archive=TASK/"complete-original-public192-source-build-reference-and-raw-v2.tar.xz"
    archive_pin=identity(archive);watched[str(archive)]=archive_pin
    need(archive_pin==completed["compressed_archive"],"every complete compressed archive byte")
    readback=json.loads(bind(TASK/"archive-readback-v2.json"))
    need(readback["status"]=="PASS_COMPLETE_ARCHIVE_AND_PHYSICAL_INPUT_READBACK"
         and readback["complete_source_census_equal"] is True
         and readback["all_physical_member_bytes_reread"] is True and readback["all_tar_member_bytes_verified"] is True,
         "complete actual tar and physical input census readback")
    archive_launch=json.loads(bind(TASK/"archive-process-v2/launch.sdk.json"))
    archive_authority=json.loads(bind(TASK/"archive-process-v2/authority.sdk.json"))
    archive_streams=json.loads(bind(TASK/"archive-process-v2/complete-streams.sdk.json"))
    need(archive_launch["launch"]["ok"] and archive_launch["job"]["host"]=="desktop"
         and archive_launch["job"]["executable"]=="/usr/bin/python3.12"
         and archive_launch["job"]["args"]==["-I","-S","-B",str(TASK/"control-v2/archive_public192_v2.py"),"--qualification-sha256",completed["qualification_identity"]["sha256"]]
         and archive_launch["job"]["id"]==archive_authority["job_id"]==archive_streams["job_id"],"exact actual archive process request")
    need(archive_authority["state"]=="succeeded"and archive_authority["exit_code"]==0
         and not archive_authority["timed_out"]and not archive_authority["cancelled"]
         and archive_authority["output_complete"]and archive_authority["output_durable"]
         and archive_authority["terminal_publication_confirmed"]
         and archive_authority["log_errors"]==dict(stdout=None,stderr=None),"actual archive authority, not a report-only success")
    for kind in ("stdout","stderr"):
        stream=archive_streams[kind];raw=bytes.fromhex(stream["bytes_hex"])
        need(stream["eof"]and stream["offset"]==0 and stream["next_offset"]==stream["size"]==len(raw)
             ==archive_authority["log_bytes"][kind]["seen"]==archive_authority["log_bytes"][kind]["stored"]
             and not archive_authority["log_truncated"][kind]and archive_authority["log_synced"][kind],"whole actual archive process streams")
    need(archive_streams["stderr"]["size"]==0 and json.loads(bytes.fromhex(archive_streams["stdout"]["bytes_hex"]))==completed,"entire observed archive terminal report")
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
    parts_doc=dict(schema="heptatorch.original-public192.complete-archive-parts.v1",archive=archive_pin,
        archive_filename=archive.name,part_bytes=step,parts=parts,tensor_cases=192,native_sessions=196,
        original192_numerical_predicates_unchanged=True,all196_original_physical_sessions_included=True,
        packet_controls=18,allocation_controls=2,native_boundary_controls=2,
        all_prior_failed_attempts_included=True,
        source_original_reference_and_selected2019_build_included=True,
        extra_f64_noAD1124_counted_as_this_original_group=False,full_pytorch_rewrite_complete=False)
    save(OUTPUT/"archive-parts.json",parts_doc);files.append((PREFIX+"/archive-parts.json",OUTPUT/"archive-parts.json"))
    for relative,path in [
        ("archive-manifest.json",TASK/"archive-v2/manifest.json"),
        ("archive-report.json",TASK/"archive-report-v2.json"),
        ("archive-readback.json",TASK/"archive-readback-v2.json"),
        ("qualification.json",Path("/home/qian-qi/heptatorch-1b03-public192-current2019-run-v2/report.json")),
        ("complete-original196-physical-readback.json",Path("/home/qian-qi/heptatorch-1b03-public192-current2019-run-v2/complete-original196-physical-readback.json")),
        ("original-preparation-failure.json",Path("/home/qian-qi/heptatorch-1b03-public192-current2019-prepare-v1/report.json")),
        ("native-process-launch.json",TASK/"control-v1/qualification-launch.sdk.json"),
        ("native-process-authority.json",TASK/"control-v1/qualification-authority.sdk.json"),
        ("native-process-complete-streams.json",TASK/"control-v1/qualification-complete-streams.sdk.json"),
        ("archive-verify.stdout",TASK/"archive-process-v2/verify.stdout"),
        ("archive-verify.stderr",TASK/"archive-process-v2/verify.stderr"),
        ("archive-verify-receipt.json",TASK/"archive-process-v2/verify-receipt.json"),
        ("archive-preflight.json",TASK/"archive-process-v2/preflight.json"),
        ("archive-process-launch.json",TASK/"archive-process-v2/launch.sdk.json"),
        ("archive-process-authority.json",TASK/"archive-process-v2/authority.sdk.json"),
        ("archive-process-complete-streams.json",TASK/"archive-process-v2/complete-streams.sdk.json"),
    ]:
        bind(path);files.append((PREFIX+"/"+relative,path))
    need(all(identity(path)["bytes"]<48*1024*1024 for _,path in files),"every individual Git artifact within explicit byte budget")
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
    report=dict(schema="heptatorch.original-public192.complete-raw-publication.v1",
        status="FAIL_OR_INDETERMINATE_PUBLICATION",parent=args.parent,branch=BRANCH,prefix=PREFIX,operations=operations,
        native_executed_by_publisher=False,full_pytorch_rewrite_complete=False)
    try:
        need(text("rev-parse","HEAD")==SHARED_HEAD and index_before["sha256"]==SHARED_INDEX,"exact shared checkout remains frozen")
        need(remote() is None,"only the new explicit original public192 raw branch may be created")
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
        for item in staged:
            need(git("cat-file","blob",item["git_blob_sha1"]).stdout==read(Path(item["source"])),"complete staged Git object reread")
        need(text("rev-parse","HEAD")==SHARED_HEAD and identity(index)==index_before,"shared worktree and full index unchanged before push")
        report.update(status="PREPARED_COMPLETE_RAW_TREE",tree=tree,staged=staged,archive=archive_pin,batch_commits=[])
        save(OUTPUT/"prepared.json",report)
        # All complete objects are locally verified before any remote mutation.
        # Each bounded batch extends only this previously absent evidence branch.
        batches=[];batch=[];batch_bytes=0;limit=6*1024*1024;maximum=48*1024*1024
        for item in staged:
            need(item["bytes"]<=maximum,"each exact unsplit metadata blob fits the48MiB cap")
            if batch and batch_bytes+item["bytes"]>limit:
                batches.append(batch);batch=[];batch_bytes=0
            batch.append(item);batch_bytes+=item["bytes"]
        if batch:batches.append(batch)
        need(sum(len(batch)for batch in batches)==len(staged)and bool(batches),"every complete staged blob assigned once")
        git("read-tree",args.parent)
        previous=args.parent;expected_remote=None;seen={}
        for number,batch in enumerate(batches):
            for item in batch:
                git("update-index","--add","--cacheinfo","100644",item["git_blob_sha1"],item["path"])
                need(item["path"]not in seen,"unique once-only bounded raw publication")
                seen[item["path"]]=item["git_blob_sha1"]
            batch_tree=text("write-tree","--missing-ok")
            current={}
            for line in text("ls-tree","-r",batch_tree,"--",PREFIX).splitlines():
                metadata,path=line.split("\t",1);mode,kind,oid=metadata.split()
                need(mode=="100644"and kind=="blob"and path not in current,"whole ordinary partial-tree census")
                current[path]=oid
            need(current==seen,"every completed batch tree is exactly its declared cumulative files")
            message=("Preserve original public-F64 logical192 complete raw archive batch %d of %d; completeness requires final publication and remote readback\n"%(number+1,len(batches))).encode()
            commit=git("commit-tree",batch_tree,"-p",previous,stdin=message).stdout.decode().strip()
            need(remote()==expected_remote,"exact own previous batch lease before mutation")
            item=dict(index=number,parent=previous,commit=commit,tree=batch_tree,files=len(batch),
                      bytes=sum(row["bytes"]for row in batch),cumulative_files=len(seen),
                      expected_remote=expected_remote,numeric_qualification_transferred=False,attempts=[])
            save(OUTPUT/("batch-%04d-prepared.json"%number),item)
            for attempt in range(4):
                need(remote()==expected_remote,"exact own prior ref before every bounded attempt")
                pushed=git("push","--porcelain","--force-with-lease=refs/heads/"+BRANCH+":"+(expected_remote or ""),"origin",commit+":refs/heads/"+BRANCH,check=False)
                actual=remote()
                item["attempts"].append(dict(attempt=attempt,push_exit_code=pushed.returncode,remote_readback=actual))
                if actual==commit:break
                need(actual==expected_remote,"no unexplained remote branch mutation")
            item.update(push_exit_code=pushed.returncode,remote_readback=actual)
            save(OUTPUT/("batch-%04d-actual.json"%number),item)
            report["batch_commits"].append(item)
            need(actual==commit,"actual exact cumulative raw commit published and remote head read back")
            expected_remote=commit;previous=commit
        need(seen==expected and batch_tree==tree and remote()==commit,"final complete tree and every intended raw blob published")
        for path,pin in watched.items():need(identity(Path(path))==pin,"all full source and evidence bytes unchanged after every batch push")
        need(text("rev-parse","HEAD")==SHARED_HEAD and identity(index)==index_before,"entire shared checkout unchanged after publication")
        report.update(status="PASS_COMPLETE_ORIGINAL_PUBLIC192_RAW_OBJECTS_PUBLISHED",
            commit=commit,remote_readback=commit,push_exit_code=pushed.returncode,all_archive_parts_published=True,
            all_staged_object_bytes_reread=True,shared_head_after=SHARED_HEAD,shared_index_after=index_before,
            complete_original192_and196_evidence_preserved=True,full_remote_blob_download_readback_pending=True,
            target_batch_bytes=limit,max_single_blob_bytes=maximum,all_batch_heads_read_back=True,whole_final_tree_exact=True,
            archive_process_authority_exit_code=archive_authority["exit_code"])
    except BaseException as error:
        import traceback
        report.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        raise
    finally:save(OUTPUT/"report.json",report)
    print(json.dumps({key:report[key] for key in ("status","commit","tree","branch","remote_readback",
        "all_archive_parts_published","complete_original192_and196_evidence_preserved","shared_head_after",
        "full_remote_blob_download_readback_pending")},sort_keys=True))
if __name__=="__main__":main()
