#!/usr/bin/env python3
"""Single original-budget native Adam28 supervisor; reuse unchanged complete pipe/descendant control."""
import argparse,hashlib,importlib.util,json,os,sys,time,traceback
from pathlib import Path
SUPERVISOR_PIN=(15380,"e04731824c994568dd31ed43c391416d5411ad07bd2f7e0ac19c5c005a5f12c4")
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only output");f.flush()
 need(p.read_bytes()==b,"complete original output readback")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--request",type=Path,required=True);ap.add_argument("--request-sha256",required=True);ap.add_argument("--directory",type=Path,required=True);a=ap.parse_args()
 a.directory.mkdir(parents=True,exist_ok=False);result=dict(status="FAIL",native_execution_requested=True,started=False,aggregate_cgroup_qualification=False,retry_count=0)
 try:
  raw=a.request.read_bytes();put(a.directory/"REQUEST.json",raw);need(pin(raw)["sha256"]==a.request_sha256,"whole predeclared request");q=json.loads(raw)
  need(q["schema"]=="heptatorch.adam-rankn.native28-request.v1"and q["limits"]==LIMITS and q["cohort"]==dict(cases=28,stages_per_case=9,stages=252),"complete original scope/limits")
  need(q["native_execution_requested"]is True and q["Torch_execution_requested"]is False and q["source_VM_execution_requested"]is False,"native-only independent cohort")
  worker=Path(q["worker"]["path"]);code=worker.read_bytes();need(pin(code)==q["worker"]["content"],"complete fixed worker")
  helper=Path(__file__).with_name("ORIGINAL_PIPE_SUPERVISOR.py");hb=helper.read_bytes();need((len(hb),pin(hb)["sha256"])==SUPERVISOR_PIN,"complete original supervisor")
  controls={}
  for row in q["control_inputs"]:
   p=Path(row["path"]);b=p.read_bytes();need(pin(b)==row["content"],"whole request control");controls[str(p)]=b
  binding=Path(q["image_binding"]["path"]);bb=binding.read_bytes();need(pin(bb)==q["image_binding"]["content"],"complete new image binding")
  sp=importlib.util.spec_from_file_location("original_adam_pipe_supervisor",helper);S=importlib.util.module_from_spec(sp);sp.loader.exec_module(S)
  need(S.LIMITS==LIMITS,"unchanged original supervisor budget");os.nice(max(0,19-os.nice(0)))
  argv=[sys.executable,"-I","-S","-B",str(worker)]+q["arguments"];overall_start=time.monotonic()
  result=S.supervise(argv,a.directory,outer_seconds=150,CPU_seconds=90)
  result["request"]=pin(raw);result["whole_worker_after_equal"]=worker.read_bytes()==code;result["whole_request_after_equal"]=a.request.read_bytes()==raw;result["whole_image_binding_after_equal"]=binding.read_bytes()==bb;result["whole_supervisor_after_equal"]=helper.read_bytes()==hb
  result["whole_control_inputs_after_equal"]=all(Path(p).read_bytes()==b for p,b in controls.items())
  rp=Path(q["worker_report_path"])
  if rp.exists():
   rb=rp.read_bytes();report=json.loads(rb);result["worker_report"]=pin(rb);result["worker_status"]=report.get("status")
   result["complete252_worker_pass"]=report.get("status")=="PASS_ACTUAL_NATIVE_ADAM28_ALL252_FIXED_TORCH_STAGES"and report.get("completed_cases")==report.get("passed_cases")==28 and report.get("completed_stages")==252 and report.get("public53_successes")==252 and report.get("actual_Adam_steps")==84 and report.get("observed_original_resource_bounds")is True and report.get("final_direct_children")==[]
  else:result["complete252_worker_pass"]=False
  result["complete_final_readback_elapsed_seconds"]=time.monotonic()-overall_start;result["final_readback_within_original_outer_bound"]=result["complete_final_readback_elapsed_seconds"]<=150
  result["status"]="PASS_ACTUAL_NATIVE_ADAM28_COMPLETE252_AND_TERMINAL"if result["protocol_pass"]and result["complete252_worker_pass"]and all(result[k]for k in("whole_worker_after_equal","whole_request_after_equal","whole_image_binding_after_equal","whole_supervisor_after_equal","whole_control_inputs_after_equal","final_readback_within_original_outer_bound"))else"FAIL"
  result["native_application_qualification_scope"]="Only this fixed new source/image and the complete finite ordinary F32 cohort."
  result["aggregate_cgroup_qualification"]=False
 except BaseException as e:result["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc());result["status"]="FAIL"
 put(a.directory/"TERMINAL.json",enc(result));print(json.dumps({k:result.get(k)for k in("status","exit_code","elapsed_seconds","actual_child_CPU_seconds","stdout_EOF","stderr_EOF","cleanup_complete","worker_status","failure")}),flush=True)
 return 0 if result["status"]=="PASS_ACTUAL_NATIVE_ADAM28_COMPLETE252_AND_TERMINAL"else 1
if __name__=="__main__":raise SystemExit(main())
