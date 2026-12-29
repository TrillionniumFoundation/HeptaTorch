"""Audit unchanged full3043 input availability without native or model execution."""
import argparse,ast,hashlib,json,os,sys,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise AssertionError(m)
def main():
 p=argparse.ArgumentParser();p.add_argument("--request",required=True);args=p.parse_args()
 rq=Path(args.request).read_bytes();a=json.loads(rq);code=Path(a["preparer"]["path"]).read_bytes()
 need(pin(code)=={k:a["preparer"][k]for k in("bytes","sha256")},"complete preparation module")
 m=types.ModuleType("_original3043_preparation");m.__file__=a["preparer"]["path"];exec(compile(code,m.__file__,"exec"),m.__dict__)
 cb=m.read(a["control_inputs"]);c=json.loads(cb);raw,bases=m.custody(c);q=bases["canonical"]
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("no child process or network in input audit")
  if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("no numerical library in input audit")
 sys.addaudithook(audit)
 direct=set()
 for n in ast.walk(ast.parse(raw["controller"])):
  if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="read"and len(n.args)==1:
   e=n.args[0]
   if isinstance(e,ast.Subscript)and isinstance(e.value,ast.Name)and e.value.id=="q"and isinstance(e.slice,ast.Constant)and isinstance(e.slice.value,str):direct.add(e.slice.value)
 current={"binding","binding_request","source_index","cold_report","native"};checked={};failures=[]
 def check(role,row):
  try:b=m.read(row);checked[role]=dict(input=row,complete_bytes_read=True);return b
  except Exception as e:failures.append(dict(role=role,input=row,error=dict(type=type(e).__name__,message=str(e))));return None
 for role in sorted(direct-current):check("request."+role,q[role])
 inv=json.loads(raw["controller_inverse"]);prior=inv["actual_544_execution"]
 check("actual544.archive_index",prior["archive_index"])
 for name,row in prior["records"].items():check("actual544."+name,row["frozen_copy"])
 check("old_pending_handoff",q["new_execution_contract"]["old_pending_handoff"])
 for name,row in q["owner_dependencies"].items():check("owner."+name,row)
 authority=q["reference_authority"]
 for name,row in authority["six"].items():
  b=check("reference_authority."+name,row)
  if b is not None:need(b==authority["whole_six_utf8"][name].encode(),"complete reference authority bytes")
 pm=q["current_source_contract"]["python_execution_mapping"]
 check("python.physical",pm["physical"]);pa=check("python.actual",pm["stdlib_preflight_actual"]);ps=check("python.stdlib",pm["stdlib_preflight_report"])
 if pa is not None:
  actual=json.loads(pa);check("python.original_request",actual["request"]);check("python.stderr",actual["stderr"])
 if ps is not None:
  std=json.loads(ps);need(len(std["loaded_module_files"])==75,"all75 original stdlib modules")
  for i,row in enumerate(std["loaded_module_files"]):check("python.stdlib."+str(i),dict(path=row["path"],**row["identity"]))
 refb=check("reference.complete",q["reference"]);planb=check("plan.complete",q["plan"])
 if refb is not None:
  ref=json.loads(refb);obsb=check("reference.original_observations",ref["observations"])
  if obsb is not None and planb is not None:
   plan=json.loads(planb);obs=json.loads(obsb)
   need([v["id"]for v in plan["cases"]]==[v["case_id"]for v in obs]==list(range(3043)),"complete original ordered3043 source/reference population")
 skipped=q["new_execution_contract"]["missing_historical_proofs_at_preparation"]
 need(skipped==[q["cast_controller_request_inverse"]],"retain exact historical missing-proof boundary")
 for e in list(m.WATCH.values()):m.read(e)
 out=Path(a["output"]);out.mkdir(parents=True,exist_ok=False)
 result=dict(schema="r47.current47.original3043-fixed-input-availability.v1",
  status="PASS_ALL_FIXED_ORIGINAL3043_INPUTS_AVAILABLE"if not failures else"FAIL_FIXED_ORIGINAL3043_INPUTS_MISSING",
  checked=checked,failures=failures,checked_roles=len(checked),complete_distinct_inputs=len(m.WATCH),
  total_distinct_input_bytes=sum(v["bytes"]for v in m.WATCH.values()),
  source_cold_native_binding_not_executed=True,excluded_current_endpoint_roles=sorted(current),
  original_missing_proof_still_unverified=skipped,unchanged_original_population=3043,
  native_executed=False,model_executed=False,full_SOURCE_admission=None,ready=False,
  watched_inputs=m.WATCH,request=dict(path=str(Path(args.request)),**pin(rq)))
 rp=m.put(out/"REPORT.json",result)
 print(json.dumps(dict(status=result["status"],report=rp,checked_roles=len(checked),failures=len(failures),ready=False),sort_keys=True),flush=True)
 return 0 if not failures else 1
if __name__=="__main__":raise SystemExit(main())
