#!/usr/bin/env python3
import hashlib,json,os,resource,subprocess,sys,time
from pathlib import Path
W=Path("/tmp/HeptaTorch-unified3124-3125-source-v1")
R=W/"repository"
P=Path("/tmp/HeptaTorch-current-saved3125-transport-v1/sources/3112.hepta")
O=W/"joined3131-v1"
C=W/"joined3131-v1-control"
C.mkdir(exist_ok=False)
def snapshot():
 lock=R/"tools/current_runtime/unified3131_saved_sgd_v1/inputs-lock.json"
 spec=json.loads(lock.read_bytes())["files"]
 out={}
 for p in [Path("/tmp/HeptaTorch-current-saved3125-transport-v1/sources")/(n+".hepta") for n in ("3112","3118","3125","3061","2812")]+[lock]+[R/r for r in sorted(spec)]:
  a=p.lstat();b=p.read_bytes();z=p.lstat()
  assert not p.is_symlink() and a.st_nlink==1
  assert (a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mode,z.st_mtime_ns,z.st_ctime_ns)
  v={"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"mode":a.st_mode&4095}
  if str(p).startswith(str(R)+"/") and p!=lock:assert {k:v[k] for k in ("bytes","sha256")}==spec[str(p.relative_to(R))]
  out[str(p)]=v
 return out
argv=[sys.executable,"-I","-S","-B",str(R/"tools/current_runtime/unified3131_saved_sgd_v1/compose.py"),"--parent","/tmp/HeptaTorch-current-saved3125-transport-v1/sources/3125.hepta","--chain-parent","/tmp/HeptaTorch-current-saved3125-transport-v1/sources/3118.hepta","--saved-donor","/tmp/HeptaTorch-current-saved3125-transport-v1/sources/3061.hepta","--seed-parent","/tmp/HeptaTorch-current-saved3125-transport-v1/sources/2812.hepta","--base3112",str(P),"--output",str(O)]
plan={"schema":"heptatorch.joined3131.complete-source-replay.plan.v1","argv":argv,"cwd":str(R),"source_only":True,"native_executed":False,"Torch_executed":False,"address_space_bytes":1073741824,"cpu_seconds":180,"wall_seconds":240}
(C/"plan.json").write_text(json.dumps(plan,sort_keys=True,indent=2)+"\n")
before=snapshot();(C/"inputs-before.json").write_text(json.dumps(before,sort_keys=True,indent=2)+"\n")
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));resource.setrlimit(resource.RLIMIT_CPU,(180,180));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
t=time.monotonic()
with (C/"stdout").open("xb") as out,(C/"stderr").open("xb") as err:
 proc=subprocess.Popen(argv,cwd=R,stdin=subprocess.DEVNULL,stdout=out,stderr=err,preexec_fn=limits,env={"PATH":os.environ["PATH"],"LANG":"C.UTF-8","LC_ALL":"C.UTF-8"})
 try:code=proc.wait(timeout=240)
 except subprocess.TimeoutExpired:proc.kill();code=proc.wait()
after=snapshot();(C/"inputs-after.json").write_text(json.dumps(after,sort_keys=True,indent=2)+"\n")
rep={"schema":"heptatorch.joined3131.complete-source-replay.actual.v1","exit_code":code,"duration_seconds":time.monotonic()-t,"all_inputs_unchanged":before==after,"complete_fixed_inputs":len(before),"stdout":{"bytes":(C/"stdout").stat().st_size,"sha256":hashlib.sha256((C/"stdout").read_bytes()).hexdigest()},"stderr":{"bytes":(C/"stderr").stat().st_size,"sha256":hashlib.sha256((C/"stderr").read_bytes()).hexdigest()},"native_executed":False,"Torch_executed":False}
(C/"report.json").write_text(json.dumps(rep,sort_keys=True,indent=2)+"\n")
print(json.dumps(rep,sort_keys=True))
if code!=0:print((C/"stderr").read_text())
assert code==0 and before==after
print((C/"stdout").read_text(),end="")
