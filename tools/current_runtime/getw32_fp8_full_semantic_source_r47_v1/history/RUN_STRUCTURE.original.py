"""One observed 180s/2GiB structural composition. Does not claim SOURCE or model admission."""
import hashlib,json,os,sys,time,traceback,types
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated strict runner")
 here=Path(__file__).absolute().parent;manifest=json.loads((here/"CONTROL_MANIFEST.json").read_bytes())
 need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==set(manifest["files"])|{"CONTROL_MANIFEST.json"},"exact complete execution controls")
 for n,p in manifest["files"].items():need(pin((here/n).read_bytes())==p,"whole execution control "+n)
 q=json.loads((here/"RUN_STRUCTURE_INPUTS.json").read_bytes());out=Path(q["actual_output"])
 need(not out.exists(),"new actual structural output");out.mkdir(parents=True)
 def put(n,v):
  b=v if type(v)is bytes else enc(v);p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==b,"whole actual record");return dict(path=str(p),**pin(b))
 R=dict(schema="r47.getw32-fp8.actual-structure.v1",status="STARTING",started_ns=time.time_ns(),source_gate_executed=False,HIA_interpreter_executed=False,model_replayed=False,compiler_executed=False,native_executed=False,Torch_executed=False,prior_qualification_transferred=False)
 try:
  raw=(here/"ORIGINAL_SOURCE_SUPERVISOR.py").read_bytes()
  need(pin(raw)==dict(bytes=18375,sha256="ec53d3ccd206f43dd18ad5963678df580b43479f7147e31a7b203f5ee6acdb31"),"original bounded operator")
  S=types.ModuleType("_original_fp8_structure_operator");S.__file__=str(here/"ORIGINAL_SOURCE_SUPERVISOR.py")
  exec(compile(raw,S.__file__,"exec"),S.__dict__)
  env=dict(os.environ);env.update(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8",PYTHONHASHSEED="0",XDG_RUNTIME_DIR="/run/user/"+str(os.getuid()),DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/"+str(os.getuid())+"/bus")
  need(Path(env["XDG_RUNTIME_DIR"]+"/bus").exists(),"existing authorized user bus")
  receipt,actual=S.run_bounded(q["stage"],here,out,here,env,dict(repository_inputs={"STRUCTURE.py":manifest["files"]["STRUCTURE.py"]}))
  R["actual_receipt"]=receipt
  need(actual["exit_code"]==0 and actual["output_complete"]and actual["observation_check"]is True and not actual["supervisor_timeout"]and actual["error"]is None,"complete observed structural exit0")
  p=Path(q["proposal_output"])/"REPORT.json";r=json.loads(S.read(p))
  need(r["status"]=="PASS_EXACT_110_COMPOSITION_STRUCTURE_ONLY","exact structural report")
  for key in("source_gate_executed","HIA_interpreter_executed","model_replayed","compiler_executed","linker_executed","native_executed","Torch_executed","prior_qualification_transferred"):need(r[key]is False,"no later qualification "+key)
  for key in("source_gate_qualification","model_qualification","cold_qualification","native_qualification"):need(r[key]is None,"qualification pending "+key)
  for key in("other4420_original_functions_unchanged","all_original_ABI_preserved","other26_client_files_unchanged","all110_both_orders_equal","all110_both_inverses_equal_parent","all64_original14_structural_checks","all_SSA2047_and_declarations_unique","all_CFGs_reachable","exact32_original_P8_table_unchanged","all4428_ordinary_model_functions_and_calls_unchanged","all_inputs_unchanged"):need(r[key]is True,"full structural predicate "+key)
  need((r["changed_old_functions"],r["new_functions"],r["changed_source_files"],r["changed_client_files"],r["projection_negative_controls"])==(39,1,37,2,4),"complete exact structural populations")
  ix=r["structural_index"];ib=S.read(ix["path"],ix);I=json.loads(ib)
  need(I["schema"]=="r47.getw32-fp8.physical-structural-index.v1"and I["actual_structure"]is True and all(I[k]is None for k in("actual_source","actual_model","actual_cold","actual_native")),"explicit structural endpoint")
  need(I["unit_count"]==64 and len(I["limits"])==14,"same64/14")
  for g,n in(("source82",82),("client14",14),("canonical_client14",14)):
   need(len(I[g])==n,"all110 output members")
   for row in I[g].values():S.read(row["path"],row)
  R.update(status="PASS_ACTUAL_COMPLETE110_STRUCTURE_ONLY",report=S.entry(p),structural_index=ix,candidate_handoff=S.entry(Path(q["proposal_output"])/"HANDOFF.json"),counts=r["counts"])
 except BaseException as e:R.update(status="FAIL_ACTUAL_COMPLETE110_STRUCTURE_ONLY",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_ns"]=time.time_ns();rp=put("FINAL_REPORT.json",R)
  entries={p.relative_to(out).as_posix():dict(path=str(p),**pin(p.read_bytes()))for p in sorted(out.rglob("*"))if p.is_file()}
  ip=put("ALL_ARTIFACTS.json",dict(files=entries,count=len(entries),bytes=sum(e["bytes"]for e in entries.values())))
  hp=put("HANDOFF.json",dict(schema="r47.getw32-fp8.actual-structure-handoff.v1",status=R["status"],report=rp,artifacts=ip,actual_receipt=R.get("actual_receipt"),structural_index=R.get("structural_index"),actual_source=None,actual_model=None,actual_cold=None,actual_native=None))
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ACTUAL_COMPLETE110_STRUCTURE_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
