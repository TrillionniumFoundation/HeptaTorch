import hashlib,json,os,resource,signal,stat,sys,time,traceback,types
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-precision-capacity-applications-v2')
REPO=Path('/home/runner/work/HeptaTorch/HeptaTorch')
RUN=Path('/home/runner/work/_temp/heptatorch-current110-capacity-52890534942-1')
HEAD='e87b1aa09c82c3008b2cc6cc9624d9a6e54caed8'
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pairs(p):
 d={}
 for k,v in p:
  need(k not in d,'duplicate field');d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def version(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
WATCH={};READS=0
def observe(p):
 global READS
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(q.is_symlink()for q in(p,*p.parents)),'ordinary full input');b=p.read_bytes();need(version(s)==version(p.lstat())and len(b)==s.st_size,'entire stable local read')
 row=dict(path=str(p),**pin(b));v=(row,version(s));need(str(p)not in WATCH or WATCH[str(p)]==v,'one observed local version');WATCH[str(p)]=v;READS+=1;return row,b
def read(row):
 r,b=observe(row['path']);need(row==r,'exact declared actual input');return b
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CPU,(90,90));signal.alarm(120)
started=time.monotonic();cpu=time.process_time();result=dict(schema='heptatorch.capacity-applications.actual-local-admission.v2',status='FAIL',native_execution=False,CI_application_executed=False,original_genuine_CI='52890534942',original_document_bytes_unchanged=True,local_resource_limits=dict(rlimit_as_bytes=536870912,cpu_seconds=90,alarm_seconds=120,not_a_cgroup_MemoryMax_measurement=True))
code=1
try:
 path=REPO/'tools/current_runtime/current110_capacity_apps/CI_ADMISSION.py';row,raw=observe(path)
 A=types.ModuleType('_actual_capacity_ci_admission');A.__file__=str(path);A.__dict__.update(need=need,pin=pin,enc=enc,parse=parse,Path=Path)
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),A.__dict__)
 lock,actual=A.ci_locks(observe,RUN/'capacity-prepare/result/package',RUN/'capacity-native/result/REPORT.json',RUN/'capacity-machine/result/REPORT.json',HEAD)
 result['lock']=lock;result['actual']=actual
 fact=A.api_verify_ci_endpoint(read,lock,actual)
 need(fact['units_decoded']==64 and fact['processes']==65 and fact['all64_views_and_whole_stack_recomputed']is True and fact['whole_link_request_equal']is True,'whole original machine gate recomputed')
 result.update(status='PASS_COMPLETE_REAL_CI_ENDPOINT_LOCAL_READONLY_REPLAY',admission=fact);code=0
except BaseException as e:result.update(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
finally:
 signal.alarm(0);result.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,whole_reads=READS,watched_inputs={p:r for p,(r,v)in WATCH.items()})
 out=ROOT/'LOCAL_ENDPOINT_ACTUAL.v2.json'
 with out.open('xb')as f:f.write(enc(result))
 print(json.dumps({k:result.get(k)for k in('status','error_type','error','elapsed_seconds','cpu_seconds','maxrss_kib','whole_reads')},sort_keys=True))
raise SystemExit(code)
