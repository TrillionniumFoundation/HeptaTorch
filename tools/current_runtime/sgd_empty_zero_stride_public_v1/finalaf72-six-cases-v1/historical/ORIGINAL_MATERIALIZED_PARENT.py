#!/usr/bin/env python3
"""One bounded child; retain original streams and terminal without automatic retry."""
import argparse,hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
WORKER={"bytes":19158,"sha256":"694646fcbe0e303420b896550e5a0ebec580a8dc74c9cc77e5ecaadcbf51fbc2"}
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def put(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--case',type=int,choices=range(6),required=True);a.add_argument('--label',required=True);args=a.parse_args()
if not args.label or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789-_' for c in args.label):raise ValueError('simple fresh label')
worker=ROOT/'RUN_PUBLIC_LAYOUT_CASE.py'
if pin(worker.read_bytes())!=WORKER:raise ValueError('complete fixed worker')
out=ROOT/'new-cases'/args.label;out.mkdir(parents=True,exist_ok=False)
command=[sys.executable,'-I','-S','-B',str(worker),'--case',str(args.case),'--output',str(out/'result')]
request={'schema':'heptatorch.empty-gradient-layout.bounded-process-request.v2','case':args.case,'label':args.label,'argv':command,'worker':WORKER,'outer_seconds':150,'CPU_seconds':90,'alarm_seconds':120,'AS_bytes':2147483648,'aggregate_cgroup_qualification':False,'old_process_identity_inherited':False}
put(out/'REQUEST.json',request)
start=time.monotonic();prior=resource.getrusage(resource.RUSAGE_CHILDREN)
p=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
timed=False
try:stdout,stderr=p.communicate(timeout=150)
except subprocess.TimeoutExpired:
    timed=True;os.killpg(p.pid,signal.SIGTERM)
    try:stdout,stderr=p.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate()
(out/'stdout.original.log').write_bytes(stdout);(out/'stderr.original.log').write_bytes(stderr)
after=resource.getrusage(resource.RUSAGE_CHILDREN);cpu=after.ru_utime+after.ru_stime-prior.ru_utime-prior.ru_stime
try:os.killpg(p.pid,0);gone=False
except ProcessLookupError:gone=True
rpath=out/'result/REPORT.json';report_raw=rpath.read_bytes() if rpath.exists() else None
terminal={'schema':'heptatorch.empty-gradient-layout.actual-process-terminal.v2','case':args.case,'label':args.label,'exit_code':p.returncode,'outer_timeout':timed,'outer_elapsed_seconds':time.monotonic()-start,'child_CPU_seconds':cpu,'stdout':pin(stdout),'stderr':pin(stderr),'stdout_EOF':True,'stderr_EOF':True,'child_reaped':True,'process_group_gone':gone,'original_worker_cpu_bound_satisfied':cpu<=90,'report':pin(report_raw) if report_raw is not None else None,'worker':WORKER,'program':pin(Path(__file__).read_bytes()),'new_attempt_started':False,'Core_grant':False,'full_SOURCE_admission':None}
put(out/'TERMINAL.json',terminal)
print(stdout.decode(),end='');print(stderr.decode(),end='',file=sys.stderr);print(json.dumps(terminal,sort_keys=True),flush=True)
raise SystemExit(0 if p.returncode==0 and not timed and gone and cpu<=90 else 1)

