#!/usr/bin/env python3
"""Read three complete frozen source branches and report exact merge intersections."""
import hashlib,json,pathlib,re,resource,signal,time
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
start=time.monotonic();cpu=time.process_time()
B=pathlib.Path("/workspace/library-files/heptatorch-execution-cp175")
roots={"D7":B/"root-240d-recovery-v3/installed/package","a79":B/"precision/f32-sum-rankn-v1/complete113-v3/package","poly":B/"owner/optimizer-scheduler-v1/polynomial-lr-v1/dispatch-source-v2/result/package"}
expected={"D7":"240d4341","a79":"a79df63b3cced8f984d7b64284a66887917775521b783c0f1b6b2e82b547358a","poly":"8c1a9eb304e6becef5af178132709f4cf7d7850e3ffa0a7dfd57bb5df79a9920"}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def funcs(b):
 m=list(re.finditer(rb"^fn ([A-Za-z_0-9]+)\(",b,re.M));d={}
 for i,x in enumerate(m):
  name=x[1].decode();assert name not in d;d[name]=b[x.start():m[i+1].start() if i+1<len(m)else len(b)].strip()+b"\n"
 return d
data={};profiles={};fs={}
for name,p in roots.items():
 profile=json.loads((p/"PROFILE.json").read_bytes());profiles[name]=profile
 r=(p/"source82/tools/current_runtime/source/runtime.hepta").read_bytes();assert pin(r)["sha256"].startswith(expected[name])
 data[name]=r;fs[name]=funcs(r);assert len(fs[name])==profile["source_counts"]["functions"]
diffs={}
for name in("a79","poly"):
 assert set(fs["D7"])<=set(fs[name])
 diffs[name]={"changed":[k for k in fs["D7"] if fs["D7"][k]!=fs[name][k]],"added":[k for k in fs[name] if k not in fs["D7"]],"changed_units":[]}
 for path in profiles["D7"]["files"]:
  if "/units/" in path:
   old=(roots["D7"]/path).read_bytes();new=(roots[name]/path).read_bytes()
   if old!=new:diffs[name]["changed_units"].append({"path":path,"before":pin(old),"after":pin(new),"old_declarations":len(re.findall(rb"^fn ",old,re.M)),"new_declarations":len(re.findall(rb"^fn ",new,re.M))})
report={"schema":"heptatorch.a79-polynomial.merge-intersection.v1","status":"PASS_READONLY_COMPLETE_SOURCE_BRANCH_INTERSECTION","runtime":{k:pin(v)for k,v in data.items()},"differences_from_D7":diffs,"changed_function_intersection":sorted(set(diffs["a79"]["changed"])&set(diffs["poly"]["changed"])),"added_function_intersection":sorted(set(diffs["a79"]["added"])&set(diffs["poly"]["added"])),"unit_intersection":sorted(set(x["path"]for x in diffs["a79"]["changed_units"])&set(x["path"]for x in diffs["poly"]["changed_units"])),"all_public_headers_equal":all(fs["D7"][k].splitlines()[0]==fs[n][k].splitlines()[0] for n in("a79","poly")for k in fs["D7"]),"all14_caps_equal":profiles["D7"]["original14_limits"]==profiles["a79"]["original14_limits"]==profiles["poly"]["original14_limits"],"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"native_VM_Torch_executed":False}
print(json.dumps(report,indent=2,sort_keys=True),flush=True)
