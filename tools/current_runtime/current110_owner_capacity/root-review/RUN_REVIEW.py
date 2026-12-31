#!/usr/bin/env python3
import hashlib,json,os,resource,signal,subprocess,time
from pathlib import Path
ROOT=Path(__file__).parent
FIXTURE=Path('/dev/shm/heptatorch-owner-v9-capacity-boundaries-v1/fixture-repo')
LEDGER=Path('/workspace/heptatorch-precision-owner-capacity-v1/CI_INTEGRATION_DELIVERY_LEDGER.json')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(name,v):
    p=ROOT/name
    with p.open('xb')as f:f.write(enc(v))
    return pin(p.read_bytes())
def need(v,s):
    if not v:raise AssertionError(s)
expected=json.loads((ROOT/'EXPECTED.json').read_bytes())
raw=LEDGER.read_bytes()
need(pin(raw)=={k:expected['ledger'][k]for k in('bytes','sha256')},'whole Git-read ledger')
need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==expected['ledger']['sha'],'whole Git object')
observed=[]
for r in expected['files']:
    p=Path(r['path'])
    need(p.is_file()and not p.is_symlink(),'ordinary delivery file')
    b=p.read_bytes();need(pin(b)=={k:r[k]for k in('bytes','sha256')},'whole delivery '+str(p))
    need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob_sha1'],'whole Git '+str(p))
    if r['kind']=='install':
        f=FIXTURE/r['install_path']
        need(f.is_file()and not f.is_symlink()and f.read_bytes()==b,'same actual installed fixture '+r['install_path'])
    observed.append(r)
need(len(observed)==116 and sum(r['bytes']for r in observed)==3151821,'whole116 population')
save('INPUTS.json',dict(schema='heptatorch.root.owner-capacity-ci.actual-inputs.v1',files=observed,whole_all116_Git_and_local_equal=True))
command=['python3','-I','-S','-B',str(FIXTURE/'tests/current110_owner_capacity/test_integration.py'),'--repo',str(FIXTURE),'--output',str(ROOT/'REPORT.json')]
def limit():
    os.setsid();resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(19)
start=time.monotonic();cpu=resource.getrusage(resource.RUSAGE_CHILDREN)
with (ROOT/'stdout.log').open('xb')as out,(ROOT/'stderr.log').open('xb')as err:
    p=subprocess.Popen(command,cwd='/tmp',stdout=out,stderr=err,preexec_fn=limit)
    timed_out=False
    try:code=p.wait(timeout=90)
    except subprocess.TimeoutExpired:
        timed_out=True;os.killpg(p.pid,signal.SIGKILL);code=p.wait()
end=resource.getrusage(resource.RUSAGE_CHILDREN);elapsed=time.monotonic()-start
process=dict(schema='heptatorch.root.owner-capacity-ci.actual-process.v1',argv=command,exit_code=code,timeout=timed_out,elapsed_seconds=elapsed,cpu_user_seconds=end.ru_utime-cpu.ru_utime,cpu_system_seconds=end.ru_stime-cpu.ru_stime,maxrss_kib=end.ru_maxrss,
    bounds=dict(cpu_seconds=60,wall_seconds=90,address_space_bytes=2147483648,nice=19,actual_cgroup_claimed=False),stdout=pin((ROOT/'stdout.log').read_bytes()),stderr=pin((ROOT/'stderr.log').read_bytes()),native_executed=False)
save('PROCESS.json',process)
need(code==0 and not timed_out and not(ROOT/'stderr.log').read_bytes(),'original full preflight exit0')
report=json.loads((ROOT/'REPORT.json').read_bytes())
original=json.loads(Path('/workspace/heptatorch-precision-owner-capacity-v1/integration-test-v4.json').read_bytes())
for value in(report,original):value.pop('elapsed_seconds')
need(report==original,'every original report field except measured elapsed seconds')
need(report['check_groups']==14 and len(report['files'])==61,'complete original14/61')
need(report['actual_native_build']is None and report['actual_machine64']is None and report['actual_applications']is None and report['full_SOURCE_admission']is None and report['native_executed']is False,'qualification remains open')
for r in observed:
    need(pin(Path(r['path']).read_bytes())=={k:r[k]for k in('bytes','sha256')},'whole delivery unchanged')
    if r['kind']=='install':need(pin((FIXTURE/r['install_path']).read_bytes())=={k:r[k]for k in('bytes','sha256')},'whole installed controls unchanged')
result=dict(schema='heptatorch.root.owner-capacity-ci.actual-review.v1',status='PASS_ORIGINAL_FULL_SOURCE_AND_CI_PREFLIGHT',ledger=expected['ledger'],complete_files=116,complete_bytes=3151821,original_check_groups=14,installed_controls=61,whole_original_report_equal_except_elapsed=True,all_inputs_after_equal=True,process=pin((ROOT/'PROCESS.json').read_bytes()),report=pin((ROOT/'REPORT.json').read_bytes()),native_qualification=None,full_SOURCE=None,original32=None)
save('REVIEW.json',result)
print(json.dumps(dict(status=result['status'],elapsed_seconds=elapsed,whole_original_report_equal_except_elapsed=True),sort_keys=True))
