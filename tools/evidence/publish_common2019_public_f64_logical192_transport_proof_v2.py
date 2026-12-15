#!/usr/bin/env python3
"""Publish the complete sealed original public192 transport and finite qualification evidence."""
import argparse,hashlib,json,os,re,shutil,stat,subprocess,sys
from pathlib import Path
TASK=Path("/home/qian-qi/heptatorch-1b03-public192-evidence-v1")
RAW=TASK/"raw-publication-v2"
EXPORT=TASK/"transport-proof-export-v2"
OUTPUT=TASK/"transport-proof-publication-v2"
REPOSITORY=Path("/home/qian-qi/heptatorch-1b03-run/repo")
BRANCH="codex/hia-common2019-public-f64-logical192-proof-20261215"
PROOF_PARENT="e121cd793570e33a92db63f56d6b4e5333e5b6db"
PREFIX="reports/common2019_public_f64_logical192_v1/publication-and-full-remote-readback-20261215"
FINAL_PREFIX="reports/common2019_public_f64_logical192_v1/qualified-complete-publication-20261215"
SHARED_HEAD="9417890f015a84467737e4565abf0b009487eeeb"
SHARED_INDEX="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128"
SEAL_PIN="a389219d6433ae7fcbec4825283360715eecc75e8a3dc8f589e8d95a778d83dd"
SEAL_PATH=TASK/"transport-control-v2/seal_transport_v3.py"
PRODUCER_PATH="tools/evidence/publish_common2019_public_f64_logical192_transport_proof_v2.py"
def need(ok,message):
    if not ok:raise ValueError(message)
def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def read(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary single-link complete input")
    raw=path.read_bytes();after=path.lstat()
    fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
    need(fields(before)==fields(after)and len(raw)==before.st_size,"whole input stable throughout read")
    return raw
def save(path,value):
    with path.open("x")as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--commit",required=True);parser.add_argument("--source-parent",required=True);a=parser.parse_args()
    SOURCE_PARENT=a.source_parent
    need(re.fullmatch("[0-9a-f]{40}",SOURCE_PARENT)is not None,"explicit exact qualified source parent")
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"complete isolated assertions")
    need(re.fullmatch("[0-9a-f]{40}",a.commit)is not None,"exact raw commit")
    need(shutil.disk_usage(TASK).free>2*1024**3,"actual output filesystem complete proof budget")
    OUTPUT.mkdir(exist_ok=False);(OUTPUT/"objects").mkdir();(OUTPUT/"git").mkdir()
    watched={}
    def bind(path):
        raw=read(path);watched[str(path)]=identity(raw);return raw
    index=json.loads(bind(EXPORT/"export-index.json"));manifest_raw=bind(EXPORT/"manifest.json");m=json.loads(manifest_raw)
    need(identity(manifest_raw)==index["manifest"],"whole exact exported proof manifest")
    need(index["status"]==m["status"]=="PASS_COMPLETE_TRANSPORT_PROOF_EXPORT"
         and index["commit"]==m["commit"]==a.commit and m["prefix"]==PREFIX,"complete sealed actual transport proof")
    need(m["all_original_input_files_unchanged"]and m["every_original_transport_byte_preserved_directly_or_by_exact_published_range"]
         and not m["native_executed"]and not m["Torch_executed"]and not m["numeric_qualification_transferred"],"proof scope not additional execution")
    need(b"".join(bind(Path(x["path"]))for x in index["manifest_parts"])==manifest_raw,"all proof manifest fragments exact")
    need(identity(bind(SEAL_PATH))["sha256"]==SEAL_PIN,"exact executed proof producer")
    archive=json.loads(bind(TASK/"archive-report-v2.json"))
    pub=json.loads(bind(RAW/"report.json"));remote=json.loads(bind(TASK/"remote-readback-v2/report.json"))
    need(pub["status"]=="PASS_COMPLETE_ORIGINAL_PUBLIC192_RAW_OBJECTS_PUBLISHED"and pub["commit"]==pub["remote_readback"]==a.commit
         and pub["parent"]==SOURCE_PARENT and pub["whole_final_tree_exact"],"whole raw source ancestry and actual publication")
    need(remote["status"]=="PASS_EVERY_REMOTE_ORIGINAL_PUBLIC192_BLOB_AND_COMPLETE_ARCHIVE"and remote["commit"]==a.commit
         and remote["every_staged_blob_downloaded"]and remote["every_staged_file_requested"]
         and remote["zero_byte_files_verified_by_actual_HTTP"]and remote["complete_downloaded_archive_decoded"],"every actual HTTP input and full decoded tar")
    need(archive["status"]=="PASS_COMPLETE_ORIGINAL_PUBLIC192_ARCHIVE_READBACK"
         and archive["required_original35_group"]=="public_f64_logical192"
         and archive["tensor_cases"]==192 and archive["native_sessions"]==196
         and archive["packet_controls"]==18 and archive["allocation_controls"]==2 and archive["native_boundary_controls"]==2
         and archive["original_all196_reexecuted"] and archive["original_actual_Torch_reference_reused"]
         and archive["extra_f64_noAD1124_counted_as_this_original_group"] is False
         and archive["all_prior_failures_preserved"]and archive["all_qualified_input_files_preserved"],"entire original192/196 group and actual retained preparation failure")
    authority_root=TASK/"transport-authority-v2"
    seal_docs={}
    for name in("launch","authority","complete-streams"):
        path=authority_root/("seal-"+name+".sdk.json");seal_docs[name]=(path,bind(path))
    launch=json.loads(seal_docs["launch"][1]);status=json.loads(seal_docs["authority"][1]);streams=json.loads(seal_docs["complete-streams"][1])
    need(launch["job"]["host"]=="desktop"and launch["job"]["executable"]=="/usr/bin/python3.12"
         and launch["job"]["args"]==["-I","-S","-B",str(SEAL_PATH),"--commit",a.commit]
         and launch["launch"]["ok"]and launch["job"]["id"]==status["job_id"]==streams["job_id"],"exact actual sealed proof operation")
    need(status["state"]=="succeeded"and status["exit_code"]==0 and not status["timed_out"]and not status["cancelled"]
         and status["output_complete"]and status["output_durable"]and status["terminal_publication_confirmed"]
         and status["log_errors"]==dict(stdout=None,stderr=None),"complete actual seal process authority")
    for kind in("stdout","stderr"):
        stream=streams[kind];raw=bytes.fromhex(stream["bytes_hex"])
        need(stream["offset"]==0 and stream["eof"]and stream["next_offset"]==stream["size"]==len(raw)
             ==status["log_bytes"][kind]["seen"]==status["log_bytes"][kind]["stored"]
             and status["log_synced"][kind]and not status["log_truncated"][kind],"all actual sealed proof streams")
    need(streams["stderr"]["size"]==0 and json.loads(bytes.fromhex(streams["stdout"]["bytes_hex"]))["status"]==m["status"],"actual completed proof output")
    env=dict(os.environ)
    for key in("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):env.pop(key,None)
    env.update(GIT_INDEX_FILE=str(OUTPUT/"index"),GIT_OBJECT_DIRECTORY=str(OUTPUT/"objects"),
        GIT_ALTERNATE_OBJECT_DIRECTORIES=str(RAW/"objects")+os.pathsep+str(REPOSITORY/".git/objects"),
        GIT_TERMINAL_PROMPT="0",GIT_AUTHOR_NAME="Codex",GIT_AUTHOR_EMAIL="codex@openai.com",
        GIT_COMMITTER_NAME="Codex",GIT_COMMITTER_EMAIL="codex@openai.com")
    operations=[]
    def git(*argv,stdin=None,check=True):
        stem=OUTPUT/"git"/("%05d"%len(operations))
        proc=subprocess.run(["git","-c","maintenance.auto=false","-c","gc.auto=0","-C",str(REPOSITORY),*argv],
                input=stdin,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=1800)
        stem.with_suffix(".stdout").write_bytes(proc.stdout);stem.with_suffix(".stderr").write_bytes(proc.stderr)
        operations.append(dict(argv=list(argv),exit_code=proc.returncode,stdout=identity(proc.stdout),stderr=identity(proc.stderr)))
        if check:need(proc.returncode==0,"actual complete Git operation failed; streams retained")
        return proc
    def text(*argv):return git(*argv).stdout.decode().strip()
    def remote_ref():
        parts=text("ls-remote","--heads","origin","refs/heads/"+BRANCH).split()
        need(len(parts)==2 and parts[1]=="refs/heads/"+BRANCH,"exact own proof branch read")
        return parts[0]
    def tree_entries(tree,path):
        entries={}
        for line in text("ls-tree","-r",tree,"--",path).splitlines():
            metadata,name=line.split("\t",1);mode,kind,oid=metadata.split()
            need(mode=="100644"and kind=="blob"and name not in entries,"exact ordinary unique proof tree")
            entries[name]=oid
        return entries
    shared_index=bind(REPOSITORY/".git/index")
    report=dict(schema="heptatorch.original-public192.complete-proof-publication.v1",
        status="FAIL_OR_INDETERMINATE_PROOF_PUBLICATION",branch=BRANCH,raw_commit=a.commit,proof_parent=PROOF_PARENT,
        operations=operations,native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False)
    try:
        need(text("rev-parse","HEAD")==SHARED_HEAD and identity(shared_index)["sha256"]==SHARED_INDEX,"shared checkout frozen")
        need(remote_ref()==PROOF_PARENT,"exact own source-only proof branch lease")
        git("fetch","--no-write-fetch-head","--filter=blob:none","--no-tags","origin",PROOF_PARENT)
        need(text("rev-parse",a.commit+"^{commit}")==a.commit and text("rev-parse",PROOF_PARENT+"^{commit}")==PROOF_PARENT,"both complete exact parents")
        need(not tree_entries(a.commit,PREFIX)and not tree_entries(a.commit,FINAL_PREFIX),"both new proof subtrees absent")
        git("read-tree",a.commit)
        expected={}
        def add(target,path,pin=None):
            need(target not in expected and not target.startswith("/")and ".."not in Path(target).parts,"unique explicit ordinary repository path")
            raw=bind(path);actual=identity(raw)
            if pin is not None:need(actual=={k:pin[k]for k in("bytes","sha256","git_blob_sha1")},"whole document byte and blob identity")
            oid=text("hash-object","-w",str(path));need(oid==actual["git_blob_sha1"],"complete actual Git object")
            git("update-index","--add","--cacheinfo","100644",oid,target)
            expected[target]=oid
        checkpoint_paths=["tools/evidence/archive_common2019_public_f64_logical192_complete_v1.py",
                          "reports/common2019_public_f64_logical192_v1/archive-source-checkpoint-v1",
                          "reports/common2019_public_f64_logical192_v1/transport-source-checkpoint-v1"]
        checkpoint={}
        for path in checkpoint_paths:
            rows=tree_entries(PROOF_PARENT,path);need(bool(rows),"complete existing source checkpoint")
            need(tree_entries(SOURCE_PARENT,path)==rows,"all prior source checkpoint bytes unchanged in the newer raw parent")
            checkpoint.update(rows)
            for name,oid in rows.items():
                need(name not in expected,"unique complete checkpoint path")
                git("update-index","--add","--cacheinfo","100644",oid,name);expected[name]=oid
        for path in ("tools/evidence/archive_common2019_public_f64_logical192_complete_v2.py",
                     "tools/evidence/common2019_public192_archive_v2",
                     "reports/common2019_public_f64_logical192_v1/archive-optimization-v2",
                     "reports/common2019_public_f64_logical192_v1/transport-source-checkpoint-v2"):
            rows=tree_entries(SOURCE_PARENT,path);need(bool(rows),"complete current indexed archive/source checkpoint")
            checkpoint.update(rows)
            for name,oid in rows.items():
                need(name not in expected,"unique complete indexed archive checkpoint path")
                git("update-index","--add","--cacheinfo","100644",oid,name);expected[name]=oid
        need(index["document_count"]==len(m["documents"])and index["published_blob_aliases"]==len(m["published_blob_aliases"]),"complete exported document and alias populations")
        for doc in m["documents"]:
            need(doc["path"].startswith(PREFIX+"/"),"all direct proof documents in owned scope")
            raw=bind(Path(doc["source"]));parts=b"".join(bind(Path(x["path"]))for x in doc["fragments"])
            need(parts==raw,"all complete exact per-document fragments")
            add(doc["path"],Path(doc["source"]),doc)
        staged={x["path"]:x for x in pub["staged"]}
        for alias in m["published_blob_aliases"]:
            target=alias["path"];need(target.startswith(PREFIX+"/")and target not in expected,"unique proof alias in owned scope")
            raw=bind(Path(alias["source"]));pin=staged[alias["published_source"]]
            need(identity(raw)=={k:alias[k]for k in("bytes","sha256","git_blob_sha1")}
                 =={k:pin[k]for k in("bytes","sha256","git_blob_sha1")},"all actual aliased raw bytes exact")
            oid=alias["git_blob_sha1"];need(git("cat-file","blob",oid).stdout==raw,"all aliased published bytes reread")
            git("update-index","--add","--cacheinfo","100644",oid,target);expected[target]=oid
        for body in m["http_response_body_reconstruction"]:
            if body["reconstruction"]=="literal base64":
                path=Path(body["literal_path"]);add(PREFIX+"/http-literal-bodies/"+path.name,path,body["literal_identity"])
        add(PREFIX+"/manifest.json",EXPORT/"manifest.json",index["manifest"])
        add(PREFIX+"/export-index.json",EXPORT/"export-index.json")
        for name,(path,raw)in seal_docs.items():add(PREFIX+"/seal-"+name+".sdk.json",path)
        final=dict(schema="heptatorch.original-public192.complete-current2019-qualification.v1",
            status="PASS_COMPLETE_CURRENT2019_ORIGINAL_PUBLIC_F64_LOGICAL192_WITH_COMPLETE_REMOTE_RAW",
            required_original35_group="public_f64_logical192",
            qualified_source_commit=SOURCE_PARENT,raw_commit=a.commit,proof_source_parent=PROOF_PARENT,
            qualification_path="reports/common2019_public_f64_logical192_v1/desktop-complete-raw-20261215/qualification.json",
            tensor_cases=192,native_sessions=196,packet_controls=18,allocation_controls=2,native_boundary_controls=2,
            actual_original_Torch_observations=200,outside_native_scope_Torch_observations=6,
            original_all196_reexecuted=True,original_actual_Torch_reference_reused=True,
            original192_numeric_predicate_edits=[],all_prior_failures_preserved=True,
            retained_AD_scope_refusal=True,explicit_original_F64_view_successor=True,
            source_sha256=archive["source_sha256"],native_sha256=archive["native_sha256"],
            actual_build_sha256=archive["actual_build_sha256"],frames=archive["frames"],assertions=archive["assertions"],
            archive=archive["compressed_archive"],decoded_archive=archive["uncompressed_archive"],
            whole_remote_bytes=remote["whole_remote_bytes"],remote_file_count=remote["file_count"],
            every_staged_blob_downloaded=True,every_staged_file_requested=True,
            zero_byte_files_verified_by_actual_HTTP=True,complete_downloaded_archive_decoded=True,
            complete_transport_metadata_manifest=PREFIX+"/manifest.json",
            all_transport_bytes_preserved_by_exact_documents_aliases_and_body_reconstruction=True,
            original35_group_count_increment=1,extra_f64_noAD1124_counted_as_this_original_group=False,
            old_archive_cancelled_exit_code=-15,old_archive_cancelled_job="1a27ac58478-10ced-1e1e5",
            original8_transport_controls_reapplied=True,all_prior_archive_files_preserved=True,
            prior_cancelled_archive_relabelled_as_success=False,raw_publisher_target_batch_bytes=6*1024*1024,
            full_pytorch_rewrite_complete=False)
        save(OUTPUT/"final-qualified.json",final);add(FINAL_PREFIX+"/qualification.json",OUTPUT/"final-qualified.json")
        add(PRODUCER_PATH,Path(__file__).resolve())
        add("tools/evidence/seal_common2019_public_f64_logical192_transport_v3.py",SEAL_PATH)
        add("tools/evidence/publish_common2019_public_f64_logical192_complete_v2.py",TASK/"transport-control-v2/publish_public192_v2.py")
        add("tools/evidence/readback_common2019_public_f64_logical192_remote_v2.py",TASK/"transport-control-v2/readback_public192_v2.py")
        final_tree=text("write-tree","--missing-ok")
        for prefix in(PREFIX,FINAL_PREFIX):
            need(tree_entries(final_tree,prefix)=={k:v for k,v in expected.items()if k.startswith(prefix+"/")},"all and only every final proof path")
        for name,oid in checkpoint.items():need(tree_entries(final_tree,name)=={name:oid},"existing source checkpoint exact")
        for name in(PRODUCER_PATH,"tools/evidence/seal_common2019_public_f64_logical192_transport_v3.py","tools/evidence/publish_common2019_public_f64_logical192_complete_v2.py","tools/evidence/readback_common2019_public_f64_logical192_remote_v2.py"):
            need(tree_entries(final_tree,name)=={name:expected[name]},"all executed transport producer sources exact")
        raw_prefix=pub["prefix"];need(tree_entries(final_tree,raw_prefix)=={x["path"]:x["git_blob_sha1"]for x in pub["staged"]},"every raw blob unchanged in final proof tree")
        need(remote_ref()==PROOF_PARENT,"proof lease still current after all complete work")
        commit=git("commit-tree",final_tree,"-p",PROOF_PARENT,"-p",a.commit,
            stdin=b"Seal complete original public-F64 logical192 and196 raw evidence, every HTTP/Git byte and full remote archive readback; preserve failures\n").stdout.decode().strip()
        save(OUTPUT/"prepared.json",dict(commit=commit,tree=final_tree,expected_remote=PROOF_PARENT,raw_commit=a.commit,files=expected))
        pushed=git("push","--porcelain","--force-with-lease=refs/heads/"+BRANCH+":"+PROOF_PARENT,
                   "origin",commit+":refs/heads/"+BRANCH,check=False)
        actual=remote_ref();need(actual==commit,"actual complete proof commit pushed and read back")
        for name,pin in watched.items():need(identity(read(Path(name)))==pin,"all complete physical inputs unchanged after publication")
        need(text("rev-parse","HEAD")==SHARED_HEAD and read(REPOSITORY/".git/index")==shared_index,"shared entire checkout unchanged")
        report.update(status="PASS_COMPLETE_ORIGINAL_PUBLIC192_TRANSPORT_PROOF_PUBLISHED",commit=commit,tree=final_tree,
                      remote_readback=actual,push_exit_code=pushed.returncode,files=expected,
                      all_complete_proof_inputs_unchanged=True,all_original_raw_blobs_unchanged=True,
                      shared_checkout_unchanged=True,main_updated=False)
    except BaseException as error:
        import traceback
        report.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        raise
    finally:save(OUTPUT/"report.json",report)
    print(json.dumps({k:report[k]for k in("status","commit","tree","raw_commit","remote_readback","branch","all_complete_proof_inputs_unchanged","all_original_raw_blobs_unchanged","shared_checkout_unchanged")},sort_keys=True))
if __name__=="__main__":main()
