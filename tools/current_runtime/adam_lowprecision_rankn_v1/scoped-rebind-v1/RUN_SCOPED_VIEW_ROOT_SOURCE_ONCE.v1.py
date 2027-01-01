#!/usr/bin/env python3
"""Run one new complete-source constructor and preserve real streams and terminal."""
import hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1")
OUT=ROOT/"metadata-rebind-second-refusal-v1/actual-source-v1"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def write(p,b):
    with p.open("xb") as f:f.write(b);f.flush()
    assert p.read_bytes()==b
def lower():
    os.nice(19)
def main():
    OUT.mkdir(exist_ok=False)
    argv=[sys.executable,"-B",str(ROOT/"metadata-rebind-second-refusal-v1/CONSTRUCT_SCOPED_VIEW_ROOT113.v1.py"),"--package","/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-transpose-first-refusal-v1/actual-source-v4/result/package","--entry","/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-transpose-first-refusal-v1/actual-source-v4/result/ENTRY.py","--patch",str(ROOT/"metadata-rebind-second-refusal-v1/patch-v1/PATCH.json"),"--output",str(OUT/"result")]
    request={"argv":argv,"controller":pin((ROOT/"metadata-rebind-second-refusal-v1/CONSTRUCT_SCOPED_VIEW_ROOT113.v1.py").read_bytes()),"single_child":True,"inner_limits":{"CPU":60,"wall":90,"AS":2147483648},"outer_transport_wall":100,"native_VM_Torch":False}
    write(OUT/"REQUEST.json",(json.dumps(request,indent=2,sort_keys=True)+"\n").encode())
    started=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
    p=subprocess.Popen(argv,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,preexec_fn=lower,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"})
    timedout=False
    try:stdout,stderr=p.communicate(timeout=100)
    except subprocess.TimeoutExpired:
        timedout=True
        try:os.killpg(p.pid,signal.SIGKILL)
        except ProcessLookupError:pass
        stdout,stderr=p.communicate(timeout=10)
    elapsed=time.monotonic()-started;after=resource.getrusage(resource.RUSAGE_CHILDREN)
    write(OUT/"stdout.bin",stdout);write(OUT/"stderr.bin",stderr)
    try:os.killpg(p.pid,0);group_absent=False
    except ProcessLookupError:group_absent=True
    cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime
    terminal={"schema":"heptatorch.adam-lowp-rankn.source-once-terminal.v1","exit_code":p.returncode,"pid":p.pid,"wait_returned":True,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(stdout),"stderr":pin(stderr),"wall_seconds":elapsed,"child_cpu_seconds":cpu,"child_maxrss_KiB":after.ru_maxrss,"process_group_absent":group_absent,"timed_out":timedout,"original_limits":{"CPU":60,"wall":90,"AS":2147483648},"hard_cgroup_qualification":False,"native_VM_Torch":False}
    terminal["status"]="PASS_SOURCE_ONLY" if p.returncode==0 and not timedout and group_absent and cpu<=60 and elapsed<=90 and not stderr else "FAIL"
    write(OUT/"TERMINAL.json",(json.dumps(terminal,indent=2,sort_keys=True)+"\n").encode())
    print(json.dumps(terminal,sort_keys=True))
    return 0 if terminal["status"]=="PASS_SOURCE_ONLY" else 1
if __name__=="__main__":raise SystemExit(main())
