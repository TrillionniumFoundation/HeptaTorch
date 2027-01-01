#!/usr/bin/env python3
"""One explicit Owner-fusion validation; never modifies the repository or runtime registry."""
import argparse,base64,gzip,hashlib,json,os,re,selectors,signal,stat,subprocess,sys,time,traceback,urllib.error,urllib.parse,urllib.request
from pathlib import Path
REPO='TrillionniumFoundation/HeptaTorch'
ARTIFACT=18366340266
RUN=53033591531
ZIP_PIN=dict(bytes=31516110,sha256='b8e41fecb79cf3274bb0292d606cbc9e60c3a5b7d4710a0cd6455f9e4d24a2cd')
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
 for name in('memory.max','memory.current','memory.peak','memory.events','cpu.max','cgroup.procs'):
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
 need(run_id.isdigit()and attempt.isdigit()and Path(reference['path']).name=='hepta-owner-fusion-'+run_id+'-'+attempt+'.service','exact isolated workflow service')
 need(observed['memory.max'].strip()==reference['memory.max'].strip()=='4294967296','original aggregate4GiB memory.max retained')
 need(observed['cpu.max'].split()==reference['cpu.max'].split()and len(observed['cpu.max'].split())==2 and observed['cpu.max'].split()[0]=='max','same actual CPU period and no new quota')
 need(observed['nice']==reference['nice']==0,'original controller nice0 retained')
 for name in('memory.current','memory.peak'):
  need(observed[name].strip().isdigit()and 0<=int(observed[name])<=4294967296,'bounded actual '+name)
 old=event_values(reference['memory.events']);new=event_values(observed['memory.events'])
 need(new==old,'no memory pressure, limit, or OOM event increase')
 need(os.getpid()in observed['members'],'controller remains in owned cgroup')
 if idle:need(observed['members']==[os.getpid()]and all(not row['pids']for row in observed['groups']if row['relative_path']!='.'),'all owned descendants terminated')
 return dict(same_cgroup_identity=True,memory_max_bytes=4294967296,cpu_max=observed['cpu.max'].strip(),controller_nice=0,memory_event_deltas={key:new[key]-old[key]for key in old},owned_descendants_absent=observed['members']==[os.getpid()])
def group_alive(pgid):
 try:os.killpg(pgid,0);return True
 except ProcessLookupError:return False
 except PermissionError:return True
def terminate_owned(reference):
 path=Path(reference['path']);st=path.stat()
 need(dict(device=st.st_dev,inode=st.st_ino)==reference['identity'],'same owned service before cleanup')
 need(path!=Path('/sys/fs/cgroup')and path.name.startswith('hepta-owner-fusion-')and path.name.endswith('.service'),'cleanup restricted to this isolated service')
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
def validate_controls(R):
 t=(R/'TRIGGER.json').read_bytes();trigger=json.loads(t);need(trigger['schema']=='heptatorch.owner-fusion.once-trigger.v1'and trigger['official_artifact_id']==ARTIFACT and trigger['official_zip']==ZIP_PIN,'fixed one-shot task')
 raw=(R/'CHECKOUT_INPUTS.json').read_bytes();need(pin(raw)==trigger['checkout_inputs'],'whole frozen checkout ledger');index=json.loads(raw)
 for row in index['files']:
  p=R/row['name'];need(p.is_file()and not p.is_symlink(),'ordinary checkout input');b=p.read_bytes()
  need(pin(b)=={k:row[k]for k in('bytes','sha256')}and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob_sha'],'complete pinned control/source input '+row['name'])
 return trigger,index
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):return None
def fetch(R,O):
 need(not O.exists(),'fresh one-shot run root');O.mkdir(parents=True);validate_controls(R)
 token=os.environ.get('GH_TOKEN');need(token,'read-only Actions token supplied by workflow');base='https://api.github.com/repos/'+REPO+'/actions/artifacts/'+str(ARTIFACT)
 headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'HeptaTorch-owner-fusion-frozen-validation'}
 with urllib.request.urlopen(urllib.request.Request(base,headers=headers),timeout=60)as response:raw=response.read(1048577)
 need(len(raw)<=1048576,'bounded artifact metadata');meta=json.loads(raw);need(meta['id']==ARTIFACT and meta.get('expired')is False and meta['workflow_run']['id']==RUN,'exact live original artifact and original run')
 put(O/'ORIGINAL_ARTIFACT_METADATA.json',raw);url=base+'/zip';opener=urllib.request.build_opener(NoRedirect)
 try:
  response=opener.open(urllib.request.Request(url,headers=headers),timeout=60)
 except urllib.error.HTTPError as error:
  need(error.code in(301,302,303,307,308),'artifact download redirect');location=error.headers['Location'];u=urllib.parse.urlsplit(location)
  need(u.scheme=='https'and u.hostname and (u.hostname.endswith('.blob.core.windows.net')or u.hostname.endswith('.githubusercontent.com')or u.hostname.endswith('.actions.githubusercontent.com')),'documented HTTPS artifact storage')
  response=urllib.request.urlopen(urllib.request.Request(location,headers={'User-Agent':headers['User-Agent']}),timeout=60)
 with response:archive=response.read(ZIP_PIN['bytes']+1)
 need(pin(archive)==ZIP_PIN,'entire fixed original ZIP identity');put(O/'ORIGINAL_NATIVE.zip',archive)
 put(O/'DOWNLOAD.json',enc(dict(schema='heptatorch.owner-fusion.exact-original-download.v1',artifact_id=ARTIFACT,original_run_id=RUN,metadata=pin(raw),zip=pin(archive),signed_storage_url_retained=False)))
 print(json.dumps(dict(status='PASS_EXACT_ORIGINAL_ARTIFACT_DOWNLOAD',zip=pin(archive)),sort_keys=True),flush=True)
def execute(R,O):
 trigger,index=validate_controls(R);need(pin((O/'ORIGINAL_NATIVE.zip').read_bytes())==ZIP_PIN,'fixed already downloaded ZIP')
 before=cgroup();initial_resource_check=check_resources(before,before,idle=True)
 start=time.monotonic();phases=[];error=None
 def alarm(signum,frame):raise TimeoutError('original600second entire validation wall bound')
 signal.signal(signal.SIGALRM,alarm);signal.alarm(600)
 request=dict(schema='heptatorch.owner-fusion.once-execution-request.v1',trigger=trigger,controls=pin((R/'CHECKOUT_INPUTS.json').read_bytes()),official_zip=ZIP_PIN,original_outer_memory_max_bytes=4294967296,original_outer_wall_seconds=600,cgroup_before=before,ci_identifiers={k:os.environ.get(k)for k in('GITHUB_REPOSITORY','GITHUB_SHA','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_JOB')},source_scope='one compiled unit27 plus63 exact original objects; full VM and full machine/startup rechecks',runtime_qualified=False,fresh65_qualified=False,application_executed=False)
 put(O/'REQUEST.json',enc(request))
 def run(name,args,timeout):return run_phase(name,args,timeout,O,before,phases)
 try:
  prepared=O/'prepared';component=O/'component';linked=O/'linked';machine=O/'machine'
  run('prepare',[R/'PREPARE.py','--controls',R,'--archive',O/'ORIGINAL_NATIVE.zip','--output',prepared],100)
  prep=json.loads((prepared/'PREPARATION_REPORT.json').read_bytes());need(prep['status']=='PASS_FIXED_OWNER_FUSION_PREPARATION'and prep['original14_limits']==index['original14_limits'],'complete source admission')
  run('original-owner-vm',[prepared/'vm/CHECK_MODEL.py'],100)
  model=json.loads((prepared/'vm/model-v1/REPORT.json').read_bytes());need(model['status']=='PASS_COMPLETE395_FULL_EVENTS_OUTPUTS_AND_ALL8_ACTUAL_MUTANTS'and model['statistics']['cases']==4160 and model['statistics']['projection_exhaustive_byte']==4096 and model['statistics']['projection_boundary']==38 and model['statistics']['full_original_owner']==10 and model['statistics']['full_mutated_owner']==16 and len(model['mutants'])==8 and len(model['fusion_mutants'])==7,'every original VM case/control and all seven new controls')
  need(model['CPU_seconds']==60 and model['wall_seconds']==90 and model['address_space_bytes']==1073741824 and model['original_VM_per_case_instruction_bound']==12000000,'unchanged original VM resource contract')
  run('compile-unit27',[R/'COMPILE_UNIT27.py','--inputs',prepared/'unit-inputs','--candidate',R/'inputs/FUSED_UNIT27.hepta','--output',component],160)
  cpraw=(component/'REPORT.json').read_bytes();cp=json.loads(cpraw);obj=(component/'OBJECT.after.o').read_bytes()
  need(cp['status']=='PASS_ONE_UNIT_AND_ALL254_MACHINE_RECORDS'and cp['source_after']==prep['fused_unit']and cp['new_object']==pin(obj)==cp['process']['stdout']and cp['native_compiler_invocations']==1,'actual new unit27 completed')
  put(component/'ADMISSION.json',enc(dict(schema='heptatorch.owner-fusion.actual-component-admission.v1',report=pin(cpraw),object=pin(obj),candidate_source=prep['fused_unit'],completed_process=cp['process'],controller=pin((R/'COMPILE_UNIT27.py').read_bytes()))))
  run('link-reuse63',[R/'LINK_SUCCESSOR.py','--parent-build',prepared/'official/native/result/cold','--successor',prepared/'package','--component',component,'--linker',prepared/'official/native/result/cold/toolchain/stack-linker-session','--inspector',prepared/'unit-inputs/inspect_stack.py','--model-bindings',prepared/'MODEL_BINDINGS.json','--output',linked],160)
  run('complete-machine-stack-startup',[R/'CHECK_MACHINE.py','--controls',R,'--prepared',prepared,'--component',component,'--linked',linked,'--output',machine],160)
  machine_report=json.loads((machine/'REPORT.json').read_bytes());need(machine_report['status']=='PASS_ALL64_MACHINE_STACK_AND_ORIGINAL_STARTUP','entire original machine/startup gate')
 except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  signal.alarm(0)
  after=None;final_resource_check=None;resource_error=None
  try:
   after=cgroup();final_resource_check=check_resources(before,after,idle=True)
   need(time.monotonic()-start<=600,'original complete validation wall bound retained')
   need(len(phases)==5 and all(p['error']is None and p['waited_and_reaped']and p['stdout_EOF']and p['stderr_EOF']and p['process_group_gone']and p['resource_contract']['owned_descendants_absent']for p in phases),'five complete actual process and resource obligations')
  except BaseException as e:
   resource_error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
   if error is None:error=resource_error
  report=dict(schema='heptatorch.owner-fusion.once-ci-result.v1',status='PASS_OWNER_FUSION_VM_UNIT27_REUSED63_LINK_MACHINE_STACK'if error is None else'FAIL_OWNER_FUSION_VALIDATION',error=error,phases=phases,elapsed_seconds=time.monotonic()-start,cgroup_before=before,cgroup_after=after,initial_resource_check=initial_resource_check,final_resource_check=final_resource_check,resource_error=resource_error,original14_limits=index['original14_limits'],all_original_resource_limits_retained=error is None and resource_error is None,actual_source_candidate=dict(bytes=707149,sha256='ca52b4e8543e19203431a6063fc81d96938a37d1da650fe5f671fdcb9b747df7'),native_application_executed=False,runtime_qualified=False,fresh65_qualified=False,full_PyTorch_rewrite_complete=False,whole_worker_speedup_measured=False,registry_changed=False,production_defaults_changed=False,repository_written=False)
  put(O/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
 return int(error is not None)
def seal(O):
 need(O.is_dir(),'existing diagnostic outputs');critical={}
 small=('REPORT.json','PROCESS.json','ADMISSION.json','REQUEST.json','PREPARATION_REPORT.json','OBSERVED_LIMITS.json','DOWNLOAD.json','COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json','CASES.jsonl','CASE_INDEX.json','INPUTS.json','FULL_STACK.before.json','FULL_STACK.after.json','ALL64_BINDINGS.json','MODEL_BINDINGS.json')
 for p in sorted(O.rglob('*')):
  need(not p.is_symlink(),'ordinary complete output tree')
  if p.is_file()and(p.name in small or p.name in('stdout.log','stderr.log','compiler.stderr','link.stderr','COMPLETE64_MACHINE_STACK_PROOF.json.zlib')or '/mutants/'in p.as_posix()or '/fusion-mutants/'in p.as_posix()or '/payloads/'in p.as_posix()):
   b=p.read_bytes();critical[p.relative_to(O).as_posix()]=dict(**pin(b),data_base64=base64.b64encode(b).decode())
 raw=enc(dict(schema='heptatorch.owner-fusion.complete-critical-report-log-capsule.v1',files=critical));packed=gzip.compress(raw,compresslevel=9,mtime=0);need(gzip.decompress(packed)==raw,'whole critical log capsule inverse');put(O/'CRITICAL_REPORTS.json.gz',packed)
 transports=[dict(name='CRITICAL_REPORTS.json.gz',data=packed,decoded=pin(raw),purpose='all complete selected reports, process stdout/stderr, VM events and VM input/output payload bodies; complete original archive and checkout inputs remain in the full artifact')]
 for name,source,cap in[('UNIT27_OBJECT.o.gz',O/'component/OBJECT.after.o',1048576),('FUSED_HEPTATORCH.elf.gz',O/'linked/link.stdout',16777216)]:
  if source.is_file():
   b=source.read_bytes();need(len(b)<=cap,'original raw product size bound');packed=gzip.compress(b,compresslevel=9,mtime=0);need(gzip.decompress(packed)==b,'entire actual binary compression inverse');put(O/'log-transport'/name,packed);transports.append(dict(name=name,data=packed,decoded=pin(b),original_path=source.relative_to(O).as_posix(),purpose='whole actual raw native product, never executed here'))
 raw_budget=67108864;log_budget=25165824;decoded_total=sum(t['decoded']['bytes']for t in transports);need(decoded_total<=raw_budget,'bounded complete log decoded bytes')
 rows=[];lines=[]
 for t in transports:
  b=t['data'];parts=[]
  for i,off in enumerate(range(0,len(b),49152)):parts.append(dict(index=i,offset=off,**pin(b[off:off+49152])))
  row={k:v for k,v in t.items()if k!='data'};row.update(compressed=pin(b),parts=parts,part_count=len(parts),part_bytes_cap=49152);rows.append(row)
  lines.append('OWNER_FUSION_TRANSPORT_BEGIN '+json.dumps(row,sort_keys=True,separators=(',',':')))
  for p in parts:
   chunk=b[p['offset']:p['offset']+p['bytes']];lines.append('OWNER_FUSION_TRANSPORT_PART '+json.dumps(dict(name=t['name'],**p,data_base64=base64.b64encode(chunk).decode()),sort_keys=True,separators=(',',':')))
  lines.append('OWNER_FUSION_TRANSPORT_END '+json.dumps(dict(name=t['name'],compressed=pin(b),decoded=t['decoded']),sort_keys=True,separators=(',',':')))
 emitted_bytes=sum(len((line+'\n').encode())for line in lines);need(emitted_bytes<=log_budget,'bounded entire evidence log bytes')
 put(O/'LOG_TRANSPORT_MANIFEST.json',enc(dict(schema='heptatorch.owner-fusion.complete-log-transport.v1',files=rows,decoded_bytes=decoded_total,decoded_bytes_cap=raw_budget,emitted_bytes=emitted_bytes,emitted_bytes_cap=log_budget,whole_native_product_readback_supported=True,complete_VM_input_output_payloads_included=True,complete_process_stdout_stderr_included=True,entire_checkout_and_original_archive_in_log=False,complete_artifact_preserves_all_inputs_outputs=True,native_application_executed=False,execution_budgets_changed=False)))
 census=[]
 for p in sorted(O.rglob('*')):
  need(not p.is_symlink(),'ordinary complete final tree')
  if p.is_file():b=p.read_bytes();census.append(dict(path=p.relative_to(O).as_posix(),**pin(b)))
 put(O/'COMPLETE_FILE_CENSUS.json',enc(dict(schema='heptatorch.owner-fusion.complete-upload-census.v1',files=census,file_count=len(census),total_bytes=sum(r['bytes']for r in census),self_excluded=True)))
 for line in lines:print(line,flush=True)
 print('OWNER_FUSION_ALL_TRANSPORTS_END '+json.dumps(dict(files=len(rows),decoded_bytes=decoded_total,emitted_bytes=emitted_bytes),sort_keys=True),flush=True)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--mode',choices=('fetch','execute','seal'),required=True);ap.add_argument('--controls',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();R=a.controls.resolve();O=a.output.resolve()
 if a.mode=='fetch':fetch(R,O);return 0
 if a.mode=='execute':return execute(R,O)
 seal(O);return 0
if __name__=='__main__':raise SystemExit(main())
