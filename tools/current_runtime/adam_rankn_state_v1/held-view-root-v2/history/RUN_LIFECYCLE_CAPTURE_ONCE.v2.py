#!/usr/bin/env python3
"""One new original90/120/150/2GiB native-prefix plus source-VM diagnostic."""
import hashlib,importlib.util,json,os,sys,time
from pathlib import Path
R=Path(__file__).resolve().parent
W=R/"CAPTURE_STEP2_LIFECYCLE.v2.py"
O=Path("/workspace/library-files/heptatorch-execution-cp175/owner/native-lowprecision-materialized42-v1/prepared-v1/RUN_NATIVE_SGD20_ONCE.v3.py")
PINS={W:(9353,"18826e58c089796c453630fbfca17c563079ed045d5f9263349b7cabdcf4539c"),O:(15380,"e04731824c994568dd31ed43c391416d5411ad07bd2f7e0ac19c5c005a5f12c4")}
def main():
 before={p:p.read_bytes()for p in PINS}
 for p,b in before.items():assert(len(b),hashlib.sha256(b).hexdigest())==PINS[p]
 s=importlib.util.spec_from_file_location("original_supervisor",O);S=importlib.util.module_from_spec(s);s.loader.exec_module(S)
 d=R/"lifecycle-process-v2";d.mkdir(exist_ok=False);start=time.monotonic();os.nice(max(0,19-os.nice(0)));argv=[sys.executable,"-I","-S","-B",str(W)]
 S.put(d/"REQUEST.json",S.enc(dict(argv=argv,fixed_inputs={str(p):S.pin(b)for p,b in before.items()},limits=S.LIMITS,native_requested=True,Torch_requested=False,VM_requested=False,retry_count=0,new_diagnostic_identity=True,original_case_retried=False)))
 q=S.supervise(argv,d,outer_seconds=150,CPU_seconds=90);q["fixed_inputs_after_equal"]=all(p.read_bytes()==b for p,b in before.items())
 if(R/"diagnostic-v2/REPORT.json").exists():
  raw=(R/"diagnostic-v2/REPORT.json").read_bytes();v=json.loads(raw);q["worker_report"]=S.pin(raw);q["worker_status"]=v.get("status")
  q["complete_model_cohort"]=(v.get("status")=="PASS_CAPTURED_EXISTING_STEP2_LIFECYCLE_PREFIX"and len(v.get("frames",[]))==219 and v.get("all_fixed_inputs_unchanged")is True and v.get("failure")is None and v.get("native_finish_verified")is True and len(v.get("per_frame_owners",[]))==125)
 else:q["complete_model_cohort"]=False
 q["final_elapsed_seconds"]=time.monotonic()-start;q["status"]="PASS_ADAM_STEP2_LIFECYCLE_CAPTURE_AND_TERMINAL"if(q["protocol_pass"]and q["fixed_inputs_after_equal"]and q["complete_model_cohort"]and q["final_elapsed_seconds"]<=150)else"FAIL"
 q["aggregate_cgroup_qualification"]=False;q["native_qualification"]=None;q["full_SOURCE_admission"]=False
 S.put(d/"TERMINAL.json",S.enc(q));print(json.dumps({k:q.get(k)for k in("status","exit_code","elapsed_seconds","actual_child_CPU_seconds","stdout_EOF","stderr_EOF","cleanup_complete","worker_status")}),flush=True)
 return int(q["status"]!="PASS_ADAM_STEP2_LIFECYCLE_CAPTURE_AND_TERMINAL")
if __name__=="__main__":raise SystemExit(main())
