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
parent=Path("/tmp/heptatorch-empty-gradient-remote-cp166-v1")
relation_path=parent/"parent-outer/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json"
runtime_path=parent/"candidate4506-package/source82/tools/current_runtime/source/runtime.hepta"
def physical(p):
 s=p.stat();return tuple(getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns"))
relation_before=physical(relation_path);runtime_before=physical(runtime_path)
relation_raw=relation_path.read_bytes();runtime_raw=runtime_path.read_bytes()
assert len(relation_raw)==554265 and hashlib.sha256(relation_raw).hexdigest()=="54bf10ed0442c561bd68512f7f2a0075a99f1fdd512747bd76d1594a982d3b43"
assert len(runtime_raw)==15757595 and hashlib.sha256(runtime_raw).hexdigest()=="a9d1d18ffa0d42725689d8e4dd2ddba44a2873e8e6bc53b93c3a1f3fbb5842ad"
relation=json.loads(relation_raw)["runtime"];append=relation["appended_complete_functions"].encode()
assert append and runtime_raw.endswith(append)
prefix=runtime_raw[:-len(append)];new=relation["complete_public_after"].encode();old=relation["complete_public_before"].encode()
assert prefix.count(new)==1
original=prefix.replace(new,old)
assert len(original)==15674964 and hashlib.sha256(original).hexdigest()=="6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd"
assert physical(relation_path)==relation_before and physical(runtime_path)==runtime_before
rows.append(put(root/"original-runtime.hepta",original))
source_recovery=dict(relation_path=str(relation_path),relation=pin(relation_raw),candidate_path=str(runtime_path),candidate=pin(runtime_raw),original=pin(original),complete_inverse=True,input_physical_stable=True,original_physical_identity_reused=False)
cgroup={}
for n in("cgroup","status"):
 p=Path("/proc/self")/n
 if p.is_file():cgroup[n]=p.read_text()
report=dict(status="PASS_FIXED_FILES_SYNTAX_AND_ORIGINAL_SOURCE_INVERSE_ONLY",files=rows,request=pin(raw),elapsed_seconds=time.monotonic()-started,python=sys.version,executable=sys.executable,cgroup=cgroup,limits=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0)),source_model_executed=False,native_executed=False,source_recovery=source_recovery)
data=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();put(root/"MATERIALIZE_REPORT.json",data)
signal.alarm(0);print(json.dumps(dict(status=report["status"],report=pin(data)),sort_keys=True),flush=True)
