#!/usr/bin/env python3
"""Apply the exact real low-cast increment to the combined alpha/complex source."""
import argparse,copy,hashlib,json,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parent/'real_source_low_cast_r47_v1'
GROUPS=(('source82','source82',82),('client14','client14',14),('canonical_client14','canonical-client14',14))
EXPECTED={'functions':4455,'blocks':44238,'instructions':210555,'external_calls':24992,'unit_count':64}
STATUS='PASS_COMBINED_REAL_CAST_PORTABLE_SOURCE_ONLY'
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in ('bytes','sha256')}
def enc(obj):return(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def unique(rows):
 result={}
 for k,v in rows:need(k not in result,'duplicate JSON key');result[k]=v
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def module(name,path,raw):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,str(path),'exec'),m.__dict__);return m
def project(actual,fixed):
 need(set(actual)==set(fixed),'exact parent index fields');result=copy.deepcopy(actual);changes=[]
 for group,directory,count in GROUPS:
  need(len(actual[group])==len(fixed[group])==count and set(actual[group])==set(fixed[group]),'complete110 index members')
  for name,row in actual[group].items():
   need(set(row)==set(fixed[group][name])and isinstance(row['path'],str)and Path(row['path']).is_absolute(),'explicit file locator')
   changes.append(dict(field=[group,name,'path'],actual=row['path'],frozen=fixed[group][name]['path']));result[group][name]['path']=fixed[group][name]['path']
 need(set(actual['parent_index'])==set(fixed['parent_index'])and isinstance(actual['parent_index']['path'],str)and Path(actual['parent_index']['path']).is_absolute(),'explicit provenance locator')
 changes.append(dict(field=['parent_index','path'],actual=actual['parent_index']['path'],frozen=fixed['parent_index']['path']));result['parent_index']['path']=fixed['parent_index']['path']
 need(result==fixed,'all nonlocator parent index fields exact');return changes
def adapt(raw,spec):
 need(pin(raw)==spec['before'],'original complete source controller');text=raw.decode()
 for e in spec['edits']:
  need(text.count(e['before'])==e['count'],'adapter exact before count');text=text.replace(e['before'],e['after'])
 result=text.encode();need(pin(result)==spec['after'],'derived complete source controller')
 for e in reversed(spec['edits']):
  need(text.count(e['after'])==e['count'],'adapter exact inverse count');text=text.replace(e['after'],e['before'])
 need(text.encode()==raw,'whole controller exact inverse');return result

def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'python3 -I -S -B with assertions enabled')
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--base-assembly',type=Path,required=True);ap.add_argument('--base-index',type=Path,default=HERE/'PARENT_SOURCE_INDEX.json');ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 base,ip,out=a.base_assembly.absolute(),a.base_index.absolute(),a.output.absolute()
 need(base.is_dir()and not out.exists()and base!=out and base not in out.parents and out not in base.parents and HERE not in out.parents,'fresh separate output')
 config_raw=(HERE/'DEPENDENCIES.json').read_bytes();deps=parse(config_raw);raw={};bindings={HERE/'DEPENDENCIES.json':config_raw,HERE/'SOURCE.py':(HERE/'SOURCE.py').read_bytes()}
 for root,key in ((ORIGINAL,'files'),(HERE,'local')):
  for name,expected in deps[key].items():
   path=root/name;need(not any(p.is_symlink()for p in(path,*path.parents)),'symlink input');b=path.read_bytes();need(pin(b)==expected,'fixed whole input '+name);raw[(key,name)]=b;bindings[path]=b
 common=module('_combined_real_common',ORIGINAL/'COMMON_SOURCE.original.py',raw[('files','COMMON_SOURCE.original.py')]);read,write=common.read,common.write
 input_raw=read(ip);fixed=parse(raw[('local','PARENT_SOURCE_INDEX.json')]);projection=project(parse(input_raw),fixed)
 out.mkdir(parents=True);R=dict(schema='r49.combined-real-cast.portable-source-report.v1',status='STARTING',started_time_ns=time.time_ns(),compiler_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None)
 try:
  original_spec=parse(raw[('files','PATCH_SPEC.json')]);spec=parse(raw[('local','PATCH_SPEC.json')])
  need(spec['functions']==original_spec['functions']and spec['new_functions']==original_spec['new_functions']=={}and spec['import_additions']==original_spec['import_additions']=={},'exact original two functions and no new ABI')
  need(ident(spec['parent_source_index'])==pin(raw[('local','PARENT_SOURCE_INDEX.json')]),'exact combined parent binding')
  need(set(spec['owners'])==set(original_spec['owners']),'original two owner population')
  for owner in spec['owners']:need(spec['owners'][owner]['before']==ident(fixed['source82'][owner]),'complete combined owner binding')
  adapted=adapt(raw[('files','SOURCE.py')],parse(raw[('local','ADAPTER.json')]))
  controller=out/'controller';fixed_files={}
  original_config=parse(raw[('files','FIXED_INPUTS.json')])
  for name in original_config['files']:
   data=raw[('local',name)]if name in ('PARENT_SOURCE_INDEX.json','PATCH_SPEC.json')else raw[('files',name)]
   write(controller/name,data);fixed_files[name]=pin(data)
  write(controller/'FIXED_INPUTS.json',dict(schema='r49.combined-real-cast.fixed-inputs.v1',files=fixed_files))
  write(controller/'SOURCE.py',adapted)
  stage=module('_combined_real_exact_stage',controller/'SOURCE.py',adapted);old_argv=sys.argv
  try:sys.argv=[str(controller/'SOURCE.py'),'--base-assembly',str(base),'--base-index',str(controller/'PARENT_SOURCE_INDEX.json'),'--output',str(out/'source')];code=stage.main()
  finally:sys.argv=old_argv
  need(code==0,'complete adapted original source gate')
  stage_report=parse(read(out/'source/REPORT.json'));index_path=out/'source/STATIC_SOURCE_INDEX.json';index_raw=read(index_path);index=parse(index_raw)
  need(stage_report['status']=='PASS_COMBINED_REAL_LOW_CAST_SOURCE_ONLY','full original source gate status')
  need({k:index[k]for k in EXPECTED}==EXPECTED and stage_report['counts_after']==EXPECTED,'exact combined final counts')
  checks=('all64_original14_passed','all_functions_and64_native_ssa_passed','all_declarations_unique','complete82_forward_inverse','complete28_forward_inverse','all28_clients_unchanged','complete_bounded_model_passed','all_inputs_unchanged')
  for key in checks:need(stage_report[key]is True,'full source proof '+key)
  need(stage_report['changed_functions']==list(stage.NAMES)and set(stage.NAMES)==set(spec['functions'])and stage_report['unchanged_function_count']==4453,'exact two-function population')
  need(index['limits']==fixed['limits']and len(index['limits'])==14 and stage_report['original_native_ssa_limit']==2047,'original resource and SSA boundaries')
  candidate=out/'source/candidate';output_files={}
  for group,directory,count in GROUPS:
   group_root=candidate/directory
   need(len(index[group])==count and set(index[group])==set(fixed[group]),'complete candidate membership')
   need({p.relative_to(group_root).as_posix()for p in group_root.rglob('*')if p.is_file()}==set(index[group]),'no added candidate members')
   output_files[group]={}
   for name,row in index[group].items():
    path=group_root/name;actual=read(path);need(pin(actual)==ident(row)and row['path']==str(path),'complete candidate readback')
    if group!='source82':need(ident(row)==ident(fixed[group][name]),'all28 original clients preserved')
    output_files[group][name]=pin(actual)
  need(read(ip)==input_raw,'supplied index unchanged')
  for path,b in bindings.items():need(read(path)==b,'whole dependency unchanged')
  need(not any(n=='torch'or n.startswith('torch.')for n in sys.modules),'no Torch')
  projection_proof=write(out/'PARENT_LOCATOR_PROJECTION.json',dict(schema='r49.combined-real-cast.locator-projection.v1',actual_index=dict(path=str(ip),**pin(input_raw)),fixed_index=pin(raw[('local','PARENT_SOURCE_INDEX.json')]),fields=projection,all_nonlocator_fields_identical=True,all110_members_bound_by_original_stage=True))
  adapter_proof=write(out/'EXACT_CONTROLLER_ADAPTER_PROOF.json',dict(schema='r49.combined-real-cast.controller-proof.v1',adapter=parse(raw[('local','ADAPTER.json')]),original_source=pin(raw[('files','SOURCE.py')]),derived_source=pin(adapted),whole_forward_inverse=True,original_support_files={n:pin(raw[('files',n)])for n in original_config['files']if n not in('PARENT_SOURCE_INDEX.json','PATCH_SPEC.json')},original_two_function_rows_identical=True))
  R.update(status=STATUS,source_index=dict(path=str(index_path),**pin(index_raw)),assembly=str(candidate),stage_report=dict(path=str(out/'source/REPORT.json'),**pin(read(out/'source/REPORT.json'))),parent_index=dict(path=str(ip),**pin(input_raw)),fixed_parent=pin(raw[('local','PARENT_SOURCE_INDEX.json')]),parent_locator_projection=projection_proof,controller_adapter=adapter_proof,source_controller=pin(read(HERE/'SOURCE.py')),dependencies={str(p):pin(b)for p,b in bindings.items()},all_inputs_unchanged=True,counts_before=stage_report['counts_before'],counts_after=EXPECTED,limits=index['limits'],changed_functions=stage_report['changed_functions'],changed_files=stage_report['changed_files'],unchanged_function_count=4453,all110_output_files=output_files,model_summary=stage_report['model_summary'],native_ssa_counts=stage_report['native_ssa_counts'],original_native_ssa_limit=2047,original224_native_qualification=None,**{k:stage_report[k]for k in checks if k!='all_inputs_unchanged'})
 except BaseException as e:R.update(status='FAIL_COMBINED_REAL_CAST_PORTABLE_SOURCE_ONLY',error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R['finished_time_ns']=time.time_ns();report=write(out/'REPORT.json',R)
  handoff=write(out/'HANDOFF.json',dict(schema='r49.combined-real-cast.portable-handoff.v1',status=R['status'],report=report,stage_report=R.get('stage_report'),source_index=R.get('source_index'),assembly=R.get('assembly'),counts_after=R.get('counts_after'),actual_cold=None,actual_native=None,full_SOURCE_admission=None))
  print(json.dumps(dict(status=R['status'],report=report,handoff=handoff),sort_keys=True),flush=True)
 return 0 if R['status']==STATUS else 1
if __name__=='__main__':raise SystemExit(main())
