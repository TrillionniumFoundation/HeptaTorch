#!/usr/bin/env python3
"""One bounded source-only whole cohort; the original process supervisor is unchanged."""
import hashlib,importlib.util,json,os,sys,time
from pathlib import Path
R=Path(__file__).resolve().parent
W=R/"CHECK_LEGAL_PUBLIC_SECOND_STEP.v2.py"
O=Path("/workspace/library-files/heptatorch-execution-cp175/owner/native-lowprecision-materialized42-v1/prepared-v1/RUN_NATIVE_SGD20_ONCE.v3.py")
PINS={W:(13553,"79d093b6b76cd8232a3ec2d2cc1126db3cd14de1c21643c527ebbf7778aa189c"),O:(15380,"e04731824c994568dd31ed43c391416d5411ad07bd2f7e0ac19c5c005a5f12c4")}
def main():
 before={p:p.read_bytes()for p in PINS}
 for p,b in before.items():assert(len(b),hashlib.sha256(b).hexdigest())==PINS[p]
 sp=importlib.util.spec_from_file_location("original_supervisor",O);S=importlib.util.module_from_spec(sp);sp.loader.exec_module(S)
 d=R/"legal-public-model-process-v2";d.mkdir(exist_ok=False);start=time.monotonic();os.nice(max(0,19-os.nice(0)));argv=[sys.executable,"-I","-S","-B",str(W)]
 S.put(d/"REQUEST.json",S.enc(dict(argv=argv,fixed_inputs={str(p):S.pin(b)for p,b in before.items()},limits=S.LIMITS,native_requested=False,Torch_requested=False,VM_requested=True,retry_count=0,new_legal_public_model_identity=True,damaged_Owner_requested=False,malformed_wire_requested=False,previous_native28_retried=False)))
 q=S.supervise(argv,d,outer_seconds=150,CPU_seconds=90);q["fixed_inputs_after_equal"]=all(p.read_bytes()==b for p,b in before.items())
 if(R/"legal-public-model-v2/REPORT.json").exists():
  raw=(R/"legal-public-model-v2/REPORT.json").read_bytes();v=json.loads(raw);q["worker_report"]=S.pin(raw);q["worker_status"]=v.get("status")
  q["complete_model_cohort"]=(v.get("status")=="PASS_CAPTURED_LEGAL_ADAM_SECOND_STEP"and len(v.get("count_timeline",[]))==125 and len(v.get("public_sequence",[]))==4 and v.get("all_inputs_after_equal")is True and v.get("failure")is None and v.get("observed_RLIMIT_CPU")==[90,90]and v.get("observed_RLIMIT_AS")==[2147483648,2147483648]and v.get("observed_nice")==19)
 else:q["complete_model_cohort"]=False
 q["final_elapsed_seconds"]=time.monotonic()-start;q["status"]="PASS_LEGAL_PUBLIC_STEP2_COMPONENT_AND_TERMINAL"if(q["protocol_pass"]and q["fixed_inputs_after_equal"]and q["complete_model_cohort"]and q["final_elapsed_seconds"]<=150)else"FAIL"
 q["aggregate_cgroup_qualification"]=False;q["native_qualification"]=None;q["full_SOURCE_admission"]=False
 S.put(d/"TERMINAL.json",S.enc(q));print(json.dumps({k:q.get(k)for k in("status","exit_code","elapsed_seconds","actual_child_CPU_seconds","stdout_EOF","stderr_EOF","cleanup_complete","worker_status")}),flush=True)
 return int(q["status"]!="PASS_LEGAL_PUBLIC_STEP2_COMPONENT_AND_TERMINAL")
if __name__=="__main__":raise SystemExit(main())
