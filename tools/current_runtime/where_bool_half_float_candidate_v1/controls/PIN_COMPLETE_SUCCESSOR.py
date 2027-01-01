#!/usr/bin/env python3
"""Bind the exact one-function successor to both fixed complete parent runtimes; no model execution."""
import hashlib,json,os,re,resource,signal,stat,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(536870912,)*2);signal.alarm(60)
start=time.monotonic();cpu=time.process_time();root=Path("/tmp/heptatorch-where-bool-half-float-v1");out=root/"seed";out.mkdir()
PINS={"before_original":{"bytes":3834,"sha256":"e0e4145ea0216855565f1d215f8df2325cbb16c350739c5e5c9da104fc4216b3","git_blob_sha":"cac3eb38470d2a2ec2a73e4f4efa639575de29d0"},"before_predecessor":{"bytes":3968,"sha256":"46ceb057549c572e20d7ba4381ad9eb1e19a14d29d5ee4a4ef0286756e92253e","git_blob_sha":"21a5595e5bcf55435834153428330a4da77af5c4"},"after":{"bytes":4975,"sha256":"ab109d24881e438fe74dd0dd01b55fc02b48bc4d4272b4f547a956fc20d442c4","git_blob_sha":"5e7ffbcae9550d37da40ed3bc312819e55812a3b"}}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(o):return(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def fields(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,w):
 assert not any(q.is_symlink()for q in[p,*p.parents])
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert fields(a)==fields(z)and pin(b)==w
 return b,dict(path=str(p),body=pin(b),fields=fields(a),whole_EOF=True)
raw=sys.stdin.buffer.read(32769);assert len(raw)<=32768;I=json.loads(raw);assert set(I)==set(PINS)
bodies={}
for n,s in I.items():
 b=s.encode();assert dict(**pin(b),git_blob_sha=git(b))==PINS[n];bodies[n]=b;(out/(n+".hepta")).write_bytes(b)
original,oi=read(Path("/tmp/heptatorch-empty-gradient-remote-cp166-v1/parent-package/source82/tools/current_runtime/source/runtime.hepta"),dict(bytes=15674964,sha256="6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd"))
previous,pi=read(Path("/tmp/heptatorch-where-ai395-continuation-cp166-v1/full64-source/runtime.hepta"),dict(bytes=15675098,sha256="0151913fa733f93d2b6c40aaa20d94d6e96d6b8fb4e784ca71875151b04665c0"))
assert original.count(bodies["before_original"])==previous.count(bodies["before_predecessor"])==1
candidate=previous.replace(bodies["before_predecessor"],bodies["after"])
assert candidate==original.replace(bodies["before_original"],bodies["after"])
assert candidate.replace(bodies["after"],bodies["before_original"])==original and candidate.replace(bodies["after"],bodies["before_predecessor"])==previous
def defs(b):return{m[1]:m[0]for m in re.finditer(rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",b,re.M|re.S)}
od,pd,nd=defs(original),defs(previous),defs(candidate);assert len(od)==len(pd)==len(nd)==4483 and set(od)==set(pd)==set(nd)
assert[n for n in od if od[n]!=nd[n]]==[b"u1524_rankn_where_promoted_dtype"] and[n for n in pd if pd[n]!=nd[n]]==[b"u1524_rankn_where_promoted_dtype"]
for b,identity in[(original,oi),(previous,pi)]:
 b2,i2=read(Path(identity["path"]),identity["body"]);assert b2==b and i2==identity
report=dict(status="PASS_EXACT_TWO_PARENT_COMPLETE_RUNTIME_BINDING",source_inputs=[oi,pi],functions=4483,changed_function="u1524_rankn_where_promoted_dtype",function_inputs=PINS,candidate=pin(candidate),exact_two_full_forward_inverse=True,all_parent_physical_fields_unchanged=True,original_model_or_native_executed=False,exact_stdin=pin(raw),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
body=enc(report);(root/"SOURCE_PINS.json").write_bytes(body);signal.alarm(0);print(json.dumps(dict(status=report["status"],candidate=report["candidate"],report=pin(body))),flush=True)
