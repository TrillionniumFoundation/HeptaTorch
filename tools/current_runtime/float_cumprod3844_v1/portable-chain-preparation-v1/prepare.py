"""Rebind complete physical producer identities for the portable3844 chain."""
import argparse,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
TEMPLATE_LOCK=dict(bytes=23321,sha256='d026062de62a517faae83227ed3a4ee256e37037352049a69fa89746838af86d')
SOURCE=dict(bytes=12608599,sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb')
PARENT=dict(bytes=12592828,sha256='215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1')
NATIVE=dict(bytes=13398016,sha256='918b1bdf51d933aac6b056b02892d7a57eaccfccdce7841f012ef6cf6e9cdf8f')
PARENT_NATIVE=dict(bytes=13381632,sha256='8d7b99003ef84ed707a7e529b42e990a609d1ea36e3e3b25d786b0ad4e275aac')
CANONICAL=dict(bytes=2664217,sha256='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==420,'ordinary complete source')
 raw=p.read_bytes();need(identity(s)==identity(p.lstat())and len(raw)==s.st_size,'whole stable source')
 if want is not None:need(pin(raw)=={k:want[k]for k in('bytes','sha256')},'whole fixed source')
 return raw
def save(p,data):
 raw=data if isinstance(data,bytes)else encoded(data);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(raw)
 p.chmod(420);need(read(p)==raw,'whole written source')
def module(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def names(root):
 need(root.is_dir()and not root.is_symlink()and not any(p.is_symlink()for p in root.rglob('*')),'ordinary closed source directory')
 return{p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}
def full_template(root):
 lock_raw=read(root/'source-lock.json',TEMPLATE_LOCK);lock=json.loads(lock_raw)
 need(len(lock['files'])==114 and names(root)=={r['path']for r in lock['files']}|{'source-lock.json'},'complete original115 template')
 data={r['path']:read(root/r['path'],r)for r in lock['files']};data['source-lock.json']=lock_raw
 gate=module(root/'source_check.py','portable3844_original115_template').validate();need(gate['source_files']==115,'complete original source gate')
 return data,gate
def changed(raw,edits):
 text=raw.decode();before=text
 for a,b in edits:need(text.count(a)==1,'one exact whole forward occurrence');text=text.replace(a,b,1)
 back=text
 for a,b in reversed(edits):need(back.count(b)==1,'one exact whole inverse occurrence');back=back.replace(b,a,1)
 need(back==before,'entire original source inverse')
 return text.encode(),dict(before=pin(raw),after=pin(text.encode()),edits=[dict(before=a,after=b,count=1)for a,b in edits],whole_forward_and_reverse_equal=True)
def admitted(raw,source,native,calls):
 d=json.loads(raw);need(d['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and d['source']==source and d['native']==native,'complete actual source/native admission')
 need(d['units']==31 and d['products_per_side']==66 and d['processes']==64 and d['external_call_sites']==calls
  and d['original_global_patch_capacity']==32768 and d['all_inputs_whole_bytes_and_identity_rechecked']
  and d['all_actual_modes_and_executable_bits_verified']and d['full_original_linker_frames_reconstructed']
  and d['whole_object_stack_recomputed']and d['audit']==dict(process_attempts=0,Torch_import_attempts=0)
  and not d['new_native_executed']and not d['Torch_executed'],'all unchanged original complete physical predicates')
 return d
def runtime(a,data,materialize=True):
 parent=a.parent_actual.resolve(strict=True);basis=a.basis.resolve(strict=True);canonical=a.canonical.resolve(strict=True)
 read(canonical,CANONICAL)
 parent_raw=read(parent/'report.json');source_raw=read(parent/'source/report.json');jraw=read(a.parent_admission)
 admitted(jraw,PARENT,PARENT_NATIVE,31609);g=json.loads(parent_raw);s=json.loads(source_raw)
 need(g['status']=='PASS_COMPLETE_PARENT_SOURCE_PROJECTION_AND_PAIRED_NATIVE_BUILD_ONLY'and g['source']==PARENT
  and g['native']==PARENT_NATIVE and g['source_report']==pin(source_raw),'whole actual parent producer')
 need(s['status']=='PASS_COMPLETE_ORIGINAL_PARENT_AND_CURRENT_SOURCE_ONLY'and s['source']==PARENT
  and s['whole_parent_inverse']and s['all_original_parent_gates_reexecuted_twice'],'complete actual parent source proof')
 old=data['runtime/guard.py'];newroot=a.output.parent.absolute();need(a.output.name=='package','original complete runtime layout')
 edits=[("ROOT = Path('/tmp/HeptaTorch-float-cumprod3844-paired-native-H-v1')",'ROOT = Path('+repr(str(newroot))+')'),
  ("PARENT = Path('/tmp/HeptaTorch-f32-saved-binary-retains3840-H-v1/actual')",'PARENT = Path('+repr(str(parent))+')'),
  ("BASIS = Path('/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis')",'BASIS = Path('+repr(str(basis))+')'),
  ("CANONICAL = Path('/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/canonical800.hepta')",'CANONICAL = Path('+repr(str(canonical))+')'),
  ("dict(bytes=20623, sha256='926b39113c56230a28e692845195a76eb40df6f7dba01847ad00049772197121')","dict(bytes="+str(len(parent_raw))+", sha256='"+pin(parent_raw)['sha256']+"')"),
  ("dict(bytes=4319746, sha256='f7c22a14026de1bbc15bcf01a610a556a446220480bc1f7c224f60d0a6e82322')","dict(bytes="+str(len(source_raw))+", sha256='"+pin(source_raw)['sha256']+"')")]
 guard,inverse=changed(old,edits)
 selected={n[len('runtime/'):]:b for n,b in data.items()if n.startswith('runtime/')};need(len(selected)==31,'complete31 original runtime sources');selected['guard.py']=guard
 if materialize:
  a.output.mkdir(parents=True,exist_ok=False)
  for n,b in selected.items():save(a.output/n,b)
 need(read(parent/'report.json')==parent_raw and read(parent/'source/report.json')==source_raw and read(a.parent_admission)==jraw,'all whole parent inputs unchanged')
 return dict(status='PASS_PORTABLE3844_COMPLETE_RUNTIME_PREPARATION_ONLY',source_files=31,guard_inverse=inverse,
  actual_parent_report=pin(parent_raw),actual_parent_source=pin(source_raw),complete_parent_admission=pin(jraw),
  files={n:pin(b)for n,b in selected.items()},all_HIA_bodies_unchanged=True,native_executed=False,Torch_executed=False)
def admission(a,data,template_gate):
 parent_package=a.parent_admission_package.resolve(strict=True);current_runtime=a.runtime.resolve(strict=True)
 parent_gate=module(parent_package/'source_check.py','portable3844_actual_parent78').validate()
 need(parent_gate['source_files']==78,'complete actual78 parent admission sources')
 parent_names={n[len('basis3840/'):]for n in data if n.startswith('basis3840/')}
 need(len(parent_names)==78 and names(parent_package)==parent_names,'every actual parent source and unchanged population')
 dry=argparse.Namespace(**(vars(a)|dict(output=current_runtime)))
 expected=runtime(dry,data,materialize=False);expected.update(template_lock=TEMPLATE_LOCK,complete_original_template_source_gate=template_gate)
 runtime_record_raw=read(a.runtime_record);need(json.loads(runtime_record_raw)==expected,'entire runtime preparation independently rederived')
 need(names(current_runtime)==set(expected['files']),'all actual31 producer sources')
 values=dict(data)
 for n in parent_names:values['basis3840/'+n]=read(parent_package/n)
 for n,want in expected['files'].items():values['runtime/'+n]=read(current_runtime/n,want)
 parent_raw=read(a.parent_admission);admitted(parent_raw,PARENT,PARENT_NATIVE,31609)
 guard_raw=read(a.guard);guard=json.loads(guard_raw)
 need(guard['status']=='PASS_COMPLETE_3844_REPAIRED_SOURCE_AND_PAIRED_NATIVE_BUILD_ONLY'and guard['source']==SOURCE and guard['native']==NATIVE
  and guard['unit_count']==31 and guard['external_calls']==30931 and guard['all_66_products_identical']and guard['all_parent_inputs_unchanged'],'entire actual current paired producer')
 old=data['admission.py'];edits=[]
 for name,raw in [('PARENT_ADMISSION',parent_raw),('GUARD',guard_raw)]:
  lines=[line for line in old.decode().splitlines()if line.startswith(name+'=dict(')];need(len(lines)==1,'one complete original pin line')
  edits.append((lines[0],name+'=dict(bytes='+str(len(raw))+",sha256='"+pin(raw)['sha256']+"')"))
 values['admission.py'],inverse=changed(old,edits)
 lock=json.loads(data['source-lock.json']);lock['files']=[dict(path=n,mode=420,**pin(b))for n,b in sorted(values.items())if n!='source-lock.json'];values['source-lock.json']=encoded(lock)
 need(set(values)==set(data)and len(values)==115,'unchanged complete115 source population')
 a.output.mkdir(parents=True,exist_ok=False)
 for n,b in values.items():save(a.output/n,b)
 gate=module(a.output/'source_check.py','portable3844_derived_complete115').validate();need(gate['source_files']==115,'entire original source and reader gates')
 need(read(a.parent_admission)==parent_raw and read(a.guard)==guard_raw and read(a.runtime_record)==runtime_record_raw,'whole actual inputs unchanged')
 for n in parent_names:need(read(parent_package/n)==values['basis3840/'+n],'all78 actual parent sources reread')
 for n in expected['files']:need(read(current_runtime/n)==values['runtime/'+n],'all31 actual producer sources reread')
 return dict(status='PASS_PORTABLE3844_COMPLETE_ADMISSION_PREPARATION_ONLY',source_files=115,complete_parent_source_gate=parent_gate,
  complete_current_source_gate=gate,admission_pin_inverse=inverse,actual_guard=pin(guard_raw),actual_parent_admission=pin(parent_raw),
  runtime_preparation=pin(runtime_record_raw),all_native_object_projection_and_process_predicates_preserved=True,native_executed=False,Torch_executed=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source preparation')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('mode',choices=['runtime','admission'])
 for name in('template','parent-actual','parent-admission','basis','canonical','output','record'):p.add_argument('--'+name,type=Path,required=True)
 for name in('parent-admission-package','runtime','runtime-record','guard'):p.add_argument('--'+name,type=Path)
 a=p.parse_args();a.template=a.template.resolve(strict=True);a.output=a.output.absolute();a.record=a.record.absolute()
 need(not a.output.exists()and not a.output.is_symlink()and not a.record.exists()and not a.record.is_relative_to(a.output),'new output directory and separate immutable record')
 if a.mode=='admission':need(all(getattr(a,n)is not None for n in('parent_admission_package','runtime','runtime_record','guard')),'complete actual current admission arguments')
 os.umask(0o022);data,gate=full_template(a.template)
 result=runtime(a,data)if a.mode=='runtime'else admission(a,data,gate)
 for n,b in data.items():need(read(a.template/n)==b,'every original115 template source reread')
 result.update(template_lock=TEMPLATE_LOCK,complete_original_template_source_gate=gate);save(a.record,result)
 print(json.dumps(dict(status=result['status'],source_files=result['source_files'],record=pin(read(a.record)),native_executed=False,Torch_executed=False),sort_keys=True))
if __name__=='__main__':main()
