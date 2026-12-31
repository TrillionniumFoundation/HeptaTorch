#!/usr/bin/env python3
"""Run the full pair regression with local bounds and retain complete process evidence."""
import argparse,hashlib,json,os,resource,signal,subprocess,sys,time,traceback
from pathlib import Path
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def bounds():
    os.setsid();os.nice(19-os.getpriority(os.PRIO_PROCESS,0));resource.setrlimit(resource.RLIMIT_CPU,(1500,1500));resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--repository',type=Path,required=True);p.add_argument('--r53-root',type=Path,required=True);p.add_argument('--current-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);repository=a.repository.resolve(strict=True)
argv=[sys.executable,'-I','-S','-B',str(Path(__file__).with_name('CHECK_PROFILE_PAIR_REGRESSIONS.py')),'--repository',str(repository),'--r53-root',str(a.r53_root.resolve(strict=True)),'--current-root',str(a.current_root.resolve(strict=True)),'--output',str(out/'result')]
environment={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1'};start=time.monotonic();child=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=repository,env=environment,preexec_fn=bounds);error=None
try:stdout,stderr=child.communicate(timeout=1800)
except BaseException:error=traceback.format_exc();os.killpg(child.pid,signal.SIGKILL);stdout,stderr=child.communicate(timeout=10)
for name,raw in [('child.stdout',stdout),('child.stderr',stderr)]:
    with (out/name).open('xb') as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
    assert (out/name).read_bytes()==raw
report={'schema':'heptatorch.scalartype.full-pair-regression-process.v1','argv':argv,'cwd':str(repository),'environment':environment,'pid':child.pid,'exit_code':child.returncode,'elapsed_seconds':time.monotonic()-start,'stdout':pin(stdout),'stderr':pin(stderr),'stdout_EOF':True,'stderr_EOF':True,'child_reaped':True,'error':error,'local_bound':{'cpu_seconds':1500,'outer_seconds':1800,'RLIMIT_AS_bytes':4294967296,'nice':19},'local_RLIMIT_AS_is_aggregate_CI_MemoryMax':False,'new_native_execution':False,'new_reference_execution':False}
raw=enc(report);(out/'PROCESS.json').write_bytes(raw);assert (out/'PROCESS.json').read_bytes()==raw;print(json.dumps(report,sort_keys=True));raise SystemExit(int(child.returncode!=0 or error is not None))
