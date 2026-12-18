#!/usr/bin/env python3
"""Whole source-only preflight through the unchanged original exact-PID supervisor."""
import hashlib,importlib.util,json,sys,time,traceback
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-current-training-rankn3271-strided-source-v1/repository")
OUT=ROOT.parent/"actual-source-v1"
def need(ok,label):
 if not ok:raise ValueError(label)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2);f.write("\n")
def main():
 OUT.mkdir(parents=True,exist_ok=False);started=time.monotonic();processes=[]
 original=ROOT/"tests/current_runtime_process.py";raw=original.read_bytes()
 need(pin(raw)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"entire original process supervisor")
 spec=importlib.util.spec_from_file_location("original_strided56_source_process",original)
 P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
 calls=[("shared-source",[sys.executable,"-I","-S","-B",str(ROOT/"tests/training_rankn3271_shared_v1/check.py"),"--output",str(OUT/"shared-source.json")]),
  ("consumer-source",[sys.executable,"-I","-S","-B",str(ROOT/"tests/current_training_rankn3271_strided_v1/check.py"),"--output",str(OUT/"consumer-source")])]
 for name in ("run","gate_stage","read_reference"):
  calls.append((name+"-help",[sys.executable,"-I","-S","-B",str(ROOT/"tests/current_training_rankn3271_strided_v1"/(name+".py")),"--help"]))
 result=dict(schema="heptatorch.training-rankn3271.strided56.actual-source-preflight.v1",status="RUNNING",native_executed=False,Torch_executed=False,physical_reference_read=False)
 try:
  deriv=json.loads((ROOT/"tests/current_training_rankn3271_strided_v1/binding-derivation.json").read_bytes())
  new=(ROOT/deriv["successor"]["path"]).read_bytes();old=(ROOT/deriv["original"]["path"]).read_bytes()
  need(pin(new)=={k:deriv["successor"][k] for k in ("bytes","sha256")} and pin(old)=={k:deriv["original"][k] for k in ("bytes","sha256")},"entire exact old/new consumer bindings")
  inverse=new.decode()
  for edit in reversed(deriv["edits"]):
   before,after,count=edit["before"],edit["after"],edit["count"]
   need(inverse.count(after)==count,"exact whole inverse occurrence")
   inverse=inverse.replace(after,before)
  need(inverse.encode()==old,"entire old consumer binding restored")
  for name,expected in deriv["numerical_modules_unchanged"].items():
   need(pin((ROOT/"tests/current_training_rankn3271_strided_v1"/name).read_bytes())==expected,"entire old numerical/reference/Owner/resource body "+name)
  for label,argv in calls:
   directory=OUT/("process-"+label);directory.mkdir()
   process=P.execute(argv,directory,90,cwd=ROOT)
   processes.append(dict(label=label,argv=argv,process=process))
   need(process.get("exit_code")==0 and process.get("stdout_EOF") is True and process.get("stderr_EOF") is True and not process.get("timed_out") and not process.get("forced_cleanup") and not process.get("cleanup_errors") and not process.get("running_descendants_after_cleanup") and not process.get("execution_error"),"whole original exact-PID source process "+label)
   need((directory/"runner.stderr").read_bytes()==b"","whole empty source stderr "+label)
  source=json.loads((OUT/"consumer-source/report.json").read_bytes());shared=json.loads((OUT/"shared-source.json").read_bytes())
  need(source["status"]=="PASS_SOURCE_ONLY" and shared["status"]=="PASS_COMPLETE_SHARED_SOURCE_ONLY","both complete source gates")
  result.update(status="PASS_WHOLE_CONSUMER_SHARED_SOURCE_AND_THREE_CLI_HELPS",consumer_sources=len(source["source_files"]),shared_sources=shared["files"],shared_profile_rejections=len(shared["rejected_profile_controls"]),complete_consumer_binding_inverse=True,seven_whole_numerical_bodies_unchanged=True)
 except BaseException:
  result.update(status="FAIL_SOURCE_PREFLIGHT_PRESERVED",traceback=traceback.format_exc());raise
 finally:
  result.update(processes=processes,elapsed_seconds=time.monotonic()-started);save(OUT/"report.json",result)
 print(json.dumps({k:result[k] for k in ("status","consumer_sources","shared_sources","shared_profile_rejections","elapsed_seconds")}),flush=True)
if __name__=="__main__":main()
