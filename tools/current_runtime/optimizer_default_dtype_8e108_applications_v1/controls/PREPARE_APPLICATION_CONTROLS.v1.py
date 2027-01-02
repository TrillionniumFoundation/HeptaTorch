#!/usr/bin/env python3
"""Freeze five finite-cohort controls; parse and compare source only."""
import argparse,ast,hashlib,json,os,resource,signal,time,traceback
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(s):return {k:str(getattr(s,k))for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_mode")}
def bound(p,want=None):
 p=Path(p);s=p.stat();b=p.read_bytes();t=p.stat();need(physical(s)==physical(t),"stable full read")
 got=pin(b)
 if want:need(all(got[k]==v for k,v in want.items()if k in got),"whole content "+str(p))
 return dict(path=str(p),content=got,physical=physical(t))
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create")
 need(p.read_bytes()==b,"complete readback")
def check(key,rel,old,new):
 need(old==rel["complete_before"]and new==rel["complete_after"]and pin(old.encode())==rel["before"]and pin(new.encode())==rel["after"],"whole endpoints")
 x=old
 for e in rel["edits"]:
  p=e["position"];need(x[p:p+len(e["before"])]==e["before"],"forward position");x=x[:p]+e["after"]+x[p+len(e["before"]):]
 need(x==new,"whole forward")
 for e in reversed(rel["edits"]):
  p=e["position"];need(x[p:p+len(e["after"])]==e["after"],"reverse position");x=x[:p]+e["before"]+x[p+len(e["after"]):]
 need(x==old,"whole reverse")
 names={"default":{"CLIENT_MANIFEST_PIN","PROFILE_PIN","RUNTIME_PIN","COUNTS","IMPORTED_CALLS"},"adagrad":{"CLIENT_MANIFEST_PIN","PROFILE_PIN","RUNTIME_PIN"}}
 allowed=names.get(key,{"SOURCE","PROFILE","COUNTS","IMPORTED_CALLS"})
 normalized=new
 if key=="default":
  normalized=normalized.replace("heptatorch.optimizer-default-dtype.8e10881b.native65-machine-image-binding.v1","heptatorch.optimizer-default-dtype.dd860ee8.native65-machine-image-binding.v1").replace("exact new 8e10881b default-dtype source","exact new dd860 default-dtype source")
 trees=[]
 for text in(old,normalized):
  tree=ast.parse(text);seen=set();rows=[]
  for node in tree.body:
   name=node.targets[0].id if isinstance(node,ast.Assign)and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)else None
   if name in allowed:seen.add(name)
   else:rows.append(node)
  need(seen==allowed,"complete fixed constants");tree.body=rows;trees.append(tree)
 need(ast.dump(trees[0],include_attributes=False)==ast.dump(trees[1],include_attributes=False),"whole AST identities only")
 fs=[]
 for text in(old,normalized):fs.append({n.name:ast.get_source_segment(text,n)for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)})
 need(fs[0]==fs[1],"every complete function unchanged after exact identity normalization")
 return dict(edits=len(rel["edits"]),complete_functions=list(fs[0]),whole_forward_inverse=True,whole_AST_identity_only=True)
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--bundle",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)))
 signal.signal(signal.SIGALRM,lambda *x:(_ for _ in()).throw(TimeoutError("original15")));signal.setitimer(signal.ITIMER_REAL,15)
 start=time.monotonic();cpu=time.process_time();a.output.mkdir(parents=True,exist_ok=False)
 report=dict(schema="heptatorch.8e10881b.five-cohort-control-materialization.v1",status="FAIL",native_executed=False,Torch_executed=False,source_VM_executed=False,final_image_machine_requests_pending=True,cohorts=[],outputs=[]);inputs={}
 try:
  raw=a.bundle.read_bytes();need((len(raw),hashlib.sha256(raw).hexdigest())==(585183,"2f0d07c40d98acbba46e1e97743109390ad49ec2aae9784a99d0edfb547fb966"),"whole bundle")
  b=json.loads(raw);inputs[str(a.bundle)]=bound(a.bundle);files={}
  for f in b["files"]:
   name=f["path"];need(not Path(name).is_absolute()and ".."not in Path(name).parts and name not in files,"unique member")
   data=b["contents"][f["content"]["git_blob_sha"]].encode();need(pin(data)==f["content"],"whole member");files[name]=data
   if name.endswith(".py"):ast.parse(data);compile(data,name,"exec")
  need(len(files)==36 and len(b["contents"])==27 and len(b["cohorts"])==5,"whole population")
  limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
  for c in b["cohorts"]:
   qraw=files[c["folder"]+"/ORIGINAL_REQUEST.json"];need(pin(qraw)==c["original_request"],"whole original request");q=json.loads(qraw);need(q["limits"]==limits,"original limits")
   for item in[c["original_worker"]]+q["control_inputs"]+[v["original"]for v in c["controls"]]:
    r=bound(item["path"],item["content"])
    if r["path"]in inputs:need(inputs[r["path"]]==r,"same original identity")
    inputs[r["path"]]=r
   old=Path(c["original_worker"]["path"]).read_text();new=files[c["new_worker"]["path"]].decode();rel=json.loads(files[c["identity_relation"]])
   checked=check(c["key"],rel,old,new);need(pin(new.encode())==c["new_worker"]["content"],"new worker")
   for v in c["controls"]:need(files[c["folder"]+"/prepared/"+v["name"]]==Path(v["original"]["path"]).read_bytes(),"whole original helper")
   report["cohorts"].append(dict(key=c["key"],worker=c["new_worker"],checks=checked))
  for name,data in files.items():
   p=a.output/name;put(p,data);report["outputs"].append(dict(path=str(p),content=pin(data)))
  for path,row in inputs.items():need(bound(path)==row,"full before/after identity")
  report.update(status="PASS_COMPLETE_FIVE_COHORT_CONTROLS_AST_AND_WHOLE_INVERSES",checked_inputs=list(inputs.values()),complete_files=36,unique_contents=27)
 except BaseException as ex:report["failure"]=dict(type=type(ex).__name__,message=str(ex),traceback=traceback.format_exc())
 finally:
  report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0))
  if report["CPU_seconds"]>10 or report["wall_seconds"]>15:report["status"]="FAIL_ORIGINAL_RESOURCE_BOUND"
  put(a.output/"PREPARE_CONTROLS_REPORT.json",enc(report));signal.setitimer(signal.ITIMER_REAL,0);print(json.dumps({k:report.get(k)for k in("status","CPU_seconds","wall_seconds","failure")}),flush=True)
 return 0 if report["status"]=="PASS_COMPLETE_FIVE_COHORT_CONTROLS_AST_AND_WHOLE_INVERSES"else 1
if __name__=="__main__":raise SystemExit(main())
