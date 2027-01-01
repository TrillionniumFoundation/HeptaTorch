#!/usr/bin/env python3
"""Whole-source binding only; no model, compiler or runtime execution."""
import hashlib,json,os,re,resource,signal,subprocess,time
from pathlib import Path
ROOT=Path("/tmp/heptatorch-where-composed7cd235-v1")
PARENT=Path("/tmp/heptatorch-empty-gradient-remote-cp166-v1/parent-package")
COMPOSED=Path("/tmp/heptatorch-empty-where-composed4483-v2/package")
PREVIOUS=Path("/tmp/heptatorch-where-bool-half-float-v1/full64-source/runtime.hepta")
TARGET="u1524_rankn_where_promoted_dtype"
EMPTY="te220_tensor"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def defs(b):
 out={}
 for m in re.finditer(rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",b,re.M|re.S):
  n=m[1].decode();assert n not in out;out[n]=m[0]
 assert len(out)==4483
 return out
def files(p):
 q=subprocess.run(["/usr/bin/rg","--files",str(p)],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10)
 assert q.stderr==b""
 return [Path(s) for s in q.stdout.decode().splitlines()]
def one_runtime(p):
 arr=[q for q in files(p) if q.name=="runtime.hepta"];assert len(arr)==1,arr;return arr[0]
started=time.monotonic();cpu=time.process_time()
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(45)
ROOT.mkdir(exist_ok=False);out=ROOT/"preparation";out.mkdir()
oldpath=one_runtime(PARENT);newpath=one_runtime(COMPOSED)
old,prior,new=oldpath.read_bytes(),PREVIOUS.read_bytes(),newpath.read_bytes()
assert pin(old)=={"bytes":15674964,"sha256":"6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd"}
assert pin(prior)=={"bytes":15676105,"sha256":"71017be66341a04c09e3bd58ac9f0c876792432b964eb1bb979990c504bf93bf"}
d0,dp,dn=map(defs,(old,prior,new));assert set(d0)==set(dp)==set(dn)
diff=[n for n in d0 if d0[n]!=dn[n]];pdiff=[n for n in dp if dp[n]!=dn[n]]
assert set(diff)=={TARGET,EMPTY} and pdiff==[EMPTY],(diff,pdiff)
assert dn[TARGET]==dp[TARGET]
forward=old;reverse=new;edits=[]
for name in diff:
 before,after=d0[name],dn[name]
 assert forward.count(before)==reverse.count(after)==1
 forward=forward.replace(before,after);reverse=reverse.replace(after,before)
 for label,body in [("before",before),("after",after)]:
  f=out/(name+"."+label+".hepta");f.write_bytes(body);assert f.read_bytes()==body
 edits.append({"function":name,"before":pin(before),"after":pin(after)})
assert forward==new and reverse==old
assert prior.count(dp[EMPTY])==new.count(dn[EMPTY])==1
assert prior.replace(dp[EMPTY],dn[EMPTY])==new and new.replace(dn[EMPTY],dp[EMPTY])==prior
inventory=[]
for p in files(COMPOSED):
 b=p.read_bytes();st=p.stat();inventory.append({"relative_path":str(p.relative_to(COMPOSED)),**pin(b),"device":st.st_dev,"inode":st.st_ino,"mtime_ns":st.st_mtime_ns,"ctime_ns":st.st_ctime_ns})
assert len(inventory)==113,len(inventory)
r={"schema":"heptatorch.where.composed.source.binding.v1","status":"PASS_COMPLETE_TWO_FUNCTION_INVERSE_AND_113_SOURCE_BINDING","program":pin(__import__("sys").stdin.buffer.read()) if False else None,
 "baseline_path":str(oldpath),"baseline":pin(old),"previous_where_path":str(PREVIOUS),"previous_where":pin(prior),"composed_path":str(newpath),"composed":pin(new),"functions":len(dn),
 "changed_from_baseline":diff,"changed_from_previous_where":pdiff,"edits":edits,"whole_forward_inverse":True,"unchanged_definitions":4481,
 "complete_package":inventory,"package_files":len(inventory),"package_bytes":sum(x["bytes"]for x in inventory),
 "model_executed":False,"native_executed":False,"source_or_native_qualification_granted":False,"cpu_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-started,
 "resource_enforcement_claimed":False}
raw=enc(r);(out/"SOURCE_BINDING.json").write_bytes(raw);assert(out/"SOURCE_BINDING.json").read_bytes()==raw
signal.alarm(0)
print(json.dumps({"status":r["status"],"report":pin(raw),"composed":r["composed"],"runtime_path":str(newpath),"functions":len(dn),"changed_from_baseline":diff,"edits":edits,"package_files":len(inventory),"cpu_seconds":r["cpu_seconds"],"wall_seconds":r["wall_seconds"]},sort_keys=True),flush=True)
