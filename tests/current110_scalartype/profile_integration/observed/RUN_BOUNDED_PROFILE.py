#!/usr/bin/env python3
"""Capture a local full evidence readback; the actual CI resource gate is separate."""
import argparse,hashlib,json,os,resource,signal,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(allow_abbrev=False)
parser.add_argument('--root',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
parser.add_argument('--script',choices=('CHECK_OBSERVED_CURRENT110.py','CHECK_PROFILE_REGRESSIONS.py','CHECK_COMPLETE_PROOF.py'),default='CHECK_OBSERVED_CURRENT110.py')
args=parser.parse_args();root=args.root.resolve(strict=True);out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
argv=[sys.executable,'-I','-S','-B',str(HERE/args.script),'--root',str(root),'--output',str(out/'result')]
def limit():
    os.setsid();os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
    resource.setrlimit(resource.RLIMIT_CPU,(1500,1500));resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
environment={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1'}
start=time.monotonic();process=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=root,env=environment,preexec_fn=limit)
error=None;timed_out=False
try:stdout,stderr=process.communicate(timeout=1800)
except BaseException:
    error=traceback.format_exc();timed_out=True;os.killpg(process.pid,signal.SIGKILL);stdout,stderr=process.communicate(timeout=10)
for channel,raw in [('stdout',stdout),('stderr',stderr)]:
    with (out/('child.'+channel)).open('xb') as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
    assert (out/('child.'+channel)).read_bytes()==raw
report={'schema':'heptatorch.scalartype.profile-local-readback-process.v1','argv':argv,'cwd':str(root),'environment':environment,'pid':process.pid,'exit_code':process.returncode,'stdout':pin(stdout),'stderr':pin(stderr),'stdout_EOF':True,'stderr_EOF':True,'child_reaped':True,'elapsed_seconds':time.monotonic()-start,'error':error,'timed_out':timed_out,'local_bound':{'cpu_seconds':1500,'outer_wall_seconds':1800,'RLIMIT_AS_bytes':4294967296,'nice':19},'local_RLIMIT_AS_is_aggregate_memory_limit':False,'aggregate_CI_resources_verified_from_actual_capture_by_original_predicates':True,'new_native_or_reference_execution':False}
raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();(out/'PROCESS.json').write_bytes(raw);assert (out/'PROCESS.json').read_bytes()==raw
print(json.dumps(report,sort_keys=True));raise SystemExit(int(process.returncode!=0 or error is not None))
