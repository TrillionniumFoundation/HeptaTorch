"""One scoped180s/2GiB physical SOURCE with bound existing models; no historical full core replay."""
import hashlib,json,os,sys,time,traceback,types
from pathlib import Path
PENDING=("owner_complete","adjoint_complete","integer_getter_complete","client_diagnostics_complete","graph_lifecycle_complete")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated strict runner")
 here=Path(__file__).absolute().parent;manifest=json.loads((here/"CONTROL_MANIFEST.json").read_bytes())
 need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==set(manifest["files"])|{"CONTROL_MANIFEST.json"},"exact complete execution controls")
 for n,p in manifest["files"].items():need(pin((here/n).read_bytes())==p,"whole execution control "+n)
 q=json.loads((here/"RUN_SOURCE_INPUTS.json").read_bytes());out=Path(q["actual_output"])
 need(not out.exists(),"new actual structural output");out.mkdir(parents=True)
 def put(n,v):
  b=v if type(v)is bytes else enc(v);p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==b,"whole actual record");return dict(path=str(p),**pin(b))
 R=dict(schema="r47.getw32-fp8.actual-complete-source.v1",status="STARTING",started_ns=time.time_ns(),source_gate_executed=True,HIA_interpreter_executed=False,model_replayed=False,compiler_executed=False,native_executed=False,Torch_executed=False,prior_qualification_transferred=False)
 R.update(scope="PHYSICAL_SOURCE_WITH_BOUND_EXISTING_GETTER7_AND_FP8_MODELS",full_original_semantic_core_reexecuted=False,full_SOURCE_admission=None,pending_historical_semantic_groups=list(PENDING))
 try:
  raw=(here/"ORIGINAL_SOURCE_SUPERVISOR.py").read_bytes()
  need(pin(raw)==dict(bytes=18375,sha256="ec53d3ccd206f43dd18ad5963678df580b43479f7147e31a7b203f5ee6acdb31"),"original bounded operator")
  S=types.ModuleType("_original_fp8_structure_operator");S.__file__=str(here/"ORIGINAL_SOURCE_SUPERVISOR.py")
  exec(compile(raw,S.__file__,"exec"),S.__dict__)
  env=dict(os.environ);env.update(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8",PYTHONHASHSEED="0",XDG_RUNTIME_DIR="/run/user/"+str(os.getuid()),DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/"+str(os.getuid())+"/bus")
  need(Path(env["XDG_RUNTIME_DIR"]+"/bus").exists(),"existing authorized user bus")
  receipt,actual=S.run_bounded(q["stage"],here,out,here,env,dict(repository_inputs={"SOURCE.py":manifest["files"]["SOURCE.py"]}))
  R["actual_receipt"]=receipt
  need(actual["exit_code"]==0 and actual["output_complete"]and actual["observation_check"]is True and not actual["supervisor_timeout"]and actual["error"]is None,"complete observed structural exit0")
  p=Path(q["proposal_output"])/"REPORT.json";r=json.loads(S.read(p))
  need(r["status"]=="PASS_COMPLETE_PHYSICAL_SOURCE_WITH_BOUND_MODELS"and r["source_gate_executed"]is True,"complete physical SOURCE report")
  for key in("HIA_interpreter_executed","model_replayed","compiler_executed","linker_executed","native_executed","Torch_executed","prior_qualification_transferred"):need(r[key]is False,"no later qualification "+key)
  need(r["source_gate_qualification"]=="PASS_ORIGINAL64_14_WITH_BOUND_EXISTING_MODELS"and r["model_records_reverified"]is True,"SOURCE plus complete original model binding")
  for key in("cold_qualification","native_qualification","full_SOURCE_admission"):need(r[key]is None,"qualification pending "+key)
  need(r["scope"]==R["scope"]and r["full_original_semantic_core_reexecuted"]is False and r["pending_historical_semantic_groups"]==list(PENDING),"all historical semantic obligations remain explicit")
  obligation_raw=S.read(r["semantic_obligations"]["path"],r["semantic_obligations"]);obligation=json.loads(obligation_raw)
  need(obligation_raw==(here/"SEMANTIC_OBLIGATIONS.json").read_bytes(),"complete fixed scope declaration")
  relation=json.loads(S.read(r["semantic_obligation_relations"]["path"],r["semantic_obligation_relations"]))
  need(relation["obligations"]==pin(obligation_raw)and relation["full_original_semantic_core_reexecuted"]is False and relation["full_SOURCE_admission"]is None and relation["pending_historical_semantic_groups"]==list(PENDING),"complete fixed scope relation")
  model_binding=json.loads(S.read(r["model_qualification"]["path"],r["model_qualification"]))
  need(model_binding["status"]=="PASS_EXISTING_MODELS_BOUND_TO_IDENTICAL_PHYSICAL110"and model_binding["original_models_replayed"]is False,"exact newly bound existing model result")
  for key in("other4420_original_functions_unchanged","all_original_ABI_preserved","other26_client_files_unchanged","all110_both_orders_equal","all110_both_inverses_equal_parent","all64_original14_structural_checks","all_SSA2047_and_declarations_unique","all_CFGs_reachable","exact32_original_P8_table_unchanged","all4428_ordinary_model_functions_and_calls_unchanged","all_inputs_unchanged"):need(r[key]is True,"full structural predicate "+key)
  need((r["changed_old_functions"],r["new_functions"],r["changed_source_files"],r["changed_client_files"],r["projection_negative_controls"])==(39,1,37,2,4),"complete exact structural populations")
  ix=r["source_index"];ib=S.read(ix["path"],ix);I=json.loads(ib)
  need(I["schema"]=="r47.getw32-fp8.complete-source-index.v1"and I["status"]=="PASS_COMPLETE_PHYSICAL_SOURCE_WITH_BOUND_MODELS"and I["actual_structure"]is True and I["actual_source"]is True and I["actual_model"]==dict(scope=model_binding["model_semantic_scope"],binding=r["model_qualification"],original_models_replayed=False)and all(I[k]is None for k in("actual_cold","actual_native")),"explicit complete SOURCE endpoint")
  need(I["modeled_physical_index"]==model_binding["fixed_modeled_index"]==r["modeled_physical_index"]and I["model_binding"]==r["model_qualification"],"one fixed original physical110 model endpoint")
  need(I["scope"]==R["scope"]and I["full_original_semantic_core_reexecuted"]is False and I["full_SOURCE_admission"]is None and I["pending_historical_semantic_groups"]==list(PENDING),"index cannot promote bound model records to historical core replay")
  need(I["semantic_obligations"]==r["semantic_obligations"]and I["semantic_obligation_relations"]==r["semantic_obligation_relations"],"one complete obligation binding")
  need(I["unit_count"]==64 and len(I["limits"])==14,"same64/14")
  for g,n in(("source82",82),("client14",14),("canonical_client14",14)):
   need(len(I[g])==n,"all110 output members")
   for row in I[g].values():S.read(row["path"],row)
  R.update(status="PASS_ACTUAL_COMPLETE_SOURCE_WITH_BOUND_MODELS",report=S.entry(p),source_index=ix,candidate_handoff=S.entry(Path(q["proposal_output"])/"HANDOFF.json"),counts=r["counts"],actual_source=r["source_gate_qualification"],actual_model=r["model_qualification"],modeled_physical_index=r["modeled_physical_index"])
 except BaseException as e:R.update(status="FAIL_ACTUAL_COMPLETE_SOURCE_WITH_BOUND_MODELS",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_ns"]=time.time_ns();rp=put("FINAL_REPORT.json",R)
  entries={p.relative_to(out).as_posix():dict(path=str(p),**pin(p.read_bytes()))for p in sorted(out.rglob("*"))if p.is_file()}
  ip=put("ALL_ARTIFACTS.json",dict(files=entries,count=len(entries),bytes=sum(e["bytes"]for e in entries.values())))
  hp=put("HANDOFF.json",dict(schema="r47.getw32-fp8.actual-complete-source-handoff.v1",status=R["status"],report=rp,artifacts=ip,actual_receipt=R.get("actual_receipt"),source_index=R.get("source_index"),actual_source=R.get("actual_source"),actual_model=R.get("actual_model"),scope=R["scope"],full_original_semantic_core_reexecuted=False,full_SOURCE_admission=None,pending_historical_semantic_groups=list(PENDING),actual_cold=None,actual_native=None))
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ACTUAL_COMPLETE_SOURCE_WITH_BOUND_MODELS"else 1
if __name__=="__main__":raise SystemExit(main())
