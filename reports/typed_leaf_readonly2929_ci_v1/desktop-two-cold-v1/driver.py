#!/usr/bin/env python3
"""One independent desktop two-cold execution of the published2929 producer; no Torch or application gate."""
import ast,hashlib,json,os,shutil,signal,subprocess,time,traceback
from pathlib import Path
ROOT=Path('/tmp/heptatorch-readonly2929-cold-c10d-v1')
BASIS=Path('/tmp/heptatorch-readonly2929-ci-plan-c10d-v1/repository')
LOCK='tools/ci/typed_leaf_readonly2929_v1/source-lock.json'
LOCK_SHA='736b8599e3366ec1be498288be59b01db539ede9b6b4e677fd95d31b3ff23bb9'
def need(value,message):
    if not value:raise AssertionError(message)
def save(path,value):
    with path.open('x')as f:json.dump(value,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def pin(path):
    before=path.stat()
    with path.open('rb')as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    after=path.stat()
    need((before.st_dev,before.st_ino,before.st_size,before.st_mode,before.st_mtime_ns)==
         (after.st_dev,after.st_ino,after.st_size,after.st_mode,after.st_mtime_ns),'whole stable physical source')
    return dict(bytes=before.st_size,sha256=digest)
ROOT.mkdir(parents=True,exist_ok=False)
REPO=ROOT/'repository';REPO.mkdir()
result=dict(status='RUNNING',Torch_executed=False,application_HIA_executed=False)
before=None
try:
    need(pin(BASIS/LOCK)['sha256']==LOCK_SHA,'whole already materialized source lock')
    lock=json.loads((BASIS/LOCK).read_bytes());pins=lock['files']
    need(len(pins)==85,'whole fixed source population')
    free=shutil.disk_usage(ROOT).free
    memory={line.split(':')[0]:int(line.split()[1])*1024 for line in Path('/proc/meminfo').read_text().splitlines()if line.startswith(('MemTotal:','MemAvailable:','Shmem:'))}
    save(ROOT/'resource-start.json',dict(free_disk_bytes=free,memory=memory,cpu_quota_percent=100,memory_max_bytes=2147483648))
    need(free>=6*(1<<30)and memory['MemAvailable']>=3*(1<<30),'bounded cold resource floor')
    before={name:pin(BASIS/name)for name in pins};need(before==pins,'all original85 fixed sources')
    for name in [*pins,LOCK]:
        src=BASIS/name;dst=REPO/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
        need((src.stat().st_dev,src.stat().st_ino)!=(dst.stat().st_dev,dst.stat().st_ino),'independent physical source copy')
        if name.endswith('.py'):ast.parse(dst.read_bytes(),filename=name)
    need({name:pin(REPO/name)for name in pins}==pins,'all copied sources identical')
    save(ROOT/'source-inputs-before.json',before)
    argv=['/usr/bin/python3.12','-I','-S','-B',str(REPO/'tools/ci/typed_leaf_readonly2929_v1/cold.py'),
          '--repository',str(REPO),'--source-lock',str(REPO/LOCK),'--source-lock-sha256',LOCK_SHA,
          '--capsule',str(REPO/'artifacts/current_runtime/typed_leaf_hole2894_v1/parent2849-and-exact-toolchain.tar.xz'),
          '--output',str(ROOT/'build')]
    save(ROOT/'request.json',dict(argv=argv,timeout_seconds=9000,actual_cold_builds_planned=2))
    start=time.monotonic();p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    timed_out=False
    try:stdout,stderr=p.communicate(timeout=9000)
    except subprocess.TimeoutExpired:
        timed_out=True;os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate(timeout=20)
    (ROOT/'stdout').write_bytes(stdout);(ROOT/'stderr').write_bytes(stderr)
    terminal=dict(pid=p.pid,argv=argv,exit_code=p.returncode,timed_out=timed_out,stdout_EOF=True,stderr_EOF=True,
                  stdout=pin(ROOT/'stdout'),stderr=pin(ROOT/'stderr'),elapsed_seconds=time.monotonic()-start)
    save(ROOT/'terminal.json',terminal);result['terminal']=terminal
    need(p.returncode==0 and not timed_out and not stderr,'complete two-cold producer clean exit')
    report=json.loads((ROOT/'build/report.json').read_bytes())
    need(report['status']=='PASS_ACTUAL2925_AND2929_COLD_AND_COMPLETE_READERS_ONLY'and report['actual_cold_builds']==2,'entire actual cold gate')
    result.update(status='PASS_INDEPENDENT_DESKTOP2929_AND2925_COMPLETE_COLD',complete_cold_report=report)
except BaseException:
    result.update(status='FAIL_INDEPENDENT_DESKTOP2929_COLD_RETAINED',error=traceback.format_exc())
finally:
    if before is not None:
        after={name:pin(BASIS/name)for name in before}
        save(ROOT/'basis-inputs-after.json',after)
        if after!=before:
            result.update(status='FAIL_BASIS_SOURCE_MUTATION_RETAINED')
    save(ROOT/'result.json',result)
    print(json.dumps({key:result.get(key)for key in('status','Torch_executed','application_HIA_executed','terminal','error','complete_cold_report')},sort_keys=True),flush=True)
need(result['status']=='PASS_INDEPENDENT_DESKTOP2929_AND2925_COMPLETE_COLD','independent cold failed')
