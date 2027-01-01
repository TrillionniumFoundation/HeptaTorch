#!/usr/bin/env python3
"""One bounded complete113 Adam HIA source composition; original supervisor unchanged."""
import hashlib,importlib.util,json,os,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
WORKER=ROOT/"BUILD_COMPLETE_ADAM_STATE113.v1.py"
PATCH=ROOT/"ADAM_RANKN_HIA_PATCH.v1.py"
PACKAGE=Path("/workspace/library-files/heptatorch-execution-cp175/source/materialized-layout-on-control-flow-v1/actual-v1/package")
OUTER=Path("/workspace/library-files/heptatorch-execution-cp175/owner/native-lowprecision-materialized42-v1/prepared-v1/RUN_NATIVE_SGD20_ONCE.v3.py")
PINS={WORKER:(16829,"df1d669a04aff9405ad320796f6cf5599efefd79c2461afabccd306d6b122c97"),PATCH:(3352,"63aec5df5c73e591487245ff614654da973b40fe31641a32d03ee2378192aa21"),OUTER:(15380,"e04731824c994568dd31ed43c391416d5411ad07bd2f7e0ac19c5c005a5f12c4")}
def main():
    before={p:p.read_bytes()for p in PINS}
    for p,b in before.items():assert(len(b),hashlib.sha256(b).hexdigest())==PINS[p]
    s=importlib.util.spec_from_file_location("original_supervisor",OUTER);S=importlib.util.module_from_spec(s);s.loader.exec_module(S)
    directory=ROOT/"source-process-v1";directory.mkdir(exist_ok=False);start=time.monotonic();os.nice(max(0,19-os.nice(0)))
    output=ROOT/"source-v1"
    argv=[sys.executable,"-I","-S","-B",str(WORKER),"--package",str(PACKAGE),"--output",str(output)]
    S.put(directory/"REQUEST.json",S.enc(dict(argv=argv,fixed_inputs={str(p):S.pin(b)for p,b in before.items()},limits=dict(CPU_seconds=60,wall_seconds=90,AS_bytes=2147483648,nice=19),native_requested=False,source_VM_execution_requested=False,Torch_requested=False,retry_count=0)))
    r=S.supervise(argv,directory,outer_seconds=90,CPU_seconds=60);r["fixed_inputs_after_equal"]=all(p.read_bytes()==b for p,b in before.items())
    if(output/"REPORT.json").exists():
        raw=(output/"REPORT.json").read_bytes();w=json.loads(raw);r["worker_report"]=S.pin(raw);r["worker_status"]=w.get("status")
        r["source_result_complete"]=(w.get("status")=="PASS_THREE_ADAM_STATE_HIA_FULL113_AND_ORIGINAL64_SOURCE_ONLY"and w.get("observed_RLIMIT_CPU")==[60,60]and w.get("observed_RLIMIT_AS")==[2147483648,2147483648]and w.get("observed_nice")==19 and w.get("all_original_inputs_unchanged")is True)
    else:r["source_result_complete"]=False
    r["final_elapsed_seconds"]=time.monotonic()-start
    r["status"]="PASS_BOUNDED_ADAM_HIA_SOURCE_COMPONENT"if(r["protocol_pass"]and r["fixed_inputs_after_equal"]and r["source_result_complete"]and r["final_elapsed_seconds"]<=90)else"FAIL"
    r["aggregate_cgroup_qualification"]=False;r["full_SOURCE_admission"]=False;r["native_qualification"]=None
    S.put(directory/"TERMINAL.json",S.enc(r));print(json.dumps({k:r.get(k)for k in("status","exit_code","elapsed_seconds","actual_child_CPU_seconds","stdout_EOF","stderr_EOF","cleanup_complete","worker_status")}),flush=True)
    return int(r["status"]!="PASS_BOUNDED_ADAM_HIA_SOURCE_COMPONENT")
if __name__=="__main__":raise SystemExit(main())
