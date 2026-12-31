#!/usr/bin/env python3
"""Inspect exactly three proved compact objects in the original64 ordering.
Constructs no native executable and invokes no compiler, linker or application.
"""
import argparse,copy,gzip,hashlib,json,os,re,resource,signal,struct,time,traceback,types
from pathlib import Path
FIX={
'build':(87115,'8685f1e11614176ee0e20b38d63b565a8cbc612d668c24df3a2f159c078879ba'),
'profile':(28507,'2912211b1212907b186c805b4b81752284fd0a810a56ed6751bbeb753007fe59'),
'active_builder':(18797,'e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c'),
'original_runtime':(15711461,'6ef7a8977ae72f4526a3303e6fa81ffbcf94858198c84e7668385688a43d6258'),
'two_report':(37204,'8d8482699ccda0b9e9b0cba7be872e9fdc6ebd877870e8a07f27e2122a8eea39'),
'scalar_report':(53080,'1b42ba0418eae6dd52d7d59c54dff8b5e2eee930e7044f8686d46ce8f3791750'),
'linker_source':(309879,'0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0'),
'parser':(4069,'399657c88437e56e56785134c3a11c0db166d0f153846253e15e5b29d9c67598'),
'model':(24974,'039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c'),
'prior_diagnose':(10505,'49998cec09a3cd45c193d6f2b7f94d41638fa5fbe69cbcccb88c33a11087ea48')}
F=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(p):s=p.lstat();return{k:getattr(s,k)for k in F}
def mod(name,raw,path):m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def alarm(_a,_b):raise TimeoutError('original120second read-only bound')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--recovery',type=Path,required=True);ap.add_argument('--two-unit',type=Path,required=True);ap.add_argument('--scalar-unit',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(120);os.nice(19)
 a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();watched={};failure=None
 report=dict(schema='heptatorch.three-compact-units.original64-layout-source-model.v1',status='FAIL_THREE_OBJECT_DIAGNOSIS',native_executed=False,original_source_VM_changed=False,original14_limits_changed=False,qualification=None,resources=dict(cpu_seconds=90,wall_seconds=120,address_space_bytes=1<<30,model_step_limit=2000000))
 def read(path,want,label):
  before=version(path);need(path.is_file()and not path.is_symlink(),'regular complete input '+label);raw=path.read_bytes();need(version(path)==before,'stable complete input '+label)
  q=pin(raw)
  if isinstance(want,tuple):need((q['bytes'],q['sha256'])==want,'exact fixed input '+label)
  else:need(q=={k:want[k]for k in('bytes','sha256')},'exact fixed whole input '+label)
  watched[str(path)]=dict(version=before,content=q,label=label);return raw
 try:
  D=a.recovery;P=D/'restored-combined-source/package';S=P/'source82/tools/current_runtime/source'
  build=json.loads(read(D/'ORIGINAL_FAILED_BUILD.json',FIX['build'],'original failed native report'));profile=json.loads(read(P/'PROFILE.json',FIX['profile'],'complete original profile'))
  B=mod('exact_active_source_checker',read(P/'tools/current_runtime/build.py',FIX['active_builder'],'active source builder'),P/'tools/current_runtime/build.py')
  need(B.LIMITS==build['limits']==profile['original14_limits'],'entire original14 fixed bounds')
  original={}
  for name,row in profile['files'].items():original[name]=read(P/name,row,'original110 '+name)
  runtime=read(S/'runtime.hepta',FIX['original_runtime'],'whole original aggregate runtime');old_defs=B.parse_source(runtime)['definitions'];need(len(old_defs)==4482,'all original4482 definitions')
  roots=json.loads(read(a.two_unit/'REPORT.json',FIX['two_report'],'actual two-unit compile report'));scalar=json.loads(read(a.scalar_unit/'REPORT.json',FIX['scalar_report'],'actual Scalar unit compile report'))
  need(roots['status']=='PASS_TWO_CHANGED_UNITS_COMPILED'and roots['native_compiler_processes']==2 and not roots['linker_executed']and roots['compiler']['sha256']==build['compiler_sha256'],'actual original compiler two-unit relationship')
  need(scalar['status']=='PASS_COMPILER_DIAGNOSTIC'and scalar['actual_compiler_processes']==1 and not scalar['linker_executed'],'actual independent Scalar one-unit relationship')
  replacements={};changes={}
  for r in roots['changed_units']:
   name=r['name'];need(name in ('scan3920v1_00','scan3920v1_25')and r['compiler_exit']==0 and r['stdout_EOF']and r['stderr_EOF']and r['stderr']['bytes']==0,'exact completed two-unit native output')
   before=read(a.two_unit/(name+'.before.hepta'),r['source_before'],'root original whole unit '+name);after=read(a.two_unit/(name+'.after.hepta'),r['source_after'],'root new whole unit '+name);obj=read(a.two_unit/(name+'.o'),r['stdout'],'root actual new object '+name)
   replacements[name]=(before,after,obj,r['old_object'])
  for r in scalar['compiled_units']:
   name=r['name'];t=r['terminal'];need(name=='scan3920v1_24'and t['exit_code']==0 and not t['timed_out']and t['stdout_eof']and t['stderr_eof']and t['stderr']['bytes']==0,'actual Scalar complete process')
   before=original['source82/tools/current_runtime/source/units/'+name+'.hepta'];need(pin(before)=={k:r['source_before'][k]for k in('bytes','sha256')},'Scalar source parent whole byte match')
   after=read(a.scalar_unit/'package/source82/tools/current_runtime/source/units'/ (name+'.hepta'),r['source_after'],'Scalar new complete unit');obj=read(a.scalar_unit/(name+'.o'),r['object_after'],'Scalar actual new object');replacements[name]=(before,after,obj,r['object_before'])
  need(set(replacements)=={'scan3920v1_00','scan3920v1_24','scan3920v1_25'},'exact three changed units')
  manifest=json.loads(original['source82/tools/current_runtime/source/manifest.json']);new_manifest=copy.deepcopy(manifest);overrides={}
  for name,(before,after,obj,prior_obj)in replacements.items():
   rel='source82/tools/current_runtime/source/units/'+name+'.hepta';need(before==original[rel],'same original full source unit')
   old=B.parse_source(before,True);new=B.parse_source(after,True);need(old['signatures']==new['signatures']and old['exports']==new['exports']and set(old['definitions'])==set(new['definitions']),'all original unit public signatures and whole function population')
   for fn,body in old['definitions'].items():
    if body!=new['definitions'][fn]:
     need(fn not in changes and old_defs[fn]==body,'disjoint original function definition');changes[fn]={'before':body.decode(),'after':new['definitions'][fn].decode()}
   overrides[str(S/'units'/(name+'.hepta'))]=after
   u=next(r for r in new_manifest['units']if r['name']==name);need(u['sha256']==pin(before)['sha256'],'original unit manifest identity');u['sha256']=pin(after)['sha256']
  need(set(changes)=={'so_uget','to_view_sync_requires','purescalar_type_v1','purescalar_default_command_value_v1'},'exact four whole-function changes')
  composed=runtime
  for fn,row in changes.items():
   old=row['before'].encode();new=row['after'].encode();need(composed.count(old)==1,'one complete source replacement '+fn);composed=composed.replace(old,new,1)
  parsed=B.parse_source(composed);need(len(parsed['definitions'])==4482 and all(parsed['definitions'][n]==body for n,body in old_defs.items()if n not in changes),'all4478 other original functions byte-identical')
  new_manifest['runtime'].update(sha256=pin(composed)['sha256'],functions=parsed['functions'],blocks=parsed['blocks'],instructions=parsed['instructions']);overrides[str(S/'runtime.hepta')]=composed
  def bind(path,expected=None):
   name=str(path);raw=overrides[name]if name in overrides else B.read_file(path,expected)
   if expected is not None:need(pin(raw)['sha256']==expected,'complete derived source manifest binding')
   return raw
  _,units,source_summary=B.check_sources(new_manifest,S,bind);need(len(units)==64,'entire original64 source checker')
  helper=mod('original_exact_section_decoder',read(D/'DIAGNOSE_EXACT_REQUEST.py',FIX['prior_diagnose'],'unchanged original section decoder'),D/'DIAGNOSE_EXACT_REQUEST.py')
  objects=[];all_rows=[];allocations=[];cursor=4096;data_cursor=0;text_total=0;padding_total=0;first_bad=None
  unit_map={r['name']:r for r in units}
  request=b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step';request_at=36
  for i,u in enumerate(build['units']):
   name=u['name'];old=read(D/'recovered/objects'/(name+'.o'),dict(bytes=u['object_bytes'],sha256=u['object_sha256']),'original actual object '+name)
   if name in replacements:
    before,after,obj,prior_obj=replacements[name];need(pin(old)=={k:prior_obj[k]for k in('bytes','sha256')},'new native report binds original object')
   else:obj=old
   need(len(obj)<=B.LIMITS['object_bytes'],'unchanged original per-object cap');request+=struct.pack('<Q',len(obj))+obj;request_at+=8;sections=helper.read_sections(obj)
   for sec in sections:
    if sec['flags']&2 and sec['type']!=7:
     alignment=sec['alignment']or 1;need(alignment<=4096 and not(alignment&(alignment-1)),'original allocation alignment')
     writable=bool(sec['flags']&1);previous=data_cursor if writable else cursor;aligned=(previous+alignment-1)&-alignment;end=aligned+sec['bytes'];refuses=aligned>16777216 or sec['bytes']>16777216-aligned
     row=dict(unit=i,name=name,section=sec['name'],section_index=sec['index'],global_section_index=i*9+sec['index'],cursor_before=previous,aligned_start=aligned,end=end,bytes=sec['bytes'],alignment=alignment,request_section_start=request_at+sec['offset'],section_guard_refuses=refuses)
     allocations.append(row)
     if first_bad is None and refuses:first_bad=row
     if writable:data_cursor=end
     else:cursor=end
     if sec['name']=='.text':text_total+=sec['bytes'];padding_total+=aligned-previous
   all_rows.append(dict(index=i,name=name,changed=name in replacements,original_object=pin(old),current_object=pin(obj),all9_sections=sections));objects.append(obj);request_at+=len(obj)
  need(len(request)<=B.LIMITS['link_bytes']and len(request)==request_at,'entire64 derived request and original link-input cap')
  need(first_bad is not None and data_cursor==0,'fixed three compact units still reach section cap; no further full native attempt authorized by this controller')
  link_source=read(D/'original-candidate-linker.hepta',FIX['linker_source'],'complete unchanged original44 HIA');parser=mod('same_original_source_parser',read(D/'image16_source.py',FIX['parser'],'same original source parser'),D/'image16_source.py');M=mod('same_original_bounded_VM',read(D/'CHECK_COMPLETE_ORIGINAL_HEADER.py',FIX['model'],'same unchanged bounded VM'),D/'CHECK_COMPLETE_ORIGINAL_HEADER.py')
  fs={n:M.parse(b)for n,b in parser.functions(link_source).items()};typed=M.validate(fs);need(len(fs)==44,'all44 original functions')
  output=bytearray(16777216);work=bytearray(33554432);vm=M.VM(fs);value=vm.run('f0',[request,output,work]);need(value==4294967295 and not any(output),'complete unchanged model refuses exact new request without image writes')
  trace=dict(steps=vm.steps,ordered_calls=vm.calls,complete_loads=vm.loads,complete_stores=vm.stores);tp=a.output/'COMPLETE_SOURCE_MODEL_TRACE.json.gz'
  with tp.open('wb')as f:
   with gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0)as gz:
    for part in json.JSONEncoder(sort_keys=True,indent=2,allow_nan=False).iterencode(trace):gz.write(part.encode())
    gz.write(b'\n')
  (a.output/'DERIVED_REQUEST.bin').write_bytes(request);(a.output/'DERIVED_RUNTIME.hepta').write_bytes(composed);(a.output/'DERIVED_MANIFEST.json').write_bytes(enc(new_manifest));(a.output/'COMPLETE_FOUR_FUNCTION_RELATION.json').write_bytes(enc(changes))
  report.update(status='PASS_EXACT_THREE_UNIT_LAYOUT_AND_ORIGINAL44_REFUSAL_MODEL',current_request=pin(request),source_summary=source_summary,whole_runtime=pin(composed),source_changes=changes,all4478_other_functions_unchanged=True,original14limits=B.LIMITS,objects=all_rows,allocated_sections=allocations,layout=dict(text_bytes=text_total,alignment_bytes=padding_total,code_end=cursor,data_bytes=data_cursor,page_rounded_extent=(cursor+4095)//4096*4096,unchanged_image_cap=16777216,unrounded_excess=cursor-16777216,page_rounded_excess=(cursor+4095)//4096*4096-16777216,first_bad_section=first_bad),all44_typed_model=typed,actual_modeled_return=value,actual_modeled_steps=vm.steps,whole_output=pin(output),whole_work=pin(work),complete_trace=pin(tp.read_bytes()),native_linker_ran=False)
 except BaseException as exc:failure=exc;report.update(error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc())
 finally:
  try:
   for name,row in watched.items():
    p=Path(name);need(version(p)==row['version']and pin(p.read_bytes())==row['content'],'every complete observed input and9 physical fields unchanged')
   report['every_admitted_input_stable']=True
  except BaseException as exc:failure=failure or exc;report['status']='FAIL_THREE_OBJECT_DIAGNOSIS';report['stability_error']=traceback.format_exc()
  report['inputs']=watched;report['elapsed_seconds']=time.monotonic()-started;raw=enc(report);(a.output/'REPORT.json').write_bytes(raw)
  print(json.dumps(dict(status=report['status'],report=pin(raw),layout=report.get('layout'),steps=report.get('actual_modeled_steps'),seconds=report['elapsed_seconds'],error=report.get('error')),sort_keys=True))
 if failure:raise SystemExit(1)
if __name__=='__main__':main()
