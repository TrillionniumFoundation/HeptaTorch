#!/usr/bin/env python3
"""Remove only the proved unreachable block from the complete fixed015 package."""
import gc, hashlib, json, os, resource, signal, stat, sys, time, types
from pathlib import Path
ROOT=Path('/workspace/library-files/heptatorch-execution-cp175')
HERE=Path(__file__).resolve().parent
PARENT=ROOT/'precision/lowprecision-rankn-sgd-v5/actual-package-v3/source/package'
OUT=HERE/'source-repair-v2'
TARGET=OUT/'package'
WATCH={}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def encode(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def physical(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink(),'ordinary source')
 return tuple(getattr(s,k)for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns'))
def read(path,expected=None):
 p=Path(path);before=physical(p);raw=p.read_bytes();need(physical(p)==before and len(raw)==before[3],'whole stable source')
 if expected is not None:need(pin(raw)=={k:expected[k]for k in('bytes','sha256')},'complete fixed pin '+str(p))
 WATCH[str(p)]=(before,pin(raw));return raw
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as stream:need(stream.write(raw)==len(raw),'full write');stream.flush();os.fsync(stream.fileno())
 need(path.read_bytes()==raw,'whole output reread')
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source invocation')
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 os.nice(max(0,19-os.getpriority(os.PRIO_PROCESS,0)))
 def expired(*unused):raise TimeoutError('original15-second source wall limit')
 signal.signal(signal.SIGALRM,expired);signal.alarm(15)
 start=time.monotonic();cpu=time.process_time();need(not OUT.exists(),'new complete source identity');OUT.mkdir()
 old_profile=read(PARENT/'PROFILE.json',{'bytes':56333,'sha256':'c4c13181021c816c785d9fcbe7bd41f03a56cd2bfafb422e4c9026f8ed890b18'})
 profile=json.loads(old_profile);files={**profile['files'],profile['builder']['path']:profile['builder'],profile['stack_inspector']['path']:profile['stack_inspector']}
 need(len(files)==112 and {p.relative_to(PARENT).as_posix()for p in PARENT.rglob('*')if p.is_file()}==set(files)|{'PROFILE.json'},'exact complete113 parent')
 runtime_name='source82/tools/current_runtime/source/runtime.hepta';unit_name='source82/tools/current_runtime/source/units/scan3920v1_24.hepta';manifest_name=profile['source_manifest']
 runtime=read(PARENT/runtime_name,files[runtime_name]);unit=read(PARENT/unit_name,files[unit_name]);runtime_before=pin(runtime);unit_before=pin(unit)
 need(runtime_before=={'bytes':15789215,'sha256':'015469e59111b68db0315fe26f6502682addf93eafcec70f1f54f522bdbe1095'},'exact015 original source')
 relation_path=HERE/'unreachable-block-diagnostic-v1/SOURCE_RELATION.json'
 relation_raw=read(relation_path,{'bytes':9223,'sha256':'3c33d6d5a5f9ba672cbf15665528328a091a916c3a5ad796665797986aa018c9'})
 relation=json.loads(relation_raw);removed=relation['removed_block_utf8'].encode()
 needle=b'fn r57_sgd_lowp_node_valid_v5('
 need(runtime.count(needle)==1,'one full target definition');at=runtime.index(needle);end=runtime.index(b'\nend\n',at)+5;before=runtime[at:end]
 need(before.count(removed)==1 and before.count(b'old(')==1 and b'entry(start)'in before and b'jump extended(s,node,dtype,role,rank)'in before,'one unreachable old block with no entry or incoming reference')
 after=before.replace(removed,b'');offset=before.index(removed)
 need(after[:offset]+removed+after[offset:]==before,'complete function inverse')
 need(unit.count(before)==1,'whole target function matches unit')
 new_runtime=runtime[:at]+after+runtime[end:];new_unit=unit.replace(before,after)
 need(new_runtime[:at+offset]+removed+new_runtime[at+offset:]==runtime,'complete runtime inverse')
 need(new_unit[:new_unit.index(after)+offset]+removed+new_unit[new_unit.index(after)+offset:]==unit,'complete unit inverse')
 runtime_after=pin(new_runtime);unit_after=pin(new_unit)
 old_manifest=read(PARENT/manifest_name,files[manifest_name]);manifest=json.loads(old_manifest)
 need(manifest['runtime']['sha256']==runtime_before['sha256'],'old manifest runtime')
 manifest['runtime'].update(sha256=runtime_after['sha256'],functions=4539,blocks=44722,instructions=210815)
 matched=[row for row in manifest['units']if row['name']=='scan3920v1_24'];need(len(matched)==1 and matched[0]['sha256']==unit_before['sha256'],'one old unit binding');matched[0]['sha256']=unit_after['sha256']
 new_manifest=encode(manifest);changes={runtime_name:new_runtime,unit_name:new_unit,manifest_name:new_manifest}
 proof={'schema':'heptatorch.lowp015.complete-unreachable-block-removal.v1','function':'r57_sgd_lowp_node_valid_v5','before_utf8':before.decode(),'after_utf8':after.decode(),'removed_block_utf8':removed.decode(),'offset_in_function':offset,'offset_in_runtime':at+offset,'parent_runtime':runtime_before,'candidate_runtime':runtime_after,'unit_before':unit_before,'unit_after':unit_after,'whole_unit_before_utf8':unit.decode(),'whole_unit_after_utf8':new_unit.decode(),'manifest_before_utf8':old_manifest.decode(),'manifest_after_utf8':new_manifest.decode(),'whole_forward_inverse':True,'whole_reverse_inverse':True,'all_reachable_operations_and4539_headers_unchanged':True,'no_entry_or_incoming_edge_to_removed_block':True,'original_native_refusal_not_reclassified':True}
 proof_raw=encode(proof);write(OUT/'COMPLETE_SOURCE_RELATION.json',proof_raw)
 del runtime,unit;gc.collect()
 parent_rows=[];candidate_rows=[]
 for name,expected in sorted(files.items()):
  raw=read(PARENT/name,expected);replacement=changes.get(name,raw);write(TARGET/name,replacement)
  parent_rows.append({'path':name,**pin(raw)});candidate_rows.append({'path':name,**pin(replacement)})
  if name in changes:profile['files'][name]={**profile['files'][name],**pin(replacement)}
 profile['name']='current113-lowprecision-sgd-v5-reachable015-root-v1'
 profile['source_counts']={'functions':4539,'blocks':44722,'instructions':210815,'units_planned':64}
 original_derivation=profile['source_derivation'];profile['source_derivation']={'kind':'single-proved-unreachable-block-removal','parent_profile':pin(old_profile),'parent_runtime':runtime_before,'parent_source_derivation':original_derivation,'complete_source_relation':pin(proof_raw),'changed_function':'r57_sgd_lowp_node_valid_v5','all4539_prior_ABIs_unchanged':True,'all_reachable_operations_unchanged':True,'original14_limits_unchanged':True,'native_executed':False,'Core_gate_grant_issued':False,'full_SOURCE_admission':False}
 need(profile['source_origin_index']is None and profile['expected_native_sha256']is None and profile['runtime_qualified']is False and profile['full_pytorch_rewrite_complete']is False,'no inherited qualification')
 new_profile=encode(profile);write(TARGET/'PROFILE.json',new_profile)
 write(OUT/'COMPLETE_PROFILE_RELATION.json',encode({'before_utf8':old_profile.decode(),'after_utf8':new_profile.decode(),'before':pin(old_profile),'after':pin(new_profile),'all_original14_limits_unchanged':True}))
 builder_path=TARGET/'source82/tools/current_runtime/build.py';builder_raw=builder_path.read_bytes();need(pin(builder_raw)['sha256']=='96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051','original source checker')
 module=types.ModuleType('fixed_original64_source_gate');module.__file__=str(builder_path);exec(compile(builder_raw,str(builder_path),'exec',dont_inherit=True,optimize=0),module.__dict__)
 need(module.LIMITS==profile['original14_limits'],'all14 original caps')
 source_root=TARGET/'source82/tools/current_runtime/source'
 def bind(path,expected=None):
  data=path.read_bytes()
  if expected is not None:need(hashlib.sha256(data).hexdigest()==expected,'original complete source binding')
  return data
 actual_runtime,units,summary=module.check_sources(manifest,source_root,bind)
 need(pin(actual_runtime)==runtime_after and len(units)==64 and all(summary[k]==v for k,v in profile['source_counts'].items()),'complete original64 source gate')
 need(summary['complete_core_bodies_matched']==4539,'all4539 Core bodies')
 del actual_runtime,units;changes.clear();del new_runtime,new_unit;gc.collect()
 need({p.relative_to(TARGET).as_posix()for p in TARGET.rglob('*')if p.is_file()}==set(files)|{'PROFILE.json'},'exact complete113 candidate')
 for row in candidate_rows:need(pin((TARGET/row['path']).read_bytes())=={k:row[k]for k in('bytes','sha256')},'final complete candidate file')
 for path,(identity,expected)in WATCH.items():
  p=Path(path);need(physical(p)==identity and pin(p.read_bytes())==expected and physical(p)==identity,'whole original input unchanged')
 need(time.monotonic()-start<=15,'original full source wall bound')
 report={'schema':'heptatorch.lowp015.complete-reachable-source.v1','status':'PASS_COMPLETE113_ORIGINAL64_UNREACHABLE_BLOCK_REPAIR','runtime':runtime_after,'profile':pin(new_profile),'source_counts':profile['source_counts'],'source_summary':summary,'complete_original_gate':True,'parent_files':parent_rows+[{'path':'PROFILE.json',**pin(old_profile)}],'candidate_files':candidate_rows+[{'path':'PROFILE.json',**pin(new_profile)}],'changed_files':sorted([*changes.keys(),'PROFILE.json']) if changes else [runtime_name,unit_name,manifest_name,'PROFILE.json'],'whole_inputs_unchanged':True,'original14_limits':module.LIMITS,'limits':{'CPU':10,'wall':15,'AS':268435456,'nice':19},'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-start,'maxrss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'source_job11116':'UNKNOWN','native_execution':False,'full_SOURCE_admission':False,'full_PyTorch':False}
 write(OUT/'REPORT.json',encode(report));signal.alarm(0)
 print(json.dumps({k:report[k]for k in('status','runtime','profile','source_counts','CPU_seconds','wall_seconds','maxrss_kib')},sort_keys=True),flush=True)
if __name__=='__main__':main()
