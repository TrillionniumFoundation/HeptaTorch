#!/usr/bin/env python3
"""One new original90/120/150/2GiB native-prefix plus source-VM diagnostic."""
import hashlib,importlib.util,json,os,sys,time
from pathlib import Path
R=Path(__file__).resolve().parent
W=R/"CAPTURE_LEGAL_PREFIX.v1.py"
O=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/native12-active-v1/PROC_EXIT_PIPE_SUPERVISOR.v3.py')
PINS={W:(10554,'b9d4224f2ee3988d6b5823504ceb0d908dff301ab414b5260ccc4b11cfe5ae1b'),O:(15445,"26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0")}
def main():
 before={p:p.read_bytes()for p in PINS}
 for p,b in before.items():assert(len(b),hashlib.sha256(b).hexdigest())==PINS[p]
 s=importlib.util.spec_from_file_location("original_supervisor",O);S=importlib.util.module_from_spec(s);s.loader.exec_module(S)
 d=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/legal-prefix-process-v1');d.mkdir(exist_ok=False);start=time.monotonic();os.nice(max(0,19-os.nice(0)));argv=[sys.executable,"-I","-S","-B",str(W)]
 S.put(d/"REQUEST.json",S.enc(dict(argv=argv,fixed_inputs={str(p):S.pin(b)for p,b in before.items()},limits=S.LIMITS,native_requested=True,Torch_requested=False,VM_requested=False,retry_count=0,new_diagnostic_identity=True,original_case_retried=False)))
 q=S.supervise(argv,d,outer_seconds=150,CPU_seconds=90);q["fixed_inputs_after_equal"]=all(p.read_bytes()==b for p,b in before.items())
 if(Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/legal-prefix-native-v1/REPORT.json')).exists():
  raw=(Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/legal-prefix-native-v1/REPORT.json')).read_bytes();v=json.loads(raw);q["worker_report"]=S.pin(raw);q["worker_status"]=v.get("status")
  q["complete_model_cohort"]=(v.get("status")=="PASS_CAPTURED_EXISTING_TRANSPOSED_MOMENT_REBIND_PREFIX"and len(v.get("frames",[]))==250 and v.get("all_fixed_inputs_unchanged")is True and v.get("failure")is None and v.get("native_finish_verified")is True and len(v.get("per_frame_owners",[]))==4)
 else:q["complete_model_cohort"]=False
 q["final_elapsed_seconds"]=time.monotonic()-start;q["status"]="PASS_TRANSPOSED_MOMENT_REBIND_CAPTURE_AND_TERMINAL"if(q["protocol_pass"]and q["fixed_inputs_after_equal"]and q["complete_model_cohort"]and q["final_elapsed_seconds"]<=150)else"FAIL"
 q["aggregate_cgroup_qualification"]=False;q["native_qualification"]=None;q["full_SOURCE_admission"]=False
 S.put(d/"TERMINAL.json",S.enc(q));print(json.dumps({k:q.get(k)for k in("status","exit_code","elapsed_seconds","actual_child_CPU_seconds","stdout_EOF","stderr_EOF","cleanup_complete","worker_status")}),flush=True)
 return int(q["status"]!="PASS_TRANSPOSED_MOMENT_REBIND_CAPTURE_AND_TERMINAL")
if __name__=="__main__":raise SystemExit(main())
