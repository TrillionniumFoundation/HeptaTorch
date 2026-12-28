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
 R=dict(schema="r47.integral-leaf-diagnostics-graph.actual.v1",status="STARTING",started_time_ns=time.time_ns(),initial_capacity=capacity(),
  compiler_executed=False,native_executed=False,Torch_executed=False,historical_native_qualification_transferred=False)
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
  need(report["status"]=="PASS_INTEGRAL_LEAF_DIAGNOSTICS_AND_GRAPH_REQUEST_SOURCE_ONLY","exact repaired source terminal")
  for key in("all64_original14_passed","all_functions_and64_native_ssa_passed","all_declarations_unique","complete82_forward_inverse","complete28_forward_inverse","other26_client_files_unchanged","all_original_owner_and_adjoint_models_replayed","all4459_and4487_CFGs_reachable","owner_and_adjoint_results_identical_except_exact_source_identities","all4640_getter_states_and_three_mutations_replayed","all160_client_cases_and480_calls_per_role_replayed","all_original_client_model_outputs_identical","graph40_comparisons_and_four_mutations_passed","both_client_composition_orders_equal","all_inputs_unchanged"):
   need(report[key]is True,"complete original SOURCE predicate "+key)
  owner="tools/current_runtime/source/units/scan3920v1_28.hepta"
  need(report["original_native_ssa_limit"]==2047 and report["unchanged_function_count"]==4458 and report["changed_functions"]==["gradient_get_public"],"one exact getter and original SSA bound")
  need(report["changed_owners"]==[owner]and set(report["changed_files"])=={owner,"tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/manifest.json"},"one original owner and explicit runtime/manifest")
  need(report["counts_after"]=={"functions":4459,"blocks":44324,"instructions":211201,"external_calls":25193,"unit_count":64},"exact complete source counts")
  need(report["parent_SOURCE_pass_preserved"]is True and report["parent_cold_and_native_records_unchanged"]is True and report["new_combination_requires_fresh_cold_and_native"]is True,"distinct new source qualification")
  for key in("compiler_executed","native_executed","Torch_executed","old_native_qualification_transferred"):need(report[key]is False,"source-only boundary "+key)
  ix=report["source_index"];need(pin(S.read(ix["path"]))=={k:ix[k]for k in("bytes","sha256")},"whole source index")
  index=json.loads(S.read(ix["path"]));need(index["schema"]=="r47.integral-leaf-diagnostics-and-graph.static-source-index.v1"and index["unit_count"]==64 and len(index["limits"])==14,"explicit source endpoint")
  for group,count in(("source82",82),("client14",14),("canonical_client14",14)):
   need(len(index[group])==count,"complete110 population")
   for row in index[group].values():need(pin(S.read(row["path"]))=={k:row[k]for k in("bytes","sha256")},"complete output bytes")
  R.update(status="PASS_ACTUAL_INTEGRAL_LEAF_DIAGNOSTICS_GRAPH_SOURCE_ONLY",report=S.entry(path),source_index=ix,candidate_handoff=S.entry(Path(cfg["proposal_output"])/"HANDOFF.json"))
 except BaseException as e:R.update(status="FAIL_ACTUAL_INTEGRAL_LEAF_DIAGNOSTICS_GRAPH_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();R["final_capacity"]=capacity();rp=put("FINAL_REPORT.json",R)
  entries={p.relative_to(out).as_posix():dict(path=str(p),**pin(p.read_bytes()))for p in sorted(out.rglob("*"))if p.is_file()}
  ip=put("ALL_ARTIFACTS.json",dict(files=entries,count=len(entries),bytes=sum(r["bytes"]for r in entries.values())))
  hp=put("HANDOFF.json",dict(status=R["status"],report=rp,artifacts=ip,actual_receipt=R.get("actual_receipt"),source_index=R.get("source_index"),actual_cold=None,actual_native=None))
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ACTUAL_INTEGRAL_LEAF_DIAGNOSTICS_GRAPH_SOURCE_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
