import ast,hashlib,json,os,resource,signal,sys,time
from pathlib import Path,PurePosixPath
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
started=time.monotonic();raw=sys.stdin.buffer.read(1048577)
assert len(raw)<=1048576
q=json.loads(raw);root=Path(q["directory"])
assert root.is_absolute() and root.parent==Path("/tmp") and root.name=="heptatorch-precision-remote-f32-layout-cache-v2"
assert os.statvfs("/tmp").f_bavail*os.statvfs("/tmp").f_frsize>=16777216
root.mkdir(mode=0o700,exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),sha1=hashlib.sha1(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 s=p.stat();return dict(path=str(p),**pin(b),physical={k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","uid","gid","nlink")})
rows=[]
for name,item in q["files"].items():
 p=PurePosixPath(name);assert not p.is_absolute()and str(p)==name and ".."not in p.parts and "\\"not in name
 b=item["content"].encode();assert pin(b)==item["pin"]
 if name.endswith(".py"):ast.parse(b,filename=name);compile(b,name,"exec")
 rows.append(put(root/name,b))
rows.append(put(root/"MATERIALIZE_CONTROL.py",q["bootstrap_source"].encode()))
rows.append(put(root/"BUNDLE_REQUEST.json",raw))
cgroup={}
for n in("cgroup","status"):
 p=Path("/proc/self")/n
 if p.is_file():cgroup[n]=p.read_text()
report=dict(status="PASS_FIXED_FILES_MATERIALIZED_AND_PYTHON_SYNTAX_ONLY",files=rows,request=pin(raw),elapsed_seconds=time.monotonic()-started,python=sys.version,executable=sys.executable,cgroup=cgroup,limits=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0)),source_model_executed=False,native_executed=False)
data=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();put(root/"MATERIALIZE_REPORT.json",data)
signal.alarm(0);print(json.dumps(dict(status=report["status"],report=pin(data)),sort_keys=True),flush=True)
