#!/usr/bin/env python3
"""Execute every frozen public cohort once, under original per-child limits."""
import concurrent.futures,hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,d):
    b=(json.dumps(d,sort_keys=True,indent=2)+"\n").encode()
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    assert p.read_bytes()==b
def main():
    start=time.monotonic();plan_raw=(ROOT/"controls/PLAN.json").read_bytes()
    assert pin(plan_raw)==dict(bytes=8074,sha256="5049034190d1033ad1d1674c35c85e331c3651726f277579176a190b84331a68")
    plan=json.loads(plan_raw)
    assert plan["workers"]==2 and plan["retries"]==0 and sorted(plan["launch_order"])==list(range(28))
    preflight=(ROOT/"preflight-v1/REPORT.json").read_bytes()
    assert pin(preflight)==dict(bytes=122815,sha256="91c8ac063a37a203181d24c25be5690419e897e937b7097f3905d7543f7e682b")
    assert json.loads(preflight)["status"]=="PASS_SOURCE_BINDINGS_AND_RETAINED_REFERENCE_ONLY"
    runner=ROOT/"controls/RUN_STAGE_TOTAL_CPU.py";assert pin(runner.read_bytes())==plan["supervisor"]
    actual=ROOT/"actual";actual.mkdir(exist_ok=False);put(actual/"FROZEN_LAUNCH_PLAN.json",plan)
    def one(row):
        i=row["case"];case=actual/("case-%02d-v1"%i);case.mkdir(exist_ok=False)
        request=Path(row["path"]);assert pin(request.read_bytes())=={k:row[k] for k in ("bytes","sha256")}
        argv=[sys.executable,"-I","-S","-B",str(runner),"--request",str(request),"--request-sha256",row["sha256"],"--directory",str(case/"process")]
        began=time.monotonic();child=subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
        put(case/"SUPERVISOR_STARTED.json",dict(case=i,pid=child.pid,process_group=os.getpgid(child.pid),argv=argv,request=pin(request.read_bytes()),retry_count=0,monotonic_start=began))
        stdout,stderr=child.communicate()
        for name,b in (("supervisor.stdout.bin",stdout),("supervisor.stderr.bin",stderr)):
            with (case/name).open("xb") as f:f.write(b)
        result=dict(case=i,supervisor_exit=child.returncode,supervisor_reaped=child.poll() is not None,stdout_eof=True,stderr_eof=True,elapsed_seconds=time.monotonic()-began,stdout=pin(stdout),stderr=pin(stderr),retry_count=0,terminal_observed=(case/"process/TERMINAL.json").is_file(),worker_report_observed=(case/"result/REPORT.json").is_file())
        if result["terminal_observed"]:
            raw=(case/"process/TERMINAL.json").read_bytes();result["terminal"]=pin(raw);t=json.loads(raw);result["actual_child_CPU_seconds"]=t.get("actual_child_CPU_seconds");result["child_exit"]=t.get("exit_code");result["child_reaped"]=t.get("child_reaped");result["process_group_gone"]=t.get("process_group_gone")
        if result["worker_report_observed"]:
            raw=(case/"result/REPORT.json").read_bytes();result["worker_report"]=pin(raw);r=json.loads(raw);result["worker_status"]=r["status"];result["public_frames"]=len(r["observations"]);result["worker_CPU_seconds"]=r["cpu_seconds"];result["worker_wall_seconds"]=r["elapsed_seconds"]
        result["passed"]=bool(child.returncode==0 and result.get("worker_status")=="PASS_PREDECLARED_FINITE_PUBLIC_SOURCE_COHORT_ONLY" and result.get("public_frames")==16 and not stderr)
        put(case/"SUPERVISOR_RESULT.json",result);print(json.dumps(result,sort_keys=True),flush=True)
        return result
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures=[pool.submit(one,row) for row in plan["requests"]]
        done=[]
        for future in concurrent.futures.as_completed(futures):done.append(future.result())
    done.sort(key=lambda x:x["case"]);assert [x["case"] for x in done]==list(range(28))
    report=dict(schema="heptatorch.finalaf72.public28.actual-batch.v1",status="PASS_ALL28_ORIGINAL_PUBLIC_SOURCE_COHORTS" if all(r["passed"] for r in done) else "FAIL_ORIGINAL_PUBLIC_SOURCE_COHORTS",cases=done,planned_cases=28,complete_cases=len(done),passed_cases=sum(r["passed"] for r in done),retries=0,concurrent_workers=2,elapsed_seconds=time.monotonic()-start,program=pin(Path(__file__).read_bytes()),plan=pin(plan_raw),new_Torch_executed=False,new_native_executed=False,external_Owner_executed=False,full_SOURCE_admission=False,qualified_runtime=False)
    put(actual/"BATCH_REPORT.json",report)
    print(json.dumps(dict(status=report["status"],passed_cases=report["passed_cases"],report=pin((actual/"BATCH_REPORT.json").read_bytes())),sort_keys=True),flush=True)
    return 0 if all(r["passed"] for r in done) else 1
if __name__=="__main__":raise SystemExit(main())
