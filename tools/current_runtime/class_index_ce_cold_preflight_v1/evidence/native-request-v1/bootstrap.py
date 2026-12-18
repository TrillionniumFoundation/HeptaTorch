#!/usr/bin/env python3
"""Materialize the frozen source package, pass its full gate, then run original resource limits."""
import ast,hashlib,json,os,pathlib,stat,subprocess,sys
P=payload
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=pathlib.Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
    b=p.read_bytes();c=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(c,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole file");return b
def write(p,b):
    p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(read(p)==b,"whole create-only materialization")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated bootstrap")
root=pathlib.Path(P["root"]);root.mkdir(parents=True,exist_ok=False);repo=root/"repository"
write(root/"bootstrap.py",P["bootstrap"].encode())
for rel,row in P["sources"].items():
    p=pathlib.PurePosixPath(rel);need(not p.is_absolute() and ".." not in p.parts,"safe complete source path")
    b=row["content"].encode();need(pin(b)==row["pin"],"whole frozen source bytes")
    if p.suffix==".py":ast.parse(b)
    write(repo/rel,b)
argv=[sys.executable,"-I","-S","-B","-u",str(repo/"tools/current_runtime/class_index_ce_cold_preflight_v1/source_check.py"),"--repository",str(repo),"--report",str(root/"source-preflight.json")]
write(root/"source-preflight-request.json",(json.dumps(dict(argv=argv,cwd=str(root),timeout_seconds=300),sort_keys=True,indent=2)+"\n").encode())
process=repo/"tools/current_runtime/class_index_ce_resource_cold_v1/current_runtime_process.py"
need(pin(read(process))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"complete original source preflight supervisor")
import importlib.util
sp=importlib.util.spec_from_file_location("class_ce_original_preflight_process",process);M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
logs=root/"source-preflight-process";logs.mkdir()
receipt=M.execute(argv,logs,300,cwd=root,mirror_stderr=True)
write(logs/"terminal.json",(json.dumps(receipt,sort_keys=True,indent=2)+"\n").encode())
for ch in ("stdout","stderr"):need(pin(read(logs/("runner."+ch)))==dict(bytes=receipt[ch+"_bytes"],sha256=receipt[ch+"_sha256"]),"whole source preflight stream")
need(receipt["started"] and receipt["exit_code"]==0 and receipt["stderr_bytes"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not any(receipt.get(k) for k in ("timed_out","forced_cleanup","cleanup_errors","execution_error","terminated_process_groups","running_descendants_after_cleanup")),"all original source preflight process gates")
preflight=json.loads(read(root/"source-preflight.json"));need(preflight["status"]=="PASS_COMPLETE_COLD_SOURCE_AND_RESOURCE_BOUNDARIES" and len(preflight["corruption_controls"])==9 and preflight["whole_file_inverses"]==4,"entire real source preflight and original bad-boundary population")
for rel,row in P["sources"].items():need(read(repo/rel)==row["content"].encode(),"all materialized source bytes unchanged")
config=root/"native-request.json";write(config,(json.dumps(P["request"],sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status=preflight["status"],native_status="STARTING_UNIQUE_COMPLETE_RESOURCE_PAIRED_BUILD")),flush=True)
wrapper=repo/"tools/current_runtime/class_index_ce_resource_cold_v1/run.py"
os.execv(sys.executable,[sys.executable,"-I","-S","-B","-u",str(wrapper),str(config)])
