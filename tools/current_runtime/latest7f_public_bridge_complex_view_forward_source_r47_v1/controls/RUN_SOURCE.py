"""Run one fresh original64 source gate under the unchanged observed operator."""
import hashlib,json,os,sys,time,traceback,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 def need(v,m):
  if not v:raise ValueError(m)
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated interpreter")
 here=Path(__file__).absolute().parent;cfg=json.loads((here/"RUN_SOURCE_INPUTS.json").read_bytes())
 manifest=json.loads((here/"CONTROL_MANIFEST.json").read_bytes())
 for n,e in manifest["files"].items():need(pin((here/n).read_bytes())==e,"whole control "+n)
 out=Path(cfg["actual_output"]);need(not out.exists(),"new actual output");out.mkdir(parents=True)
 def put(n,obj):
  raw=obj if isinstance(obj,bytes)else enc(obj);p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==raw,"whole output readback");return dict(path=str(p),**pin(raw))
 def capacity():
  s=os.statvfs(out);return dict(available_bytes=s.f_bavail*s.f_frsize,available_inodes=s.f_favail)
 R=dict(schema="r47.latest7f-public-bridge-complex-view-forward.actual.v1",status="STARTING",started_time_ns=time.time_ns(),initial_capacity=capacity(),
  compiler_executed=False,native_executed=False,Torch_executed=False,original100_cases_executed=0)
 try:
  S=types.ModuleType("_frozen_source_operator");S.__file__=str(here/"ORIGINAL_SOURCE_SUPERVISOR.py");sys.modules[S.__name__]=S
  exec(compile((here/"ORIGINAL_SOURCE_SUPERVISOR.py").read_bytes(),S.__file__,"exec"),S.__dict__)
  env=dict(os.environ);env.update(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8",PYTHONHASHSEED="0",XDG_RUNTIME_DIR="/run/user/"+str(os.getuid()),DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/"+str(os.getuid())+"/bus")
  need(Path(env["XDG_RUNTIME_DIR"]+"/bus").exists(),"existing authorized user bus")
  stage=cfg["stage"];R["stage"]=stage
  receipt,actual=S.run_bounded(stage,here,out,here,env,dict(repository_inputs={"SOURCE.py":manifest["files"]["SOURCE.py"]}))
  R["actual_receipt"]=receipt
  need(actual["observation_check"]is True and actual["exit_code"]==0 and actual["output_complete"]and not actual["supervisor_timeout"]and actual["error"]is None,"source gate complete actual0")
  path=Path(cfg["proposal_output"])/"REPORT.json";report=json.loads(S.read(path))
  need(report["status"]=="PASS_LATEST7F_PUBLIC_BRIDGE_COMPLEX_VIEW_AND_FORWARD_SOURCE_ONLY","exact original source terminal")
  for key in("all64_original14_passed","all_functions_and64_native_ssa_passed","all_declarations_unique","complete82_forward_inverse","complete28_forward_inverse","all28_clients_unchanged","complete_models_passed","all_inputs_unchanged"):need(report[key]is True,"original source gate "+key)
  owner=json.loads((here/"OWNER_QUERY_SPEC.json").read_bytes());adjoint=json.loads((here/"ADJOINT_SPEC.json").read_bytes());plan=json.loads((here/"RELOCATION_PLAN.json").read_bytes())
  bridge=json.loads((here/"BRIDGE_PATCH_SPEC.json").read_bytes());live=json.loads((here/"OWNER_FILL_SPEC.json").read_bytes());wrappers=json.loads((here/"WRAPPER_SPEC.json").read_bytes())
  names=set(owner["functions"])|set(adjoint["functions"])|{live["functions"][0]["name"],bridge["functions"][0]["name"]}|{r["name"]for r in wrappers["pairs"]}
  need(report["original_native_ssa_limit"]==2047 and report["unchanged_function_count"]==4441 and len(names)==15 and set(report["changed_functions"])==names,"fifteen exact bodies and original SSA bound")
  moves={row["name"]for row in plan["relocation"]}|{bridge["relocations"][0]["name"]}
  need(set(report["new_functions"])==set(owner["new_helpers"])and len(owner["new_helpers"])==3 and set(report["relocated_functions"])==moves and len(moves)==10,"three exact new helpers and ten whole-body relocations")
  need(report["existing93_identified_without_reapplication"]is True and len(report["permitted_component_orders"])==6,"explicit dependency order and retained93 identity")
  for key in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred"):need(report[key]is False,"source-only boundary "+key)
  need(report["original100_execution_not_performed"]is True and report["original100_native_qualification"]is None and report["lowrank_complex_dispatch_present_in_fixed_parent"]is True and report["public60018_bridge_applied"]is True and report["all_new_native_scores"]is None,"no original-case score transfer")
  ix=report["source_index"];need(pin(S.read(ix["path"]))=={k:ix[k]for k in("bytes","sha256")},"whole source index")
  index=json.loads(S.read(ix["path"]));need(index["schema"]=="r47.latest7f-public-bridge-complex-view-forward.static-source-index.v1"and index["unit_count"]==64 and len(index["limits"])==14,"explicit source endpoint")
  for group,count in(("source82",82),("client14",14),("canonical_client14",14)):
   need(len(index[group])==count,"complete110 population")
   for row in index[group].values():need(pin(S.read(row["path"]))=={k:row[k]for k in("bytes","sha256")},"complete output bytes")
  R.update(status="PASS_ACTUAL_LATEST7F_PUBLIC_BRIDGE_COMPLEX_VIEW_FORWARD_SOURCE_ONLY",report=S.entry(path),source_index=ix,candidate_handoff=S.entry(Path(cfg["proposal_output"])/"HANDOFF.json"))
 except BaseException as e:R.update(status="FAIL_ACTUAL_LATEST7F_PUBLIC_BRIDGE_COMPLEX_VIEW_FORWARD_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();R["final_capacity"]=capacity();rp=put("FINAL_REPORT.json",R)
  entries={p.relative_to(out).as_posix():dict(path=str(p),**pin(p.read_bytes()))for p in sorted(out.rglob("*"))if p.is_file()}
  ip=put("ALL_ARTIFACTS.json",dict(files=entries,count=len(entries),bytes=sum(r["bytes"]for r in entries.values())))
  hp=put("HANDOFF.json",dict(status=R["status"],report=rp,artifacts=ip,actual_receipt=R.get("actual_receipt"),source_index=R.get("source_index"),actual_cold=None,actual_native=None))
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ACTUAL_LATEST7F_PUBLIC_BRIDGE_COMPLEX_VIEW_FORWARD_SOURCE_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
