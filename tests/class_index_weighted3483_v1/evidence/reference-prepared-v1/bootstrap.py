"""Stage immutable weighted CE reference sources, pass full source gate, then run original custody."""
import ast,hashlib,importlib.util,json,os,pathlib,stat,sys
P=payload
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=pathlib.Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary full input")
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"whole stable input");return b
def write(p,b):
    with pathlib.Path(p).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(read(p)==b,"whole create-only readback")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated bootstrap")
root=pathlib.Path(P["root"]);root.mkdir(parents=True,exist_ok=False);source=root/"source";source.mkdir()
write(root/"bootstrap.py",P["bootstrap"].encode())
need(len(P["files"])==23,"whole declared reference source population")
for name,row in P["files"].items():
    need(pathlib.PurePosixPath(name).name==name,"flat exact source")
    b=row["content"].encode();need(pin(b)==row["pin"],"whole frozen source")
    if name.endswith(".py"):ast.parse(b)
    write(source/name,b)
process=pathlib.Path("/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2/basis-process.py")
need(pin(read(process))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original process supervisor")
sp=importlib.util.spec_from_file_location("class_index_original_source_process",process);M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
argv=[sys.executable,"-I","-S","-B","-u",str(source/"source_check.py"),"--report",str(root/"source-report.json")]
logs=root/"source-process";logs.mkdir();receipt=M.execute(argv,logs,300,cwd=root,mirror_stderr=True)
write(logs/"terminal.json",(json.dumps(receipt,sort_keys=True,indent=2)+"\n").encode())
need(receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"all original source process gates")
for ch in ("stdout","stderr"):need(pin(read(logs/("runner."+ch)))==dict(bytes=receipt[ch+"_bytes"],sha256=receipt[ch+"_sha256"]),"complete original source stream")
report=json.loads(read(root/"source-report.json"));need(report["status"]=="PASS_COMPLETE_WEIGHTED_REFERENCE_SOURCE_ONLY" and report["cases"]==96 and report["cycles"]==192 and report["snapshots"]==1602 and report["whole_reference_inverses"]==3 and report["original_three_full_inverses_reexecuted"] and report["original_source_controls_reexecuted"]==7 and len(report["negative_controls"])==15,"entire weighted and original fixed reference source gates")
for n,row in P["files"].items():need(read(source/n)==row["content"].encode(),"all reference source bytes unchanged")
argv=[sys.executable,"-I","-S","-B","-u",str(source/"run.py"),"--environment",P["environment"],"--environment-sha256",P["environment_sha256"],"--source-manifest-sha256",P["source_index_sha256"],"--output",str(root/"actual")]
write(root/"reference-exact-argv.json",(json.dumps(dict(argv=argv,source_index=P["files"]["source-index.json"]["pin"]),sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status=report["status"],next="ORIGINAL_LOCK_AND_ALL_ELEVEN_FULL_CUSTODY_REFERENCE")),flush=True)
os.execv(sys.executable,argv)
