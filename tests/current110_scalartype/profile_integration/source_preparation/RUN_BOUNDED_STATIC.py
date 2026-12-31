#!/usr/bin/env python3
"""Capture bounded local checks without claiming a CI aggregate resource gate."""
import hashlib,json,os,resource,signal,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
scope=Path('/dev/shm/heptatorch-scalartype-selector-original-scope-v1')
name=sys.argv[1]
if name=='selector':argv=[sys.executable,'-I','-S','-B',str(HERE/'CHECK_STATIC_SELECTOR.py'),str(scope),str(HERE/'static-selector-actual/result')]
elif name=='framework25':argv=[sys.executable,'-I','-S','-B',str(scope/'tests/check_acceptance_contracts.py')]
else:raise ValueError('fixed local check')
out=HERE/('static-'+name+'-actual');out.mkdir(parents=True,exist_ok=False)
def limit():
    os.setsid();os.nice(19-os.getpriority(os.PRIO_PROCESS,0));resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
start=time.monotonic();process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=scope,env={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1'},preexec_fn=limit)
error=None
try:stdout,stderr=process.communicate(timeout=60)
except BaseException:
    error=traceback.format_exc();os.killpg(process.pid,signal.SIGKILL);stdout,stderr=process.communicate(timeout=10)
for channel,raw in [('stdout',stdout),('stderr',stderr)]:
    with (out/('child.'+channel)).open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    assert (out/('child.'+channel)).read_bytes()==raw
report={'argv':argv,'cwd':str(scope),'pid':process.pid,'exit_code':process.returncode,'stdout':pin(stdout),'stderr':pin(stderr),'stdout_EOF':True,'stderr_EOF':True,'child_reaped':True,'elapsed_seconds':time.monotonic()-start,'error':error,'local_bound':{'cpu_seconds':30,'wall_seconds':60,'RLIMIT_AS_bytes':536870912,'nice':19},'aggregate_cgroup_resource_admission_claimed':False,'current110_complete_native_contract_claimed':False}
raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(out/'PROCESS.json').write_bytes(raw);assert (out/'PROCESS.json').read_bytes()==raw
print(json.dumps(report,sort_keys=True));raise SystemExit(int(process.returncode!=0 or error is not None))
