"""Run one new native client component under the unchanged 180s/2GiB source-stage supervisor.
The supervisor is reused only for cgroup accounting and cleanup. This job executes
native children and makes no SOURCE admission or original-suite claim.
"""
import hashlib,json,os,sys,time,traceback,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 def need(v,m):
  if not v:raise ValueError(m)
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"Python -I -S -B")
 C=Path(__file__).absolute().parent;manifest=json.loads((C/"CONTROL_MANIFEST.v2.json").read_bytes())
 for n,e in manifest["files"].items():need(pin((C/n).read_bytes())==e,"whole frozen control "+n)
 q=json.loads((C/"REQUEST.v2.json").read_bytes());out=C.parent/"operator-v2";out.mkdir(parents=True,exist_ok=False)
 def put(name,obj):
  raw=obj if isinstance(obj,bytes)else enc(obj);p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==raw,"complete output");return dict(path=str(p),**pin(raw))
 R=dict(schema="r47.owned-node-reuse-sync.native-component.actual.v1",status="STARTING",full_SOURCE_admission=False,original344_qualification=False,original3043_qualification=False,full_PyTorch_qualification=False)
 try:
  S=types.ModuleType("_fixed_component_supervisor");S.__file__=str(C/"ORIGINAL_SOURCE_SUPERVISOR.py");sys.modules[S.__name__]=S
  exec(compile((C/"ORIGINAL_SOURCE_SUPERVISOR.py").read_bytes(),S.__file__,"exec"),S.__dict__)
  env=dict(os.environ);env.update(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8",PYTHONHASHSEED="0",XDG_RUNTIME_DIR="/run/user/"+str(os.getuid()),DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/"+str(os.getuid())+"/bus")
  need(Path(env["XDG_RUNTIME_DIR"]+"/bus").exists(),"existing same-user service manager")
  stage=dict(name="owned-node-sync-native16-v2",unit="heptatorch-r47-c188-owned-node-sync-native16-v2-followupv2.service",script="NATIVE_COMPONENT.v2.py",timeout_seconds=180,memory_max_bytes=2147483648,
   command=["/usr/bin/python3","-I","-S","-B",str(C/"NATIVE_COMPONENT.v2.py"),str(C/"REQUEST.v2.json")])
  receipt,actual=S.run_bounded(stage,C,out,C,env,dict(repository_inputs={"NATIVE_COMPONENT.v2.py":q["worker"]}))
  R.update(actual_receipt=receipt,stage=stage)
  need(actual["observation_check"]is True and actual["exit_code"]==0 and actual["output_complete"]and not actual["supervisor_timeout"]and actual["error"]is None,"actual component clean exit0 inside fixed limits")
  hp=Path(q["output"])/"HANDOFF.json";handoff=json.loads(S.read(hp));report=json.loads(S.read(handoff["report"]["path"],handoff["report"]))
  need(report["status"]=="PASS_ALL16_REAL_NATIVE_CAPTURES_16_COMPLETE_REPLAYS_AND8_CLIENT_PAIRS","complete real native component")
  need(len(report["captures"])==16 and len(report["comparisons"])==8 and report["native_child_count"]==32 and report["all_inputs_unchanged"]is True,"complete fixed component population")
  for key in("full_SOURCE_admission","original344_qualification","original3043_qualification","full_PyTorch_qualification"):need(report[key]is False,"explicit component qualification boundary")
  S.read(handoff["proof"]["transport"]["path"],handoff["proof"]["transport"])
  R.update(status="PASS_ACTUAL_NATIVE_NODE_SYNC_COMPONENT",handoff=S.entry(hp),report=handoff["report"],proof=handoff["proof"])
 except BaseException as e:R.update(status="FAIL_ACTUAL_NATIVE_NODE_SYNC_COMPONENT",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  rp=put("FINAL_REPORT.json",R);files={p.relative_to(out).as_posix():dict(path=str(p),**pin(p.read_bytes()))for p in sorted(out.rglob("*"))if p.is_file()}
  ap=put("ALL_ARTIFACTS.json",dict(files=files,count=len(files)));hp=put("HANDOFF.json",dict(status=R["status"],report=rp,artifacts=ap,actual_receipt=R.get("actual_receipt")))
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ACTUAL_NATIVE_NODE_SYNC_COMPONENT"else 1
if __name__=="__main__":raise SystemExit(main())
