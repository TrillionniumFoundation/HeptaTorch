"""Run the independent exact45 SOURCE under the unchanged original observed180s/2GiB operator."""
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
 R=dict(schema="r47.highcomplex196.owner45.actual-source.v1",status="STARTING",started_time_ns=time.time_ns(),initial_capacity=capacity(),
  compiler_executed=False,native_executed=False,Torch_executed=False,historical_native_qualification_transferred=False)
 try:
  S=types.ModuleType("_frozen_source_operator");S.__file__=str(here/"ORIGINAL_SOURCE_SUPERVISOR.py");sys.modules[S.__name__]=S
  exec(compile((here/"ORIGINAL_SOURCE_SUPERVISOR.py").read_bytes(),S.__file__,"exec"),S.__dict__)
  env=dict(os.environ);env.update(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8",PYTHONHASHSEED="0",XDG_RUNTIME_DIR="/run/user/"+str(os.getuid()),DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/"+str(os.getuid())+"/bus")
  need(Path(env["XDG_RUNTIME_DIR"]+"/bus").exists(),"existing authorized user bus")
  stage=cfg["stage"];R["stage"]=stage;package=Path(cfg["package"])
  need(pin(S.read(package/"CONTROL_MANIFEST.json"))==cfg["source_control_manifest"],"whole independent source control closure")
  need(pin(S.read(package/"SOURCE.py"))==cfg["source_program"],"whole exact45 source program")
  receipt,actual=S.run_bounded(stage,package,out,here,env,dict(repository_inputs={"SOURCE.py":cfg["source_program"]}))
  R["actual_receipt"]=receipt
  need(actual["observation_check"]is True and actual["exit_code"]==0 and actual["output_complete"]and not actual["supervisor_timeout"]and actual["error"]is None,"source gate complete actual0")
  path=Path(cfg["proposal_output"])/"REPORT.json";report=json.loads(S.read(path))
  need(report["status"]=="PASS_PHYSICAL_OWNER45_AND_FIVE_ORIGINAL_SEMANTIC_GROUPS","complete exact45 SOURCE terminal")
  for key in("all64_original14_passed","all4459_and4487_SSA2047_unique_and_CFG_reachable","all110_both_function_orders_equal","all110_complete_inverse_equal_parent","other26_client_files_unchanged","full_original_semantic_core_reexecuted","all_inputs_unchanged","other4414_complete_functions_unchanged","all_original_function_ABI_preserved","requires_new_original65_and_native"):
   need(report[key]is True,"complete original SOURCE predicate "+key)
  need(report["changed_old_functions"]==45 and report["new_functions"]==0 and report["pending_original_semantic_groups"]==[],"complete independent45 endpoint")
  need(report["counts"]["functions"]==4459 and report["counts"]["blocks"]==44337 and report["counts"]["instructions"]==211477 and report["counts"]["unit_count"]==64 and len(report["limits"])==14,"all exact physical counts and unchanged14 limits")
  need(set(report["changed_client_files"])=={"client14/heptatorch/_rankn.py","canonical_client14/heptatorch/_rankn.py"},"only two complete rank-N constructor methods")
  for key in("compiler_executed","linker_executed","native_executed","Torch_executed","prior_native_qualification_transferred","model196_reexecuted","model196_added_to_SOURCE_budget"):need(report[key]is False,"independent gate boundary "+key)
  need(report["source_gate_qualification"]==report["full_SOURCE_admission"]=="PASS_ORIGINAL64_14_AND_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS","all five semantic groups discharged here")
  core_entry=report["historical_semantic_core"];core=json.loads(S.read(core_entry["path"],core_entry))
  need(core["status"]=="PASS_ALL_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS"and core["all_original_populations_retained"]is True and core["all_verifier_callables_original"]is True,"complete unchanged original semantic predicates")
  binding=report["original196_model_bound_to_same_complete45"];bound=json.loads(S.read(binding["path"],binding))
  need(bound["status"]=="PASS_BOUND_EXISTING_COMPLETE_OWNER196_MODEL_SAME45"and bound["model_reexecuted_here"]is False and bound["separate_model_gate_not_added_to_SOURCE_budget"]is True,"prior196 only exactly rebound to same45")
  ix=report["source_index"];index=json.loads(S.read(ix["path"],ix))
  need(index["schema"]=="r47.highcomplex196.owner45.complete-source-index.v1"and index["status"]==report["status"]and index["unit_count"]==64 and index["limits"]==report["limits"],"explicit new exact physical endpoint")
  for group,count in(("source82",82),("client14",14),("canonical_client14",14)):
   need(len(index[group])==count,"complete110 population")
   for row in index[group].values():need(pin(S.read(row["path"]))=={k:row[k]for k in("bytes","sha256")},"complete actual110 output bytes")
  for name,row in report["proofs"].items():
   if "compressed"in row:S.read(row["compressed"]["path"],row["compressed"])
   else:S.read(row["path"],row)
  need(index["actual_cold"]is None and index["actual_native"]is None,"no unrelated compiler/native result inherited")
  R.update(status="PASS_ACTUAL_OWNER45_AND_FIVE_ORIGINAL_SEMANTIC_GROUPS_SOURCE_ONLY",report=S.entry(path),source_index=ix,candidate_handoff=S.entry(Path(cfg["proposal_output"])/"HANDOFF.json"))
 except BaseException as e:R.update(status="FAIL_ACTUAL_OWNER45_AND_FIVE_ORIGINAL_SEMANTIC_GROUPS_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();R["final_capacity"]=capacity();rp=put("FINAL_REPORT.json",R)
  entries={p.relative_to(out).as_posix():dict(path=str(p),**pin(p.read_bytes()))for p in sorted(out.rglob("*"))if p.is_file()}
  ip=put("ALL_ARTIFACTS.json",dict(files=entries,count=len(entries),bytes=sum(r["bytes"]for r in entries.values())))
  hp=put("HANDOFF.json",dict(status=R["status"],report=rp,artifacts=ip,actual_receipt=R.get("actual_receipt"),source_index=R.get("source_index"),actual_cold=None,actual_native=None))
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ACTUAL_OWNER45_AND_FIVE_ORIGINAL_SEMANTIC_GROUPS_SOURCE_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
