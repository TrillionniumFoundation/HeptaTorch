#!/usr/bin/env python3
"""Original real-pipe/descendant protocol specialized to the original 2 GiB preparation envelope."""
import hashlib,json,os,selectors,signal,subprocess,sys,time,traceback
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete create-only output');return pin(b)
def walk_error(error):raise error
def cgroup():
 lines=Path('/proc/self/cgroup').read_text().splitlines()
 entries=[x.split(':',2)[2]for x in lines if x.startswith('0::')]
 need(len(entries)==1 and entries[0].startswith('/') and '..'not in Path(entries[0]).parts,'one absolute cgroup-v2 path')
 path=Path('/sys/fs/cgroup')/entries[0].lstrip('/')
 need(path!=Path('/sys/fs/cgroup')and path.is_dir()and not path.is_symlink(),'isolated existing service cgroup')
 st=path.stat()
 result=dict(proc_self_cgroup=lines,unified_path=entries[0],path=str(path),identity=dict(device=st.st_dev,inode=st.st_ino),pid=os.getpid(),nice=os.getpriority(os.PRIO_PROCESS,0))
 for name in('memory.max','memory.current','memory.peak','memory.events','cpu.max','cpu.stat','cgroup.procs'):
  p=path/name;need(p.is_file()and not p.is_symlink(),'required cgroup observation '+name);result[name]=p.read_text()
 groups=[];members=set()
 for directory,dirs,files in os.walk(path,followlinks=False,onerror=walk_error):
  group=Path(directory);need(not group.is_symlink(),'ordinary child cgroup')
  procs=group/'cgroup.procs';need(procs.is_file(),'complete descendant cgroup membership')
  pids=sorted(set(int(x)for x in procs.read_text().split()))
  groups.append(dict(relative_path=group.relative_to(path).as_posix(),pids=pids));members.update(pids)
 result['groups']=sorted(groups,key=lambda row:row['relative_path']);result['members']=sorted(members)
 return result
def event_values(raw):
 rows=[line.split()for line in raw.splitlines()]
 need(all(len(row)==2 and row[1].isdigit()for row in rows),'complete memory event counters')
 need(len({row[0]for row in rows})==len(rows),'unique memory event names')
 values={name:int(value)for name,value in rows}
 need({'low','high','max','oom','oom_kill'}<=set(values),'required memory event counters')
 return values
def check_resources(reference,observed,idle=False):
 need(observed['pid']==reference['pid']==os.getpid(),'same validation controller')
 need(observed['path']==reference['path']and observed['unified_path']==reference['unified_path']and observed['identity']==reference['identity'],'same actual cgroup identity')
 run_id=os.environ.get('GITHUB_RUN_ID','');attempt=os.environ.get('GITHUB_RUN_ATTEMPT','')
 need(run_id.isdigit()and attempt.isdigit()and Path(reference['path']).name=='hepta-empty-sgd-zero-preparation-'+run_id+'-'+attempt+'.service','exact isolated workflow service')
 need(observed['memory.max'].strip()==reference['memory.max'].strip()=='2147483648','original aggregate2GiB memory.max retained')
 need(observed['cpu.max'].split()==reference['cpu.max'].split()and len(observed['cpu.max'].split())==2 and observed['cpu.max'].split()[0]=='max','same actual CPU period and no new quota')
 need(observed['nice']==reference['nice']==19,'original controller nice19 retained')
 for name in('memory.current','memory.peak'):
  need(observed[name].strip().isdigit()and 0<=int(observed[name])<=2147483648,'bounded actual '+name)
 old=event_values(reference['memory.events']);new=event_values(observed['memory.events'])
 need(new==old,'no memory pressure, limit, or OOM event increase')
 cpu_stats=[]
 for snapshot in(reference,observed):
  rows=[line.split()for line in snapshot['cpu.stat'].splitlines()]
  need(all(len(row)==2 and row[1].isdigit()for row in rows)and len({row[0]for row in rows})==len(rows),'complete unique cgroup CPU counters')
  values={key:int(value)for key,value in rows}
  need({'usage_usec','user_usec','system_usec'}<=set(values),'actual aggregate cgroup CPU counters')
  cpu_stats.append(values)
 need(0<=cpu_stats[0]['usage_usec']<=cpu_stats[1]['usage_usec']<=120000000,'original aggregate120 CPU seconds retained')
 need(os.getpid()in observed['members'],'controller remains in owned cgroup')
 if idle:need(observed['members']==[os.getpid()]and all(not row['pids']for row in observed['groups']if row['relative_path']!='.'),'all owned descendants terminated')
 return dict(same_cgroup_identity=True,memory_max_bytes=2147483648,cpu_max=observed['cpu.max'].strip(),controller_nice=19,memory_event_deltas={key:new[key]-old[key]for key in old},owned_descendants_absent=observed['members']==[os.getpid()],aggregate_cpu_usage_usec=cpu_stats[1]['usage_usec'],aggregate_cpu_seconds_cap=120,aggregate_CPU_limit_observations_only=True)
def group_alive(pgid):
 try:os.killpg(pgid,0);return True
 except ProcessLookupError:return False
 except PermissionError:return True
def terminate_owned(reference):
 path=Path(reference['path']);st=path.stat()
 need(dict(device=st.st_dev,inode=st.st_ino)==reference['identity'],'same owned service before cleanup')
 need(path!=Path('/sys/fs/cgroup')and path.name.startswith('hepta-empty-sgd-zero-preparation-')and path.name.endswith('.service'),'cleanup restricted to this isolated service')
 killed=[]
 for directory,dirs,files in os.walk(path,followlinks=False,onerror=walk_error):
  for token in(Path(directory)/'cgroup.procs').read_text().split():
   pid=int(token)
   if pid==os.getpid():continue
   try:
    entries=[line.split(':',2)[2]for line in Path('/proc',str(pid),'cgroup').read_text().splitlines()if line.startswith('0::')]
    need(len(entries)==1 and(entries[0]==reference['unified_path']or entries[0].startswith(reference['unified_path']+'/')),'cleanup target belongs to owned service')
    os.kill(pid,signal.SIGKILL);killed.append(pid)
   except ProcessLookupError:pass
   except FileNotFoundError:pass
 return sorted(set(killed))
def drain_pipes(selector,logs,eof,counts,timeout):
 for key,mask in selector.select(timeout):
  name=key.data
  try:chunk=os.read(key.fd,65536)
  except BlockingIOError:continue
  if chunk:
   logs[name].write(chunk);counts[name]+=len(chunk)
  else:
   eof[name]=True;selector.unregister(key.fileobj);key.fileobj.close()
def run_phase(name,args,timeout,O,reference,phases):
 directory=O/'processes'/name;directory.mkdir(parents=True)
 argv=[sys.executable,'-I','-S','-B',*map(str,args)]
 started=time.monotonic();deadline=started+timeout;current=None;failure=None;cleanup_errors=[];samples=[];killed=[]
 eof=dict(stdout=False,stderr=False);counts=dict(stdout=0,stderr=0);logs={};selector=selectors.DefaultSelector();terminal_cgroup=None;resource_check=None;group_gone=False
 try:
  initial=cgroup();check_resources(reference,initial,idle=True);samples.append(dict(elapsed_seconds=time.monotonic()-started,observation=initial))
  logs={key:(directory/(key+'.log')).open('xb')for key in('stdout','stderr')}
  current=subprocess.Popen(argv,cwd=O,env={'PATH':'/usr/bin:/bin'},stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  for name_,stream in(('stdout',current.stdout),('stderr',current.stderr)):
   os.set_blocking(stream.fileno(),False);selector.register(stream,selectors.EVENT_READ,name_)
  next_sample=started
  while True:
   now=time.monotonic()
   if now>=deadline:raise TimeoutError('original phase wall bound reached')
   if now>=next_sample:
    observed=cgroup();check_resources(reference,observed);samples.append(dict(elapsed_seconds=now-started,observation=observed));next_sample=now+1
   drain_pipes(selector,logs,eof,counts,min(0.05,deadline-now))
   if current.poll()is not None and not selector.get_map():
    terminal_cgroup=cgroup();resource_check=check_resources(reference,terminal_cgroup)
    group_gone=not group_alive(current.pid)
    if group_gone and terminal_cgroup['members']==[os.getpid()]:
     check_resources(reference,terminal_cgroup,idle=True);current.wait(timeout=max(0.001,deadline-time.monotonic()));break
  need(current.returncode==0,'actual phase failed '+name)
 except BaseException as error:
  failure=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
 finally:
  if failure is not None and current is not None:
   cleanup_deadline=time.monotonic()+10
   try:
    while time.monotonic()<cleanup_deadline:
     try:killed=sorted(set(killed+terminate_owned(reference)))
     except BaseException as error:cleanup_errors.append(dict(operation='terminate-owned-service-descendants',type=type(error).__name__,message=str(error)))
     if current.poll()is None:
      try:current.kill()
      except ProcessLookupError:pass
     drain_pipes(selector,logs,eof,counts,min(0.05,max(0,cleanup_deadline-time.monotonic())))
     observed=cgroup()
     if not selector.get_map()and current.poll()is not None and observed['identity']==reference['identity']and observed['path']==reference['path']and observed['members']==[os.getpid()]:break
    current.wait(timeout=max(0.001,cleanup_deadline-time.monotonic()))
   except BaseException as error:cleanup_errors.append(dict(operation='drain-and-reap-after-failure',type=type(error).__name__,message=str(error)))
  for key in list(selector.get_map().values()):
   selector.unregister(key.fileobj);key.fileobj.close()
  selector.close()
  for stream in logs.values():stream.flush();os.fsync(stream.fileno());stream.close()
  try:
   terminal_cgroup=cgroup();resource_check=check_resources(reference,terminal_cgroup,idle=True)
   group_gone=current is not None and not group_alive(current.pid)
   need(group_gone,'actual child process group fully terminated')
   need(current is not None and current.returncode is not None and all(eof.values()),'actual direct reaping and both pipe EOFs')
  except BaseException as error:
   if failure is None:failure=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
   cleanup_errors.append(dict(operation='final-terminal-observations',type=type(error).__name__,message=str(error)))
  terminal=dict(name=name,argv=argv,cwd=str(O),env={'PATH':'/usr/bin:/bin'},pid=current.pid if current is not None else None,returncode=current.returncode if current is not None else None,timed_out=failure is not None and failure['type']in('TimeoutError','TimeoutExpired'),waited_and_reaped=current is not None and current.returncode is not None,elapsed_seconds=time.monotonic()-started,phase_wall_seconds=timeout,stdout_EOF=eof['stdout'],stderr_EOF=eof['stderr'],stream_bytes_observed=counts,process_group_gone=group_gone,cgroup_terminal=terminal_cgroup,resource_contract=resource_check,resource_samples=samples,cleanup_killed_pids=killed,cleanup_errors=cleanup_errors,error=failure)
  for key in('stdout','stderr'):
   path=directory/(key+'.log');terminal[key]=pin(path.read_bytes())if path.is_file()else None
   if terminal[key]is not None:need(terminal[key]['bytes']==counts[key],'whole pipe log byte count')
  if terminal['elapsed_seconds']>timeout and failure is None:
   failure=dict(type='TimeoutError',message='phase terminal readback exceeded original wall bound');terminal.update(error=failure,timed_out=True)
  put(directory/'PROCESS.json',enc(terminal));phases.append(terminal)
 if failure is not None:raise RuntimeError('phase '+name+' failed: '+failure['type']+': '+failure['message'])
 print(json.dumps(dict(phase=name,status='PASS',elapsed_seconds=terminal['elapsed_seconds']),sort_keys=True),flush=True)
