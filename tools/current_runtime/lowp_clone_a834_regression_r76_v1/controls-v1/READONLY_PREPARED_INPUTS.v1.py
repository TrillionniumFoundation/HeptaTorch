#!/usr/bin/env python3
"""Read-only full clone44 input admission and exact controller inverse; no candidate execution."""
import ast,hashlib,importlib.util,json,os,resource,signal,stat,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
if os.getpriority(os.PRIO_PROCESS,0)<19:os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def phys(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
seen={}
def read(path,w=None,physical=None):
 p=Path(path);need(p.is_absolute() and not any(x.is_symlink() for x in (p,*p.parents)),"ordinary absolute input")
 with p.open("rb") as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"unique ordinary input")
  b=f.read();z=os.fstat(f.fileno())
 need(phys(s)==phys(z)==phys(p.lstat()) and len(b)==s.st_size,"complete unchanged file EOF")
 h=pin(b)
 if w:need(all(h[k]==w[k] for k in ("bytes","sha256")),"whole input identity")
 if physical is not None:need([s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns]==physical,"exact native-binding physical identity")
 row={"path":str(p),"content":h,"physical_decimal_strings":[str(x) for x in phys(s)]}
 if str(p) in seen:need(seen[str(p)]==row,"same duplicate input")
 seen[str(p)]=row
 return b
def load_module(name,path):
 sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
started=time.monotonic();cpu=time.process_time()
qp,sha,ip,pp,op=map(str,sys.argv[1:])
qb=read(qp);need(hashlib.sha256(qb).hexdigest()==sha,"exact new request");q=json.loads(qb)
ib=read(ip);iv=json.loads(ib);old_worker=iv["parent"]["complete_text"];new_worker=iv["candidate"]["complete_text"]
need(pin(old_worker.encode())=={k:iv["parent"][k] for k in ("bytes","sha256","git_blob_sha")} and pin(new_worker.encode())==q["worker"]["content"],"complete worker originals")
t=old_worker
for e in iv["edits"]:
 at=e["offset"];need(t[at:at+len(e["before"])]==e["before"],"forward exact identity edit");t=t[:at]+e["after"]+t[at+len(e["before"]):]
need(t==new_worker,"whole forward worker")
for e in reversed(iv["edits"]):
 at=e["offset"];need(t[at:at+len(e["after"])]==e["after"],"inverse exact identity edit");t=t[:at]+e["before"]+t[at+len(e["after"]):]
need(t==old_worker,"whole inverse worker")
def bodies(s):return {n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
ow,nw=bodies(old_worker),bodies(new_worker)
need(ow.keys()==nw.keys() and all(ow[k]==nw[k] for k in ow if k!="main"),"all six complete numerical observation and wire functions unchanged")
pb=read(pp,{"bytes":7537,"sha256":"9d3427eaae49a467b53d28ff5efd68e8bee0195b6010bddea975d7c827115c9e"});parent=json.loads(pb)
for k in ("automatic_retry","cohort","cohort_name","kind","limits","schema","reference","expected_worker_status"):need(q[k]==parent[k],"fixed original scope "+k)
need(q["cohort"]=={"cases":44,"stages":132} and q["plan"]["content"]==parent["plan"]["content"],"whole original44 plan")
for i in (1,2,3,4,5,7,8):need(q["control_inputs"][i]["content"]==parent["control_inputs"][i]["content"],"original fixed control content")
for row in q["control_inputs"]:read(row["path"],row["content"])
need(read(q["worker"]["path"],q["worker"]["content"])==new_worker.encode(),"actual worker equals inverse")
plan=json.loads(read(q["plan"]["path"],q["plan"]["content"]));ref=json.loads(read(q["reference"]["path"],q["reference"]["content"]))
need(len(plan["cases"])==len(ref["cases"])==44 and ref["status"]=="PASS_COMPLETE_FIXED_TORCH_CLONE_COHORT" and ref["completed_stages"]==132,"complete original reference")
need(all(x==y["spec"] and len(y["stages"])==3 for x,y in zip(plan["cases"],ref["cases"])),"all44 original case specs and132 stages")
br=json.loads(read(q["image_binding"]["path"],q["image_binding"]["content"]));machine=json.loads(read(q["machine"]["path"],q["machine"]["content"]))
image={"bytes":16560128,"sha256":"520c2cffb9c7c1872567754536fa6ce07e7e6a22375da36f523fbd71bc8a516b"}
source={"bytes":16566376,"sha256":"a8345543ca97ba779bb4bd0491c7f556b665f2f2691d749af9f45e06b3a70217"}
need(br["schema"]=="heptatorch.exacta8345543.native65-image-binding.v1" and br["status"]=="PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING","actual native binding")
for key,w in (("image",image),("runtime",source)):need(all(br[key]["content"][k]==w[k] for k in w),"source/image identity")
need(br["source_counts"]=={"functions":4756,"blocks":46102,"instructions":219530,"units_planned":64} and br["source_units"]==64 and br["completed_native_processes"]==65 and br["objects_reused"] is False and br["native_application_execution_inherited"] is False,"original complete fresh65")
need(len(br["checked_inputs"])==316 and len(br["whole64_objects"])==64,"original complete input populations")
for row in br["checked_inputs"]:read(row["path"],row["content"],row["physical"])
read(br["image"]["path"],image)
need(machine["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY" and machine["native"]["sha256"]==image["sha256"] and machine["imported_call_occurrences"]==28348 and machine["all64_machine_frames_decoded"] is True,"complete same-image MACHINE64")
cm=json.loads(read(q["client_manifest"]["path"],q["client_manifest"]["content"]));need(cm["schema"]=="heptatorch.client16.tracked-mean-and-lowp-clone.r74.v1","candidate client schema")
root=Path(q["client"]);need(len(cm["files"])==16 and set(cm["files"])=={p.relative_to(root).as_posix() for p in (root/"heptatorch").rglob("*.py")},"all and only client16")
for name,w in cm["files"].items():read(root/name,w)
need(cm["files"]["heptatorch/_tensor.py"]=={"bytes":206988,"sha256":"f766f5513e0f181a0b2d72e52fdba3867bfccafeb679a4e9fc729deb9995313e","git_blob_sha":"4efb5cc48f6b774c3fc6d50dde153418c5e4aaa9"},"frozen exact explicit clone methods")
before=list(seen.values())
for row in before:read(row["path"],row["content"])
need(len(seen)==len(before),"complete inputs unchanged after")
r={"schema":"heptatorch.clone44-a834-complete-readonly-preflight.v1","status":"PASS_COMPLETE_BOUND_INPUTS_AND_ORIGINAL_COMPARISON_BODY","request":pin(qb),"worker":pin(new_worker.encode()),"worker_inverse":pin(ib),"original_request":pin(pb),"complete_nonmain_functions":list(k for k in ow if k!="main"),"all_input_bindings":before,"all_complete_inputs_after_equal":True,"input_files":len(before),"original_cases":44,"original_reference_stages":132,"native_or_Torch_or_HIA_executed":False,"preparation_limits":{"CPU":10,"wall":15,"outer":20,"AS":268435456,"nice":19},"unchanged_application_limits":q["limits"],"cpu_seconds_before_final_output":time.process_time()-cpu,"wall_seconds_before_final_output":time.monotonic()-started}
out=(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with Path(op).open("xb") as f:need(f.write(out)==len(out),"whole new report");f.flush();os.fsync(f.fileno())
need(Path(op).read_bytes()==out,"report readback")
print(json.dumps({"status":r["status"],"report":pin(out),"input_files":len(before),"cpu_seconds":r["cpu_seconds_before_final_output"],"wall_seconds":r["wall_seconds_before_final_output"]},sort_keys=True),flush=True)
