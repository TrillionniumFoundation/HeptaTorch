#!/usr/bin/env python3
"""Complete bytes for an explicit immutable blob list; never change a branch."""
import argparse,base64,concurrent.futures,hashlib,importlib.util,json,re,shutil,stat,sys,traceback
from pathlib import Path
PROCESS_SHA="3b6f96775be014792b3f4958e730a866c67eb02ee034d5daa3d963bfa5e1237a"
ORIGINAL_PROCESS_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
def need(ok,message):
    if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def oid(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary independent full input")
    raw=path.read_bytes();z=path.lstat()
    key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
    need(key(a)==key(z)and len(raw)==a.st_size,"whole stable bytes")
    return raw
def save(path,value):
    with Path(path).open("x")as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest",type=Path,required=True);p.add_argument("--expected-manifest-sha256",required=True)
    p.add_argument("--expected-count",type=int,required=True);p.add_argument("--expected-source-sha256",required=True)
    p.add_argument("--output",type=Path,required=True);p.add_argument("--workers",type=int,default=4)
    p.add_argument("--reserve-free-bytes",type=int,default=512*1024**2)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated unoptimized transport")
    need(1<=a.workers<=4 and a.expected_count>0 and a.reserve_free_bytes>=512*1024**2,"bounded explicit scope and reserve")
    source=read(__file__);manifest=read(a.manifest);items=json.loads(manifest)
    need(identity(source)["sha256"]==a.expected_source_sha256 and identity(manifest)["sha256"]==a.expected_manifest_sha256,"whole pinned source and explicit manifest")
    need(isinstance(items,list)and len(items)==a.expected_count,"entire fixed manifest population")
    source_root=Path(__file__).resolve().parent;process_raw=read(source_root/"process.py")
    original=read(source_root/"original-process.py");derivation_raw=read(source_root/"process-derivation.json");derivation=json.loads(derivation_raw)
    need(identity(process_raw)["sha256"]==PROCESS_SHA and identity(original)["sha256"]==ORIGINAL_PROCESS_SHA,"fixed transport-only supervisor")
    restored=process_raw.decode()
    for e in reversed(derivation["edits"]):
        need(restored.count(e["after"])==1,"exact process inverse edit");restored=restored.replace(e["after"],e["before"])
    need(restored.encode()==original,"whole original PID/EOF/process-ownership predicates unchanged")
    before={};names=set()
    for item in items:
        need(set(item)=={"path","source","bytes","sha256","git_blob_sha1"},"explicit complete per-file schema")
        name=item["path"];need(isinstance(name,str)and not name.startswith("/")and ".."not in Path(name).parts and name not in names,"all unique ordinary intended paths")
        need(type(item["bytes"])is int and 0<=item["bytes"]<=48*1024**2 and re.fullmatch("[0-9a-f]{64}",item["sha256"])
            and re.fullmatch("[0-9a-f]{40}",item["git_blob_sha1"]),"exact bounded object identities")
        raw=read(item["source"]);pin=identity(raw)
        need(pin=={k:item[k]for k in("bytes","sha256")}and oid(raw)==item["git_blob_sha1"],"every complete source byte")
        names.add(name);before[item["source"]]=pin
    need(not a.output.exists(),"new independent output directory")
    budget=sum(2*((x["bytes"]+2)//3*4+8192)for x in items)
    need(shutil.disk_usage(a.output.parent).free>budget+a.reserve_free_bytes,"all retained request/full-response bytes and explicit remaining budget")
    a.output.mkdir();(a.output/"items").mkdir()
    for name,raw in(("manifest.json",manifest),("blobs.py",source),("process.py",process_raw),("original-process.py",original),("process-derivation.json",derivation_raw)):
        (a.output/name).write_bytes(raw)
    spec=importlib.util.spec_from_file_location("exact_api_blob_supervisor",source_root/"process.py")
    supervisor=importlib.util.module_from_spec(spec);spec.loader.exec_module(supervisor)
    gh=shutil.which("gh");need(gh is not None,"existing GitHub CLI authentication context")
    endpoint="repos/TrillionniumFoundation/HeptaTorch/git/blobs"
    report=dict(schema="heptatorch.exact-api-blob-list.full-bytes.v1",status="FAIL_INCOMPLETE_EXPLICIT_BLOB_LIST",
        manifest=identity(manifest),source=identity(source),expected_count=len(items),items=[],
        branch_modified=False,native_executed=False,Torch_executed=False,numeric_qualification_transferred=False,
        full_pytorch_rewrite_complete=False,required_output_budget=budget,reserve_free_bytes=a.reserve_free_bytes)
    def worker(pair):
        index,item=pair;directory=a.output/"items"/("%05d"%index);directory.mkdir()
        record=dict(index=index,expected=item,status="FAIL_BLOB",operations=[],uploaded=False)
        def execute(name,argv):
            target=directory/name;target.mkdir()
            r=supervisor.execute(argv,target,600,cwd=directory,mirror_stderr=False)
            record["operations"].append(dict(name=name,receipt=str(target/"runner.json"),**r))
            for ch in("stdout","stderr"):
                need(identity(read(target/("runner."+ch)))==dict(bytes=r[ch+"_bytes"],sha256=r[ch+"_sha256"]),"every actual whole child stream")
            need(r["started"]and r["stdout_EOF"]and r["stderr_EOF"]and not r.get("timed_out")and not r["forced_cleanup"]
                and not r["cleanup_errors"]and not r["running_descendants_after_cleanup"],"complete actual owned child terminal and EOF")
            return r,json.loads(read(target/"runner.stdout"))
        def validate(value):
            need(value["sha"]==item["git_blob_sha1"]and value["size"]==item["bytes"]and value["encoding"]=="base64","complete remote object metadata")
            raw=base64.b64decode("".join(value["content"].splitlines()),validate=True)
            need(identity(raw)=={k:item[k]for k in("bytes","sha256")}and oid(raw)==item["git_blob_sha1"],"all remote decoded bytes/SHA256/Git blob")
            need(read(item["source"])==raw,"all remote bytes equal every original byte")
            return identity(raw)
        try:
            before_get,value=execute("before-get",[gh,"api","--method","GET",endpoint+"/"+item["git_blob_sha1"]])
            if before_get["exit_code"]==0:
                record["remote"]=validate(value);record["already_present"]=True
            else:
                need(before_get["exit_code"]==1 and str(value.get("status"))=="404"and value.get("message")=="Not Found","only actual absent blobs may be uploaded")
                record["already_present"]=False
                raw=read(item["source"])
                need(identity(raw)=={k:item[k]for k in("bytes","sha256")}and oid(raw)==item["git_blob_sha1"],"whole same source immediately before POST")
                payload=json.dumps(dict(content=base64.b64encode(raw).decode("ascii"),encoding="base64"),separators=(",",":")).encode()
                request=directory/"request.json";request.write_bytes(payload)
                need(read(request)==payload,"whole exact actual request retained")
                record["request"]=dict(path=str(request),**identity(payload))
                post,response=execute("post",[gh,"api","--method","POST",endpoint,"--input",str(request)])
                need(post["exit_code"]==0 and response["sha"]==item["git_blob_sha1"],"API accepted exact original complete blob")
                record["uploaded"]=True
                after_get,value=execute("after-get",[gh,"api","--method","GET",endpoint+"/"+item["git_blob_sha1"]])
                need(after_get["exit_code"]==0,"actual full remote readback after upload")
                record["remote"]=validate(value)
            record.update(status="PASS_COMPLETE_EXACT_REMOTE_BLOB",whole_source_unchanged=True,full_GET_body_and_EOF_retained=True)
        except BaseException as error:
            record.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        finally:
            save(directory/"report.json",record)
        return record
    code=1
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers)as pool:
            report["items"]=list(pool.map(worker,enumerate(items)))
        need(len(report["items"])==len(items)and {r["expected"]["path"]for r in report["items"]}==names,"entire exact manifest denominator")
        need(all(r["status"]=="PASS_COMPLETE_EXACT_REMOTE_BLOB"for r in report["items"]),"all explicit remote objects fully read and equal")
        for path,pin in before.items():need(identity(read(path))==pin,"every original source file unchanged after full operation")
        need(read(__file__)==source and read(a.manifest)==manifest and read(source_root/"process.py")==process_raw
            and read(source_root/"original-process.py")==original and read(source_root/"process-derivation.json")==derivation_raw,"all exact executed producers and original inverse unchanged")
        report.update(status="PASS_ALL_EXPLICIT_BLOBS_REMOTE_BYTES",actual_count=len(items),
            full_remote_bytes=sum(i["bytes"]for i in items),new_blobs_uploaded=sum(r["uploaded"]for r in report["items"]),
            existing_blobs_only_read=sum(r["already_present"]for r in report["items"]),
            every_original_source_unchanged=True,all_whole_GET_bytes_SHA256_Git_SHA1_equal=True,
            original_process_supervisor_inverse_exact=True)
        code=0
    except BaseException as error:
        report.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
    finally:
        save(a.output/"report.json",report)
    print(json.dumps({k:report.get(k)for k in("status","expected_count","actual_count","full_remote_bytes","new_blobs_uploaded","existing_blobs_only_read","branch_modified","error")},sort_keys=True),flush=True)
    return code
if __name__=="__main__":raise SystemExit(main())
