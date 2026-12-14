#!/usr/bin/env python3
"""Install and verify the exact AD-view4 producer source; execute no native/Tensor/Torch request."""
from pathlib import Path, PurePosixPath
import base64, hashlib, json, os, stat, sys, traceback, types, zlib
WATCH={}
def need(v,m):
    if not v: raise AssertionError(m)
def sha(b): return hashlib.sha256(b).hexdigest()
def js(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
    result={}
    for k,v in pairs:
        need(k not in result,"duplicate JSON key")
        result[k]=v
    return result
def parse(raw): return json.loads(raw,object_pairs_hook=unique)
def ident(s): return (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(row,body=False,observe_mode=False):
    need(set(row)==({"path","bytes","sha256"} if observe_mode else {"path","bytes","sha256","mode"}),"complete declared input row")
    p=Path(row["path"]);first=p.lstat()
    need(p.is_absolute() and str(p)==row["path"] and stat.S_ISREG(first.st_mode) and first.st_nlink==1,"regular single-link absolute file")
    mode=stat.S_IMODE(first.st_mode)
    if not observe_mode: need(mode==row["mode"],"exact original declared mode")
    digest=hashlib.sha256();count=0;pieces=[] if body else None
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb") as f:
        need(ident(os.fstat(f.fileno()))==ident(first),"original file/open identity")
        while True:
            piece=f.read(1<<20)
            if not piece:break
            digest.update(piece);count+=len(piece)
            if body:pieces.append(piece)
        need(ident(os.fstat(f.fileno()))==ident(first),"whole file stable read")
    need(ident(p.lstat())==ident(first),"path stable after whole read")
    need(count==row["bytes"]==first.st_size and digest.hexdigest()==row["sha256"],"entire expected bytes/SHA")
    result=dict(path=str(p),bytes=count,sha256=digest.hexdigest(),mode=mode,dev=first.st_dev,ino=first.st_ino,nlink=first.st_nlink,mtime_ns=first.st_mtime_ns,ctime_ns=first.st_ctime_ns)
    need(str(p) not in WATCH or WATCH[str(p)]==result,"every repeated input retains exact content/mode/version")
    WATCH[str(p)]=result
    return b"".join(pieces) if body else result
def write(path,raw,mode):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
    with os.fdopen(fd,"wb") as f:
        os.fchmod(f.fileno(),mode);f.write(raw);f.flush();os.fsync(f.fileno())
    s=path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode and path.read_bytes()==raw,"complete create-only output")
def local_path(root,name):
    p=PurePosixPath(name)
    need(name and not p.is_absolute() and str(p)==name and ".." not in p.parts and "\\" not in name,"normalized local source member")
    path=root
    for part in p.parts:
        path/=part
        need(not path.is_symlink(),"no source path symlink")
    return path
def verify_cold(authority_raw,expected,build,own,manifest):
    need(sha(authority_raw)==expected["authority_sha256"],"whole original six-field cold authority")
    a=parse(authority_raw);need(set(a)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"},"original six-field authority")
    canon=json.dumps(a["request"],sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
    need(sha(canon)==expected["request_canonical_sha256"],"original complete cold request")
    launch=parse(a["launch_raw"]);terminal=parse(a["terminal_raw"])
    job=expected["job_id"]
    need(a["job_id"]==launch["job"]["id"]==terminal["job_id"]==job and not launch["reused"],"same actual cold job and first launch")
    need(terminal["state"]=="succeeded" and terminal["exit_code"]==0 and terminal["output_complete"] and terminal["output_durable"] and not terminal["timed_out"] and not terminal["cancelled"],"actual complete cold success")
    need(len(a["output_pages_raw"])==1,"one whole cold output page")
    page=parse(a["output_pages_raw"][0]);need(page["job_id"]==job,"same output job")
    streams={}
    for kind in ("stdout","stderr"):
        s=page[kind];raw=s["text"].encode()
        need(s["offset"]==0 and s["next_offset"]==s["size"]==len(raw)==terminal["log_bytes"][kind]["stored"]==terminal["log_bytes"][kind]["seen"] and s["eof"],"complete original cold stream")
        need(raw==bytes.fromhex(s["bytes_hex"]) and terminal["log_synced"][kind] and not terminal["log_truncated"][kind] and terminal["log_errors"][kind] is None,"whole text/hex/EOF")
        streams[kind]=raw
    need(len(streams["stdout"])==894 and streams["stderr"]==b"","original whole 894/0 streams")
    lines=[parse(x) for x in streams["stdout"].splitlines()]
    need(len(lines)==2 and lines[1]==own,"second original JSON equals current complete physical report")
    for k,v in lines[0].items():need(build[k]==v,"first original JSON equals complete current build")
    need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["source_sha256"]==expected["source_sha256"] and build["functions"]==build["complete_core_bodies_matched"]==1542,"exact whole1542 build")
    need(build["units_planned"]==len(build["units"])==len(manifest["units"])==30 and len(build["processes"])==31 and len(build["inputs"])==36,"all30 objects/31 tools/36 builder inputs")
    need(build["all_inputs_unchanged"] and all(build[k] is False for k in ("objects_reused","result_executable_executed","runtime_qualified","torch_executed","historical_runtime_executed","full_pytorch_rewrite_complete")),"no qualification transfer or result execution")
    need([u["name"] for u in build["units"]]==[u["name"] for u in manifest["units"]],"complete original partition order")
    need([p["name"] for p in build["processes"]]==[u["name"] for u in build["units"]]+["link"],"all original tool process order")
    for u,m,p in zip(build["units"],manifest["units"],build["processes"]):
        need(u["source_sha256"]==m["sha256"]==p["input_sha256"] and u["object_bytes"]==p["stdout_bytes"] and u["object_sha256"]==p["stdout_sha256"],"each original complete source/object binding")
    for p in build["processes"]:
        need(p["exit_code"]==0 and p["started"] and p["stdout_EOF"] and p["stderr_EOF"] and p["stderr_bytes"]==0,"all original tool successes and whole streams")
    need(build["native_sha256"]==expected["binary_sha256"]==own["native_sha256"] and build["native_bytes"]==own["native_bytes"]==6438912,"one exact actual1542 ELF")
    return dict(actual_job=job,original_stdout_bytes=894,original_stderr_bytes=0,objects=30,tool_processes=31,no_execution_credit_transferred=True)

RUN_OUTPUT=None
def main():
    global RUN_OUTPUT
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"unchanged isolated Python3.12")
    config_raw=sys.stdin.buffer.read()
    cfg=parse(config_raw)
    need(cfg["schema"]=="adview1542-native4-exact-source-installation-v1","exact SOURCE configuration")
    q=Path(cfg["package_directory"]);out=Path(cfg["output_directory"])
    need(q.is_absolute() and out.is_absolute() and not q.exists() and not q.is_symlink() and not out.exists() and not out.is_symlink(),"fresh independent package and output")
    compressed=read(cfg["compressed_payload"],True)
    decoder=zlib.decompressobj()
    raw=decoder.decompress(compressed,cfg["payload"]["bytes"]+1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and len(raw)==cfg["payload"]["bytes"] and sha(raw)==cfg["payload"]["sha256"],"whole bounded lossless source payload")
    payload=parse(raw)
    need(payload["schema"]=="adview1542-native4-complete-source-payload-v1" and len(payload["files"])==112,"all112 complete source members")
    texts={}
    for name,row in payload["files"].items():
        local_path(q,name);data=row["text"].encode()
        need(set(row)=={"text","bytes","sha256","git_blob_sha1","mode"} and row["mode"]==420 and len(data)==row["bytes"] and sha(data)==row["sha256"],"complete frozen source row")
        need(hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==row["git_blob_sha1"],"full Git body identity")
        texts[name]=data
    contract=parse(texts["source-contract.json"])
    need(sha(texts["source-contract.json"])==cfg["source_contract_sha256"] and contract["schema"]=="adview1542-fixed4-source-contract-v1","exact installed producer contract")
    need(set(contract["files"])==set(texts)-{"source-contract.json"} and len(contract["files"])==111,"all111 nonrecursive installed dependencies")
    need(contract["original_indices"]==[36,37,38,39] and contract["runtime_admission_bound"] is False and all(v is None for v in contract["actual"].values()),"native admission remains explicitly inactive")
    for name,pin in contract["files"].items():
        need(pin==dict(bytes=len(texts[name]),sha256=sha(texts[name]),mode=420),"whole contract/current source agreement")
    cold=cfg["cold"];physical={}
    for name,row in cold["physical_files"].items():
        physical[name]=read(row,body=name in {"build","own_report","manifest","inventory"})
    build=parse(physical["build"]);own=parse(physical["own_report"]);manifest=parse(physical["manifest"]);inventory=parse(physical["inventory"])
    need(own["build_sha256"]==cold["physical_files"]["build"]["sha256"] and build["manifest_sha256"]==cold["physical_files"]["manifest"]["sha256"],"original reports bind entire physical build/manifest")
    cold_proof=verify_cold(cold["authority_text"].encode(),cold,build,own,manifest)
    need(len(inventory)==229,"original full229 cold inventory")
    for path,pin in inventory.items():
        need(set(pin)=={"bytes","sha256","mode"},"complete original cold input record")
        read(dict(path=path,**pin))
    need(len(build["inputs"])==36,"original whole builder population")
    for path,pin in build["inputs"].items():
        need({k:inventory[path][k] for k in ("bytes","sha256")}==pin,"every actual builder input in current full inventory")
    candidate=read(cfg["candidate_source"])
    need(candidate["bytes"]==5062247 and candidate["sha256"]==cold["source_sha256"] and candidate["mode"]==420,"complete current own1542 source")
    objects=[]
    for unit in build["units"]:
        need(unit["name"].isidentifier(),"one exact object basename")
        path=Path(cold["build_directory"])/(unit["name"]+".o")
        # The fixed builder report pins complete object bytes. This SOURCE
        # observes current object modes; later native binding must freeze them.
        objects.append(read(dict(path=str(path),bytes=unit["object_bytes"],sha256=unit["object_sha256"]),observe_mode=True))
    need(len(objects)==30 and len({x["path"] for x in objects})==30,"all distinct actual current objects")
    q.mkdir()
    out.mkdir()
    RUN_OUTPUT=out
    for name,data in texts.items():write(local_path(q,name),data,420)
    for name,pin in payload["files"].items():
        read(dict(path=str(local_path(q,name)),bytes=pin["bytes"],sha256=pin["sha256"],mode=pin["mode"]))
    sys.path.insert(0,str(q))
    module=types.ModuleType("adview1542_fixed4_source_controls")
    module.__file__=str(q/"source_controls.py")
    sys.modules[module.__name__]=module
    exec(compile(texts["source_controls.py"],module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
    module.admit.contract_files(contract)
    proof=module.run(q,local_unbound=False)
    need(proof["status"]=="SOURCE_ONLY_PASS" and proof["candidate"]["whole_functions"]==1542 and proof["candidate"]["whole_candidate_sha256"]==cold["source_sha256"] and proof["candidate"]["named_bodies"]==51,"actual complete source role membership")
    need(proof["complete_files"]==109 and proof["unchanged_support_modules"]==6 and proof["planned"]==contract["plan"] and proof["runtime_admission_bound"] is False,"complete unchanged producer SOURCE conditions")
    need("torch" not in sys.modules and all(proof[k] is False for k in ("HIA_executed","native_executed","Torch_executed")),"no product/native/reference execution")
    for path in list(WATCH):
        row=WATCH[path]
        read({k:row[k] for k in ("path","bytes","sha256","mode")})
    source_rows={name:dict(path=str(q/name),bytes=len(data),sha256=sha(data),mode=420) for name,data in texts.items()}
    outputs={}
    def emit(name,data):
        write(out/name,data,384)
        outputs[name]=dict(path=str(out/name),bytes=len(data),sha256=sha(data),mode=384)
    emit("source-proof.json",js(dict(source_controls=proof,original_cold=cold_proof,complete_objects=objects,object_modes_observed_here_not_claimed_predeclared=True)))
    emit("input-inventory.json",js(dict(schema="adview1542-native4-complete-actual-source-inputs-v1",files=WATCH,complete_input_count=len(WATCH),all_inputs_rechecked=True)))
    emit("materialized-source-manifest.json",js(dict(schema="adview1542-native4-complete-materialized112-v1",files=source_rows)))
    emit("source-controller.py",cfg["controller_text"].encode())
    emit("source-config.json",config_raw)
    need(sha(cfg["controller_text"].encode())==cfg["controller_sha256"],"whole exact inline controller copy")
    report=dict(schema="adview1542-native4-source-actual-v1",status="PASS_SOURCE_ONLY",source_contract_sha256=cfg["source_contract_sha256"],source_files=112,static_files=109,original_parent_files=67,named_HIA_bodies=51,whole_functions=1542,candidate_source_sha256=cold["source_sha256"],original_cold_job=cold["job_id"],actual_current_object_count=len(objects),actual_current_ELF_sha256=build["native_sha256"],complete_inputs=len(WATCH),all_inputs_rechecked=True,planned=contract["plan"],outputs=outputs,HIA_executed=False,Tensor_executed=False,Torch_executed=False,native_executed=False,native_admission_bound=False)
    write(out/"report.json",js(report),384)
    print(js(report).decode(),end="",flush=True)
    return 0
if __name__=="__main__":
    try:
        raise SystemExit(main())
    except Exception:
        if RUN_OUTPUT is not None:
            write(RUN_OUTPUT/"failure.json",js(dict(status="FAIL_SOURCE_ONLY",error=traceback.format_exc(),automatic_retry=False,partial_outputs_preserved=True)),384)
        raise
