#!/usr/bin/env python3
"""Prepare portable3840 runtime, complete78-source admission and exact physical binding."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,os,stat,sys
TEMPLATE=dict(bytes=15335,sha256='b0a2de96c519b9e1b86cdbaa4c6f9a302e4eb146c2752a7543117253d85117bc')
PARENT=dict(bytes=12576479,sha256='59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec')
PARENT_NATIVE=dict(bytes=13365248,sha256='616260077276cc99de3aaeb30ef8aad03a3f6e226805e7b738f7efee127fa7ff')
SOURCE=dict(bytes=12592828,sha256='215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1')
NATIVE=dict(bytes=13381632,sha256='8d7b99003ef84ed707a7e529b42e990a609d1ea36e3e3b25d786b0ad4e275aac')
OLD={
 'admission.py':dict(bytes=38446,sha256='14a32a94e85603d475725983499dba19d99f49700e252f03c463934c29e032c1'),
 'source_evidence.py':dict(bytes=47813,sha256='b417c12456328c74cf90a7508517565ac255eadfc4869948dfba910e661a13e0'),
 'source_check.py':dict(bytes=9581,sha256='490edb22fd9ffc8c8a6482f6111b3b093d7b52e5ba2545dc9059602ac1e7dc65'),
 'runtime/source_stage.py':dict(bytes=11258,sha256='f427083be4c9367c10f6f69bbd9265c9190043b3acbc5cd8b3b9a38d7928672f'),
 'runtime/package-lock.json':dict(bytes=5610,sha256='fc8b4e010b201fcdc983d2f10431c29371d8ec2a8c274353dea55476c161f6b4'),
 'admission-inverse.json':dict(bytes=13251,sha256='24c742842f2d9764455f6c2e6c00362b9c2a8de0bd884bc7c01e37b834ab83c8')}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==420,'ordinary complete0644 file '+str(p))
 raw=p.read_bytes();need(ident(s)==ident(p.lstat())and len(raw)==s.st_size,'stable complete file')
 if want is not None:need(pin(raw)=={k:want[k]for k in('bytes','sha256')},'whole fixed file '+str(p))
 return raw
def save(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(420);need(read(p)==b,'whole immutable output')
def module(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def closed_names(root):
 need(root.is_dir()and not root.is_symlink()and not any(p.is_symlink()for p in root.rglob('*')),'whole ordinary source directory')
 return{p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}
def template(root):
 raw=read(root/'source-lock.json',TEMPLATE);lock=json.loads(raw);names={r['path']for r in lock['files']}|{'source-lock.json'}
 need(len(names)==len(lock['files'])+1==78 and closed_names(root)==names,'whole unchanged78-source template')
 data={r['path']:read(root/r['path'],r)for r in lock['files']};data['source-lock.json']=raw
 for n,p in OLD.items():need(pin(data[n])==p,'whole original precursor '+n)
 gate=module(root/'source_check.py','portable3840_whole_original78_source').validate()
 need(gate['source_files']==78 and gate['whole_admission_edits']==19 and gate['all_original14_limits_preserved']and gate['all_original800_controls_preserved'],'all unchanged original78-source predicates')
 return data,gate
def changed(raw,edits):
 value=raw.decode();rows=[]
 for a,b in edits:
  if a==b:continue
  need(value.count(a)==1,'unique complete source change '+a[:80]);value=value.replace(a,b,1);rows.append(dict(before=a,after=b,count=1))
 after=value.encode()
 for e in reversed(rows):need(value.count(e['after'])==1,'unique whole reverse source edit');value=value.replace(e['after'],e['before'],1)
 need(value.encode()==raw,'entire original source recovered')
 return after,dict(original=pin(raw),derived=pin(after),changes=rows)
def pin_line(raw,name,wanted):
 lines=[s for s in raw.decode().splitlines()if s.startswith(name+'=')];need(len(lines)==1,'one complete binding line '+name)
 return lines[0],name+'='+repr(wanted)
def parent(a,data):
 raw=read(a.parent_admission_report);d=json.loads(raw);binding_raw=read(a.parent_binding);binding=json.loads(binding_raw)
 need(d['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and d['source']==PARENT and d['native']==PARENT_NATIVE,'complete actual3838 source/image')
 J=module(a.template/'admission.py','portable3840_original_limits')
 need(d['units']==31 and d['products_per_side']==66 and d['processes']==64 and d['external_call_sites']==31568
  and d['original_global_patch_capacity']==32768 and d['original_limits']==J.LIMITS
  and d['all_inputs_whole_bytes_and_identity_rechecked']and d['all_actual_modes_and_executable_bits_verified']
  and d['full_original_linker_frames_reconstructed']and d['whole_object_stack_recomputed']
  and d['audit']==dict(process_attempts=0,Torch_import_attempts=0)and not d['new_native_executed']and not d['Torch_executed'],'all complete original parent predicates')
 need(binding['schema']=='heptatorch.joint3838.explicit-current-physical-inputs.v1'and pin(binding_raw)==d['portable_input_binding'],'whole actual parent physical binding')
 roots=binding['roots'];need(len(roots)==19 and len(binding['reports'])==11,'complete original19 roots and11 pins')
 need(all(type(v)is str and Path(v).is_absolute()and '..'not in Path(v).parts for v in roots.values()),'ordinary absolute original roots')
 key=str(Path(roots['build_root']).parent/'portable-admission-inputs.json')
 need(key in d['inputs']and {k:d['inputs'][key][k]for k in('bytes','sha256')}==pin(binding_raw)and d['inputs'][key]['mode']==420,'full parent ledger contains this exact binding')
 return raw,d,binding_raw,binding
def runtime_values(data,parent_raw,binding_raw):
 selected={n[len('runtime/'):]:b for n,b in data.items()if n.startswith('runtime/')};need(len(selected)==30,'entire30 original runtime source population')
 old=selected['source_stage.py'];new,inverse=changed(old,[pin_line(old,'PARENT_REPORT',pin(parent_raw)),pin_line(old,'PARENT_BINDING',pin(binding_raw))])
 selected['source_stage.py']=new;lock=json.loads(selected['package-lock.json']);need(len(lock['files'])==29,'original29 runtime rows')
 for row in lock['files']:
  if row['path']=='source_stage.py':row.update(pin(new))
 selected['package-lock.json']=enc(lock);old_lock=data['runtime/package-lock.json'];new_lock=selected['package-lock.json']
 lock_inverse=dict(original=pin(old_lock),derived=pin(new_lock),changes=[]if old_lock==new_lock else[dict(before=old_lock.decode(),after=new_lock.decode(),count=1)])
 for n,b in selected.items():
  if n not in('source_stage.py','package-lock.json'):need(b==data['runtime/'+n],'all other28 source/body/builder/projection files unchanged')
 return selected,{'runtime/source_stage.py':inverse,'runtime/package-lock.json':lock_inverse}
def materialize(root,values):
 need(not root.exists(),'fresh immutable package root');root.mkdir(parents=True)
 for n,b in values.items():save(root/n,b)
 need(closed_names(root)==set(values),'whole closed resulting package')
def runtime(a,data,old_gate):
 raw,d,binding_raw,b=parent(a,data);values,inverses=runtime_values(data,raw,binding_raw);materialize(a.output,values)
 S=module(a.output/'source_stage.py','portable3840_prepared_source_stage')
 need(S.PARENT_J==dict(bytes=38911,sha256='d759c182d7fe47d7e920d2bbf407c34f1edce8848443477761d6fd2a8fdd4821')and S.PARENT_J_LOCK==dict(bytes=7292,sha256='4eb34cf5bc45cdabb5382e3ac1f31525c5e9fd7a83c8e69d72b8ffb8e9dfa75f'),'whole parent code identity remains fixed')
 need(S.package(read)==pin(values['package-lock.json']),'complete current30 source closure');native=S.native_inverse(read)
 need(read(a.parent_admission_report)==raw and read(a.parent_binding)==binding_raw,'whole actual parent evidence reread')
 return dict(status='PASS_PORTABLE3840_RUNTIME_SOURCE_PREPARATION_ONLY',source_files=30,files={n:pin(v)for n,v in values.items()},inverses=inverses,parent_admission=pin(raw),parent_binding=pin(binding_raw),parent_inputs=len(d['inputs']),additional_source_inputs=48,expected_source_inputs=len(d['inputs'])+48,all28_other_files_unchanged=True,original_native_inverse=native,original78_source_gate=old_gate,all_original14_limits_and1200_preserved=True,source_producer_executed=False,native_executed=False,Torch_executed=False,numeric_qualification_granted=False)

def admission_values(data,parent_raw,binding_raw):
 values=dict(data);runtime_data,runtime_inverses=runtime_values(data,parent_raw,binding_raw)
 for n,b in runtime_data.items():values['runtime/'+n]=b
 oldE=data['source_evidence.py']
 original_union=" expected_inputs=set(previous['inputs'])|{str((runtime/n).resolve())for n in names}|{str(roots['previous_admission_report'].resolve()),str((source_root/'grafted/aggregate.hepta').resolve()),str((source_root/'focused-source.json').resolve()),str((source_root/'projection-package-derivation.json').resolve())}|{str((projection_package/n).resolve())for n in projection_values_actual}"
 portable_union=original_union.replace(" expected_inputs=set(previous['inputs'])|"," additional_inputs=")+"\n need(len(additional_inputs)==48 and not(set(previous['inputs'])&additional_inputs),'all30 runtime and18 current physical inputs distinct from entire actual parent')\n expected_inputs=set(previous['inputs'])|additional_inputs"
 original_count=" need(len(expected_inputs)==2029 and set(proof['inputs'])==expected_inputs,'exact complete parent1981 plus30 original source and18 current inputs')"
 portable_count=" need(len(expected_inputs)==len(previous['inputs'])+48 and set(proof['inputs'])==expected_inputs,'exact complete actual parent plus30 original source and18 current inputs')"
 values['source_evidence.py'],E_inverse=changed(oldE,[pin_line(oldE,'PREVIOUS_ADMISSION',pin(parent_raw)),pin_line(oldE,'PREVIOUS_BINDING',pin(binding_raw)),pin_line(oldE,'RUNTIME_LOCK',pin(runtime_data['package-lock.json'])),(original_union,portable_union),(original_count,portable_count)])
 values['admission.py'],J_inverse=changed(data['admission.py'],[pin_line(data['admission.py'],'SOURCE_EVIDENCE',pin(values['source_evidence.py']))])
 block=r""" portable=record['portable_bindings'];old_record_raw=portable['whole_original_admission_inverse'].encode()
 need(pin(old_record_raw)==dict(bytes=13251,sha256='24c742842f2d9764455f6c2e6c00362b9c2a8de0bd884bc7c01e37b834ab83c8'),'whole original19-edit admission inverse preserved')
 original_record=json.loads(old_record_raw);last=portable['admission_binding_inverse'];v=after
 for e in reversed(last['changes']):
  a,b=e['before'].encode(),e['after'].encode();need(v.count(b)==e['count'],'exact inverse portable binding');v=v.replace(b,a)
 need(pin(v)==dict(bytes=38446,sha256='14a32a94e85603d475725983499dba19d99f49700e252f03c463934c29e032c1'),'entire actual3840 original admission restored')
 inverse(before,v,original_record);inverse(v,after,last)
 old_pins=PORTABLE_ORIGINAL_PINS
 for name,d in portable['source_inverses'].items():
  current=data[name];restored=current
  for e in reversed(d['changes']):
   a,b=e['before'].encode(),e['after'].encode();need(restored.count(b)==e['count'],'one entire portable source inverse');restored=restored.replace(b,a)
  need(pin(restored)==old_pins[name],'fixed whole precursor restored '+name);inverse(restored,current,d)
  reject('portable-'+name+'-byte',lambda restored=restored,current=current,d=d:inverse(restored,current+b'\n',d))
 need(set(portable['source_inverses'])==set(old_pins),'all four entire portable source inverses')
 need(E.PREVIOUS_ADMISSION==stage.PARENT_REPORT==portable['parent_admission']and E.PREVIOUS_BINDING==stage.PARENT_BINDING==portable['parent_binding'],'entire current parent pins shared between producer and reader')
 need(portable['parent_input_count']+48==portable['expected_source_inputs']and portable['additional_source_inputs']==48,'entire current-parent plus exact48 population')
"""
 block=block.replace('PORTABLE_ORIGINAL_PINS',repr({n:OLD[n]for n in('source_evidence.py','source_check.py','runtime/source_stage.py','runtime/package-lock.json')}))
 marker=" for name,raw in data.items():need((HERE/name).read_bytes()==raw,'every complete source reread unchanged')"
 values['source_check.py'],check_inverse=changed(data['source_check.py'],[(marker,block+marker)])
 record=json.loads(data['admission-inverse.json']);need(len(record['changes'])==19,'whole original19 edits')
 record['changes']+=J_inverse['changes'];record['derived']=pin(values['admission.py'])
 record['portable_bindings']=dict(schema='heptatorch.saved3840.exact-portable-bindings.v1',whole_original_admission_inverse=data['admission-inverse.json'].decode(),admission_binding_inverse=J_inverse,source_inverses={'source_evidence.py':E_inverse,'source_check.py':check_inverse,**runtime_inverses},parent_admission=pin(parent_raw),parent_binding=pin(binding_raw),parent_input_count=len(json.loads(parent_raw)['inputs']),additional_source_inputs=48,expected_source_inputs=len(json.loads(parent_raw)['inputs'])+48)
 values['admission-inverse.json']=enc(record)
 lock=json.loads(data['source-lock.json'])
 for row in lock['files']:row.update(pin(values[row['path']]))
 values['source-lock.json']=enc(lock)
 return values,record['portable_bindings'],portable_union+'\n'+portable_count
def union_controls(previous,runtime,source_root,previous_report,projection_names,block):
 need(len(projection_names)==14,'all original14 projection files')
 add={str((runtime/n).resolve())for n in closed_names(runtime)}|{str(previous_report.resolve()),str((source_root/'grafted/aggregate.hepta').resolve()),str((source_root/'focused-source.json').resolve()),str((source_root/'projection-package-derivation.json').resolve())}|{str((source_root/'projection-package'/n).resolve())for n in projection_names}
 need(len(add)==48 and not(set(previous['inputs'])&add),'actual full48 path union disjoint from every complete parent input')
 expected=set(previous['inputs'])|add;code=compile('\n'.join(line[1:]for line in block.splitlines()),'<portable3840-exact-union>','exec')
 def run(parent,keys,root=runtime):
  ns=dict(previous=parent,runtime=root,names=closed_names(runtime),roots={'previous_admission_report':previous_report},source_root=source_root,projection_package=source_root/'projection-package',projection_values_actual=projection_names,proof={'inputs':dict.fromkeys(keys)},need=need)
  exec(code,ns);need(ns['expected_inputs']==set(keys),'complete expected input set returned')
 run(previous,expected);refused=[]
 def reject(name,parent,keys):
  try:run(parent,keys)
  except ValueError:refused.append(name)
  else:raise ValueError('invalid exact physical union accepted '+name)
 first=next(iter(expected));reject('one-missing-input',previous,expected-{first});reject('one-extra-input',previous,expected|{'/nonexistent-extra-input'})
 reject('same-count-wrong-path',previous,(expected-{first})|{'/nonexistent-swapped-input'})
 bad=dict(previous,inputs=dict(previous['inputs']));bad['inputs'][next(iter(add))]={};reject('parent-current-overlap',bad,expected)
 need(len(refused)==4,'all exact input-union controls refused')
 return dict(parent_inputs=len(previous['inputs']),runtime_inputs=30,current_inputs=18,additional_inputs=48,complete_expected_inputs=len(expected),complete_paths=sorted(expected),negative_controls=refused,physical_parent_reread_deferred_to_original_twice_executed_J=True)
def admission(a,data,old_gate):
 raw,d,binding_raw,b=parent(a,data);values,inverses,block=admission_values(data,raw,binding_raw)
 runtime_data,_=runtime_values(data,raw,binding_raw);need(a.runtime is not None,'actual prepared runtime required')
 need(closed_names(a.runtime)==set(runtime_data)and all(read(a.runtime/n)==v for n,v in runtime_data.items()),'entire same30 actual prepared runtime')
 materialize(a.output,values);gate=module(a.output/'source_check.py','portable3840_derived78_source_check').validate()
 need(gate['source_files']==78 and gate['whole_admission_edits']==20 and gate['all_original14_limits_preserved']and gate['all_original800_controls_preserved'],'all original and whole portable source predicates')
 projection_names={n[len('expected-projection-package/'):]for n in runtime_data if n.startswith('expected-projection-package/')}
 union=union_controls(d,a.runtime,a.actual/'source',a.parent_admission_report,projection_names,block)
 need(read(a.parent_admission_report)==raw and read(a.parent_binding)==binding_raw,'whole actual parent evidence reread')
 return dict(status='PASS_PORTABLE3840_COMPLETE78_SOURCE_PREPARATION_ONLY',source_files=78,source_lock=pin(values['source-lock.json']),files={n:pin(v)for n,v in values.items()},whole_inverses=inverses,complete_source_gate=gate,exact_input_union_source_checks=union,original_source_gate=old_gate,all_original14_limits_and1200_preserved=True,source_producer_executed=False,native_executed=False,Torch_executed=False,numeric_qualification_granted=False)


def binding(a,data,old_gate):
 raw,parent_report,binding_raw,pb=parent(a,data)
 need(all(x is not None for x in(a.runtime,a.actual,a.admission_package,a.parent_admission_package)),'all actual current roots and parent source package required')
 values,_,block=admission_values(data,raw,binding_raw)
 need(closed_names(a.admission_package)==set(values)and all(read(a.admission_package/n)==v for n,v in values.items()),'entire actual portable78 admission source closure')
 check=module(a.admission_package/'source_check.py','portable3840_actual_binding_source_check').validate()
 runtime_data,_=runtime_values(data,raw,binding_raw)
 need(closed_names(a.runtime)==set(runtime_data)and all(read(a.runtime/n)==v for n,v in runtime_data.items()),'entire actual portable30 production source closure')
 E=module(a.admission_package/'source_evidence.py','portable3840_actual_binding_evidence')
 actual=a.actual.resolve(strict=True);runtime_root=a.runtime.resolve(strict=True);pr={k:Path(v)for k,v in pb['roots'].items()}
 roots=dict(source_root=actual/'source',source_package=runtime_root/'source-package',basis=pr['basis'],build_root=actual/'native/build',previous_source_root=pr['source_root'],previous_build_root=pr['build_root'],previous_source_package=pr['source_package'],previous_admission_package=a.parent_admission_package.resolve(strict=True),previous_admission_report=a.parent_admission_report.resolve(strict=True),source_request=actual/'source-control/request-intent.json',source_control=actual/'source-control',projection_package=actual/'source/projection-package',preflight=actual/'projection/preflight/report.json',runtime_package=runtime_root,original_projection_package=pr['projection_package'],canonical=pr['canonical'])
 need(set(roots)==set(E.ROOT_NAMES),'all original16 physical roots')
 parent_lock=read(roots['previous_admission_package']/'source-lock.json',dict(bytes=7292,sha256='4eb34cf5bc45cdabb5382e3ac1f31525c5e9fd7a83c8e69d72b8ffb8e9dfa75f'))
 need(pin(read(roots['previous_admission_package']/'admission.py'))==dict(bytes=38911,sha256='d759c182d7fe47d7e920d2bbf407c34f1edce8848443477761d6fd2a8fdd4821'),'entire unchanged actual3838 reader')
 pnames={r['path']for r in json.loads(parent_lock)['files']}|{'source-lock.json'}
 need(len(pnames)==38 and closed_names(roots['previous_admission_package'])==pnames,'complete actual38 parent code closure')
 for row in json.loads(parent_lock)['files']:read(roots['previous_admission_package']/row['path'],row)
 locations=dict(source_proof=actual/'source/report.json',source_request=actual/'source-control/request-intent.json',source_terminal=actual/'source-control/terminal.json',projection_adaptation=actual/'source/projection-package-derivation.json',projection_supervisor_request=actual/'source/original-supervisor-request.json',preflight=actual/'projection/preflight/report.json',supervised_preflight=actual/'projection/report.json',previous_admission=a.parent_admission_report,paired=actual/'native/build/paired.json',native_request=actual/'native/control/request-intent.json',native_terminal=actual/'native/control/terminal.json',preflight_wrapper_request=actual/'projection-control/request-intent.json',preflight_wrapper_terminal=actual/'projection-control/terminal.json',guard_report=actual/'report.json')
 need(set(locations)==set(E.REPORT_NAMES),'all original14 complete report identities')
 report_raw={n:read(p)for n,p in locations.items()};reports={n:pin(b)for n,b in report_raw.items()}
 source=json.loads(report_raw['source_proof']);guard=json.loads(report_raw['guard_report']);pair=json.loads(report_raw['paired'])
 need(source['source']==SOURCE and source['parent']==PARENT and source['own_package_lock']==pin(runtime_data['package-lock.json'])and source['parent_admission_original']==pin(raw)and source['parent_physical_binding']==pin(binding_raw),'entire actual portable producer parent bindings')
 need(enc(dict(source['parent_admission'],audit=dict(process_attempts=0,Torch_import_attempts=0)))==raw and source['whole_inputs_unchanged']and source['whole_parent_inverse']and source['all_original_parent_gates_reexecuted_twice'],'two complete actual parent checks retained')
 need(guard['status']=='PASS_COMPLETE_PARENT_SOURCE_PROJECTION_AND_PAIRED_NATIVE_BUILD_ONLY'and guard['source']==SOURCE and guard['native']==NATIVE and guard['source_report']==reports['source_proof']and guard['paired']==reports['paired']and guard['source_package_lock']==pin(runtime_data['package-lock.json']),'whole actual guard source/pair joins')
 need(guard['units']==31 and guard['products_per_side']==66 and guard['compiler_linker_processes']==64 and guard['original_phase_seconds']==1200 and guard['original_outer_seconds']==3600 and guard['original_image_bytes']==16777216 and guard['original_global_patch_capacity']==32768,'all original guard limits')
 need(pair['source']==SOURCE and pair['native']==NATIVE and pair['products_count']==66 and pair['all_products_whole_bytes_and_modes_identical']and pair['all_inputs_unchanged'],'entire actual paired inputs/products result')
 projection_names={n[len('expected-projection-package/'):]for n in runtime_data if n.startswith('expected-projection-package/')}
 union=union_controls(parent_report,runtime_root,actual/'source',a.parent_admission_report,projection_names,block)
 need(set(source['inputs'])==set(union['complete_paths']),'entire actual producer physical-input population')
 for name,row in source['inputs'].items():
  p=Path(name);s=p.lstat();need(not p.is_symlink()and stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row['mode']and ident(s)==row['physical'],'exact actual physical source-input identity')
  b=p.read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')}and ident(p.lstat())==row['physical'],'every complete actual source input reread')
 for n in('source_terminal','native_terminal','preflight_wrapper_terminal'):E.receipt(json.loads(report_raw[n]),1200)
 result=dict(schema='heptatorch.joint3840.explicit-current-physical-inputs.v1',roots={k:str(v)for k,v in roots.items()},reports=reports)
 E.context(result,roots['source_root'],roots['build_root'],roots['basis'],roots['source_package'])
 E.validate_source_request(json.loads(report_raw['source_request']),roots['source_root'],runtime_root,roots)
 need(a.output==actual/'native/portable-admission-inputs.json','only original layout binding output')
 need(all(read(locations[n])==b for n,b in report_raw.items()),'every entire actual original report reread')
 save(a.output,result)
 return dict(status='PASS_PORTABLE3840_ACTUAL_BINDING_ONLY_FULL_J_STILL_REQUIRED',binding=pin(enc(result)),binding_path=str(a.output),source_gate=check,exact_input_union=union,parent_source_package=pin(parent_lock),source=SOURCE,native=NATIVE,reports=reports,all_original14_limits_and1200_preserved=True,full_current_J_executed=False,new_native_executed=False,Torch_executed=False,numeric_qualification_granted=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated exact source preparation')
 os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('mode',choices=('runtime','admission','binding'))
 for n in('template','parent-admission-report','parent-binding','output','record'):p.add_argument('--'+n,type=Path,required=True)
 for n in('runtime','actual','admission-package','parent-admission-package'):p.add_argument('--'+n,type=Path)
 a=p.parse_args()
 for n,v in vars(a).items():
  if isinstance(v,Path):setattr(a,n,v.absolute())
 need(not a.record.exists(),'fresh independent preparation report')
 if a.mode=='admission':need(a.actual is not None,'explicit future actual layout')
 data,old_gate=template(a.template)
 report=globals()[a.mode](a,data,old_gate);save(a.record,report)
 print(json.dumps({k:v for k,v in report.items()if k in('status','source_files','source_lock','parent_inputs','additional_source_inputs','expected_source_inputs','binding','binding_path')},sort_keys=True))
if __name__=='__main__':main()

