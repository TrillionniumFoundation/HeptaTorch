#!/usr/bin/env python3
"""One bounded complete113 Adam HIA source composition; original supervisor unchanged."""
import hashlib,importlib.util,json,os,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
WORKER=ROOT/"BUILD_COMPLETE_ADAM_F64_RANK64_113.v1.py"
PATCH=ROOT/"ADAM_F64_RANK64_PATCH.v1.py"
PACKAGE=Path("/workspace/library-files/heptatorch-execution-cp175/owner/adam-f64-state-v1/source-v1/package")
OUTER=Path("/workspace/library-files/heptatorch-execution-cp175/owner/adam-f64-state-v1/PROC_EXIT_PIPE_SUPERVISOR.v2.py")
PINS={WORKER:(16467,"ab4f9024b99d3ced1028fed6b900bcae3135bf914f830538da351cd09b78b66e"),PATCH:(3446,"43b81c23c7793ceaafd2d8b88317d358cd1dbe5dcff27fcccd305bc395649c55"),OUTER:(15402,"803b353a1b3f3c443d8bc34b84a96de18e7ada0697a5a3d6551d0c2af6bbb739")}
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
        r["source_result_complete"]=(w.get("status")=="PASS_ADAM_F64_RANK64_STATE_HIA_FULL113_AND_ORIGINAL64_SOURCE_ONLY"and w.get("observed_RLIMIT_CPU")==[60,60]and w.get("observed_RLIMIT_AS")==[2147483648,2147483648]and w.get("observed_nice")==19 and w.get("all_original_inputs_unchanged")is True)
    else:r["source_result_complete"]=False
    r["final_elapsed_seconds"]=time.monotonic()-start
    r["status"]="PASS_BOUNDED_ADAM_HIA_SOURCE_COMPONENT"if(r["protocol_pass"]and r["fixed_inputs_after_equal"]and r["source_result_complete"]and r["final_elapsed_seconds"]<=90)else"FAIL"
    r["aggregate_cgroup_qualification"]=False;r["full_SOURCE_admission"]=False;r["native_qualification"]=None
    S.put(directory/"TERMINAL.json",S.enc(r));print(json.dumps({k:r.get(k)for k in("status","exit_code","elapsed_seconds","actual_child_CPU_seconds","stdout_EOF","stderr_EOF","cleanup_complete","worker_status")}),flush=True)
    return int(r["status"]!="PASS_BOUNDED_ADAM_HIA_SOURCE_COMPONENT")
if __name__=="__main__":raise SystemExit(main())
