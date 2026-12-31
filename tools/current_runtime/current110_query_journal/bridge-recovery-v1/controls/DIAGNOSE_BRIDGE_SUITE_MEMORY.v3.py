"""Observe the complete unchanged original3043 suite; this is not native qualification."""
import argparse,hashlib,json,os,resource,signal,subprocess,sys,time,traceback
from pathlib import Path

def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
CHILD='''import importlib.util,resource,sys,unittest
resource.setrlimit(resource.RLIMIT_CPU,(300,300))
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
p=sys.argv[1];s=importlib.util.spec_from_file_location("exact_original_bridge_fixture",p);m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(m.Original3043))
print(m.json.dumps({"schema":"heptatorch.current110.original3043.complete-local-checks.v1","status":"PASS"if r.wasSuccessful()else"FAIL","tests":r.testsRun,"checks":m.CHECKS,"checks_count":len(m.CHECKS),"actual_helper_process_records":m.PROCESS_RESULTS,"native_executed":False,"Torch_executed":False,"actual_CI_or_H_execution":False},sort_keys=True),flush=True)
raise SystemExit(0 if r.wasSuccessful() else 1)
'''

def proc_record(pid):
 result={'monotonic_seconds':time.monotonic(),'pid':pid}
 try:
  lines=Path('/proc',str(pid),'status').read_text().splitlines()
  for line in lines:
   key,_,value=line.partition(':')
   if key in ('State','VmPeak','VmSize','VmHWM','VmRSS','RssAnon','RssFile','RssShmem','VmSwap','Threads'):result[key]=value.strip()
  result['children']=Path('/proc',str(pid),'task',str(pid),'children').read_text().split()
 except FileNotFoundError:result['already_reaped_or_exited']=True
 return result

def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--test',type=Path,required=True);a.add_argument('--bytes',type=int,required=True);a.add_argument('--sha256',required=True);a.add_argument('--output',type=Path,required=True);q=a.parse_args()
 raw=q.test.read_bytes();need(pin(raw)=={'bytes':q.bytes,'sha256':q.sha256},'complete unchanged test source')
 need(not q.output.exists(),'fresh independent diagnostic output');q.output.mkdir(parents=True)
 (q.output/'RUN_ONE_FIXTURE.py').write_text(CHILD)
 parent={'cgroup':Path('/proc/self/cgroup').read_text(),'cgroup_mounts':[x for x in Path('/proc/self/mountinfo').read_text().splitlines()if ' - cgroup'in x],
  'parent_RLIMIT_AS':list(resource.getrlimit(resource.RLIMIT_AS)),'parent_RLIMIT_CPU':list(resource.getrlimit(resource.RLIMIT_CPU)),
  'meminfo':{k:v.strip() for k,_,v in (x.partition(':')for x in Path('/proc/meminfo').read_text().splitlines())if k in ('MemTotal','MemAvailable','SwapTotal','SwapFree')}}
 argv=[sys.executable,'-I','-S','-B',str(q.output/'RUN_ONE_FIXTURE.py'),str(q.test)]
 rows=[];start=time.monotonic();timed_out=False;usage=None;error=None;child=None
 with (q.output/'stdout.log').open('xb')as out,(q.output/'stderr.log').open('xb')as err,open('/dev/null','rb')as incoming:
  child=subprocess.Popen(argv,stdin=incoming,stdout=out,stderr=err,start_new_session=True,close_fds=True)
  try:
   while True:
    rows.append(proc_record(child.pid));pid,status,ru=os.wait4(child.pid,os.WNOHANG)
    if pid:
     child.returncode=os.waitstatus_to_exitcode(status);usage=ru;break
    if time.monotonic()-start>300:
     timed_out=True;os.killpg(child.pid,signal.SIGKILL);_,status,usage=os.wait4(child.pid,0);child.returncode=os.waitstatus_to_exitcode(status);break
    time.sleep(.05)
  except BaseException as exc:
   error=repr(exc)
   try:os.killpg(child.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   try:_,status,usage=os.wait4(child.pid,0);child.returncode=os.waitstatus_to_exitcode(status)
   except ChildProcessError:pass
 report={'schema':'heptatorch.original3043.local-fixture-memory-observation.v1','test_source':{'path':str(q.test),**pin(raw)},'selected_test':'complete unchanged Original3043 class',
  'argv':argv,'parent_observations':parent,'child_resources':{'CPU_seconds':300,'AS_bytes':4294967296,'outer_wall_seconds':300},'returncode':child.returncode,'timed_out':timed_out,'elapsed_seconds':time.monotonic()-start,
  'usage':None if usage is None else {'user_seconds':usage.ru_utime,'system_seconds':usage.ru_stime,'maximum_RSS_KiB':usage.ru_maxrss,'minor_faults':usage.ru_minflt,'major_faults':usage.ru_majflt},
  'process_samples':rows,'error':error,'full_test_source_unchanged':q.test.read_bytes()==raw,'native_executed':False,'qualification':None,'signal_cause':'not inferred from signal alone'}
 report['streams']={n:pin((q.output/n).read_bytes()) for n in ('stdout.log','stderr.log')}
 b=enc(report);(q.output/'REPORT.json').write_bytes(b);need((q.output/'REPORT.json').read_bytes()==b,'entire observation readback')
 print(json.dumps({k:report[k]for k in ('returncode','timed_out','elapsed_seconds','usage','streams')},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
