#!/usr/bin/env python3
"""Capture one new process under explicit original budgets; never retry it."""
import argparse,hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
p=argparse.ArgumentParser(allow_abbrev=False)
p.add_argument("--output",type=Path,required=True)
for k in("cpu","wall","outer","memory"):p.add_argument("--"+k,type=int,required=True)
p.add_argument("argv",nargs=argparse.REMAINDER)
a=p.parse_args();args=a.argv
if args and args[0]=="--":args=args[1:]
assert args and a.cpu>0 and a.outer>a.wall and a.memory>0 and not a.output.exists()
a.output.mkdir(parents=True)
controls={x:pin(Path(x).read_bytes()) for x in args if Path(x).is_file() and str(x).endswith(".py")}
environment=dict(os.environ,LC_ALL="C",PYTHONDONTWRITEBYTECODE="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
request=dict(schema="heptatorch.lowprecision-sgd.exact-one-process.v1",argv=args,controls=controls,limits=dict(CPU=a.cpu,child_wall=a.wall,outer_wall=a.outer,AS=a.memory,nice=19),retry_count=0)
(a.output/"REQUEST.json").write_text(json.dumps(request,sort_keys=True,indent=2)+"\n")
def limit():
 resource.setrlimit(resource.RLIMIT_CPU,(a.cpu,a.cpu));resource.setrlimit(resource.RLIMIT_AS,(a.memory,a.memory));signal.alarm(a.wall);os.nice(max(0,19-os.nice(0)))
before=resource.getrusage(resource.RUSAGE_CHILDREN);start=time.monotonic();timed=False
child=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=environment,start_new_session=True,preexec_fn=limit)
try:out,err=child.communicate(timeout=a.outer)
except subprocess.TimeoutExpired:
 timed=True;os.killpg(child.pid,signal.SIGKILL);out,err=child.communicate(timeout=5)
after=resource.getrusage(resource.RUSAGE_CHILDREN)
(a.output/"stdout.bin").write_bytes(out);(a.output/"stderr.bin").write_bytes(err)
total=after.ru_utime-before.ru_utime+after.ru_stime-before.ru_stime
same=all(pin(Path(path).read_bytes())==identity for path,identity in controls.items())
terminal=dict(schema="heptatorch.lowprecision-sgd.exact-one-process-terminal.v1",argv=args,pid=child.pid,exit_code=child.returncode,outer_timeout=timed,elapsed_seconds=time.monotonic()-start,child_user_seconds=after.ru_utime-before.ru_utime,child_system_seconds=after.ru_stime-before.ru_stime,child_total_CPU_seconds=total,child_maxrss_native_units=after.ru_maxrss,stdout=pin(out),stderr=pin(err),stdout_EOF=True,stderr_EOF=True,reaped=True,retry_count=0,controls_after_equal=same,limits=request["limits"],aggregate_cgroup_qualification=False)
terminal["original_resource_gate_pass"]=not timed and child.returncode==0 and same and total<=a.cpu and terminal["elapsed_seconds"]<=a.outer
(a.output/"TERMINAL.json").write_text(json.dumps(terminal,sort_keys=True,indent=2)+"\n")
print(json.dumps(terminal,sort_keys=True),flush=True)
raise SystemExit(0 if terminal["original_resource_gate_pass"]else 1)
