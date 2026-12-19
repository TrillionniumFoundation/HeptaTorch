#!/usr/bin/env python3
"""Prepare original84/36 with whole current3844 and every completed original3840 source binding."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,os,stat,sys
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=12608599,sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb')
NATIVE=dict(bytes=13398016,sha256='918b1bdf51d933aac6b056b02892d7a57eaccfccdce7841f012ef6cf6e9cdf8f')
LOCKS={
 'observer':(37,6469,'56001c2a16d60934d8ec4ee160a7d28698ee0c19836d4ff57e1ddd3895c51f4f'),
 'native36':(24,4115,'c0e3f8e71f52f57013dcee07139e043c39b6993666a26a23e63261b9ad15ec81'),
 'comparison84':(5,786,'a6a1927be54b659b54d781e3f90501a9f9e44bf07c68b276181473631e9a0902'),
 'comparison36':(15,2800,'47e27762555bc87f09414a5b7a0c333408ccac9a116e35038955e7df2d6efba5'),
 'admission':(115,23321,'d026062de62a517faae83227ed3a4ee256e37037352049a69fa89746838af86d')}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def read(path,want=None):
 path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'whole ordinary0644 source');b=path.read_bytes();need(ident(s)==ident(path.lstat())and len(b)==s.st_size,'stable complete source')
 if want is not None:need(pin(b)=={k:want[k]for k in('bytes','sha256')},'whole frozen source '+str(path))
 return b
def save(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(b)
 path.chmod(0o644);need(read(path)==b,'entire create-only source readback')
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def closed(root,key):
 count,size,sha=LOCKS[key];raw=read(root/'source-lock.json',dict(bytes=size,sha256=sha));lock=json.loads(raw);rows=lock['files'];names={r['path']for r in rows}|{'source-lock.json'}
 need(len(rows)==count-1 and len(names)==count and not any(p.is_symlink()for p in root.rglob('*'))and{p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==names,'complete closed original/current source '+key)
 files={r['path']:read(root/r['path'],r)for r in rows};files['source-lock.json']=raw;return files
def whole_inverses(files):
 result=[]
 for name,raw in sorted(files.items()):
  if not name.endswith('.json'):continue
  d=json.loads(raw)
  if not isinstance(d,dict)or not{'original','derived','changes'}<=set(d):continue
  before=[n for n,b in files.items()if pin(b)==d['original']];after=[n for n,b in files.items()if pin(b)==d['derived']]
  for first in before:
   for last in after:
    x=files[first].decode()
    for e in d['changes']:need(x.count(e['before'])==e['count'],'whole J forward count');x=x.replace(e['before'],e['after'])
    need(x.encode()==files[last],'complete J forward')
    for e in reversed(d['changes']):need(x.count(e['after'])==e['count'],'whole J reverse count');x=x.replace(e['after'],e['before'])
    need(x.encode()==files[first],'entire original J/E reader recovered');result.append(dict(before_file=first,after_file=last,derivation_file=name))
 need(any(r['after_file']=='basis3840/admission.py'and r['derivation_file']=='basis3840/admission-inverse.json'for r in result),'complete19-edit current J inverse')
 need(any(r['after_file']=='basis3840/basis3838/source_evidence.py'and r['derivation_file']=='basis3840/basis3838/source-evidence-inverse.json'for r in result),'entire original3838 E inverse retained')
 return result
def replace_all(original,changes):
 value=original
 for before,after in changes:need(value.count(before)==1,'one exact successor edit '+before[:100]);value=value.replace(before,after)
 restored=value
 for before,after in reversed(changes):need(restored.count(after)==1,'one exact inverse successor edit');restored=restored.replace(after,before)
 need(restored==original,'whole original consumer recovered');ast.parse(value)
 return value,dict(original=pin(original.encode()),derived=pin(value.encode()),changes=[dict(before=a,after=b,count=1)for a,b in changes])
def derive_observer(files,binding,helper,checker):
 data=dict(files);old=data['run.py'];original=old.decode();new_binding=encode(binding);changes=[
  ("len(now)==3840 and len(prior)==3836 and set(now)-set(prior)=={'f32savedfill3836_metadata','f32savedfill3838_incoming_valid','f32savedfill3840_saved_refs','f32savedfill3840_retained_valid'}and {n for n in prior if prior[n]!=now[n]}=={'to_command','f64elementaryfill3132_previous_u1524_rankn_fill_admit'}", "len(now)==3844 and len(prior)==3836 and set(now)-set(prior)=={'f32savedfill3836_metadata','f32savedfill3838_incoming_valid','f32savedfill3840_saved_refs','f32savedfill3840_retained_valid','publiccumprod3844_previous_tensor','publiccumprod3844_float_tensor','publiccumprod3844_float_fill','publiccumprod3844_float_lane'}and {n for n in prior if prior[n]!=now[n]}=={'to_command','f64elementaryfill3132_previous_u1524_rankn_fill_admit','u1524_rankn_i64_cumprod_tensor'}"),
  ("'entire current3840 and parent3836 function populations'","'entire current3844 and parent3836 function populations'"),
  ('selected_proof={"complete3840_source_projections":incoming_source_proof}','selected_proof={"complete3844_source_projections":incoming_source_proof}'),
  ('current3840_bound_by_all_complete_parent_inverses=True','current3844_bound_by_all_complete_parent_inverses=True')]
 new,inverse=replace_all(original,changes)
 data['basis-run3840.py']=old;data['run.py']=new.encode();data['basis-source-lock3840.json']=files['source-lock.json'];data['basis-source-binding3840.py']=files['source_binding.py'];data['source_binding.py']=helper
 data['basis-successor-source-check3840.py']=files['successor_source_check.py'];data['successor_source_check.py']=checker
 data['basis-runtime-admission-inputs3840.json']=files['runtime-admission-inputs.json'];data['runtime-admission-inputs.json']=new_binding
 data['cumprod3844-binding-inverse.json']=encode(dict(original=pin(files['runtime-admission-inputs.json']),derived=pin(new_binding),changes=[dict(before=files['runtime-admission-inputs.json'].decode(),after=new_binding.decode(),count=1)]))
 data['cumprod3844-run-inverse.json']=encode(inverse)
 data['cumprod3844-source-check-inverse.json']=read(HERE/'successor-source-check-inverse.json')
 for name in('projection.py','basis-cumprod-derive.py'):data[name]=read(HERE/name)
 unchanged=[n.name for n in ast.parse(old).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name!='main']
 data['cumprod3844-kind.json']=encode(dict(kind='ad84',original_files=37,original_lock=pin(files['source-lock.json']),unchanged_functions=unchanged))
 lock=json.loads(data['source-lock.json']);lock['files']=[dict(path=n,**pin(b),mode=0o644)for n,b in sorted(data.items())if n!='source-lock.json'];data['source-lock.json']=encode(lock);return data,inverse
def derive_reshape(files,old_binding,helper,checker):
 data=dict(files);old=data['run.py'];new,inverse=replace_all(old.decode(),[])
 data['basis-run3840.py']=old;data['run.py']=new.encode();data['basis-source-lock3840.json']=files['source-lock.json'];data['basis-source-binding3840.py']=files['source_binding.py'];data['source_binding.py']=helper
 data['basis-successor-source-check3840.py']=files['successor_source_check.py'];data['successor_source_check.py']=checker;data['basis-runtime-admission-inputs3840.json']=old_binding
 data['cumprod3844-run-inverse.json']=encode(inverse);data['cumprod3844-source-check-inverse.json']=read(HERE/'successor-source-check-inverse.json')
 for name in('projection.py','basis-cumprod-derive.py'):data[name]=read(HERE/name)
 unchanged=[n.name for n in ast.parse(old).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
 data['cumprod3844-kind.json']=encode(dict(kind='reshape36',original_files=24,original_lock=pin(files['source-lock.json']),unchanged_functions=unchanged))
 lock=json.loads(data['source-lock.json']);lock['files']=[dict(path=n,**pin(b),mode=0o644)for n,b in sorted(data.items())if n!='source-lock.json'];data['source-lock.json']=encode(lock);return data,inverse
def derive_comparison(files):
 data=dict(files);old=data['compare.py'];original=old.decode()
 inserted=""" whole_inverse((HERE/'basis-compare3840.py').read_bytes(),(HERE/'compare.py').read_bytes(),json.loads((HERE/'cumprod3844-compare-inverse.json').read_bytes()))
 previous_lock=(HERE/'basis-source-lock3840.json').read_bytes()
 need(pin(previous_lock)==dict(bytes=2800,sha256='47e27762555bc87f09414a5b7a0c333408ccac9a116e35038955e7df2d6efba5'),'whole completed3840 pure source lock')
 previous_rows=json.loads(previous_lock)['files'];need(len(previous_rows)==14,'complete15 original3840 pure sources')
 for row in previous_rows:
  name='basis-compare3840.py'if row['path']=='compare.py'else row['path']
  need(pin((HERE/name).read_bytes())=={k:row[k]for k in('bytes','sha256')},'every complete actual3840 comparison source member')
 return lock
"""
 changes=[
  ("whole_inverse((HERE/'basis-compare3838.py').read_bytes(),(HERE/'compare.py').read_bytes(),json.loads((HERE/'saved3840-compare-inverse.json').read_bytes()))","whole_inverse((HERE/'basis-compare3838.py').read_bytes(),(HERE/'basis-compare3840.py').read_bytes(),json.loads((HERE/'saved3840-compare-inverse.json').read_bytes()))"),
  (" return lock\n",inserted),
  ("dict(bytes=12592828,sha256='215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1')","dict(bytes=12608599,sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb')"),
  ("'actual3840 source and unchanged complete cold limits'","'actual3844 source and unchanged complete cold limits'")]
 new,inverse=replace_all(original,changes);data['basis-compare3840.py']=old;data['basis-source-lock3840.json']=files['source-lock.json'];data['compare.py']=new.encode();data['cumprod3844-compare-inverse.json']=encode(inverse)
 for name in('audit','need','pin','save','module','equal','whole_inverse','flatten','tensor_diff','compare','negative_controls'):
  def segment(raw):
   node=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name==name);return ast.get_source_segment(raw.decode(),node)
  need(segment(old)==segment(new.encode()),'entire original pure comparison function '+name)
 lock=json.loads(data['source-lock.json']);lock['files']=[dict(path=n,**pin(b),mode=0o644)for n,b in sorted(data.items())if n!='source-lock.json'];data['source-lock.json']=encode(lock);return data,inverse
def stage_lock(root):
 rows=[dict(path=p.relative_to(root).as_posix(),**pin(read(p)),mode=0o644)for p in sorted(root.rglob('*'))if p.is_file()];need(not any(p.is_symlink()for p in root.rglob('*')),'whole ordinary stage')
 raw=encode(dict(schema='heptatorch.cumprod3844.original-public-consumer-stage.v1',files=rows));save(root/'stage-lock.json',raw);return dict(files=len(rows)+1,**pin(raw))
def prepare(a):
 roots={k:getattr(a,k)for k in('observer','native36','comparison84','comparison36','admission')};inputs={k:closed(r,k)for k,r in roots.items()}
 source_gate=module(a.admission/'source_check.py','saved3840_finalizer_complete_J_source_gate').validate();need(source_gate['source_files']==115 and source_gate['original78_source_gate']['source_files']==78 and source_gate['original78_source_gate']['whole_admission_edits']==19 and source_gate['all_original14_limits_preserved']and source_gate['whole_original_CLI_unchanged'],'complete final current J source gate')
 helper=read(HERE/'source_binding3844.py');checker=read(HERE/'successor_source_check3844.py');old_binding=inputs['observer']['runtime-admission-inputs.json']
 need(inputs['observer']['source_binding.py']==inputs['native36']['source_binding.py'],'same complete original source projection reader')
 actual=None
 if a.admission_report is not None:
  actual_raw=read(a.admission_report,dict(bytes=a.admission_report_bytes,sha256=a.admission_report_sha256));actual=json.loads(actual_raw)
  need(actual['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and actual['source']==SOURCE and actual['native']==NATIVE,'complete actual current source/native J')
  need(actual['units']==31 and actual['products_per_side']==66 and actual['processes']==64 and actual['external_call_sites']==30931 and actual['original_global_patch_capacity']==32768 and actual['all_inputs_whole_bytes_and_identity_rechecked'],'all original current build and physical predicates')
  need(actual['audit']==dict(process_attempts=0,Torch_import_attempts=0)and not actual['new_native_executed']and not actual['Torch_executed'],'actual independent readonly audit')
  binding_raw=read(a.build_root.parent/'portable-admission-inputs.json',actual['portable_input_binding']);record=json.loads(binding_raw);need(record['schema']=='heptatorch.cumprod3844.complete-physical-binding.v1','entire actual current13-root binding');physical=record['roots']
  for key in('source_root','source_package','build_root','basis'):need(Path(physical[key]).resolve(strict=True)==getattr(a,key).resolve(strict=True),'same exact completed J root '+key)
  previous_root=physical['previous_source_root'];report_pin=pin(actual_raw)
 else:
  need(a.source_only,'actual J mandatory before ready consumers');previous_root='/tmp/HeptaTorch-f32-saved-binary-retains3840-H-v1/actual/source';report_pin=None
 binding=dict(schema='heptatorch.cumprod3844.exact-public84-and36-binding.v1',ready=actual is not None,source=SOURCE,native=NATIVE,aggregate_relative='aggregate.hepta',previous_source_root=previous_root,previous_binding=pin(old_binding),files=[dict(path=n,**pin(b))for n,b in sorted(inputs['admission'].items())],whole_inverses=whole_inverses(inputs['admission']),complete_source_evidence_gate=pin(encode(source_gate)),actual_complete_admission_report=report_pin,reference_reexecuted=False,comparison_changed=False,original_qualification_transferred=False)
 ad,ad_inverse=derive_observer(inputs['observer'],binding,helper,checker);reshape,reshape_inverse=derive_reshape(inputs['native36'],old_binding,helper,checker);comparison36,compare_inverse=derive_comparison(inputs['comparison36'])
 out=a.output.absolute();need(not out.exists(),'fresh complete consumer source root');out.mkdir(parents=True)
 if actual is not None:save(out/'actual-complete-admission.json',actual_raw)
 save(out/'binding.json',encode(binding));save(out/'admission-source-check.json',encode(source_gate))
 guard=read(a.guard84,dict(bytes=5985,sha256='925821a8d4d9c5061c043ed7e1b798ead93b648d0d075a2f61bda8a1ef9b65f9'));reshape_guard=read(a.guard36,dict(bytes=6275,sha256='a456b7b8495d2cc8894c8e4657d6f2bed3367a6e512d0150824aee8e3e3b0363'));process=read(a.process,dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'))
 guard_inverse_raw=read(a.guard36_inverse);guard_inverse=json.loads(guard_inverse_raw);x=guard
 need(guard_inverse['original']==pin(guard)and guard_inverse['derived']==pin(reshape_guard)and len(guard_inverse['changes'])==11 and guard_inverse['original_phase_seconds']==1200 and guard_inverse['original_outer_seconds']==3600,'whole original36 guard derivation and budgets')
 for e in guard_inverse['changes']:need(x.count(e['before'].encode())==e['count'],'whole original guard forward count');x=x.replace(e['before'].encode(),e['after'].encode())
 need(x==reshape_guard,'entire original36 guard')
 for e in reversed(guard_inverse['changes']):need(x.count(e['after'].encode())==e['count'],'whole original guard reverse count');x=x.replace(e['after'].encode(),e['before'].encode())
 need(x==guard,'entire original84 guard recovered')
 locks={};checks={};proofs={}
 for label,sub,consumer,comparison,g in [('ad84','observer',ad,inputs['comparison84'],guard),('reshape36','native',reshape,comparison36,reshape_guard)]:
  stage=out/label/'package'
  for prefix,files in [(sub,consumer),('comparison',comparison),('admission',inputs['admission'])]:
   for name,b in files.items():save(stage/prefix/name,b)
  save(stage/'guard.py',g);save(stage/'basis-process.py',process)
  if label=='reshape36':save(stage/'runtime-binding.json',encode(binding));save(stage/'guard-inverse.json',guard_inverse_raw);save(stage/'basis-guard.py',guard)
  locks[label]=stage_lock(stage);checks[label]=module(stage/sub/'run.py','saved3840_'+label+'_source').source();module(stage/'comparison/compare.py','saved3840_'+label+'_unchanged_compare_source').source()
  if actual is not None:
   B=module(stage/sub/'source_binding.py','saved3840_'+label+'_actual_projections');_,_,_,proofs[label]=B.bind(a,read,actual,binding)
 for key,root in roots.items():need(closed(root,key)==inputs[key],'every complete original/current input unchanged')
 if actual is not None:need(read(a.admission_report)==actual_raw,'whole actual J unchanged')
 report=dict(status='PASS_ACTUAL3844_ORIGINAL84_AND36_READY_SOURCE_BINDINGS_ONLY'if actual is not None else'PASS_PREPARED3844_ORIGINAL84_AND36_SOURCE_ONLY',source=SOURCE,native=NATIVE,ready=actual is not None,complete_actual_admission=report_pin,stage_locks=locks,source_projections=proofs,original_observer37=pin(inputs['observer']['source-lock.json']),original_signed36_24=pin(inputs['native36']['source-lock.json']),ad84_run_inverse=ad_inverse,reshape36_run_inverse=reshape_inverse,reshape36_comparison_inverse=compare_inverse,source_checks=checks,original_phase_seconds=1200,original_outer_seconds=3600,reference_reexecuted=False,native_executed=False,Torch_executed=False,original84_qualified=False,reshape36_qualified=False)
 save(out/'report.json',encode(report));print(json.dumps({k:report[k]for k in('status','ready','source','native','stage_locks')},sort_keys=True));return report
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked source finalizer');os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False)
 for name in('observer','native36','comparison84','comparison36','admission','guard84','guard36','guard36-inverse','process','output'):p.add_argument('--'+name,type=Path,required=True)
 for name in('source-root','source-package','build-root','basis','admission-report'):p.add_argument('--'+name,type=Path)
 p.add_argument('--admission-report-bytes',type=int);p.add_argument('--admission-report-sha256');p.add_argument('--source-only',action='store_true');a=p.parse_args()
 if a.admission_report is not None:need(all(getattr(a,n)is not None for n in('source_root','source_package','build_root','basis','admission_report_bytes','admission_report_sha256')),'all complete actual physical inputs required')
 prepare(a)
if __name__=='__main__':main()
