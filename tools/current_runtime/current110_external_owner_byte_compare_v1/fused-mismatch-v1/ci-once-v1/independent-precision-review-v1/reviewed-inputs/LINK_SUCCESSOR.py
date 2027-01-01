#!/usr/bin/env python3
"""Bind all64 actual objects, inspect all machine frames and link one isolated successor."""
import argparse,hashlib,json,os,resource,runpy,signal,struct,subprocess,time
from pathlib import Path
TARGET='native_f32_graph_external_owner_r46_v1'
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def read(p,w=None):
 need(p.is_file()and not p.is_symlink(),'ordinary input '+str(p));a=p.stat();b=p.read_bytes();c=p.stat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns),'stable complete input')
 if w is not None:need(pin(b)==w,'whole fixed input '+str(p))
 return b
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--parent-build',type=Path,required=True);ap.add_argument('--successor',type=Path,required=True);ap.add_argument('--component',type=Path,required=True);ap.add_argument('--linker',type=Path,required=True);ap.add_argument('--inspector',type=Path,required=True);ap.add_argument('--model-bindings',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();out=a.output.resolve();need(not out.exists(),'fresh unique link diagnostic');out.mkdir(parents=True)
 resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));os.nice(19);signal.alarm(150);start=time.monotonic()
 def save(n,b):(out/n).write_bytes(b)
 report=dict(schema='heptatorch.external-owner-fused-mismatch.actual-complete64-link.v1',status='CHECKING_INPUTS',compiler_processes_this_controller=0,linker_processes_this_controller=0,objects_from_parent_build=63,object_from_prior_single_unit_diagnostic=1,objects_read_from_existing_files=64,fresh65_qualification=False,aggregate_cgroup_qualification=False,supervised_gate_not_replaced=True,runtime_qualified=False,application_executed=False,native_speedup_measured=False)
 save('REPORT.json',enc(report));inputs={}
 def bind(p,w=None):
  b=read(p,w);need(p not in inputs or inputs[p]==b,'repeat input equality');inputs[p]=b;return b
 try:
  parentraw=bind(a.parent_build/'build.json',dict(bytes=106826,sha256='f3a93971437ee6715be800a00ed3aa8c27e0614eb2c4fb79f4de1d2b9ba0525f'));parent=json.loads(parentraw);need(parent['status']=='PASS_NATIVE_BUILD_ONLY'and len(parent['units'])==64 and len(parent['processes'])==65,'whole original completed parent')
  need(all(x['exit_code']==0 and x['stdout_EOF']and x['stderr_EOF']and x['stderr_bytes']==0 for x in parent['processes']),'all completed original parent children')
  admission=json.loads(bind(a.successor.parent/'PREPARATION_REPORT.json'));need(admission['status']=='PASS_FIXED_OWNER_FUSION_PREPARATION'and admission['fused_unit']==dict(bytes=707149,sha256='ca52b4e8543e19203431a6063fc81d96938a37d1da650fe5f671fdcb9b747df7'),'exact newly prepared source admission')
  pro=bind(a.successor/'PROFILE.json',admission['successor_profile']);profile=json.loads(pro)
  need(len(profile['files'])==110 and profile['runtime_qualified']is False and profile['source_origin_index']is None and profile['expected_native_sha256']is None,'independent unqualified full110 source')
  for path,w in profile['files'].items():bind(a.successor/path,w)
  braw=bind(a.successor/profile['builder']['path'],{k:profile['builder'][k]for k in ('bytes','sha256')});M=runpy.run_path(str(a.successor/profile['builder']['path']),run_name='_original_builder')
  need(M['LIMITS']==profile['original14_limits']==parent['limits'],'all14 unchanged limits')
  mf=a.successor/profile['source_manifest'];manifest=json.loads(bind(mf));runtime,units,summary=M['check_sources'](manifest,mf.parent,M['read_file'])
  need({k:summary[k]for k in ('functions','blocks','instructions','units_planned')}==profile['source_counts'],'full source checker')
  iraw=bind(a.inspector,dict(bytes=4962,sha256=M['INSPECTOR']));I={};exec(compile(iraw,'<original-fixed-stack-inspector>','exec'),I)
  modelraw=bind(a.model_bindings,admission['model_bindings']);model=json.loads(modelraw)
  oldruntime=bind(a.parent_build/'runtime.hepta',dict(bytes=15674964,sha256='917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2'))
  rb=M['parse_source'](oldruntime);ra=M['parse_source'](runtime);need(rb['signatures']==ra['signatures']and [n for n in rb['definitions']if rb['definitions'][n]!=ra['definitions'][n]]==[TARGET],'one changed whole runtime function')
  expected_names={r['name']for r in model['all_complete_functions']};need(len(expected_names)==395,'complete model population')
  for which,parsed in [('parent',rb),('candidate',ra)]:
   seen=set();todo=[TARGET]
   while todo:
    n=todo.pop()
    if n in seen:continue
    seen.add(n);todo.extend(parsed['calls'][n]-seen)
   need(seen==expected_names,'exact transitive395 closure '+which)
   for row in model['all_complete_functions']:need(pin(parsed['definitions'][row['name']])==row[which],'whole395 model source bridge '+row['name'])
  component_admission=json.loads(bind(a.component/'ADMISSION.json'));need(component_admission['schema']=='heptatorch.owner-fusion.actual-component-admission.v1'and component_admission['candidate_source']==admission['fused_unit'],'fresh source-bound component admission')
  proof=bind(a.component/'REPORT.json',component_admission['report']);cp=json.loads(proof)
  need(cp['status']=='PASS_ONE_UNIT_AND_ALL254_MACHINE_RECORDS'and cp['native_compiler_invocations']==1,'one real prior component compile')
  new27=bind(a.component/'OBJECT.after.o',component_admission['object']);need(cp['new_object']==pin(new27)==cp['process']['stdout']and cp['source_after']==admission['fused_unit']and cp['compiler']==dict(bytes=729088,sha256=M['COMPILER'])and cp['process']['returncode']==0 and not cp['process']['timed_out']and cp['process']['stderr']['bytes']==0 and cp['process']['stdout_EOF']and cp['process']['stderr_EOF']and cp['process']['waited_and_reaped'],'whole actual candidate compiler result and both EOFs')
  oldobjects=[];newobjects=[];oldviews=[];newviews=[];rows=[];oldrows={r['name']:r for r in parent['units']}
  for entry,source,parsed in units:
   name=entry['name'];oldsource=bind(a.parent_build/(name+'.hepta'));obj=bind(a.parent_build/(name+'.o'));row=oldrows[name]
   need(pin(oldsource)['sha256']==row['source_sha256']and pin(obj)==dict(bytes=row['object_bytes'],sha256=row['object_sha256']),'complete original object/source binding '+name)
   need(len(obj)<=M['LIMITS']['object_bytes']and obj[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<HH',obj,16)==(1,62),'entire bounded original object')
   if name=='scan3920v1_27':
    use=new27;need(pin(source)==cp['source_after']and pin(oldsource)==cp['source_before']and pin(obj)==cp['old_object'],'same unit27 parent and actual source')
   else:use=obj;need(oldsource==source,'complete unchanged source for each reused object '+name)
   oldviews.append(I['inspect'](oldsource,obj));newviews.append(I['inspect'](source,use));oldobjects.append(obj);newobjects.append(use);rows.append(dict(name=name,source_before=pin(oldsource),source_after=pin(source),object_before=pin(obj),object_after=pin(use),object_provenance='separate_single_unit27_actual_compilation'if name=='scan3920v1_27'else'fixed_parent_actual_full65'))
  need(len(rows)==64,'entire64');before_stack=I['longest'](oldviews);after_stack=I['longest'](newviews)
  need({k:v for k,v in before_stack.items()if k!='per_function_path_bytes'}==parent['stack'],'whole original stack reproduced')
  need(after_stack['maximum_path_bytes']<=M['LIMITS']['stack_path_bytes']and after_stack['required_stack_bytes']<=M['LIMITS']['stack_bytes'],'unchanged full stack limits')
  save('FULL64_MACHINE.before.json',enc(oldviews));save('FULL64_MACHINE.after.json',enc(newviews));save('FULL_STACK.before.json',enc(before_stack));save('FULL_STACK.after.json',enc(after_stack));save('ALL64_BINDINGS.json',enc(rows));save('PARENT_BUILD.json',parentraw);save('PRIOR_UNIT27_REPORT.json',proof)
  def request(objects):return b'HIACGS01'+struct.pack('<3Q',len(objects),4,0)+b'step'+b''.join(struct.pack('<Q',len(obj))+obj for obj in objects)
  oldrequest=request(oldobjects);need(oldrequest==bind(a.parent_build/'link.request.bin'),'exact whole old64 request')
  payload=request(newobjects);need(len(payload)<=M['LIMITS']['link_bytes'],'complete original link limit');save('link.request.bin',payload)
  lraw=bind(a.linker,dict(bytes=450560,sha256=M['LINKER']));save('LINKER',lraw);(out/'LINKER').chmod(0o500)
  observed=dict(cpu_seconds=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space_bytes=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.getpriority(os.PRIO_PROCESS,0),wall_alarm_seconds=150,child_timeout_seconds=120,proc_self_cgroup=Path('/proc/self/cgroup').read_text()if Path('/proc/self/cgroup').exists()else None,sys_cgroup_exists=Path('/sys/fs/cgroup').exists(),aggregate_cgroup_enforced_by_this_controller=False);save('OBSERVED_LIMITS.json',enc(observed))
  report.update(status='LINKING',parent_build=pin(parentraw),candidate_profile=pin(pro),source_summary=summary,original14_limits=M['LIMITS'],linker=pin(lraw),old_request=pin(oldrequest),new_request=pin(payload),before_stack={k:v for k,v in before_stack.items()if k!='per_function_path_bytes'},after_stack={k:v for k,v in after_stack.items()if k!='per_function_path_bytes'},all395_model_function_bodies_exact=True,whole64_machine_records_checked=True,observed_limits=observed,linker_processes_this_controller=1);save('REPORT.json',enc(report))
  start_link=time.monotonic();u0=resource.getrusage(resource.RUSAGE_CHILDREN);p=subprocess.Popen([str(out/'LINKER')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=out,env={'PATH':''},start_new_session=True);timeout=False
  try:stdout,stderr=p.communicate(payload,timeout=120)
  except subprocess.TimeoutExpired:
   timeout=True
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   stdout,stderr=p.communicate(timeout=10)
  u1=resource.getrusage(resource.RUSAGE_CHILDREN);save('link.stdout',stdout);save('link.stderr',stderr);process=dict(pid=p.pid,elapsed_seconds=time.monotonic()-start_link,returncode=p.returncode,timed_out=timeout,stdout=pin(stdout),stderr=pin(stderr),stdout_EOF=True,stderr_EOF=True,waited_and_reaped=p.returncode is not None,original_timeout_seconds=120,child_user_cpu_seconds=u1.ru_utime-u0.ru_utime,child_system_cpu_seconds=u1.ru_stime-u0.ru_stime);save('PROCESS.json',enc(process));report['process']=process;save('REPORT.json',enc(report))
  need(not timeout and p.returncode==0 and not stderr,'original linker accepted');need(len(stdout)<=M['LIMITS']['image_bytes']and len(stdout)>=64 and stdout[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<HH',stdout,16)==(2,62),'complete executable within original image cap')
  for path,b in inputs.items():need(read(path)==b,'all inputs unchanged');need(read(out/'LINKER')==lraw,'linker snapshot unchanged')
  report.update(status='PASS_COMPLETE64_STACK_AND_ONE_ACTUAL_LINK',elapsed_seconds=time.monotonic()-start,native=pin(stdout),image_headroom_bytes=M['LIMITS']['image_bytes']-len(stdout),all_inputs_unchanged=True,inputs={str(p):pin(b)for p,b in inputs.items()})
  save('REPORT.json',enc(report));signal.alarm(0);print(json.dumps({k:v for k,v in report.items()if k not in ('source_summary','inputs')},sort_keys=True));return 0
 except Exception as e:
  report.update(status='FAIL',elapsed_seconds=time.monotonic()-start,error_type=type(e).__name__,error=str(e));save('REPORT.json',enc(report));raise
if __name__=='__main__':raise SystemExit(main())
