#!/usr/bin/env python3
"""Read-only complete inverse and AST check; never executes the native controller."""
import ast,hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.alarm(15)
if os.getpriority(os.PRIO_PROCESS,0)<19:os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def read(p):
 p=Path(p);need(not any(x.is_symlink() for x in (p,*p.parents)),"ordinary path")
 with p.open("rb") as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"unique regular file")
  b=f.read();z=os.fstat(f.fileno())
 fields=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_uid,x.st_gid,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(fields(a)==fields(z)==fields(p.stat()) and len(b)==a.st_size,"unchanged complete EOF")
 return b
start=time.monotonic();cpu=time.process_time()
control,inverse,output=map(Path,sys.argv[1:])
cb=read(control);ib=read(inverse);q=json.loads(ib)
b=q["parent"]["complete_text"];a=q["candidate"]["complete_text"]
need(cb==a.encode(),"actual controller complete candidate")
for role,text in (("parent",b),("candidate",a)):
 need(pin(text.encode())=={k:q[role][k] for k in ("bytes","sha256","git_blob_sha")},"whole "+role+" pin")
v=b
for e in q["edits"]:
 i=e["offset"];need(v[i:i+len(e["before"])]==e["before"],"forward exact edit");v=v[:i]+e["after"]+v[i+len(e["before"]):]
need(v==a,"complete forward text")
for e in reversed(q["edits"]):
 i=e["offset"];need(v[i:i+len(e["after"])]==e["after"],"inverse exact edit");v=v[:i]+e["before"]+v[i+len(e["after"]):]
need(v==b,"complete inverse text")
old,new=ast.parse(b),ast.parse(a)
def funcs(tree,text):return {x.name:ast.get_source_segment(text,x) for x in tree.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))}
of,nf=funcs(old,b),funcs(new,a)
need(of.keys()==nf.keys(),"all functions and order")
changed=[k for k in of if of[k]!=nf[k]]
need(changed==["inspect_inputs","audit_products","main"],"only identity-bearing original function text changes")
def assignments(tree):return {x.targets[0].id:ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and isinstance(x.targets[0],ast.Name) and isinstance(x.value,(ast.Dict,ast.Constant))}
oa,na=assignments(old),assignments(new)
need(oa["LIMITS"]==na["LIMITS"] and len(na["LIMITS"])==14,"original fourteen caps")
need(na["SOURCE"]=={"bytes":16560010,"sha256":"3714fba5baf62e1364aa3f96a20d4e151e06e2384958ec12075adcf52337f9e2"},"source identity")
need(na["EXPECTED_PROFILE"]=={"bytes":77650,"sha256":"94f065864dc86cb3de6100d409f2e723004e6e917d995fb1f801ac93b13d8bb7"},"profile identity")
for stale in ("2c2f451f","93a761aa","16508108","72998","45989","218539","4750"):need(stale not in a,"no stale identity")
need(read(control)==cb and read(inverse)==ib,"all input bytes unchanged")
r={"schema":"heptatorch.clone3714.native65-controller-readonly-prepare.v1","status":"PASS_COMPLETE_TEXT_INVERSE_AND_AST_ONLY","controller":pin(cb),"inverse":pin(ib),"parent":pin(b.encode()),"edits":len(q["edits"]),"functions":list(of),"unchanged_functions":[k for k in of if of[k]==nf[k]],"changed_identity_only_functions":changed,"original14_limits":na["LIMITS"],"cpu_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU":10,"worker_wall":15,"outer_wall":20,"AS":268435456,"nice":19},"native_controller_executed":False,"native_or_HIA_tools_executed":False}
out=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode()
with output.open("xb") as f:need(f.write(out)==len(out),"whole report");f.flush();os.fsync(f.fileno())
need(read(output)==out,"whole result readback")
print(json.dumps({"status":r["status"],"report":pin(out),"cpu_seconds":r["cpu_seconds"],"wall_seconds":r["wall_seconds"]},sort_keys=True),flush=True)
