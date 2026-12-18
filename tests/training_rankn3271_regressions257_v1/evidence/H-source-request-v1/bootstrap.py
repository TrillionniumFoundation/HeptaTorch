from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys,time
CFG=json.loads(sys.stdin.read())
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
ROOT=Path(CFG["root"]);ROOT.mkdir(parents=True,exist_ok=False);REPO=ROOT/"repository";REPO.mkdir()
START=time.monotonic()
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 raw=p.read_bytes();b=p.lstat()
 assert all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns"))
 return raw
def save(p,x):
 with p.open("x") as f:f.write(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n")
assert os.statvfs(ROOT).f_bavail*os.statvfs(ROOT).f_frsize>=2*1024**3
mem=next(int(x.split()[1])*1024 for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:"))
assert mem>=2*1024**3
before={}
for row in CFG["files"]:
 rel=Path(row["path"]);assert not rel.is_absolute() and ".." not in rel.parts
 raw=row["content"].encode("utf-8");assert pin(raw)==row["identity"]
 p=REPO/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(raw)
 p.chmod(0o644);assert read(p)==raw and stat.S_IMODE(p.stat().st_mode)==0o644
 before[str(p)]=pin(raw)
save(ROOT/"source-restoration.json",dict(files=before,source_refs=CFG["source_refs"],all_complete_bytes_equal=True))
process=Path("/data/heptatorch-root-unified257-inputs-r126-v1/fixtures/process.py")
raw=read(process);assert pin(raw)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
spec=importlib.util.spec_from_file_location("original257_full_source_supervisor",process);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
rows=[]
for label,args,seconds in (("physical-source",["--physical","--output",str(ROOT/"source-result")],300),("help",["--help"],60)):
 output=ROOT/(label+"-process");output.mkdir()
 argv=[sys.executable,"-I","-S","-B",str(REPO/"tests/training_rankn3271_regressions257_v1/source_check.py"),*args]
 save(output/"request.json",dict(argv=argv,cwd="/data",timeout_seconds=seconds))
 r=P.execute(argv,output,seconds,cwd=Path("/data"),mirror_stderr=True);save(output/"terminal.json",r)
 for channel in ("stdout","stderr"):assert pin(read(output/("runner."+channel)))==dict(bytes=r[channel+"_bytes"],sha256=r[channel+"_sha256"])
 assert r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"] and r["stderr_bytes"]==0 and not any(r.get(k) for k in ("timed_out","forced_cleanup","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),r
 rows.append(dict(stage=label,process=r))
assert all(pin(read(path))==identity for path,identity in before.items()) and read(process)==raw
result=dict(schema="heptatorch.training3271.original257.H-source-preflight.v1",status="PASS_COMPLETE_ORIGINAL257_SOURCE_AND_PHYSICAL_REFERENCE_ONLY",source_result=pin(read(ROOT/"source-result/report.json")),sources=len(before),processes=rows,all_source_inputs_unchanged=True,native_executed=False,Torch_executed=False,elapsed_seconds=time.monotonic()-START)
save(ROOT/"report.json",result)
print(json.dumps({k:result[k] for k in ("status","source_result","sources","elapsed_seconds")}),flush=True)
