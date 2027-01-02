"""One new complete machine readback with original600 wall/4GiB and unlimited CPU."""
import argparse,hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path

def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
    a=argparse.ArgumentParser()
    a.add_argument("--cpu",type=int,required=True);a.add_argument("--wall",type=int,required=True)
    a.add_argument("--as-bytes",type=int,required=True);a.add_argument("--output",type=Path,required=True)
    a.add_argument("command",nargs=argparse.REMAINDER);x=a.parse_args()
    command=x.command[1:] if x.command and x.command[0]=="--" else x.command
    assert command and x.cpu==-1 and x.wall==600 and x.as_bytes==4294967296
    assert resource.getrlimit(resource.RLIMIT_CPU)==(-1,-1)
    out=x.output.resolve();out.mkdir(parents=True,exist_ok=False)
    request={"schema":"heptatorch.local.machine64-readback.resource-request.v1","argv":command,
             "cpu_seconds":None,"observed_RLIMIT_CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"wall_seconds":x.wall,"RLIMIT_AS_bytes":x.as_bytes,
             "nice":19,"native_started":False,"aggregate_cgroup_qualification":False,
             "wrapper":pin(Path(__file__).read_bytes())}
    save(out/"REQUEST.json",request)
    before=resource.getrusage(resource.RUSAGE_CHILDREN);start=time.monotonic()
    status={"schema":"heptatorch.local.machine64-readback.actual-terminal.v1","request":pin((out/"REQUEST.json").read_bytes()),
            "spawned":False,"timed_out":False,"stdout_EOF":False,"stderr_EOF":False,
            "native_started":False,"aggregate_cgroup_qualification":False}
    process=None;stdout=b"";stderr=b""
    def limits():
        os.setsid();os.nice(max(0,19-os.getpriority(os.PRIO_PROCESS,0)))
        if resource.getrlimit(resource.RLIMIT_CPU)!=(-1,-1): raise AssertionError("original unlimited CPU must remain inherited")
        resource.setrlimit(resource.RLIMIT_AS,(x.as_bytes,x.as_bytes))
    try:
        process=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                 stdin=subprocess.DEVNULL,cwd="/",preexec_fn=limits)
        status.update(spawned=True,pid=process.pid)
        try:stdout,stderr=process.communicate(timeout=x.wall)
        except subprocess.TimeoutExpired:
            status["timed_out"]=True
            os.killpg(process.pid,signal.SIGKILL)
            stdout,stderr=process.communicate(timeout=5)
        status.update(exit_code=process.returncode,stdout_EOF=True,stderr_EOF=True,wait_returned=True)
    except BaseException as e:
        status.update(error_type=type(e).__name__,error=str(e))
        if process is not None and process.poll() is None:
            os.killpg(process.pid,signal.SIGKILL)
            stdout,stderr=process.communicate(timeout=5)
            status.update(exit_code=process.returncode,stdout_EOF=True,stderr_EOF=True,wait_returned=True)
    finally:
        elapsed=time.monotonic()-start;after=resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu=(after.ru_utime-before.ru_utime)+(after.ru_stime-before.ru_stime)
        (out/"stdout").write_bytes(stdout);(out/"stderr").write_bytes(stderr)
        status.update(elapsed_seconds=elapsed,child_user_cpu_seconds=after.ru_utime-before.ru_utime,
                      child_system_cpu_seconds=after.ru_stime-before.ru_stime,total_child_CPU_seconds=cpu,
                      child_maxrss_KiB=after.ru_maxrss,stdout=pin(stdout),stderr=pin(stderr))
        status["actual_resources_pass"]=resource.getrlimit(resource.RLIMIT_CPU)==(-1,-1) and elapsed<=x.wall and not status["timed_out"]
        status["status"]="PASS" if (status.get("exit_code")==0 and status.get("wait_returned") is True
                           and status["stdout_EOF"] and status["stderr_EOF"] and
                           status["actual_resources_pass"] and not stderr) else "FAIL"
        save(out/"TERMINAL.json",status)
    print(json.dumps(status,sort_keys=True))
    return 0 if status["status"]=="PASS" else 1
if __name__=="__main__":raise SystemExit(main())
