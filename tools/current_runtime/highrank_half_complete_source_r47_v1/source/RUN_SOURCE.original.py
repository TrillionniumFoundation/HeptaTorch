"""Run one new source-only candidate under the existing observed operator cgroup contract."""
import hashlib,json,os,sys,time,traceback,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 need=lambda v,m:None if v else (_ for _ in()).throw(AssertionError(m))
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated interpreter")
 here=Path(__file__).absolute().parent
 cfg=json.loads((here/"INPUTS.json").read_bytes());manifest=json.loads((here/"CONTROL_MANIFEST.json").read_bytes())
 for n,e in manifest["files"].items():need(pin((here/n).read_bytes())==e,"complete control "+n)
 out=Path(cfg["actual_output"]);need(not out.exists(),"new actual output");out.mkdir(parents=True)
 def put(n,b):
  if not isinstance(b,bytes):b=enc(b)
  p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==b,"whole output");return dict(path=str(p),**pin(b))
 R=dict(schema="r47.high196-complete-source.actual.v1",status="STARTING",compiler_executed=False,native_executed=False,old_native_qualification_transferred=False,started_time_ns=time.time_ns())
 try:
  S=types.ModuleType("_exact_operator_source_supervisor");S.__file__=str(here/"ORIGINAL_SOURCE_SUPERVISOR.py");sys.modules[S.__name__]=S
  exec(compile((here/"ORIGINAL_SOURCE_SUPERVISOR.py").read_bytes(),S.__file__,"exec"),S.__dict__)
  env=dict(os.environ);env.update(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8",PYTHONHASHSEED="0",XDG_RUNTIME_DIR="/run/user/"+str(os.getuid()),DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/"+str(os.getuid())+"/bus")
  need(Path(env["XDG_RUNTIME_DIR"]+"/bus").exists(),"existing authorized user bus")
  stage=cfg["stage"];R["stage"]=stage
  rp,actual=S.run_bounded(stage,here,out,here,env,dict(repository_inputs={"APPLY_SOURCE.py":manifest["files"]["APPLY_SOURCE.py"]}))
  R["actual_receipt"]=rp
  need(actual["observation_check"]is True and actual["exit_code"]==0 and actual["output_complete"]and not actual["supervisor_timeout"]and actual["error"]is None,"source stage actual full0")
  report_path=Path(cfg["proposal_output"])/"REPORT.json";report=json.loads(S.read(report_path))
  need(report["status"]=="PASS_HIGH196_COMPLETE_SOURCE_ONLY" and report["all64_original14_passed"] and report["complete82_forward_inverse"]and report["complete28_forward_inverse"]and report["all28_clients_unchanged"]is False and report["other24_clients_unchanged"]and set(report["changed_clients"])==set(cfg["changed_clients"]),"complete original source gate")
  need(report["compiler_executed"]is False and report["native_executed"]is False and report["old_native_qualification_transferred"]is False,"strict source-only boundary")
  need(report["all_declarations_unique"]is True and report["unchanged_original_function_count"]==4420 and set(report["changed_functions"])==set(cfg["changed_functions"]) and set(report["new_functions"])==set(cfg["new_functions"]),"all complete fixed function changes and inverses")
  need(report["all_functions_and64_native_ssa_passed"]is True and report["original_native_ssa_limit"]==2047 and report["native_ssa_counts"]["candidate_functions"]==4456 and report["native_ssa_counts"]["candidate_unit_instances"]==4484,"all original native SSA declarations and unchanged limit")
  need(report["bounded_layout_model_controls"]==1755 and report["bounded_outer_model_controls"]==6613 and report["original196_case_count"]==196 and report["original196_backward_count"]==588,"all original inner and complete196 model populations")
  index_path=Path(cfg["proposal_output"])/"STATIC_SOURCE_INDEX.json";index=json.loads(S.read(index_path))
  need(index["schema"]=="r47.high196-complete-source.v1"and index["unit_count"]==64 and index["limits"]==cfg["limits"],"original64/14 endpoint")
  for group,count in(("source82",82),("client14",14),("canonical_client14",14)):
   need(len(index[group])==count,"complete output population")
   for n,e in index[group].items():need(pin(S.read(e["path"]))=={k:e[k]for k in("bytes","sha256")},"whole candidate file")
  R.update(status="PASS_ACTUAL_HIGH196_COMPLETE_SOURCE_ONLY",report=S.entry(report_path),index=S.entry(index_path),candidate_handoff=S.entry(Path(cfg["proposal_output"])/"HANDOFF.json"))
 except BaseException as e:R.update(status="FAIL_ACTUAL_HIGH196_COMPLETE_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=put("FINAL_REPORT.json",R)
  members={p.relative_to(out).as_posix():dict(path=str(p),**pin(p.read_bytes()))for p in sorted(out.rglob("*"))if p.is_file()}
  inv=put("ALL_ARTIFACTS.json",dict(files=members,count=len(members),bytes=sum(e["bytes"]for e in members.values())))
  hp=put("HANDOFF.json",dict(status=R["status"],report=rp,artifacts=inv,index=R.get("index"),actual_receipt=R.get("actual_receipt"),actual_cold=None,actual_native=None,full_SOURCE_admission=None))
  print("R47_HIGH196_COMPLETE_SOURCE_FINAL="+json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ACTUAL_HIGH196_COMPLETE_SOURCE_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
