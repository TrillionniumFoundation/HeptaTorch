#!/usr/bin/env python3
"""Real pipe lifecycle tests; resource snapshots are explicit test fixtures, not qualification."""
import copy,ctypes,hashlib,importlib.util,json,os,signal,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
EXPECTED=dict(bytes=24176,sha256='966e840c14abb23fde7d44308f1a764b4705024d351736d352ca4ef94d372b47')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(x,m):
 if not x:raise AssertionError(m)
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
def main():
 start=time.monotonic();need(pin((ROOT/'RUN_ONCE.py').read_bytes())==EXPECTED,'exact frozen source')
 spec=importlib.util.spec_from_file_location('tested_runner',ROOT/'RUN_ONCE.py');M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
 O=ROOT/'actual-v1';need(not O.exists(),'fresh output');O.mkdir()
 saved={k:os.environ.get(k)for k in('GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT')};os.environ.update(GITHUB_RUN_ID='999999',GITHUB_RUN_ATTEMPT='1')
 ref=dict(pid=os.getpid(),path='/sys/fs/cgroup/system.slice/hepta-owner-fusion-999999-1.service',unified_path='/system.slice/hepta-owner-fusion-999999-1.service',identity=dict(device=99,inode=37),nice=0,members=[os.getpid()],groups=[dict(relative_path='.',pids=[os.getpid()])])
 ref.update({'memory.max':'4294967296\n','memory.current':'1048576\n','memory.peak':'2097152\n','memory.events':'low 0\nhigh 0\nmax 0\noom 0\noom_kill 0\noom_group_kill 0\n','cpu.max':'max 100000\n'})
 positive=M.check_resources(ref,copy.deepcopy(ref),idle=True);rejected=[]
 variants={'path':['/sys/fs/cgroup/elsewhere.service'],'unified_path':['/elsewhere.service'],'identity':[dict(device=99,inode=38)],'pid':[os.getpid()+1],'memory.max':['2147483648\n','8589934592\n','max\n'],'cpu.max':['10000 100000\n','max 200000\n','max\n'],'nice':[19],'memory.current':['4294967297\n','unknown\n'],'memory.peak':['4294967297\n'],'memory.events':[ref['memory.events'].replace(k+' 0',k+' 1')for k in('max','oom','oom_kill','high')]+[ref['memory.events'].replace('oom_kill 0\n',''),ref['memory.events']+'oom 0\n',ref['memory.events'].replace('max 0','max x')],'members':[[],[os.getpid(),os.getpid()+1]],'groups':[[dict(relative_path='.',pids=[os.getpid()]),dict(relative_path='child',pids=[os.getpid()+1])]]}
 for key,values in variants.items():
  for i,value in enumerate(values):
   observed=copy.deepcopy(ref);observed[key]=value
   try:M.check_resources(ref,observed,idle=True)
   except (AssertionError,ValueError,KeyError)as e:rejected.append(dict(field=key,variant=i,error=str(e)))
   else:raise AssertionError('accepted changed resource '+key)
 for path in('/sys/fs/cgroup/system.slice/other.service','/sys/fs/cgroup'):
  bad=copy.deepcopy(ref);bad['path']=path
  try:M.check_resources(bad,bad,idle=True)
  except AssertionError as e:rejected.append(dict(field='unowned-service',value=path,error=str(e)))
  else:raise AssertionError('accepted unowned service')
 libc=ctypes.CDLL(None,use_errno=True);old=ctypes.c_int()
 need(libc.prctl(37,ctypes.byref(old),0,0,0)==0 and libc.prctl(36,1,0,0,0)==0,'harness owns orphaned test descendants')
 phases=[];cases=[];childfile=None
 def observed():
  result=copy.deepcopy(ref)
  if childfile is not None and childfile.is_file():
   pid=int(childfile.read_text())
   try:os.kill(pid,0)
   except ProcessLookupError:pass
   else:result['members'].append(pid);result['groups'][0]['pids'].append(pid)
  return result
 def cleanup(reference):
  if childfile is None or not childfile.is_file():return []
  pid=int(childfile.read_text())
  try:os.kill(pid,signal.SIGKILL)
  except ProcessLookupError:pass
  try:os.waitpid(pid,0)
  except ChildProcessError:pass
  return[pid]
 M.cgroup=observed;M.terminate_owned=cleanup
 fixtures=[
 ('binary-pipes',3.0,False,"import os\nos.write(1,b'complete\\x00stdout\\xff\\n')\nos.write(2,b'complete stderr\\n')\n"),
 ('nonzero-exit',3.0,True,"import os\nos.write(1,b'failed-output\\n')\nos.write(2,b'failed-error\\n')\nraise SystemExit(7)\n"),
 ('direct-timeout',0.4,True,"import os,time\nos.write(1,b'before-timeout\\n')\ntime.sleep(30)\n"),
 ('escaped-descendant',0.7,True,"import os,time\nfrom pathlib import Path\np=os.fork()\nif p:\n Path('descendant.pid').write_text(str(p))\n os._exit(0)\nos.setsid()\nf=os.open('/dev/null',os.O_WRONLY)\nos.dup2(f,1);os.dup2(f,2)\ntime.sleep(30)\n")]
 try:
  for name,limit,refuse,body in fixtures:
   script=O/(name+'.py');put(script,body.encode());work=O/name;work.mkdir();childfile=work/'descendant.pid'if name=='escaped-descendant'else None
   failure=None;n=len(phases)
   try:M.run_phase(name,[script],limit,work,ref,phases)
   except RuntimeError as e:failure=str(e)
   need((failure is not None)==refuse and len(phases)==n+1,'actual expected phase result '+name);terminal=phases[-1]
   need(terminal['waited_and_reaped']and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['process_group_gone'],'actual EOF, direct reaping and session end '+name)
   need(terminal['cgroup_terminal']['members']==[os.getpid()],'fixture cleanup '+name)
   if name=='binary-pipes':
    need((work/'processes'/name/'stdout.log').read_bytes()==b'complete\x00stdout\xff\n','exact binary stdout')
    need((work/'processes'/name/'stderr.log').read_bytes()==b'complete stderr\n','exact stderr')
   if name=='nonzero-exit':need(terminal['returncode']==7,'exact failed exit')
   if name in('direct-timeout','escaped-descendant'):need(terminal['timed_out']and terminal['error']is not None,'timeout remains failed')
   if name=='escaped-descendant':need(terminal['returncode']==0 and len(terminal['cleanup_killed_pids'])==1,'already exited parent cannot hide live separate session')
   cases.append(dict(name=name,expected_failure=refuse,actual_failure=failure,terminal=terminal))
 finally:
  cleanup(ref);libc.prctl(36,old.value,0,0,0)
  for key,value in saved.items():
   if value is None:os.environ.pop(key,None)
   else:os.environ[key]=value
 report=dict(schema='heptatorch.owner-fusion.actual-root-pipe-resource-tests.v1',status='PASS_REAL_PIPE_TERMINALS_AND_RESOURCE_REFUSALS',runner=EXPECTED,actual_pipe_processes=len(cases),synthetic_resource_refusals=len(rejected),resource_positive=positive,refusals=rejected,actual_pipe_tests=cases,elapsed_seconds=time.monotonic()-start,resource_fixture_is_synthetic=True,aggregate_cgroup_qualification=False,HIA_model_executed=False,native_executed=False)
 raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();put(O/'REPORT.json',raw)
 print(json.dumps(dict(status=report['status'],report=pin(raw),actual_pipe_processes=len(cases),synthetic_resource_refusals=len(rejected),elapsed_seconds=report['elapsed_seconds']),sort_keys=True),flush=True)
if __name__=='__main__':main()
