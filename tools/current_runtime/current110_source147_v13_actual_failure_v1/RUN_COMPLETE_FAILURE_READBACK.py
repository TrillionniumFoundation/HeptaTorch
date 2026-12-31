"""Capture a bounded pure readback of the complete observed v13 failure."""
from pathlib import Path
import hashlib,json,os,resource,signal,subprocess,sys,time

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'failure-readback-process'
OUT.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(name,value):
    b=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
    with (OUT/name).open('xb') as f:f.write(b)
def limits():
    os.setsid()
    resource.setrlimit(resource.RLIMIT_CPU,(15,15))
    resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
    signal.alarm(30)
args=[sys.executable,'-I','-S','-B',str(ROOT/'CHECK_COMPLETE_FAILED_RUN.v13.py')]
start=time.monotonic()
save('START.json',dict(args=args,cwd=str(ROOT),cpu_seconds=15,alarm_seconds=30,
                     outer_seconds=35,address_space_bytes=268435456,
                     purpose='Pure complete retained failure readback; no SOURCE or model execution.'))
with (OUT/'stdout.txt').open('xb') as stdout,(OUT/'stderr.txt').open('xb') as stderr:
    child=subprocess.Popen(args,cwd=ROOT,stdout=stdout,stderr=stderr,preexec_fn=limits)
    timed_out=False
    try:exit_code=child.wait(timeout=35)
    except subprocess.TimeoutExpired:
        timed_out=True;os.killpg(child.pid,signal.SIGKILL);exit_code=child.wait()
usage=resource.getrusage(resource.RUSAGE_CHILDREN)
report=dict(schema='heptatorch.source147.v13.complete-failure-readback-process.v1',
            exit_code=exit_code,timed_out=timed_out,elapsed_seconds=time.monotonic()-start,
            child_user_seconds=usage.ru_utime,child_system_seconds=usage.ru_stime,
            child_maxrss_KiB=usage.ru_maxrss,pid=child.pid,
            stdout=pin((OUT/'stdout.txt').read_bytes()),stderr=pin((OUT/'stderr.txt').read_bytes()),
            cpu_seconds=15,alarm_seconds=30,outer_seconds=35,address_space_bytes=268435456,
            no_SOURCE_or_model_execution=True)
save('TERMINAL.json',report)
print(json.dumps(report,sort_keys=True))
if exit_code!=0 or timed_out:raise SystemExit(1)
