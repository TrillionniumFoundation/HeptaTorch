#!/usr/bin/env python3
"""Publish explicit immutable files through Git objects and a private index only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess

EXPECTED_CHECKOUT_HEAD="9417890f015a84467737e4565abf0b009487eeeb"
EXPECTED_REAL_INDEX_SHA="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128"
MAX_TOTAL_BYTES=142205552
MAX_FILE_BYTES=99999999


def need(value,message):
    if not value:raise AssertionError(message)


def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary single-link explicit input")
    raw=path.read_bytes();b=path.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable whole explicit input")
    return raw


def identity(path):
    raw=read(path)
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def save(path,value):
    with Path(path).open("x") as stream:json.dump(value,stream,sort_keys=True,indent=2);stream.write("\n")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("repository","manifest","output","objects"):
        parser.add_argument("--"+name,type=Path,required=True)
    for name in ("parent","branch","message"):parser.add_argument("--"+name,required=True)
    parser.add_argument("--create-branch",action="store_true")
    args=parser.parse_args();os.umask(0o077)
    repository=args.repository.resolve(strict=True);manifest_path=args.manifest.resolve(strict=True)
    manifest=json.loads(read(manifest_path));files=manifest["files"]
    need(isinstance(files,list) and files and sum(x["bytes"] for x in files)<=MAX_TOTAL_BYTES,"nonempty bounded explicit publication, at most142205552 bytes")
    need(len({x["path"] for x in files})==len(files),"unique explicit Git paths")
    need({x["path"] for x in files}==set(["evidence/unified2191-layout-complete/complete.tar.xz.part-000","evidence/unified2191-layout-complete/complete.tar.xz.part-001","evidence/unified2191-layout-complete/files.json","evidence/unified2191-layout-complete/archive-receipt.json"]) and args.parent=="3ea2a3226f67897ec52cefc31db3f71a87e97859","exact authorized unified2191 layout four files and fixed parent")
    need(len(args.parent)==40 and all(c in "0123456789abcdef" for c in args.parent),"exact complete parent commit")
    need(args.branch=="codex/hia2191-layout-complete-raw-20261215" and not any(c in args.branch for c in " ~^:?*[\\")
        and ".." not in args.branch and not args.branch.endswith("/"),"independent explicit boundary evidence branch")
    output=args.output.absolute();output.mkdir(parents=True,exist_ok=False)
    need(output.resolve().is_relative_to(Path("/data")),"publication files and private index use data filesystem")
    private_index=output/"git-index"
    objects=args.objects.absolute()
    need(objects.is_relative_to(Path("/data/heptatorch-1b03-sum2-publication-v2")),"explicit task-owned data object store")
    objects.mkdir(parents=True,exist_ok=True)
    need(objects.resolve(strict=True)==objects,"ordinary absolute private object directory")
    base_env=dict(os.environ)
    for name in ("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):base_env.pop(name,None)
    discovery_steps=[]
    discovery_root=output/"discovery";discovery_root.mkdir()
    def discover(label,command,environment):
        result=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=environment,check=False,timeout=30)
        row=dict(label=label,argv=command,exit_code=result.returncode)
        for channel in ("stdout","stderr"):
            raw=getattr(result,channel);path=discovery_root/(label+"."+channel);path.write_bytes(raw)
            row[channel+"_path"]=str(path);row[channel+"_bytes"]=len(raw);row[channel+"_sha256"]=hashlib.sha256(raw).hexdigest()
        discovery_steps.append(row)
        save(discovery_root/(label+".json"),row)
        need(result.returncode==0,"complete recorded Git discovery process")
        return result
    common_result=discover("common-dir",["git","-C",str(repository),"rev-parse","--path-format=absolute","--git-common-dir"],base_env)
    common=Path(common_result.stdout.decode().strip()).resolve(strict=True)
    alternate=(common/"objects").resolve(strict=True)
    need(objects!=alternate and not objects.is_relative_to(alternate),"all new Git objects go to the independent data directory")
    env=dict(base_env,GIT_INDEX_FILE=str(private_index),GIT_OBJECT_DIRECTORY=str(objects),GIT_ALTERNATE_OBJECT_DIRECTORIES=str(alternate),GIT_TERMINAL_PROMPT="0",
        GIT_AUTHOR_NAME="Codex",GIT_AUTHOR_EMAIL="codex@openai.com",
        GIT_COMMITTER_NAME="Codex",GIT_COMMITTER_EMAIL="codex@openai.com")
    steps=[]
    raw_git=output/"git";raw_git.mkdir()
    def git(*argv,input=None,check=True):
        command=["git","-c","maintenance.auto=false","-c","gc.auto=0","-C",str(repository),*argv]
        result=subprocess.run(command,input=input,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=1800)
        stdout_path=raw_git/(str(len(steps)).zfill(3)+".stdout")
        stderr_path=raw_git/(str(len(steps)).zfill(3)+".stderr")
        stdout_path.write_bytes(result.stdout);stderr_path.write_bytes(result.stderr)
        steps.append(dict(argv=list(argv),exit_code=result.returncode,stdout_path=str(stdout_path),stderr_path=str(stderr_path),
            stdout_bytes=len(result.stdout),stdout_sha256=hashlib.sha256(result.stdout).hexdigest(),
            stderr_bytes=len(result.stderr),stderr_sha256=hashlib.sha256(result.stderr).hexdigest()))
        if check:need(result.returncode==0,"Git operation failed; complete command identity and stream digests retained")
        return result
    def text(*argv):return git(*argv).stdout.decode("ascii").strip()
    def remote():
        raw=text("ls-remote","--heads","origin","refs/heads/"+args.branch)
        if not raw:return None
        words=raw.split();need(len(words)==2 and words[1]=="refs/heads/"+args.branch,"exact explicit remote branch response")
        return words[0]
    head_before=text("rev-parse","HEAD")
    need(head_before==EXPECTED_CHECKOUT_HEAD,"shared checkout remains at the frozen941 head")
    index_relative=text("rev-parse","--git-path","index")
    # rev-parse honors GIT_INDEX_FILE; ask for the real shared index separately.
    true_env=dict(env);true_env.pop("GIT_INDEX_FILE")
    real_index_result=discover("real-index",["git","-C",str(repository),"rev-parse","--git-path","index"],true_env)
    real_index=Path(real_index_result.stdout.decode("utf-8").strip())
    if not real_index.is_absolute():real_index=repository/real_index
    need(real_index.resolve()!=private_index.resolve(),"independent private index path")
    index_before=identity(real_index)
    need(index_before["sha256"]==EXPECTED_REAL_INDEX_SHA,"complete original frozen941 real index identity")
    report=dict(schema="heptatorch.explicit-private-data-git-object-publication.v1",status="RUNNING",parent=args.parent,discovery_steps=discovery_steps,
        branch=args.branch,expected_remote=None if args.create_branch else args.parent,
        manifest=identity(manifest_path),publisher=identity(Path(__file__).resolve()),
        checkout_head_before=head_before,real_index_before=index_before,private_index=str(private_index),
        private_object_directory=str(objects),read_only_alternate_object_directory=str(alternate),files=files,steps=steps)
    try:
        expected=None if args.create_branch else args.parent
        need(remote()==expected,"exact remote lease before preparing any commit")
        git("fetch","--no-write-fetch-head","--filter=blob:none","--no-tags","origin",args.parent)
        need(text("rev-parse",args.parent+"^{commit}")==args.parent,"exact fetched parent commit")
        git("read-tree",args.parent)
        staged=[]
        for item in files:
            relative=Path(item["path"])
            need(not relative.is_absolute() and ".." not in relative.parts and str(relative)==item["path"]
                and item["path"] in ("evidence/unified2191-layout-complete/complete.tar.xz.part-000","evidence/unified2191-layout-complete/complete.tar.xz.part-001","evidence/unified2191-layout-complete/files.json","evidence/unified2191-layout-complete/archive-receipt.json",),"explicit confined evidence Git path")
            source=Path(item["source"]).resolve(strict=True)
            need(0<=item["bytes"]<=MAX_FILE_BYTES and identity(source)=={k:item[k] for k in ("bytes","sha256")},"whole explicit source bytes before Git object creation")
            blob=text("hash-object","-w","--",str(source))
            raw=read(source)
            need(blob==hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
                and ("git_blob_sha1" not in item or blob==item["git_blob_sha1"]),"whole exact Git blob content identity")
            git("update-index","--add","--cacheinfo","100644",blob,item["path"])
            staged.append(dict(path=item["path"],source=str(source),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=blob))
        tree=text("write-tree","--missing-ok")
        commit=git("commit-tree",tree,"-p",args.parent,input=(args.message+"\n").encode()).stdout.decode("ascii").strip()
        need(len(commit)==40,"actual prepared commit identity")
        need(text("rev-parse","HEAD")==head_before and identity(real_index)==index_before,"shared HEAD and complete real index untouched before push")
        report.update(status="PREPARED_EXACT_FILES_COMMIT",commit=commit,tree=tree,staged=staged)
        save(output/"prepared.json",report)
        lease="--force-with-lease=refs/heads/"+args.branch+":"+("" if args.create_branch else args.parent)
        pushed=git("push","--porcelain",lease,"origin",commit+":refs/heads/"+args.branch,check=False)
        actual_remote=remote()
        need(actual_remote==commit,"remote readback must equal the exact prepared commit, including any ambiguous transport result")
        for item in staged:need(identity(Path(item["source"]))=={k:item[k] for k in ("bytes","sha256")},"all explicit source evidence bytes unchanged after push")
        need(text("rev-parse","HEAD")==head_before and identity(real_index)==index_before,"shared frozen HEAD and complete real index unchanged after publication")
        report.update(status="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK",push_exit_code=pushed.returncode,
            remote_readback=actual_remote,checkout_head_after=head_before,real_index_after=index_before,
            shared_worktree_not_modified=True,native_qualification_claimed_by_publisher=False)
    except BaseException as error:
        report.update(status="FAIL_OR_INDETERMINATE_PUBLICATION",error_type=type(error).__name__,error=str(error));raise
    finally:save(output/"report.json",report)
    print(json.dumps(dict(status=report["status"],commit=report["commit"],tree=report["tree"],branch=args.branch,
        files=len(files),bytes=sum(x["bytes"] for x in files),shared_head=head_before,shared_index_sha256=index_before["sha256"]),sort_keys=True),flush=True)


if __name__=="__main__":main()
