#!/usr/bin/env python3
"""Resume complete F64 raw publication through four isolated bounded upload branches."""
import argparse,base64,concurrent.futures,hashlib,json,os,re,shutil,stat,subprocess,sys,threading
from pathlib import Path
TASK=Path("/home/qian-qi/heptatorch-1b03-f64-evidence-v1")
PREVIOUS=TASK/"raw-publication-v2"
OUTPUT=TASK/"raw-publication-v4"
V3=TASK/"raw-publication-v3"
V4_CONTROL=TASK/"control-v4"
V3_HEADS={0:"675fd96142bd304d09165a02acd47506fabd097c",1:"e41bfa18c28fda3362485a9b793a583bb7415e1e",2:"1cb0df22213c9e76f74ed00b71113d78259b2956",3:"1588ba2a6b7cdf2677ed02075a2daac4cb0f1c13"}
CONTROL=TASK/"control-v3"
REPOSITORY=Path("/home/qian-qi/heptatorch-1b03-run/repo")
BRANCH="codex/hia-common2019-originalf64view-raw-20261215"
PREFIX="reports/common2019_originalf64view_v1/desktop-complete-raw-20261215"
SOURCE_PARENT="2760488afaf6e07755df05ca1671cc3084a0725c"
INITIAL_REMOTE="521000ec0837e91072466ba798fdcf50b0979471"
PREVIOUS_REPORT_SHA="e4d9a0871e712ad607b6930212d80478ff0a35403904fe018413cfa759f24445"
PREVIOUS_PUBLISHER_SHA="af5fdc7e5244d960c9105a50d53258cdcb9ed8d6404ae2c7856e371390a3a2eb"
SHARED_HEAD="9417890f015a84467737e4565abf0b009487eeeb"
SHARED_INDEX="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128"
def need(ok,message):
    if not ok:raise ValueError(message)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def read(path):
    before=path.lstat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary single-link complete source")
    raw=path.read_bytes();after=path.lstat()
    key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(key(before)==key(after)and len(raw)==before.st_size,"stable entire physical bytes")
    return raw
def save(path,value):
    with path.open("x")as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--parent",required=True);a=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"complete isolated source")
    need(a.parent==SOURCE_PARENT,"unchanged exact qualified source parent")
    need(shutil.disk_usage(TASK).free>8*1024**3,"actual filesystem complete publication and retained stream budget")
    OUTPUT.mkdir(exist_ok=False);(OUTPUT/"objects").mkdir();(OUTPUT/"git").mkdir();(OUTPUT/"controls").mkdir()
    watched={}
    def bind(path):
        raw=read(path);watched[str(path)]=ident(raw);return raw
    previous_raw=bind(PREVIOUS/"report.json")
    need(ident(previous_raw)["sha256"]==PREVIOUS_REPORT_SHA,"whole retained real failed publication report")
    old=json.loads(previous_raw)
    need(old["parent"]==a.parent and old["status"]=="PREPARED_COMPLETE_RAW_TREE"
         and old["error"]=="actual exact cumulative raw commit published and remote head read back"
         and len(old["batch_commits"])==2 and old["batch_commits"][0]["commit"]==INITIAL_REMOTE
         and old["batch_commits"][0]["remote_readback"]==INITIAL_REMOTE
         and old["batch_commits"][0]["push_exit_code"]==0
         and old["batch_commits"][1]["push_exit_code"]==1
         and old["batch_commits"][1]["remote_readback"]==INITIAL_REMOTE,"actual first batch and retained HTTP408 failure")
    authority={}
    for name in("launch","authority","complete-streams"):
        authority[name]=json.loads(bind(CONTROL/("previous-"+name+".sdk.json")))
    launch,status,streams=(authority[x]for x in("launch","authority","complete-streams"))
    need(launch["launch"]["ok"]and launch["job"]["host"]=="desktop"and launch["job"]["executable"]=="/usr/bin/python3.12"
         and launch["job"]["args"]==["-I","-S","-B",str(TASK/"control-v2/publish_complete_v2.py"),"--parent",a.parent]
         and launch["job"]["id"]==status["job_id"]==streams["job_id"]=="1a27a862c21-10ced-1dee9"
         and status["state"]=="failed"and status["exit_code"]==1 and not status["timed_out"]and not status["cancelled"]
         and status["output_complete"]and status["output_durable"]and status["terminal_publication_confirmed"]
         and status["log_errors"]==dict(stdout=None,stderr=None),"actual previous failure authority retained as failure")
    for kind in("stdout","stderr"):
        s=streams[kind];raw=bytes.fromhex(s["bytes_hex"])
        need(s["offset"]==0 and s["eof"]and s["next_offset"]==s["size"]==len(raw)
             ==status["log_bytes"][kind]["seen"]==status["log_bytes"][kind]["stored"]
             and status["log_synced"][kind]and not status["log_truncated"][kind],"complete real failed process streams")
    old_source=bind(TASK/"control-v2/publish_complete_v2.py")
    need(ident(old_source)["sha256"]==PREVIOUS_PUBLISHER_SHA,"exact failed publisher source")
    archive=json.loads(bind(TASK/"archive-report-v2.json"))
    need(archive["status"]=="PASS_COMPLETE_F64_NOAD_ARCHIVE_READBACK"and archive["tensor_cases"]==1124 and archive["physical_sessions"]==1175
         and archive["original_successful_sessions_reused"]==1174 and archive["fresh_complete_successor_sessions"]==1
         and archive["actual_Torch_acceptances"]==852 and archive["actual_Torch_geometry_errors"]==272
         and archive["all_prior_failures_preserved"]and archive["all_qualified_input_files_preserved"],"unchanged complete actual qualified finite scope")
    staged=[];known={};expected={}
    for item in old["staged"]:
        need(item["path"].startswith(PREFIX+"/")and item["path"]not in expected,"every unique original raw path")
        raw=bind(Path(item["source"]))
        need(ident(raw)=={k:item[k]for k in("bytes","sha256")}and blob(raw)==item["git_blob_sha1"],"every full original staged raw byte")
        staged.append(dict(item));expected[item["path"]]=item["git_blob_sha1"];known[item["git_blob_sha1"]]=item
    need(len(staged)==335,"full actual original raw population; no archive part omitted")
    archive_authority=json.loads(bind(Path(next(x["source"]for x in staged if x["path"]==PREFIX+"/archive-process-authority.json"))))
    need(archive_authority["state"]=="succeeded"and archive_authority["exit_code"]==0 and archive_authority["output_complete"]and archive_authority["output_durable"],"exact actual complete archive authority")
    old_git=sorted((PREVIOUS/"git").iterdir())
    need({p.name for p in old_git}=={("%03d"%i)+"."+k for i in range(len(old["operations"]))for k in("stdout","stderr")},
         "all and only every failed publisher Git stream")
    transcript=[]
    for path in old_git:
        raw=bind(path);i=int(path.stem);kind=path.suffix[1:];oid=blob(raw)
        need(ident(raw)==old["operations"][i][kind],"complete actual old Git operation stream")
        row=dict(source=str(path),operation=i,stream=kind,git_blob_sha1=oid,**ident(raw))
        if oid in known:
            pin=known[oid];need(ident(raw)=={k:pin[k]for k in("bytes","sha256")},"whole old stream is exactly a fully published raw blob")
            row.update(reconstruction="entire published raw blob",published_path=pin["path"])
        else:
            encoded=base64.b64encode(raw).decode("ascii")
            need(base64.b64decode(encoded,validate=True)==raw,"every other old stream preserved literally")
            row.update(reconstruction="literal base64",literal_base64=encoded)
        transcript.append(row)
    transcript_path=OUTPUT/"controls/retained-v2-all-git-streams.json"
    save(transcript_path,dict(schema="heptatorch.originalf64view.retained-failed-publication-transcript.v1",
        status="COMPLETE_RECONSTRUCTION_OF_ACTUAL_FAILED_PUBLICATION_NOT_SUCCESS",previous_report=ident(previous_raw),
        operations=len(old["operations"]),streams=transcript,all_original_streams_bound=True))
    additions=[("retained-publication-v2/report.json",PREVIOUS/"report.json"),
        ("retained-publication-v2/prepared.json",PREVIOUS/"prepared.json"),
        ("retained-publication-v2/all-git-streams.json",transcript_path),
        ("retained-publication-v2/publish.py",TASK/"control-v2/publish_complete_v2.py"),
        ("publication-v3/publish.py",TASK/"control-v3/publish_complete_v3.py")]
    for name in("launch","authority","complete-streams"):
        additions.append(("retained-publication-v2/"+name+".sdk.json",CONTROL/("previous-"+name+".sdk.json")))
    for path in sorted(PREVIOUS.glob("batch-*.json")):additions.append(("retained-publication-v2/"+path.name,path))
    for relative,path in additions:
        target=PREFIX+"/"+relative;need(target not in expected,"new explicit retained failure path")
        raw=bind(path);item=dict(path=target,source=str(path),git_blob_sha1=blob(raw),**ident(raw));staged.append(item);expected[target]=item["git_blob_sha1"]
    v3raw=bind(V3/"report.json")
    need(ident(v3raw)["sha256"]=="f110e99acc1abdee86d3ebbc95814b22abce9b15e7272b062d3085a3a350194d","complete actual failed V3 report")
    v3report=json.loads(v3raw)
    need(v3report["status"]=="PREPARED_COMPLETE_RAW_TREE"and v3report["parent"]==SOURCE_PARENT
         and v3report["error"]=="all four independently verified upload branches completed"
         and v3report["shard_failures"]==[dict(shard=0,error_type="ValueError",error="bounded shard publication incomplete after3 recorded attempts")],
         "actual V3 failure retained as failure")
    v3authority={k:json.loads(bind(V4_CONTROL/("previous-v3-"+k+".sdk.json")))for k in("launch","authority","complete-streams")}
    v3launch,v3status,v3streams=(v3authority[k]for k in("launch","authority","complete-streams"))
    need(v3launch["launch"]["ok"]and v3launch["job"]["host"]=="desktop"
         and v3launch["job"]["executable"]=="/usr/bin/python3.12"
         and v3launch["job"]["args"]==["-I","-S","-B",str(TASK/"control-v3/publish_complete_v3.py"),"--parent",SOURCE_PARENT]
         and v3launch["job"]["id"]==v3status["job_id"]==v3streams["job_id"]=="1a27a9cd468-10ced-1dff1"
         and v3status["state"]=="failed"and v3status["exit_code"]==1 and not v3status["timed_out"]and not v3status["cancelled"]
         and v3status["output_complete"]and v3status["output_durable"]and v3status["terminal_publication_confirmed"]
         and v3status["log_errors"]==dict(stdout=None,stderr=None),"actual authoritative complete V3 failure")
    for kind in("stdout","stderr"):
        s=v3streams[kind];raw=bytes.fromhex(s["bytes_hex"])
        need(s["offset"]==0 and s["eof"]and s["next_offset"]==s["size"]==len(raw)
             ==v3status["log_bytes"][kind]["seen"]==v3status["log_bytes"][kind]["stored"]
             and v3status["log_synced"][kind]and not v3status["log_truncated"][kind],"all actual failed V3 bytes and EOF")
    need(v3streams["stdout"]["size"]==0 and v3streams["stderr"]["size"]==687,"exact actual V3 terminal output")
    v3logs=sorted((V3/"git").iterdir())
    need({p.name for p in v3logs}=={("%03d"%i)+"."+k for i in range(len(v3report["operations"]))for k in("stdout","stderr")},
         "all actual V3 Git stream files")
    v3transcript=[]
    for path in v3logs:
        raw=bind(path);i=int(path.stem);kind=path.suffix[1:];oid=blob(raw)
        need(ident(raw)==v3report["operations"][i][kind],"every complete original V3 Git stream")
        row=dict(source=str(path),operation=i,stream=kind,git_blob_sha1=oid,**ident(raw))
        if oid in known:
            item=known[oid];need(ident(raw)=={k:item[k]for k in("bytes","sha256")},"whole V3 stream is exact full raw object")
            row.update(reconstruction="entire published raw blob",published_path=item["path"])
        else:
            encoded=base64.b64encode(raw).decode("ascii");need(base64.b64decode(encoded,validate=True)==raw,"complete V3 literal stream")
            row.update(reconstruction="literal base64",literal_base64=encoded)
        v3transcript.append(row)
    save(OUTPUT/"controls/retained-v3-all-git-streams.json",dict(schema="heptatorch.originalf64view.retained-failed-publication-transcript.v2",
        status="COMPLETE_RECONSTRUCTION_OF_ACTUAL_FAILED_V3_NOT_SUCCESS",previous_report=ident(v3raw),
        operations=len(v3report["operations"]),streams=v3transcript,all_original_streams_bound=True))
    v3plan=json.loads(bind(V3/"shard-plan.json"))
    need(ident(read(V3/"shard-plan.json"))["sha256"]=="b3b280638ecd0ce0f3d4fa4e9c452efe8413e66cbbd768aa6f6e2cbc3e4cb923","complete original157-batch plan")
    v3rows={}
    for path in sorted(V3.glob("batch-*.json")):
        row=json.loads(bind(path))
        if path.name.endswith("-actual.json"):v3rows[row["index"]]=row
    need(len(v3rows)==146 and sum(x["commit"]==x["remote_readback"]for x in v3rows.values())==145,
         "all145 committed batches and1 actual exhausted batch")
    need(v3rows[27]["remote_readback"]==V3_HEADS[0]and v3rows[27]["commit"]=="31866f3d3302f04a30a8bbfded8b3cf9337c4f40"
         and len(v3rows[27]["attempts"])==3 and all(x["push_exit_code"]==1 for x in v3rows[27]["attempts"]),
         "the precise failed original batch remains failed")
    env=dict(os.environ)
    for key in("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):env.pop(key,None)
    env.update(GIT_INDEX_FILE=str(OUTPUT/"index"),GIT_OBJECT_DIRECTORY=str(OUTPUT/"objects"),
        GIT_ALTERNATE_OBJECT_DIRECTORIES=str(V3/"objects")+os.pathsep+str(PREVIOUS/"objects")+os.pathsep+str(REPOSITORY/".git/objects"),
        GIT_TERMINAL_PROMPT="0",GIT_AUTHOR_NAME="Codex",GIT_AUTHOR_EMAIL="codex@openai.com",
        GIT_COMMITTER_NAME="Codex",GIT_COMMITTER_EMAIL="codex@openai.com")
    operations=[];lock=threading.Lock()
    def git(*argv,stdin=None,check=True,index=None):
        with lock:
            number=len(operations);operations.append(None)
        current=dict(env)
        if index is not None:current["GIT_INDEX_FILE"]=str(index)
        command=["git","-c","maintenance.auto=false","-c","gc.auto=0","-c","pack.threads=1","-C",str(REPOSITORY),*argv]
        timed_out=False
        try:
            p=subprocess.run(command,input=stdin,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=current,timeout=900)
        except subprocess.TimeoutExpired as e:
            timed_out=True;p=subprocess.CompletedProcess(command,124,e.stdout or b"",e.stderr or b"")
        stem=OUTPUT/"git"/("%03d"%number)
        stem.with_suffix(".stdout").write_bytes(p.stdout);stem.with_suffix(".stderr").write_bytes(p.stderr)
        operation=dict(argv=list(argv),index_file=current["GIT_INDEX_FILE"],exit_code=p.returncode,timed_out=timed_out,
                       stdout=ident(p.stdout),stderr=ident(p.stderr))
        with lock:operations[number]=operation
        if check:need(p.returncode==0,"complete actual Git operation failed; all streams retained")
        return p
    def text(*argv,index=None):return git(*argv,index=index).stdout.decode().strip()
    def remote(branch):
        raw=text("ls-remote","--heads","origin","refs/heads/"+branch)
        if not raw:return None
        words=raw.split();need(len(words)==2 and words[1]=="refs/heads/"+branch,"exact own branch identity");return words[0]
    def census(tree):
        result={}
        for line in text("ls-tree","-r",tree,"--",PREFIX).splitlines():
            left,path=line.split("\t",1);mode,kind,oid=left.split()
            need(mode=="100644"and kind=="blob"and path not in result,"whole unique ordinary raw subtree");result[path]=oid
        return result
    index_before=bind(REPOSITORY/".git/index")
    report=dict(schema="heptatorch.originalf64view.complete-raw-publication.v4",status="FAIL_OR_INDETERMINATE_PUBLICATION",
        parent=a.parent,branch=BRANCH,prefix=PREFIX,operations=operations,staged=staged,archive=old["archive"],
        previous_failed_report_sha256=PREVIOUS_REPORT_SHA,previous_failed_job_id=status["job_id"],
        previous_failure_relabelled=False,native_executed_by_publisher=False,full_pytorch_rewrite_complete=False,
        batch_commits=[])
    try:
        need(text("rev-parse","HEAD")==SHARED_HEAD and ident(index_before)["sha256"]==SHARED_INDEX,"exact unchanged shared checkout")
        need(remote(BRANCH)==INITIAL_REMOTE,"reconcile exact only committed previous batch")
        need(text("rev-parse",INITIAL_REMOTE+"^{commit}")==INITIAL_REMOTE,"exact complete initial commit object")
        original_expected={x["path"]:x["git_blob_sha1"]for x in old["staged"]}
        need(census(old["tree"])==original_expected,"whole original verified335-file tree")
        initial=census(INITIAL_REMOTE)
        need(len(initial)==16 and initial=={x["path"]:x["git_blob_sha1"]for x in old["staged"][:16]},"all and only the actual already-published16 fragments")
        git("read-tree",a.parent)
        for item in staged:
            oid=text("hash-object","-w",item["source"]);need(oid==item["git_blob_sha1"],"every exact recovered raw object stored")
            git("update-index","--add","--cacheinfo","100644",oid,item["path"])
        tree=text("write-tree","--missing-ok");need(census(tree)==expected,"complete original raw plus explicit actual failed transport")
        for item in staged:need(git("cat-file","blob",item["git_blob_sha1"]).stdout==bind(Path(item["source"])),"every complete staged Git object physically reread")
        need(tree==v3report["tree"] and len(staged)==347,"entire final347-object raw tree unchanged from prepared V3")
        report.update(tree=tree,status="PREPARED_COMPLETE_RAW_TREE",previous_v3_report_sha256=ident(v3raw)["sha256"],previous_v3_failed_job_id=v3status["job_id"],all145_committed_v3_batches_preserved=True,previous_v3_failure_relabelled=False)
        save(OUTPUT/"prepared.json",report)
        remaining=[x for x in staged if x["path"]not in initial]
        need({x["path"]for x in remaining}|set(initial)==set(expected),"complete original and added failure population")
        shards=[remaining[i::4]for i in range(4)];plans=[];counter=0;target_limit=12*1024*1024;maximum=48*1024*1024
        for number,items in enumerate(shards):
            batches=[];batch=[];size=0
            for item in items:
                need(item["bytes"]<=maximum,"every exact unsplit original blob within48MiB")
                if batch and size+item["bytes"]>target_limit:
                    batches.append(dict(index=counter,items=batch));counter+=1;batch=[];size=0
                batch.append(item);size+=item["bytes"]
            if batch:batches.append(dict(index=counter,items=batch));counter+=1
            plans.append(dict(shard=number,branch=BRANCH+"-recovery-v3-shard-%02d"%number,batches=batches))
        save(OUTPUT/"shard-plan.json",dict(initial=INITIAL_REMOTE,target_batch_bytes=target_limit,max_single_blob_bytes=maximum,plans=plans))
        def publish_shard(plan):
            number=plan["shard"];old_branch=plan["branch"];old_head=V3_HEADS[number]
            need(remote(old_branch)==old_head,"exact original V3 shard ref stays unchanged")
            idx=OUTPUT/("index-shard-%02d"%number);committed=census(old_head)
            expected_shard=dict(initial);ordered=[]
            for batch in plan["batches"]:
                for item in batch["items"]:
                    need(item["path"]not in expected_shard,"one original shard assignment")
                    expected_shard[item["path"]]=item["git_blob_sha1"];ordered.append(item)
            need(set(committed)<=set(expected_shard)and all(expected_shard[p]==oid for p,oid in committed.items()),
                 "complete actual original shard prefix has no unrelated object")
            missing=[item for item in ordered if item["path"]not in committed]
            present=[item for item in ordered if item["path"]in committed]
            need(ordered==present+missing,"only one exact uncommitted suffix")
            if number in(1,2,3):
                need(not missing and committed==expected_shard,"all three successful V3 shards are complete")
                return dict(shard=number,branch=old_branch,head=old_head,seen=committed,batches=[],
                            original_v3_head_unchanged=True,already_published_files=len(committed),missing_files=0)
            need(number==0 and missing and len(present)==sum(b["files"]for b in v3rows.values()if b["shard"]==0 and b["remote_readback"]==b["commit"]),
                 "only failed shard0 contributes absent suffix")
            branch=BRANCH+"-recovery-v4-missing"
            need(remote(branch)is None,"new isolated absent suffix branch")
            git("read-tree",old_head,index=idx);head=old_head;lease=None;seen=dict(committed);records=[]
            save(OUTPUT/"only-missing-original-objects.json",dict(original_failed_branch=old_branch,original_head=old_head,
                already_published_files=len(committed),missing_files=len(missing),missing_bytes=sum(x["bytes"]for x in missing),items=missing))
            for j,item in enumerate(missing):
                batch_index=counter+1+j
                need(item["bytes"]<=48*1024*1024,"complete original metadata object bound; archive fragments remain6MiB")
                git("update-index","--add","--cacheinfo","100644",item["git_blob_sha1"],item["path"],index=idx)
                seen[item["path"]]=item["git_blob_sha1"]
                bt=text("write-tree","--missing-ok",index=idx);need(census(bt)==seen,"whole cumulative recovered suffix tree")
                commit=git("commit-tree",bt,"-p",head,stdin=("Preserve only missing F64 original raw object%d; all V3 failure and branches unchanged\n"%j).encode(),index=idx).stdout.decode().strip()
                row=dict(index=batch_index,shard=number,kind="one_original_missing_object",branch=branch,parent=head,commit=commit,tree=bt,
                    files=1,bytes=item["bytes"],path=item["path"],cumulative_files=len(seen),expected_remote=lease,
                    numeric_qualification_transferred=False,attempts=[])
                save(OUTPUT/("batch-%04d-prepared.json"%batch_index),row)
                for attempt in range(4):
                    need(remote(branch)==lease,"exact recovery suffix lease")
                    p=git("push","--porcelain","--force-with-lease=refs/heads/"+branch+":"+(lease or""),"origin",commit+":refs/heads/"+branch,check=False,index=idx)
                    actual=remote(branch);row["attempts"].append(dict(attempt=attempt,push_exit_code=p.returncode,remote_readback=actual))
                    if actual==commit:break
                    need(actual==lease,"no unrelated or indeterminate suffix ref")
                row.update(push_exit_code=p.returncode,remote_readback=actual)
                save(OUTPUT/("batch-%04d-actual.json"%batch_index),row);records.append(row)
                need(actual==commit,"each absent original blob actually delivered")
                head=commit;lease=commit
            need(remote(branch)==head and census(head)==expected_shard and remote(old_branch)==old_head,
                 "complete recovered suffix and unchanged original failed branch")
            return dict(shard=number,branch=branch,head=head,seen=seen,batches=records,
                        original_v3_head_unchanged=True,already_published_files=len(committed),missing_files=len(missing))
        completed=[];failures=[]
        with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
            futures={pool.submit(publish_shard,p):p["shard"]for p in plans}
            for f in concurrent.futures.as_completed(futures):
                try:completed.append(f.result())
                except BaseException as error:failures.append(dict(shard=futures[f],error_type=type(error).__name__,error=str(error)))
        report["shards"]=sorted(completed,key=lambda x:x["shard"]);report["shard_failures"]=failures
        report["batch_commits"]=[b for x in report["shards"]for b in x["batches"]]
        need(not failures and len(completed)==4,"all four independently verified upload branches completed")
        for number in range(4):need(remote(BRANCH+"-recovery-v3-shard-%02d"%number)==V3_HEADS[number],"all original V3 refs unchanged after missing-only recovery")
        union=dict(initial)
        for shard in completed:
            for path,oid in shard["seen"].items():
                if path in initial:need(oid==initial[path],"shared original first-batch bytes unchanged")
                else:need(path not in union,"each remaining source file has exactly one upload owner");union[path]=oid
        need(union==expected and census(tree)==expected,"all and only complete union raw tree")
        need(remote(BRANCH)==INITIAL_REMOTE,"original publication branch remains exact before final union")
        parents=[]
        for shard in sorted(completed,key=lambda x:x["shard"]):parents.extend(["-p",shard["head"]])
        commit=git("commit-tree",tree,"-p",INITIAL_REMOTE,*parents,
             stdin=b"Complete original F64 no-AD raw union and preserve actual failed HTTP408 publisher; every original archive byte retained\n").stdout.decode().strip()
        row=dict(index=counter,kind="final_complete_union",parent=INITIAL_REMOTE,commit=commit,tree=tree,
            files=0,bytes=0,cumulative_files=len(expected),expected_remote=INITIAL_REMOTE,numeric_qualification_transferred=False,attempts=[])
        save(OUTPUT/("batch-%04d-prepared.json"%counter),row)
        for attempt in range(4):
            need(remote(BRANCH)==INITIAL_REMOTE,"exact final raw branch lease for each attempt")
            p=git("push","--porcelain","--force-with-lease=refs/heads/"+BRANCH+":"+INITIAL_REMOTE,
                  "origin",commit+":refs/heads/"+BRANCH,check=False)
            actual=remote(BRANCH);row["attempts"].append(dict(attempt=attempt,push_exit_code=p.returncode,remote_readback=actual))
            if actual==commit:break
            need(actual==INITIAL_REMOTE,"final raw ref has no unrelated mutation")
        row.update(push_exit_code=p.returncode,remote_readback=actual);save(OUTPUT/("batch-%04d-actual.json"%counter),row);report["batch_commits"].append(row)
        need(actual==commit,"complete union publication exact authoritative remote head")
        for name,pin in watched.items():need(ident(read(Path(name)))==pin,"every original source/raw/failed transport input unchanged after publishing")
        need(text("rev-parse","HEAD")==SHARED_HEAD and read(REPOSITORY/".git/index")==index_before,"full shared HEAD and index unchanged")
        report.update(status="PASS_COMPLETE_ORIGINALF64VIEW_RAW_OBJECTS_PUBLISHED",commit=commit,remote_readback=actual,
            push_exit_code=p.returncode,all_archive_parts_published=True,all_staged_object_bytes_reread=True,
            shared_head_after=SHARED_HEAD,shared_index_after=ident(index_before),
            complete_original1124_and1175_evidence_preserved=True,full_remote_blob_download_readback_pending=True,
            all_batch_heads_read_back=True,whole_final_tree_exact=True,all_four_shard_unions_verified=True,
            target_batch_bytes=6*1024*1024,max_single_blob_bytes=maximum,
            all_previous_failed_Git_streams_preserved=True,archive_process_authority_exit_code=archive_authority["exit_code"],
            all_prior_v3_branches_unchanged=True,only_previously_missing_objects_uploaded=True,
            all_previous_v3_2294_operations_and4588_streams_retained=len(v3report["operations"])==2294,
            previous_v3_failure_authority_retained=True)
    except BaseException as error:
        import traceback
        report.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        raise
    finally:
        need(all(x is not None for x in operations),"all actual Git operations have complete retained output")
        save(OUTPUT/"report.json",report)
    print(json.dumps({k:report[k]for k in("status","commit","tree","branch","remote_readback","all_archive_parts_published",
        "complete_original1124_and1175_evidence_preserved","shared_head_after","full_remote_blob_download_readback_pending",
        "all_four_shard_unions_verified","all_previous_failed_Git_streams_preserved")},sort_keys=True))
if __name__=="__main__":main()
