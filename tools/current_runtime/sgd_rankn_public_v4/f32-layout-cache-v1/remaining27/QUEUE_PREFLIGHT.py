import hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
start=time.monotonic();raw=sys.stdin.buffer.read(1048577);assert len(raw)<=1048576
q=json.loads(raw);root=Path(q["root"]);out=root/"remaining27-preflight-v1";out.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def identity(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()
 return {k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","uid","gid","nlink")}
files=[]
for name,w in q["files"].items():
 p=Path(name);before=identity(p);b=p.read_bytes();actual=pin(b)
 assert all(actual[k]==w[k]for k in("bytes","sha256","git_blob_sha")if k in w)
 assert identity(p)==before
 files.append(dict(path=name,pin=actual,physical=before))
v=os.statvfs(root);free=v.f_bavail*v.f_frsize
assert free>=16777216
assert len(q["stages"])==27 and {s["case"]for s in q["stages"]}==set(range(28))-{11}
for stage in q["stages"]:
 assert not Path(stage["launch_directory"]).exists()and not Path(stage["result_directory"]).exists()
 req=json.loads(Path(stage["request_path"]).read_bytes())
 assert req["worker"]==q["expected_worker"] and req["limits"]==q["original_frame_limits"]
 assert req["arguments"]==q["common_arguments"]+["--case",str(stage["case"]),"--output",stage["result_directory"]]
 assert req["native_executed"]is False and req["Torch_executed"]is False
report=dict(status="PASS_ORIGINAL16MIB_FULL_FIXED_INPUT_PREFLIGHT_NO_MODEL",files=files,filesystem_free_bytes=free,required_free_bytes=16777216,meminfo=Path("/proc/meminfo").read_text(),elapsed_seconds=time.monotonic()-start,python=sys.version,executable=sys.executable,limits=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0)),model_executed=False,native_executed=False)
for name,data in(("REQUEST.json",raw),("REPORT.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode())):
 with(out/name).open("xb")as f:f.write(data);f.flush();os.fsync(f.fileno())
 assert(out/name).read_bytes()==data
signal.alarm(0);print(json.dumps(dict(status=report["status"],report=pin((out/"REPORT.json").read_bytes()),filesystem_free_bytes=free),sort_keys=True),flush=True)
