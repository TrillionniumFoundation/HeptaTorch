#!/usr/bin/env python3
"""Capture one fresh cohort; original 150-second outer deadline, no retry."""
import argparse, hashlib, json, os, signal, stat, subprocess, sys, time, traceback
from pathlib import Path
WORKER=(15443,"93eac083867455c39962ff92ec8da4ce0a5841bae3a4e62643349199f7c3f1e9")
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def ph(s):return {k:getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(p):
    need(not p.is_symlink(),"regular nonlink file")
    with p.open("rb") as f:
        a=ph(os.fstat(f.fileno()));need(stat.S_ISREG(a["st_mode"]),"regular file")
        b=f.read();c=ph(os.fstat(f.fileno()))
    need(a==c and len(b)==a["st_size"],"stable whole file")
    return b,{"path":str(p),"content":pin(b),"physical_before":a,"physical_after":c}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def save(p,b):
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    q,x=read(p);need(q==b,"full output reread");return x
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--worker",required=True);ap.add_argument("--inputs",required=True)
    ap.add_argument("--cohort",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
    out=Path(a.output);out.mkdir(parents=True,exist_ok=False)
    os.nice(19-os.nice(0))
    worker=Path(a.worker).resolve(strict=True);raw,before=read(worker);need((len(raw),pin(raw)["sha256"])==WORKER,"fixed full worker")
    inputs=Path(a.inputs).resolve(strict=True)
    argv=[sys.executable,"-I","-B",str(worker),"--inputs",str(inputs),"--cohort",a.cohort,"--output",str(out/"worker")]
    environment={k:os.environ[k] for k in ("PATH","LANG","LC_ALL","TZ") if k in os.environ}
    environment.update(PYTHONNOUSERSITE="1",PYTHONDONTWRITEBYTECODE="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
    request={"schema":"heptatorch.final96.fresh-numeric-cohort-request.v1","argv":argv,"environment":environment,
        "worker":before,"outer_seconds":150,"worker_CPU_seconds":90,"worker_wall_seconds":120,
        "worker_AS_bytes":2147483648,"nice":19,"maximum_original_VM_steps":20000000,
        "retries":0,"group_cleanup_on_failure":True,"aggregate_MemoryMax_claim":False}
    save(out/"REQUEST.json",enc(request))
    started=time.monotonic();process=None;stdout=b"";stderr=b"";ended=False
    result={"schema":"heptatorch.final96.fresh-numeric-cohort-terminal.v1","cohort":a.cohort,
            "status":"FAIL","process_started":False,"stdout_eof":False,"stderr_eof":False,"reaped":False,
            "timed_out":False,"request":pin(enc(request)),"outer_seconds":150,"retries":0}
    try:
        process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
            cwd=str(out),env=environment,start_new_session=True,close_fds=True)
        result.update(process_started=True,pid=process.pid,process_group=process.pid)
        try:
            stdout,stderr=process.communicate(timeout=max(0.001,150-(time.monotonic()-started)))
            ended=True;result.update(stdout_eof=True,stderr_eof=True,reaped=True)
        except subprocess.TimeoutExpired:
            result["timed_out"]=True
            try:os.killpg(process.pid,signal.SIGKILL);result["cleanup_group_sigkill_sent"]=True
            except ProcessLookupError:result["cleanup_group_already_absent"]=True
            try:
                stdout,stderr=process.communicate(timeout=5)
                ended=True;result.update(stdout_eof=True,stderr_eof=True,reaped=True)
            except subprocess.TimeoutExpired as e:
                stdout=e.output or b"";stderr=e.stderr or b""
                result["cleanup_deadline_exceeded"]=True
        result["returncode"]=process.returncode
        after,afterph=read(worker);need(after==raw and afterph["physical_before"]==before["physical_after"],"worker source physical inverse")
        result["worker_after"]=afterph
        if ended and not result["timed_out"] and process.returncode==0 and not stderr:
            reportraw,rph=read(out/"worker/REPORT.json");report=json.loads(reportraw)
            need(report["status"]=="PASS_FINITE_NUMERIC_COHORT_ONLY" and report["cohort"]==a.cohort,"actual matching complete worker report")
            lines=stdout.splitlines();need(len(lines)==1,"one complete worker result")
            output=json.loads(lines[0]);need(output["report"]==pin(reportraw) and output["status"]==report["status"],"real stdout binds full report")
            need(report["observed_CPU"]==[90,90] and report["observed_AS"]==[2147483648,2147483648] and report["nice"]==19,"actual original resource values")
            need(report["cpu_seconds"]<=90 and report["elapsed_seconds"]<=120 and report["source_steps"]<=20000000,"actual original budgets")
            result.update(status="PASS_FRESH_COHORT_PROCESS_ONLY",worker_report=rph)
    except BaseException as e:
        result.update(exception_type=type(e).__name__,exception=str(e),traceback=traceback.format_exc())
        if process is not None and not ended:
            try:os.killpg(process.pid,signal.SIGKILL);result["exception_group_sigkill_sent"]=True
            except ProcessLookupError:result["exception_group_already_absent"]=True
            try:
                stdout,stderr=process.communicate(timeout=5);ended=True
                result.update(stdout_eof=True,stderr_eof=True,reaped=True,returncode=process.returncode)
            except subprocess.TimeoutExpired as e:
                stdout=e.output or b"";stderr=e.stderr or b"";result["cleanup_deadline_exceeded"]=True
    result["stdout"]=save(out/"STDOUT.bin",stdout);result["stderr"]=save(out/"STDERR.bin",stderr)
    result.update(elapsed_seconds=time.monotonic()-started,native_executed=False,Torch_executed=False,
                  source_VM_process_only=True,aggregate_cgroup_observed=False)
    if result["elapsed_seconds"]>150:
        result["status"]="FAIL_OUTER_RESOURCE_ADMISSION"
    save(out/"TERMINAL.json",enc(result))
    print(json.dumps({"status":result["status"],"cohort":a.cohort,"returncode":result.get("returncode"),
        "elapsed_seconds":result["elapsed_seconds"],"terminal":pin(enc(result))},sort_keys=True),flush=True)
    return 0 if result["status"].startswith("PASS_") else 1
if __name__=="__main__":sys.exit(main())
