#!/usr/bin/env python3
"""One original compiler process for the proved shared-entry unit28 candidate.
Checks every current source and all64 actual objects with the unchanged inspector.
Does not invoke the native linker, application, Torch, or a CI dispatch.
"""
import argparse,hashlib,json,os,resource,signal,struct,subprocess,time,traceback,types
from pathlib import Path
F=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(p):s=p.lstat();return{k:getattr(s,k)for k in F}
def module(name,raw,p):m=types.ModuleType(name);m.__file__=str(p);exec(compile(raw,str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def alarm(_a,_b):raise TimeoutError('bounded180second complete one-unit diagnostic')
def section(raw,index):
 at=struct.unpack_from('<Q',raw,40)[0];return struct.unpack_from('<IIQQQQIIQQ',raw,at+index*64)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--derived',type=Path,required=True);ap.add_argument('--proof',type=Path,required=True);ap.add_argument('--recovery',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--frozen-source-report',type=Path);ap.add_argument('--frozen-proof-report',type=Path);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(180);os.nice(19)
 a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();watched={};failure=None;child=None
 report=dict(schema='heptatorch.shared-three-entry.one-unit-native-and-all64-inspection.v1',status='FAIL_ONE_UNIT_DIAGNOSTIC',actual_compiler_processes=0,native_linker_executed=False,application_executed=False,original14_caps_changed=False,aggregate_cgroup_verified=False,qualification=None,resources=dict(controller_cpu_seconds=90,controller_wall_seconds=180,per_process_address_space_bytes=4<<30,original_compiler_timeout_seconds=120,nice=19))
 def read(p,want,label):
  v=version(p);need(p.is_file()and not p.is_symlink(),'ordinary whole input '+label);b=p.read_bytes();need(version(p)==v and pin(b)=={k:want[k]for k in('bytes','sha256')},'exact complete input '+label);watched[str(p)]=dict(version=v,content=pin(b),label=label);return b
 def save(): (a.output/'REPORT.json').write_bytes(enc(report))
 try:
  D=a.derived;P=D/'package';base=a.recovery;pr=read(a.frozen_proof_report or a.proof/'PROOF_REPORT.json',dict(bytes=11417,sha256='1c39d02783dd741e956ec29aa2a2bdc7662c4d4e79e48747c965920971185afb'),'complete actual symbolic proof');proof=json.loads(pr)
  need(proof['status']=='PASS_ALL3_MODES_ALL156_BLOCKS_AND_COMPLETE_SSA_INVERSES'and proof['mutant_count']==10,'complete all-domain proof before native')
  sr=read(a.frozen_source_report or D/'SOURCE_REPORT.json',dict(bytes=59945,sha256='7971f526174e877c14402f169a3afc310260cddaf74f81496105bc9f6ee24374'),'whole source report');source_report=json.loads(sr);need(source_report['status']=='PASS_COMPLETE112_SOURCE_AND_ORIGINAL14_CAPS','complete source checked')
  rawfiles={}
  for row in source_report['files']:rawfiles[row['path']]=read(P/row['path'],row,'current112 '+row['path'])
  need(len(rawfiles)==112,'all112 whole logical source inputs')
  profile=json.loads(rawfiles['PROFILE.json']);B=module('fixed_original_source_builder',rawfiles['tools/current_runtime/build.py'],P/'tools/current_runtime/build.py')
  need(pin(rawfiles['tools/current_runtime/build.py'])==dict(bytes=18797,sha256='e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c')and B.LIMITS==profile['original14_limits'],'original active builder and14 caps')
  manifest=json.loads(rawfiles[profile['source_manifest']]);S=P/'source82/tools/current_runtime/source';_,units,source_summary=B.check_sources(manifest,S,B.read_file);need(len(units)==64 and source_summary['functions']==4483,'entire original64 source gate')
  original_build=read(base/'ORIGINAL_FAILED_BUILD.json',dict(bytes=87115,sha256='8685f1e11614176ee0e20b38d63b565a8cbc612d668c24df3a2f159c078879ba'),'whole original64 object report');old=json.loads(original_build)
  inspector_raw=read(P/'source82/tools/stack_budget/inspect_stack.py',dict(bytes=4962,sha256='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'),'unchanged original full inspector');I=module('original_all64_stack_inspector',inspector_raw,P/'source82/tools/stack_budget/inspect_stack.py')
  compiler_raw=read(base/'tools/stack-module-compiler',dict(bytes=729088,sha256='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),'fixed original compiler')
  compiler=a.output/'stack-module-compiler';compiler.write_bytes(compiler_raw);compiler.chmod(0o500);read(compiler,pin(compiler_raw),'private exact compiler snapshot')
  name='scan3920v1_28';entry,new_source,parsed=next(row for row in units if row[0]['name']==name);need(pin(new_source)==dict(bytes=487821,sha256='eea12d33265f7e605c8b7570a18d1e6c4ab15806d184e5c3e0e2550877e3d489'),'proved whole unit28 input')
  (a.output/'scan3920v1_28.request.hepta').write_bytes(new_source);report.update(status='COMPILING_ONLY_PROVED_UNIT28',source_summary=source_summary,all14_limits=B.LIMITS,source_input=pin(new_source),proof_report=pin(pr),compiler=pin(compiler_raw));save()
  cpu_before=resource.getrusage(resource.RUSAGE_CHILDREN);t=time.monotonic();child=subprocess.Popen([str(compiler)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=a.output,env={'PATH':''},start_new_session=True);report['actual_compiler_processes']=1;timed_out=False
  try:out,err=child.communicate(new_source,timeout=120)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(child.pid,signal.SIGKILL);out,err=child.communicate()
  cpu_after=resource.getrusage(resource.RUSAGE_CHILDREN);elapsed=time.monotonic()-t
  (a.output/'scan3920v1_28.o').write_bytes(out);(a.output/'scan3920v1_28.stderr').write_bytes(err)
  gone=False
  try:os.killpg(child.pid,0)
  except ProcessLookupError:gone=True
  report['compiler_terminal']=dict(exit_code=child.returncode,timed_out=timed_out,elapsed_seconds=elapsed,stdout=pin(out),stderr=pin(err),stdout_EOF=True,stderr_EOF=True,process_group_gone_observed=gone,user_cpu_seconds=cpu_after.ru_utime-cpu_before.ru_utime,system_cpu_seconds=cpu_after.ru_stime-cpu_before.ru_stime);save()
  need(not timed_out and child.returncode==0 and not err and gone,'one original compiler terminal success/EOF/no descendants')
  need(len(out)<=B.LIMITS['object_bytes']and out[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<H',out,16)[0]==1,'original bounded x86_64 relocatable object')
  views=[];checks=[];objects=[];before_view=None;new_view=None
  old_by_name={r['name']:r for r in old['units']};need(len(old_by_name)==64,'complete original64 identities')
  for entry,raw,parsed in units:
   n=entry['name'];r=old_by_name[n];prior=read(base/'recovered/objects'/(n+'.o'),dict(bytes=r['object_bytes'],sha256=r['object_sha256']),'whole original object '+n)
   if n==name:
    old_raw=read(base/'restored-combined-source/package/source82/tools/current_runtime/source/units'/ (n+'.hepta'),dict(bytes=522556,sha256=r['source_sha256']),'entire old unit28 source')
    before_view=I.inspect(old_raw,prior);obj=out
   else:
    need(hashlib.sha256(raw).hexdigest()==r['source_sha256'],'every other63 full current unit equals original object source');obj=prior
   view=I.inspect(raw,obj);need(len(obj)<=B.LIMITS['object_bytes'],'every current object within original1MiB');views.append(view);objects.append(obj)
   if n==name:new_view=view
   checks.append(dict(name=n,source=pin(raw),object=pin(obj),changed=n==name,full_inspector=view))
  budget=I.longest(views);need(budget['maximum_path_bytes']<=B.LIMITS['stack_path_bytes']and budget['required_stack_bytes']<=B.LIMITS['stack_bytes'],'all64 original complete stack proof')
  (a.output/'ALL64_OBJECT_CHECKS.json').write_bytes(enc(checks));(a.output/'ALL64_NATIVE_STACK_REPORT.json').write_bytes(enc(budget));(a.output/'UNIT28_BEFORE_INSPECTION.json').write_bytes(enc(before_view));(a.output/'UNIT28_AFTER_INSPECTION.json').write_bytes(enc(new_view))
  before_text=section(read(base/'recovered/objects/scan3920v1_28.o',dict(bytes=old_by_name[name]['object_bytes'],sha256=old_by_name[name]['object_sha256']),'old28 complete text census'),1)[5];after_text=section(out,1)[5]
  cursor=4096;total_text=0;padding=0;sections=[]
  for n,obj in zip([e['name']for e,_,_ in units],objects):
   for i in range(9):
    s=section(obj,i)
    if s[2]&2 and s[1]!=7:
     need(not(s[2]&1),'current complete objects have no writable allocatable section');alignment=s[8]or 1;aligned=(cursor+alignment-1)&-alignment;sections.append(dict(name=n,index=i,flags=s[2],type=s[1],alignment=alignment,bytes=s[5],start=aligned,end=aligned+s[5]))
     if i==1:total_text+=s[5];padding+=aligned-cursor
     cursor=aligned+s[5]
  report.update(status='PASS_ONE_ORIGINAL_COMPILER_AND_FULL64_ORIGINAL_INSPECTOR',unit28_before_text_bytes=before_text,unit28_after_text_bytes=after_text,text_bytes_saved=before_text-after_text,current_object=pin(out),all64_objects_checked=len(views),all256_new_unit_signatures_checked=new_view['function_count'],stack={k:v for k,v in budget.items()if k!='per_function_path_bytes'},complete_stack_report=pin(enc(budget)),complete_objects_report=pin(enc(checks)),layout=dict(text_bytes=total_text,padding_bytes=padding,code_end=cursor,page_rounded_extent=(cursor+4095)//4096*4096,original_image_cap=B.LIMITS['image_bytes'],all_allocated_sections=sections),current_source_does_not_include_later_root00_25_or_Scalar24_compacts=True)
 except BaseException as exc:
  failure=exc;report.update(error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc())
  if child is not None and child.poll()is None:
   try:os.killpg(child.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   child.wait()
 finally:
  try:
   for name,row in watched.items():need(version(Path(name))==row['version']and pin(Path(name).read_bytes())==row['content'],'entire admitted source/tool/object and9 physical fields stable')
   report['all_admitted_inputs_unchanged']=True
  except BaseException as exc:failure=failure or exc;report['status']='FAIL_ONE_UNIT_DIAGNOSTIC';report['stability_error']=traceback.format_exc()
  report['inputs']=watched;report['elapsed_seconds']=time.monotonic()-started;save();raw=(a.output/'REPORT.json').read_bytes();print(json.dumps(dict(status=report['status'],report=pin(raw),compiler=report.get('compiler_terminal'),saved=report.get('text_bytes_saved'),stack=report.get('stack'),seconds=report['elapsed_seconds'],error=report.get('error')),sort_keys=True))
 if failure:raise SystemExit(1)
if __name__=='__main__':main()
