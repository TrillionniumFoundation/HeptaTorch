"""Capture every original fixture and the new real-process readiness boundaries."""
from pathlib import Path
import hashlib,json,os,resource,signal,subprocess,sys,time
W=Path(__file__).resolve().parent;OUT=W/'local-verification';OUT.mkdir(exist_ok=False)
CASES=[('TEST_RETRY_V14.py','ACTUAL_LOCAL_CHECKS_ORIGINAL26.json',26),
 ('TEST_QUERY_CONTEXT_LIFETIME.py','QUERY_CONTEXT_LIFETIME_CHECKS.json',18),
 ('TEST_CHILD_PREPARED_LIFETIME.py','CHILD_PREPARED_LIFETIME_CHECKS.json',12),
 ('TEST_PARENT_PREPARED_LIFETIME.py','PARENT_PREPARED_LIFETIME_CHECKS.json',2),
 ('TEST_QUERY_CORE_SCHEDULE.py','QUERY_CORE_SCHEDULE_CHECKS.json',3),
 ('TEST_PRE_FORK_GC_SHARING.py','PRE_FORK_GC_SHARING_CHECKS.json',4),
 ('TEST_OWNED_READY_WAIT.py','OWNED_READY_WAIT_CHECKS.json',8)]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(path,value):
 b=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
 with path.open('xb')as f:f.write(b)
def limits():
 os.setsid();resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
prior=W/'OWNED_READY_WAIT_CHECKS.json'
if prior.exists():
 target=W/'audit-history/OWNED_READY_WAIT_CHECKS.initial.json';target.parent.mkdir(exist_ok=True)
 with target.open('xb')as f:f.write(prior.read_bytes())
rows=[]
for index,(script,report,count)in enumerate(CASES):
 root=OUT/('%02d'%index);root.mkdir();args=[sys.executable,'-I','-S','-B',str(W/script)];started=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
 save(root/'START.json',dict(args=args,controller=pin((W/script).read_bytes()),cpu_seconds=15,alarm_seconds=30,outer_seconds=35,address_space_bytes=268435456,expected_check_count=count))
 with (root/'stdout.txt').open('xb')as so,(root/'stderr.txt').open('xb')as se:
  child=subprocess.Popen(args,cwd=W,stdout=so,stderr=se,preexec_fn=limits);timeout=False
  try:code=child.wait(timeout=35)
  except subprocess.TimeoutExpired:timeout=True;os.killpg(child.pid,signal.SIGKILL);code=child.wait()
 after=resource.getrusage(resource.RUSAGE_CHILDREN)
 terminal=dict(script=script,exit_code=code,timed_out=timeout,elapsed_seconds=time.monotonic()-started,
  children_user_seconds=after.ru_utime-before.ru_utime,children_system_seconds=after.ru_stime-before.ru_stime,
  cumulative_children_maxrss_KiB=after.ru_maxrss,pid=child.pid,stdout=pin((root/'stdout.txt').read_bytes()),stderr=pin((root/'stderr.txt').read_bytes()))
 save(root/'TERMINAL.json',terminal);rows.append(terminal)
 if code or timeout:raise AssertionError((script,terminal))
 result=json.loads((root/'stdout.txt').read_bytes());assert result['check_count']==count and all(r['pass_']for r in result['checks'])
 if script=='TEST_RETRY_V14.py':save(W/report,result)
 else:assert json.loads((W/report).read_bytes())==result
 print(json.dumps(dict(script=script,checks=count,exit_code=code,elapsed_seconds=terminal['elapsed_seconds'])),flush=True)
save(W/'COMPLETE_LOCAL_VERIFICATION.json',dict(schema='heptatorch.source147.v14.complete-local-fixture-processes.v1',status='PASS_ALL73_ORIGINAL_AND_ADDITIONAL_CHECKS',processes=rows,check_count=sum(n for s,r,n in CASES),SOURCE_executed=False,original32_executed=False,full_SOURCE_admission=None))
