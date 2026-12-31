#!/usr/bin/env python3
"""Run the unchanged original12 pure bridge tests under a bounded local envelope."""
import hashlib,json,os,resource,signal,subprocess,sys,time
from pathlib import Path
ROOT=Path('/tmp/heptatorch-capacity-souget-compact-zero-formal-v1')
PACKAGE=Path('/tmp/heptatorch-capacity-souget-compact-zero-formal-v1/formal-combined/package')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def limits():
    os.setsid();resource.setrlimit(resource.RLIMIT_CPU,(240,240));resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
def main():
    out=ROOT/'actual-original-bridge-checks';assert not out.exists();out.mkdir()
    source=PACKAGE/'tests/current110_capacity_souget_compact_zero/test_adapter.py';before=source.read_bytes();argv=[sys.executable,'-I','-S','-B',str(source)]
    start=time.monotonic();timeout=False
    with (out/'stdout.log').open('xb')as so,(out/'stderr.log').open('xb')as se,(Path('/dev/null')).open('rb')as null:
        p=subprocess.Popen(argv,cwd=PACKAGE,stdin=null,stdout=so,stderr=se,preexec_fn=limits)
        try:p.wait(timeout=290)
        except subprocess.TimeoutExpired:timeout=True;os.killpg(p.pid,signal.SIGKILL);p.wait()
    stdout=(out/'stdout.log').read_bytes();stderr=(out/'stderr.log').read_bytes();assert source.read_bytes()==before
    report={'schema':'heptatorch.owner-bulk-v10.original-bridge-local-execution.v1','argv':argv,'cwd':str(PACKAGE),'source':pin(before),'local_envelope':{'cpu_seconds':240,'wall_seconds':290,'address_space_bytes':4*1024**3},'elapsed_seconds':time.monotonic()-start,'exit_code':p.returncode,'timed_out':timeout,'stdout':pin(stdout),'stderr':pin(stderr),'original_numerical_budgets_changed':False,'native_or_CI_qualification':None}
    if p.returncode==0 and not timeout:
        actual=json.loads(stdout);assert actual['status']=='PASS'and actual['tests']==12 and actual['checks_count']==91 and not actual['native_executed']and not actual['Torch_executed'];report['actual_test_report']=actual;report['status']='PASS_ORIGINAL12_AND91_PURE_CHECKS_ONLY'
    else:report['status']='FAIL_LOCAL_CHECKS'
    (out/'PROCESS.json').write_bytes(enc(report));print(json.dumps({'status':report['status'],'exit_code':p.returncode,'elapsed_seconds':report['elapsed_seconds'],'report':pin(enc(report))},sort_keys=True));raise SystemExit(p.returncode or int(timeout))
if __name__=='__main__':main()
