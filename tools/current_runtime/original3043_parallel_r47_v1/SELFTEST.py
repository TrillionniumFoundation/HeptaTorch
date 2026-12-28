"""Validate original byte extraction and the real bounded process-pool control.
No HIA interpreter, compiler, native process or numerical library is executed.
"""
import ast,copy,hashlib,json,os,resource,sys,time,traceback,types
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 mode=sys.argv[1];root=Path(sys.argv[2]);root.mkdir(parents=True,exist_ok=False)
 controls=Path(__file__).parent;manifest=json.loads((controls/"SELFTEST_INPUTS.json").read_bytes());raw={}
 for n,p in manifest["files"].items():
  raw[n]=(controls/n).read_bytes();assert pin(raw[n])==p,n
 ast.parse(raw["PARALLEL3043.py"]);ast.parse(raw["SELFTEST.py"])
 D=types.ModuleType("_reviewed_parallel3043");D.__file__=str(controls/"PARALLEL3043.py");exec(compile(raw["PARALLEL3043.py"],D.__file__,"exec"),D.__dict__)
 layout=json.loads(raw["ORIGINAL_LAYOUT.json"]);original=raw["ORIGINAL_WORKER.py"];spans=D.validate_layout(layout,original)
 checks=[];start=time.monotonic()
 def reject(label,fn):
  try:fn()
  except (AssertionError,RuntimeError):checks.append({"label":label,"rejected":True});return
  raise AssertionError("negative control accepted: "+label)
 for label,mutator in [
  ("last case omitted",lambda x:x["tasks"][-1]["case_ids"].pop()),
  ("duplicate case identifier",lambda x:x["tasks"][1]["case_ids"].__setitem__(0,127)),
  ("task order reversed",lambda x:x["tasks"].reverse()),
  ("shifted batch boundary",lambda x:x["tasks"][0].__setitem__("end",127)),
  ("third native child requested",lambda x:x["tasks"][0].__setitem__("native_capture_then_replay",3)),
  ("case body modified",lambda x:x["extracted_body_relations"]["case_suite"].__setitem__("whole_body_utf8",x["extracted_body_relations"]["case_suite"]["whole_body_utf8"]+"pass\n")),
  ("span offset modified",lambda x:x["complete_contiguous_partition"][1].__setitem__("start",0)),
  ("process limit increased",lambda x:x.__setitem__("maximum_live_task_processes",5))
 ]:
  v=copy.deepcopy(layout);mutator(v);reject(label,lambda v=v:D.validate_layout(v,original))
 R={"schema":"r47.original3043.parallel-control-selftest.v1","mode":mode,"HIA_executed":False,"compiler_executed":False,"native_executed":False,"Torch_executed":False,"SOURCE_qualification":None,"native_qualification":None,"controls":manifest["files"],"complete_original_layout":True,"negative_layout_controls":checks}
 if mode=="layout":
  R.update(status="PASS_LAYOUT_AST_AND_EIGHT_NEGATIVE_CONTROLS",elapsed_seconds=time.monotonic()-start)
 elif mode in("success","failure"):
  policy=D.ProcessPolicy(None);sys.addaudithook(policy.audit)
  reject("undeclared parent fork",lambda:sys.audit("os.fork"))
  reject("parent subprocess",lambda:sys.audit("subprocess.Popen","/bin/true",["/bin/true"],None,{"PATH":""}))
  reject("external numerical import",lambda:sys.audit("import","torch",None,None,None,None))
  taskroot=root/"tasks";taskroot.mkdir()
  def model_worker(t,tr):
   reject("no child fork",lambda:sys.audit("os.fork"))
   reject("no undeclared child subprocess",lambda:sys.audit("subprocess.Popen","/bin/true",["/bin/true"],None,{"PATH":""}))
   if mode=="failure"and t["ordinal"]==0:raise RuntimeError("intentional unexpected task failure")
   time.sleep(0.2 if mode=="failure"else (3-t["ordinal"]%4)*0.015)
   D.put(tr/"MODEL_RECORD.json",{"ordinal":t["ordinal"],"case_ids":t["case_ids"],"pid":os.getpid(),"native_executed":False});return 0
  pool=D.run_pool(layout["tasks"],model_worker,policy,taskroot)
  assert pool["maximum_live"]<=4 and pool["all_direct_children_reaped"]
  if mode=="success":
   assert pool["failure"]is None and pool["dispatched"]==24 and len(pool["records"])==24
   ids=[]
   for p,t in zip(pool["records"],layout["tasks"]):
    assert p["exit_code"]==0 and p["ordinal"]==t["ordinal"]
    r=json.loads((Path(p["root"])/"MODEL_RECORD.json").read_bytes())
    assert r["ordinal"]==t["ordinal"]and r["case_ids"]==t["case_ids"]and r["pid"]==p["pid"];ids+=r["case_ids"]
   assert ids==list(range(3043))
   status="PASS_ACTUAL24_TASK_FOUR_PROCESS_ORDERED_MERGE_CONTROL"
  else:
   assert pool["failure"]is not None and pool["dispatched"]==4 and len(pool["records"])==4
   assert any(p["exit_code"]!=0 for p in pool["records"])
   status="PASS_ACTUAL_FAILURE_STOPS_DISPATCH_AND_REAPS_OWN_CHILDREN"
  try:os.waitpid(-1,os.WNOHANG)
  except ChildProcessError:pass
  else:raise AssertionError("unreaped child remains")
  R.update(status=status,pool=pool,elapsed_seconds=time.monotonic()-start,all_children_reaped=True,final_cgroup=D.cgroup_snapshot(),negative_policy_controls=checks[8:])
 else:raise ValueError("unknown selftest mode")
 for n,p in manifest["files"].items():assert pin((controls/n).read_bytes())==p
 R["all_inputs_unchanged"]=True;R["artifacts"]={str(p.relative_to(root)):pin(p.read_bytes())for p in sorted(root.rglob("*"))if p.is_file()}
 result=D.put(root/"REPORT.json",R);print(json.dumps({"status":R["status"],"report":result},sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
