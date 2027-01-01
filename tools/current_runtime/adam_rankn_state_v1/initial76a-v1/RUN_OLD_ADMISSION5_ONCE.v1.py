#!/usr/bin/env python3
"""One original-limit Adam admission diagnostic through the unchanged Linux supervisor."""
import hashlib,importlib.util,json,os,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
WORKER=ROOT/"CHECK_OLD_ADMISSION5.v1.py"
PLAN=ROOT/"PREDECLARED_OLD5.json"
OUTER=Path("/workspace/library-files/heptatorch-execution-cp175/owner/native-lowprecision-materialized42-v1/prepared-v1/RUN_NATIVE_SGD20_ONCE.v3.py")
WANTED={WORKER:(11328,"ddf3de76d3f0bd3fffacd413a150dc078e2c0d2e79d18ee1bbd12da682923fcb"),PLAN:(5007,"76c4b26b4f129de38487524af0ce5eb78c89ad5048c8b9375999cd99315a7933"),OUTER:(15380,"e04731824c994568dd31ed43c391416d5411ad07bd2f7e0ac19c5c005a5f12c4")}
def need(v,m):
    if not v:raise AssertionError(m)
def main():
    before={p:p.read_bytes()for p in WANTED}
    for p,b in before.items():need((len(b),hashlib.sha256(b).hexdigest())==WANTED[p],"complete fixed controller/input")
    s=importlib.util.spec_from_file_location("original_supervisor",OUTER);S=importlib.util.module_from_spec(s);s.loader.exec_module(S)
    directory=ROOT/"actual-old5-v1";directory.mkdir(exist_ok=False)
    start=time.monotonic();os.nice(max(0,19-os.nice(0)))
    argv=[sys.executable,"-I","-S","-B",str(WORKER),"--output",str(directory/"result")]
    S.put(directory/"REQUEST.json",S.enc(dict(schema="heptatorch.adam-rankn.old5.request.v1",argv=argv,fixed_inputs={str(p):S.pin(b)for p,b in before.items()},limits=S.LIMITS,native_requested=True,Adam_numerical_step_requested=False,Torch_requested=False,VM_requested=False,retry_count=0)))
    result=S.supervise(argv,directory,outer_seconds=150,CPU_seconds=90)
    result["all_controller_inputs_after_equal"]=all(p.read_bytes()==b for p,b in before.items())
    report=directory/"result/REPORT.json"
    if report.exists():
        raw=report.read_bytes();R=json.loads(raw);result["worker_report"]=S.pin(raw);result["worker_status"]=R.get("status")
        result["complete_old5_observation"]=(R.get("status")=="PASS_COMPLETE_OLD5_DIAGNOSTIC_WITH_REPRODUCED_HIGH_RANK_BLOCKERS"and len(R.get("cases",[]))==5 and R.get("frontend_rejections")==3 and R.get("native77_rejections")==6 and R.get("observed_original_resource_bounds")is True and R.get("final_direct_children")==[])
    else:result["complete_old5_observation"]=False
    result["whole_readback_wall_seconds"]=time.monotonic()-start
    result["status"]="PASS_BOUNDED_OLD_ADAM_HIGH_RANK_FAILURE_OBSERVATION"if(result["protocol_pass"]and result["all_controller_inputs_after_equal"]and result["complete_old5_observation"]and result["whole_readback_wall_seconds"]<=150)else"FAIL"
    result["qualification"]=dict(diagnostic_only=True,new_HIA=False,numerical_Adam=False,PyTorch_compatibility=False,aggregate_cgroup=False)
    S.put(directory/"TERMINAL.json",S.enc(result))
    print(json.dumps({k:result.get(k)for k in("status","exit_code","elapsed_seconds","actual_child_CPU_seconds","stdout_EOF","stderr_EOF","cleanup_complete","worker_status")}),flush=True)
    return int(result["status"]!="PASS_BOUNDED_OLD_ADAM_HIGH_RANK_FAILURE_OBSERVATION")
if __name__=="__main__":raise SystemExit(main())
