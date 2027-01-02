#!/usr/bin/env python3
"""Run one declared source-only process; preserve exact streams and wait4 resource usage."""
import argparse,hashlib,json,os,signal,stat,subprocess,sys,time
from pathlib import Path

def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),
            "git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,b):
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--request",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args();raw=a.request.read_bytes();q=json.loads(raw)
    need(q["schema"]=="heptatorch.source-only-once.request.v1","declared request")
    need(q["limits"]=={"CPU_seconds":10,"alarm_seconds":15,"outer_seconds":20,"AS_bytes":268435456,"nice":19},"original bounded source limits")
    need(q["native_tools_executed"] is False and q["reference_executed"] is False,"source only")
    argv=q["argv"];need(type(argv)is list and argv[0]==sys.executable and argv[1]=="-B","fixed Python source entry")
    need(not a.output.exists(),"new invocation directory")
    for x in q["fixed_inputs"]:
        p=Path(x["path"]);need(p.is_file() and all(not c.is_symlink() for c in (p,*p.parents)),"ordinary fixed input")
        b=p.read_bytes();need(all(pin(b)[k]==x["pin"][k] for k in ("bytes","sha256")),"full declared input")
    a.output.mkdir(parents=True);save(a.output/"REQUEST.json",raw)
    out=a.output/"stdout";err=a.output/"stderr";start=time.monotonic();timed_out=False
    with out.open("xb") as so,err.open("xb") as se:
        def limits():
            import resource
            resource.setrlimit(resource.RLIMIT_CPU,(10,10))
            resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
            signal.alarm(15)
            os.nice(max(0,19-os.nice(0)))
        child=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=so,stderr=se,
              start_new_session=True,preexec_fn=limits,cwd=q["cwd"],
              env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","PYTHONHASHSEED":"0"})
        save(a.output/"STARTED.json",enc({"pid":child.pid,"argv":argv,"request":pin(raw),"start_monotonic":start}))
        while True:
            pid,status,usage=os.wait4(child.pid,os.WNOHANG)
            if pid:break
            if time.monotonic()-start>20:
                timed_out=True
                try:os.killpg(child.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                pid,status,usage=os.wait4(child.pid,0);break
            time.sleep(0.01)
        child.returncode=os.waitstatus_to_exitcode(status);so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
    wall=time.monotonic()-start;cpu=usage.ru_utime+usage.ru_stime
    stdout=out.read_bytes();stderr=err.read_bytes()
    resource_ok=cpu<=10 and wall<=20 and not timed_out
    term={"schema":"heptatorch.source-only-once.terminal.v1","status":"PASS" if child.returncode==0 and resource_ok else "FAIL",
          "request":pin(raw),"argv":argv,"pid":child.pid,"exit_code":child.returncode,"wait_status":status,
          "wait_returned":True,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(stdout),"stderr":pin(stderr),
          "child_user_cpu_seconds":usage.ru_utime,"child_system_cpu_seconds":usage.ru_stime,
          "child_total_cpu_seconds":cpu,"wall_seconds":wall,"max_rss_kib":usage.ru_maxrss,
          "timed_out":timed_out,"limits":q["limits"],"actual_observed_resource_pass":resource_ok,
          "aggregate_cgroup_qualification":False,"native_tools_executed":False,"reference_executed":False}
    save(a.output/"TERMINAL.json",enc(term))
    print(json.dumps(term,sort_keys=True))
    return 0 if term["status"]=="PASS" else 1
if __name__=="__main__":raise SystemExit(main())
