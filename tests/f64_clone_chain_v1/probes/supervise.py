#!/usr/bin/env python3
"""Explicit bounded new semantic-probe supervisor, independent of any formal gate."""
from pathlib import Path
import hashlib,json,os,resource,shutil,subprocess,sys,time
BASE=Path('/tmp/HeptaTorch-f64clone-chain-gap-v1')
name=sys.argv[1];argv=sys.argv[2:]
out=BASE/(name+'-process');out.mkdir(parents=True,exist_ok=False)
def memory():return next(int(x.split()[1])*1024 for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:'))
def usage():
 return sum(p.stat().st_size for p in BASE.rglob('*') if p.is_file())
def rss_tree(root):
 total=0;pids={root}
 for ignored in range(12):
  newer=set(pids)
  for p in list(pids):
   try:
    newer.update(int(x) for x in Path('/proc/%d/task/%d/children'%(p,p)).read_text().split())
   except FileNotFoundError:pass
  if newer==pids:break
  pids=newer
 for p in pids:
  try:total+=int(Path('/proc/%d/statm'%p).read_text().split()[1])*os.sysconf('SC_PAGE_SIZE')
  except (FileNotFoundError,ProcessLookupError):pass
 return total
initial={'disk_free':shutil.disk_usage(BASE).free,'mem_available':memory(),'owned_bytes':usage()}
(out/'request.json').write_text(json.dumps({'argv':argv,'initial':initial,'startup_disk':900000000,'startup_mem':2<<30,'running_disk':512<<20,'running_mem':2<<30,'new_output_cap':24<<20,'timeout_seconds':60},sort_keys=True,indent=2)+'\n')
assert initial['disk_free']>=900000000 and initial['mem_available']>=2<<30
env={'PATH':os.environ.get('PATH','/usr/bin:/bin'),'LANG':'C.UTF-8','LC_ALL':'C.UTF-8',
     'ATEN_CPU_CAPABILITY':'avx2','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'}
start=time.monotonic();samples=[];violation=None
with (out/'stdout').open('xb') as stdout,(out/'stderr').open('xb') as stderr:
 p=subprocess.Popen(argv,stdout=stdout,stderr=stderr,stdin=subprocess.DEVNULL,env=env,start_new_session=True)
 while p.poll() is None:
  sample={'elapsed':time.monotonic()-start,'disk_free':shutil.disk_usage(BASE).free,'mem_available':memory(),'rss':rss_tree(p.pid),'new_output_bytes':usage()-initial['owned_bytes']}
  samples.append(sample)
  if sample['disk_free']<512<<20 or sample['mem_available']<2<<30 or sample['new_output_bytes']>24<<20 or sample['elapsed']>60:
   violation=sample;p.terminate();break
  time.sleep(.1)
 try:code=p.wait(timeout=10)
 except subprocess.TimeoutExpired:p.kill();code=p.wait()
report={'status':'PASS_PROCESS_CAPTURE' if code==0 and violation is None else 'FAIL_PROCESS_CAPTURE','exit_code':code,'elapsed':time.monotonic()-start,'violation':violation,'samples':samples,
        'peak_owned_RSS':max((s['rss'] for s in samples),default=0),'stdout_EOF':True,'stderr_EOF':True}
for stream in ('stdout','stderr'):
 raw=(out/stream).read_bytes();report[stream]={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
(out/'process.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='samples'}))
raise SystemExit(0 if report['status']=='PASS_PROCESS_CAPTURE' else 1)

