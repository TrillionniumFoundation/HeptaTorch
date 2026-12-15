#!/usr/bin/env python3
"""Continue exact prepared raw trees through isolated, bounded Git upload branches."""
import argparse,concurrent.futures,contextlib,fcntl,hashlib,json,os,re,shutil,stat,subprocess,sys,threading,time,traceback
from pathlib import Path
def need(x,m):
    if not x:raise ValueError(m)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary independent full input")
    raw=path.read_bytes();b=path.lstat()
    key=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_size,q.st_mtime_ns,q.st_ctime_ns,q.st_nlink)
    need(key(a)==key(b)and len(raw)==a.st_size,"complete stable physical bytes")
    return raw
def save(path,value):
    with Path(path).open("x")as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")

@contextlib.contextmanager
def publication_phase(label,out,events):
    path=Path("/data/heptatorch-1b03-publication-http11.lock")
    fd=os.open(path,os.O_RDWR|os.O_NOFOLLOW)
    with os.fdopen(fd,"r+b",buffering=0)as stream:
        original=os.fstat(stream.fileno())
        key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_nlink,s.st_uid)
        need(stat.S_ISREG(original.st_mode)and stat.S_IMODE(original.st_mode)==0o600 and original.st_size==0 and original.st_nlink==1 and original.st_uid==os.getuid()and key(path.lstat())==key(original),"existing ordinary0600 empty shared publication lock")
        row=dict(label=label,path=str(path),device=original.st_dev,inode=original.st_ino,wait_started_ns=time.time_ns(),acquired=False,released=False)
        events.append(row)
        fcntl.flock(stream.fileno(),fcntl.LOCK_EX)
        row.update(acquired=True,acquired_ns=time.time_ns())
        need(key(os.fstat(stream.fileno()))==key(original)==key(path.lstat()),"same existing lock inode after acquisition")
        try:
            yield
        finally:
            row["release_started_ns"]=time.time_ns()
            try:need(key(os.fstat(stream.fileno()))==key(original)==key(path.lstat()),"same ordinary lock after complete original phase")
            finally:
                fcntl.flock(stream.fileno(),fcntl.LOCK_UN)
                row.update(released=True,released_ns=time.time_ns())
                save(out/("publication-lock-%04d.json"%(len(events)-1)),row)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config",required=True,type=Path)
    parser.add_argument("--expected-config-sha256",required=True)
    parser.add_argument("--expected-source-sha256",required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete assertions")
    source=read(Path(__file__));config_raw=read(args.config)
    need(ident(source)["sha256"]==args.expected_source_sha256 and ident(config_raw)["sha256"]==args.expected_config_sha256,"whole explicit source and config")
    c=json.loads(config_raw)
    need(c["schema"]=="heptatorch.exact-prepared-raw-recovery-config.v1","explicit configuration schema")
    need(c["shards"]==1 and c["max_blob_bytes"]<=48*1024**2,"bounded upload population")
    for sha in [c["shared_head"],c["final_expected_head"],c["start_commit"],c["expected_tree"]]+[x["head"]for x in c["existing_refs"]]:
        need(re.fullmatch("[0-9a-f]{40}",sha)is not None,"whole exact Git identity")
    out=Path(c["output"]);repo=Path(c["repository"]);prefix=c["prefix"];branch=c["final_branch"]
    need(branch.startswith("codex/")and c["new_branch_prefix"].startswith("codex/")and branch!="main","only explicit task-owned branches")
    need(prefix.startswith("reports/")and ".."not in Path(prefix).parts,"own raw report subtree")
    need(shutil.disk_usage(out.parent).free>c["minimum_free_bytes"],"actual output filesystem budget")
    out.mkdir(exist_ok=False);(out/"git").mkdir();(out/"objects").mkdir()
    (out/"publisher.py").write_bytes(source);(out/"config.json").write_bytes(config_raw)
    watched={}
    def bind(path,expected=None):
        raw=read(path);pin=ident(raw)
        need(expected is None or pin["sha256"]==expected,"exact whole bound input")
        watched[str(Path(path).resolve(strict=True))]=pin;return raw
    bind(args.config,args.expected_config_sha256);bind(Path(__file__),args.expected_source_sha256)
    prepared_raw=bind(c["prepared_report"]["path"],c["prepared_report"]["sha256"]);old=json.loads(prepared_raw)
    need(old["status"]==c["prepared_report"]["status"]and old["tree"]==c["expected_tree"]and old["prefix"]==prefix,"unchanged entire previously prepared tree")
    staged=old["staged"];expected={}
    for item in staged:
        path=item["path"];need(path.startswith(prefix+"/")and ".."not in Path(path).parts and path not in expected,"complete unique ordinary raw paths")
        raw=bind(item["source"])
        need(ident(raw)=={k:item[k]for k in("bytes","sha256")}and blob(raw)==item["git_blob_sha1"],"every full original source byte and Git blob")
        need(item["bytes"]<=c["max_blob_bytes"],"no object exceeds explicit transport budget")
        expected[path]=item["git_blob_sha1"]
    need(len(expected)==c["expected_files"]and len(staged)==len(expected),"entire original prepared population")
    retained=[]
    for previous in c["previous_runs"]:
        raw=bind(previous["report"],previous["sha256"]);r=json.loads(raw);directory=Path(previous["git"])
        need({p.name for p in directory.iterdir()}=={("%03d"%i)+"."+ch for i in range(len(r["operations"]))for ch in("stdout","stderr")},"all and only original operation streams")
        for i,op in enumerate(r["operations"]):
            for ch in("stdout","stderr"):
                b=bind(directory/(("%03d"%i)+"."+ch))
                need(ident(b)==op[ch],"every actual old operation stream")
        retained.append(dict(report=previous["report"],identity=ident(raw),operations=len(r["operations"]),streams=2*len(r["operations"]),original_status=r["status"]))
    for item in c["extra_inputs"]:bind(item["path"],item["sha256"])
    index_before=bind(repo/".git/index",c["shared_index_sha256"])
    env=dict(os.environ)
    for key in("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):env.pop(key,None)
    env.update(GIT_INDEX_FILE=str(out/"index"),GIT_OBJECT_DIRECTORY=str(out/"objects"),
        GIT_ALTERNATE_OBJECT_DIRECTORIES=os.pathsep.join(c["alternate_objects"]),GIT_TERMINAL_PROMPT="0",
        GIT_AUTHOR_NAME="Codex",GIT_AUTHOR_EMAIL="codex@openai.com",GIT_COMMITTER_NAME="Codex",GIT_COMMITTER_EMAIL="codex@openai.com")
    operations=[];lock=threading.Lock();publication_lock_events=[]
    def git(*argv,stdin=None,index=None,alias=None,check=True):
        with lock:number=len(operations);operations.append(None)
        current=dict(env)
        if index is not None:current["GIT_INDEX_FILE"]=str(index)
        command=["git","-c","maintenance.auto=false","-c","gc.auto=0","-c","pack.threads=1","-c","http.postBuffer=67108864","-c","http.version=HTTP/1.1","-C",str(repo),*argv]
        started=time.time_ns();timed=False
        try:p=subprocess.run(command,input=stdin,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=current,timeout=1200)
        except subprocess.TimeoutExpired as e:timed=True;p=subprocess.CompletedProcess(command,124,e.stdout or b"",e.stderr or b"")
        stem=out/"git"/("%04d"%number);stem.with_suffix(".stderr").write_bytes(p.stderr)
        row=dict(argv=list(argv),complete_argv=command,index_file=current["GIT_INDEX_FILE"],exit_code=p.returncode,timed_out=timed,
                 started_ns=started,finished_ns=time.time_ns(),stdout=ident(p.stdout),stderr=ident(p.stderr),stderr_file=str(stem.with_suffix(".stderr")))
        if alias is None:
            stem.with_suffix(".stdout").write_bytes(p.stdout);row["stdout_file"]=str(stem.with_suffix(".stdout"))
        else:
            original=read(alias);need(p.returncode==0 and p.stdout==original,"every entire captured Git stdout exactly equals retained original raw file")
            row["stdout_exact_original_file_alias"]=dict(path=str(Path(alias).resolve(strict=True)),**ident(original))
            row["stdout_entire_bytes_compared_before_alias"]=True
            save(stem.with_suffix(".stdout-alias.json"),row["stdout_exact_original_file_alias"])
        with lock:operations[number]=row
        if check:need(p.returncode==0,"actual complete Git operation failed; retained streams")
        return p
    def text(*argv,index=None):return git(*argv,index=index).stdout.decode().strip()
    def remote(name):
        raw=text("ls-remote","--heads","origin","refs/heads/"+name)
        if not raw:return None
        words=raw.split();need(len(words)==2 and words[1]=="refs/heads/"+name,"only exact remote branch")
        return words[0]
    def census(tree):
        result={}
        for line in text("ls-tree","-r",tree,"--",prefix).splitlines():
            left,path=line.split("\t",1);mode,kind,oid=left.split()
            need(mode=="100644"and kind=="blob"and path not in result,"complete ordinary unique tree census");result[path]=oid
        return result
    report=dict(schema="heptatorch.exact-prepared-raw-recovery.v1",status="FAIL_OR_INDETERMINATE_PUBLICATION",source=ident(source),config=ident(config_raw),
        prefix=prefix,branch=branch,tree=c["expected_tree"],staged=staged,archive=old["archive"],operations=operations,batch_commits=[],publication_lock_events=publication_lock_events,
        original_prepared_report=ident(prepared_raw),retained_previous_runs=retained,previous_failures_relabelled=False,
        native_executed_by_publisher=False,numeric_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    try:
        need(text("rev-parse","HEAD")==c["shared_head"],"whole shared checkout identity")
        need(text("rev-parse",c["expected_tree"]+"^{tree}")==c["expected_tree"]and census(c["expected_tree"])==expected,"complete exact original prepared tree")
        need(old["parent"]==c["source_parent"],"original qualified source parent unchanged")
        def outside_unchanged(commit):
            changed=text("diff-tree","--no-commit-id","--name-status","-r",c["source_parent"],commit).splitlines()
            need(all(x.startswith("A\t"+prefix+"/")for x in changed),"all source-parent changes are added exact raw files in own subtree")
        outside_unchanged(c["expected_tree"])
        refs={x["branch"]:x["head"]for x in c["existing_refs"]}
        need(len(refs)==len(c["existing_refs"])and refs[branch]==c["final_expected_head"],"unique existing branches and final expected head")
        for name,head in refs.items():need(remote(name)==head,"exact actual previous remote head")
        need(c["start_commit"]in refs.values(),"exact already published starting commit")
        basis={};basis_census={}
        for name in c["basis_refs"]:
            need(name in refs and name not in basis_census,"explicit unique published basis")
            head=refs[name];outside_unchanged(head);seen=census(head)
            need(all(p in expected and expected[p]==oid for p,oid in seen.items()),"every existing basis raw file exact")
            for path,oid in seen.items():
                need(path not in basis or basis[path]==oid,"all common existing blob bytes identical")
                basis[path]=oid
            basis_census[name]=seen
        start=census(c["start_commit"])
        need(start and all(p in basis and basis[p]==oid for p,oid in start.items()),"complete starting prefix belongs to real published basis")
        for item in staged:
            git("cat-file","blob",item["git_blob_sha1"],alias=item["source"])
        missing=[item for item in staged if item["path"]not in basis]
        need(missing and len(missing)+len(basis)==len(expected),"every original object exactly present or absent")
        plans=[dict(shard=i,branch=c["new_branch_prefix"]+"-%02d"%i,items=missing[i::c["shards"]])for i in range(c["shards"])]
        plans=[p for p in plans if p["items"]]
        need(sum(len(p["items"])for p in plans)==len(missing)and len({x["path"]for p in plans for x in p["items"]})==len(missing),"each truly absent file assigned once")
        for plan in plans:need(plan["branch"]not in refs and remote(plan["branch"])is None,"new isolated owned upload branch")
        save(out/"plan.json",dict(schema="heptatorch.exact-missing-only-upload-plan.v1",existing_refs=refs,
            basis_files=len(basis),missing_files=len(missing),missing_bytes=sum(x["bytes"]for x in missing),plans=plans,
            every_existing_blob_preserved=True,complete_expected_files=len(expected),full_expected_tree=c["expected_tree"]))
        report.update(status="PREPARED_COMPLETE_RAW_TREE",existing_refs=refs,existing_files=len(basis),missing_files=len(missing),
                      every_original_staged_object_complete_bytes_verified=True)
        save(out/"prepared.json",report)
        def upload(plan):
            number=plan["shard"];name=plan["branch"];idx=out/("index-shard-%02d"%number)
            need(remote(name)is None,"own new branch still absent")
            git("read-tree",c["start_commit"],index=idx);head=c["start_commit"];lease=None;seen=dict(start);rows=[]
            for j,item in enumerate(plan["items"]):
                with publication_phase("shard-%02d-object-%04d"%(number,j),out,publication_lock_events):
                    need(item["path"]not in seen and item["path"]not in basis,"only globally missing original object")
                    git("update-index","--add","--cacheinfo","100644",item["git_blob_sha1"],item["path"],index=idx)
                    seen[item["path"]]=item["git_blob_sha1"]
                    tree=text("write-tree","--missing-ok",index=idx);need(census(tree)==seen,"complete cumulative branch tree equality")
                    commit=git("commit-tree",tree,"-p",head,stdin=("Retain exact original raw missing object %d in independent shard %d\n"%(j,number)).encode(),index=idx).stdout.decode().strip()
                    row=dict(shard=number,index=j,branch=name,path=item["path"],bytes=item["bytes"],git_blob_sha1=item["git_blob_sha1"],
                             parent=head,commit=commit,tree=tree,expected_remote=lease,attempts=[],numeric_qualification_transferred=False)
                    stem=out/("shard-%02d-object-%04d"%(number,j));save(stem.with_suffix(".prepared.json"),row)
                    for attempt in range(4):
                        need(remote(name)==lease,"exact prior owned upload ref before every attempt")
                        p=git("push","--porcelain","--force-with-lease=refs/heads/"+name+":"+(lease or""),"origin",commit+":refs/heads/"+name,index=idx,check=False)
                        actual=remote(name);row["attempts"].append(dict(attempt=attempt,push_exit_code=p.returncode,remote_readback=actual))
                        if actual==commit:break
                        need(actual==lease,"no unrelated or unexplained upload ref")
                    row.update(push_exit_code=p.returncode,remote_readback=actual);save(stem.with_suffix(".actual.json"),row);rows.append(row)
                    need(actual==commit,"whole exact missing object commit is reachable")
                    head=commit;lease=commit
            need(remote(name)==head and census(head)==seen,"whole completed upload branch")
            return dict(shard=number,branch=name,head=head,seen=seen,batches=rows)
        completed=[];failures=[]
        with concurrent.futures.ThreadPoolExecutor(max_workers=c["shards"])as pool:
            futures={pool.submit(upload,p):p["shard"]for p in plans}
            for future in concurrent.futures.as_completed(futures):
                try:completed.append(future.result())
                except BaseException as e:failures.append(dict(shard=futures[future],error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc()))
        report.update(shards=sorted(completed,key=lambda r:r["shard"]),shard_failures=failures)
        report["batch_commits"]=[r for s in report["shards"]for r in s["batches"]]
        need(not failures and len(completed)==len(plans),"all independently bounded missing-only upload branches completed")
        union=dict(basis);new_paths=set()
        for shard in completed:
            for path,oid in shard["seen"].items():
                if path in start:need(oid==start[path],"original common starting prefix unchanged")
                else:
                    need(path not in new_paths and path not in basis,"one upload owner for every missing blob")
                    new_paths.add(path);union[path]=oid
        need(union==expected and new_paths=={x["path"]for x in missing},"complete exact union, no extra or omitted blob")
        for name,head in refs.items():need(remote(name)==head,"all old refs unchanged before final publication")
        parents=[]
        for head in [c["final_expected_head"]]+[x["head"]for x in sorted(completed,key=lambda r:r["shard"])]+[refs[n]for n in c["basis_refs"]]:
            if head not in parents:parents.append(head)
        parent_args=[arg for head in parents for arg in("-p",head)]
        commit=git("commit-tree",c["expected_tree"],*parent_args,
            stdin=b"Complete exact prepared raw evidence union; preserve prior transport failures and every original byte\n").stdout.decode().strip()
        need(census(commit)==expected,"whole final commit has exact prepared raw census")
        final=dict(commit=commit,tree=c["expected_tree"],parents=parents,expected_remote=c["final_expected_head"],attempts=[])
        save(out/"final-prepared.json",final)
        with publication_phase("final-exact-union",out,publication_lock_events):
            for attempt in range(4):
                need(remote(branch)==c["final_expected_head"],"exact original final branch lease")
                p=git("push","--porcelain","--force-with-lease=refs/heads/"+branch+":"+c["final_expected_head"],
                      "origin",commit+":refs/heads/"+branch,check=False)
                actual=remote(branch);final["attempts"].append(dict(attempt=attempt,push_exit_code=p.returncode,remote_readback=actual))
                if actual==commit:break
                need(actual==c["final_expected_head"],"no unrelated final branch mutation")
            final.update(push_exit_code=p.returncode,remote_readback=actual);save(out/"final-actual.json",final)
            need(actual==commit,"actual complete union final remote identity")
        for name,head in refs.items():
            if name!=branch:need(remote(name)==head,"all retained old partial branches unchanged")
        for path,pin in watched.items():need(ident(read(path))==pin,"every complete original input and failure stream unchanged after publication")
        need(text("rev-parse","HEAD")==c["shared_head"]and read(repo/".git/index")==index_before,"entire shared HEAD/index unchanged")
        report.update(status="PASS_EXACT_COMPLETE_RAW_TREE_PUBLISHED",commit=commit,remote_readback=actual,
            push_exit_code=p.returncode,all_archive_parts_published=True,all_staged_object_bytes_reread=True,
            all_batch_heads_read_back=True,whole_final_tree_exact=True,only_previously_missing_objects_uploaded=True,
            previous_refs_preserved_except_explicit_final_union=True,shared_head_after=c["shared_head"],
            shared_index_after=ident(index_before),every_original_source_and_failure_stream_unchanged=True,
            full_remote_blob_download_readback_pending=True,stdout_aliases_are_complete_byte_equal_retained_original_files=True)
    except BaseException as e:
        report.update(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
        raise
    finally:
        need(all(x is not None for x in operations),"each actual operation has complete retained output or proven full-byte alias")
        save(out/"report.json",report)
    print(json.dumps({k:report[k]for k in("status","commit","tree","branch","remote_readback","missing_files",
        "all_archive_parts_published","only_previously_missing_objects_uploaded","full_remote_blob_download_readback_pending")},sort_keys=True))
if __name__=="__main__":main()
