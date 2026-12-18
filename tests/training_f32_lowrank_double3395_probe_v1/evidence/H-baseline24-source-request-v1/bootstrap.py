import ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
os.umask(0o022)
p=json.load(sys.stdin);root=Path(p["root"]);root.mkdir(exist_ok=False);src=root/"producer";src.mkdir()
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary whole file")
 b=path.read_bytes();z=path.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole file");return b
def save(path,obj):
 with path.open("x") as f:f.write(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n")
for name,item in p["files"].items():
 need(Path(name).name==name and pin(item["text"].encode())==item["pin"],"complete source payload")
 if name.endswith(".py"):ast.parse(item["text"],filename=name)
 with (src/name).open("xb") as f:f.write(item["text"].encode())
sp=Path("/tmp/HeptaTorch-f32-double3395-native16-H-v1/source/tests/rankn_double_f32_probe_v1/observer-basis/process.py")
b=read(sp);need(pin(b)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original exact-process supervisor")
spec=importlib.util.spec_from_file_location("unchanged_lowrank_source_process",sp);P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
d=root/"control";d.mkdir();argv=[sys.executable,"-I","-S","-B",str(src/"prepare.py"),"--output",str(root/"prepared")]
save(d/"request.json",dict(argv=argv,cwd=str(root),timeout_seconds=600))
t=P.execute(argv,d,600,cwd=root,mirror_stderr=False);save(d/"terminal.json",t)
for ch in ("stdout","stderr"):need(pin(read(d/("runner."+ch)))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"]),"whole original process streams")
for name,item in p["files"].items():need(pin(read(src/name))==item["pin"],"all prepared source inputs unchanged")
need(read(sp)==b,"whole original supervisor unchanged")
save(root/"process-report.json",dict(actual_process=t,complete_payload_inputs={k:v["pin"] for k,v in p["files"].items()},all_inputs_unchanged=True,native_executed=False,Torch_executed=False))
need(t["exit_code"]==0 and t["stderr_bytes"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and not any(t.get(k) for k in ("timed_out","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","terminated_process_groups","execution_error")),"complete source process")
print(read(root/"prepared/summary.json").decode(),end="",flush=True)
