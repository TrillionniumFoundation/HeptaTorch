"""Rebind complete physical producer identities for the portable3845 storage-growth chain."""
import argparse,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
TEMPLATE_LOCK=dict(bytes=36026,sha256='b40dff9208b61d7d2e5b5f5c039bd7ccd86f7f4333286bd7ee4a400646a09480')
SOURCE=dict(bytes=12613081,sha256='096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6')
PARENT=dict(bytes=12608599,sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb')
NATIVE=dict(bytes=13402112,sha256='033efae27a773e81c8e939431571ad4e92be5ac0e37767a89297a016ff463d67')
PARENT_NATIVE=dict(bytes=13398016,sha256='918b1bdf51d933aac6b056b02892d7a57eaccfccdce7841f012ef6cf6e9cdf8f')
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
 need(len(lock['files'])==174 and names(root)=={r['path']for r in lock['files']}|{'source-lock.json'},'complete original175 template')
 data={r['path']:read(root/r['path'],r)for r in lock['files']};data['source-lock.json']=lock_raw
 gate=module(root/'source_check.py','portable3845_original175_template').validate();need(gate['source_files']==175,'complete original source gate')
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
def verify_edits(original,current,edits):
 raw=original
 for row in edits:
  before=row['before'].encode();after=row['after'].encode();count=row['occurrences']
  need(type(count)is int and count>0 and raw.count(before)==count,'complete composed forward occurrences')
  raw=raw.replace(before,after,count)
 need(raw==current,'entire composed forward file')
 for row in reversed(edits):
  before=row['before'].encode();after=row['after'].encode();count=row['occurrences']
  need(raw.count(after)==count,'complete composed inverse occurrences');raw=raw.replace(after,before,count)
 need(raw==original,'entire composed original file')
 return dict(original=pin(original),current=pin(current),edits=edits,whole_file_inverse=True)
def validate_self():
 here=Path(__file__).resolve().parent;lock_raw=read(here/'source-lock.json');lock=json.loads(lock_raw)
 need(lock['schema']=='heptatorch.portable3845.preparation-source.v1'and len(lock['files'])==3
  and names(here)=={'prepare.py','basis-prepare3844.py','prepare-inverse.json','source-lock.json'},'whole four-file preparation source')
 data={r['path']:read(here/r['path'],r)for r in lock['files']}
 need(set(data)=={'prepare.py','basis-prepare3844.py','prepare-inverse.json'},'exact preparation source names')
 original=read(here/'basis-prepare3844.py',dict(bytes=11451,sha256='122634a455157b27f6e8b61097f907df7fdf1c47407303246e3510a2f4af69ad'))
 proof=json.loads(data['prepare-inverse.json']);actual=verify_edits(original,data['prepare.py'],proof['edits'])
 need(actual==proof,'entire original preparation source inverse')
 return dict(source_files=4,original=pin(original),current=pin(data['prepare.py']),inverse=pin(data['prepare-inverse.json']),whole_file_inverse=True)
def pin_line(raw,name):
 lines=[line for line in raw.decode().splitlines()if line.startswith(name+'=dict(')]
 need(len(lines)==1,'one whole physical pin line');return lines[0]
def runtime(a,data,materialize=True):
 parent=a.parent_actual.resolve(strict=True);basis=a.basis.resolve(strict=True);canonical=a.canonical.resolve(strict=True)
 read(canonical,CANONICAL)
 parent_report=parent.parent/'report.json';parent_proof=parent/'source/preparation.json'
 parent_raw=read(parent_report);source_raw=read(parent_proof,dict(bytes=3252,sha256='e3642bcc721665634d945a85a600316ed52c39f84e8d7fba0360540883409eb9'))
 parent_source=read(parent/'source/aggregate.hepta',PARENT);jraw=read(a.parent_admission)
 admitted(jraw,PARENT,PARENT_NATIVE,30931);g=json.loads(parent_raw);s=json.loads(source_raw)
 need(g['status']=='PASS_COMPLETE_3844_REPAIRED_SOURCE_AND_PAIRED_NATIVE_BUILD_ONLY'and g['source']==PARENT
  and g['native']==PARENT_NATIVE and g['unit_count']==31 and g['external_calls']==30931
  and g['all_66_products_identical']and g['all_parent_inputs_unchanged']and g['original_limits_unchanged'],'whole actual parent producer')
 need(s['status']=='SOURCE_DERIVED_NOT_QUALIFIED'and s['source']==PARENT and s['functions']==3844
  and s['unchanged_functions']==3839 and s['whole_parent_inverse']and s['whole_basis_inverses']
  and s['old_integer_entry_preserved_as']=='publiccumprod3844_previous_tensor','complete whole actual parent source proof')
 old=data['runtime/guard.py'];newroot=a.output.parent.absolute();need(a.output.name=='package','original complete runtime layout')
 edits=[("ROOT = Path('/tmp/HeptaTorch-storage-growth3845-paired-native-H-v1')",'ROOT = Path('+repr(str(newroot))+')'),
  ("PARENT = Path('/tmp/HeptaTorch-float-cumprod3844-paired-native-H-v1/actual')",'PARENT = Path('+repr(str(parent))+')'),
  ("BASIS = Path('/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis')",'BASIS = Path('+repr(str(basis))+')'),
  ("CANONICAL = Path('/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/canonical800.hepta')",'CANONICAL = Path('+repr(str(canonical))+')'),
  ("dict(bytes=19573, sha256='97d449aa13451573aa93ce1c73057b08ff8e805aacfda30cde9df9c5b22c01af')","dict(bytes="+str(len(parent_raw))+", sha256='"+pin(parent_raw)['sha256']+"')"),
  ("Path('/tmp/HeptaTorch-cumprod3844-complete-admission-H-v1/actual/admission.json')",'Path('+repr(str(a.parent_admission.resolve(strict=True)))+')'),
  ("dict(bytes=9835129, sha256='328f2ed454426c09ee8f16868bc21fb153d293d71b12514972d2a848085b58b1')","dict(bytes="+str(len(jraw))+", sha256='"+pin(jraw)['sha256']+"')")]
 guard,inverse=changed(old,edits)
 selected={n[len('runtime/'):]:b for n,b in data.items()if n.startswith('runtime/')};need(len(selected)==37,'complete37 original runtime sources')
 selected['guard.py']=guard;index_original=selected['runtime-source-index.json'];index=json.loads(index_original)
 need(index['schema']=='heptatorch.storagegrowth3845.runtime-controller-source.v1'and len(index['files'])==36
  and set(index['files'])==set(selected)-{'runtime-source-index.json'},'whole original36 runtime file index')
 for n,want in index['files'].items():need(pin(data['runtime/'+n])==want,'every original indexed runtime source')
 index['files']['guard.py']=pin(guard);selected['runtime-source-index.json']=encoded(index)
 index_back=json.loads(selected['runtime-source-index.json']);index_back['files']['guard.py']=pin(old)
 need(encoded(index_back)==index_original,'whole runtime index inverse changes only guard identity')
 if materialize:
  a.output.mkdir(parents=True,exist_ok=False)
  for n,b in selected.items():save(a.output/n,b)
 need(read(parent_report)==parent_raw and read(parent_proof)==source_raw and read(parent/'source/aggregate.hepta')==parent_source
  and read(a.parent_admission)==jraw,'all whole parent inputs unchanged')
 return dict(status='PASS_PORTABLE3845_COMPLETE_RUNTIME_PREPARATION_ONLY',source_files=37,guard_inverse=inverse,
  runtime_index_inverse=dict(original=pin(index_original),current=pin(selected['runtime-source-index.json']),changed_path=['files','guard.py'],whole_reverse_equal=True),
  actual_parent_report=pin(parent_raw),actual_parent_source=pin(source_raw),complete_parent_admission=pin(jraw),
  files={n:pin(b)for n,b in selected.items()},all_HIA_bodies_unchanged=True,native_executed=False,Torch_executed=False)
def admission(a,data,template_gate):
 parent_package=a.parent_admission_package.resolve(strict=True);current_runtime=a.runtime.resolve(strict=True)
 parent_gate=module(parent_package/'source_check.py','portable3845_actual_parent115').validate()
 need(parent_gate['source_files']==115,'complete actual115 parent admission sources')
 parent_names={n[len('basis3844/'):]for n in data if n.startswith('basis3844/')}
 need(len(parent_names)==115 and names(parent_package)==parent_names,'every actual parent source and unchanged population')
 dry=argparse.Namespace(**(vars(a)|dict(output=current_runtime)))
 expected=runtime(dry,data,materialize=False)
 expected.update(template_lock=TEMPLATE_LOCK,complete_original_template_source_gate=template_gate,preparer_source_gate=validate_self())
 runtime_record_raw=read(a.runtime_record);need(json.loads(runtime_record_raw)==expected,'entire runtime preparation independently rederived')
 need(names(current_runtime)==set(expected['files']),'all actual37 producer sources')
 values=dict(data)
 for n in parent_names:values['basis3844/'+n]=read(parent_package/n)
 for n,want in expected['files'].items():values['runtime/'+n]=read(current_runtime/n,want)
 parent_raw=read(a.parent_admission);admitted(parent_raw,PARENT,PARENT_NATIVE,30931)
 guard_raw=read(a.guard);guard=json.loads(guard_raw)
 need(guard['status']=='PASS_COMPLETE_3845_REPAIRED_SOURCE_AND_PAIRED_NATIVE_BUILD_ONLY'and guard['source']==SOURCE and guard['native']==NATIVE
  and guard['unit_count']==31 and guard['external_calls']==30961 and guard['all_66_products_identical']and guard['all_parent_inputs_unchanged'],'entire actual current paired producer')
 old=data['admission.py'];edits=[]
 for name,raw in [('PARENT_ADMISSION',parent_raw),('GUARD',guard_raw)]:
  edits.append((pin_line(old,name),name+'=dict(bytes='+str(len(raw))+",sha256='"+pin(raw)['sha256']+"')"))
 values['admission.py'],inverse=changed(old,edits)
 original_parent=data['basis3844/admission.py'];actual_parent=values['basis3844/admission.py']
 parent_restore=[(pin_line(actual_parent,name),pin_line(original_parent,name))for name in('PARENT_ADMISSION','GUARD')]
 restored,parent_inverse=changed(actual_parent,parent_restore);need(restored==original_parent,'whole parent reader differs only in the two physical report pins')
 original_j_inverse=json.loads(data['admission-inverse.json'])
 need(verify_edits(original_parent,old,original_j_inverse['edits'])==original_j_inverse,'whole frozen predecessor reader inverse')
 composed=[dict(before=a,after=b,occurrences=1)for a,b in parent_restore]+original_j_inverse['edits']+[dict(before=a,after=b,occurrences=1)for a,b in edits]
 values['admission-inverse.json']=encoded(verify_edits(actual_parent,values['admission.py'],composed))
 original_guard=data['inverses/guard/basis-guard.py'];old_guard=data['runtime/guard.py']
 original_guard_inverse=json.loads(data['inverses/guard/guard.py-inverse.json'])
 need(verify_edits(original_guard,old_guard,original_guard_inverse['edits'])==original_guard_inverse,'whole original complete guard inverse')
 guard_edits=original_guard_inverse['edits']+[dict(before=r['before'],after=r['after'],occurrences=r['count'])for r in expected['guard_inverse']['edits']]
 values['inverses/guard/guard.py-inverse.json']=encoded(verify_edits(original_guard,values['runtime/guard.py'],guard_edits))
 lock=json.loads(data['source-lock.json']);lock['files']=[dict(path=n,mode=420,**pin(b))for n,b in sorted(values.items())if n!='source-lock.json'];values['source-lock.json']=encoded(lock)
 need(set(values)==set(data)and len(values)==175,'unchanged complete175 source population')
 a.output.mkdir(parents=True,exist_ok=False)
 for n,b in values.items():save(a.output/n,b)
 gate=module(a.output/'source_check.py','portable3845_derived_complete175').validate();need(gate['source_files']==175,'entire original source and reader gates')
 need(read(a.parent_admission)==parent_raw and read(a.guard)==guard_raw and read(a.runtime_record)==runtime_record_raw,'whole actual inputs unchanged')
 for n in parent_names:need(read(parent_package/n)==values['basis3844/'+n],'all115 actual parent sources reread')
 for n in expected['files']:need(read(current_runtime/n)==values['runtime/'+n],'all37 actual producer sources reread')
 return dict(status='PASS_PORTABLE3845_COMPLETE_ADMISSION_PREPARATION_ONLY',source_files=175,complete_parent_source_gate=parent_gate,
  complete_current_source_gate=gate,admission_pin_inverse=inverse,actual_parent_pin_inverse=parent_inverse,
  composed_admission_inverse=pin(values['admission-inverse.json']),composed_guard_inverse=pin(values['inverses/guard/guard.py-inverse.json']),
  actual_guard=pin(guard_raw),actual_parent_admission=pin(parent_raw),runtime_preparation=pin(runtime_record_raw),
  all_native_object_projection_and_process_predicates_preserved=True,native_executed=False,Torch_executed=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated source preparation')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('mode',choices=['runtime','admission'])
 for name in('template','parent-actual','parent-admission','basis','canonical','output','record'):p.add_argument('--'+name,type=Path,required=True)
 for name in('parent-admission-package','runtime','runtime-record','guard'):p.add_argument('--'+name,type=Path)
 a=p.parse_args();a.template=a.template.resolve(strict=True);a.output=a.output.absolute();a.record=a.record.absolute()
 need(not a.output.exists()and not a.output.is_symlink()and not a.record.exists()and not a.record.is_relative_to(a.output),'new output directory and separate immutable record')
 if a.mode=='admission':need(all(getattr(a,n)is not None for n in('parent_admission_package','runtime','runtime_record','guard')),'complete actual current admission arguments')
 os.umask(0o022);own_gate=validate_self();data,gate=full_template(a.template)
 result=runtime(a,data)if a.mode=='runtime'else admission(a,data,gate)
 for n,b in data.items():need(read(a.template/n)==b,'every original175 template source reread')
 result.update(template_lock=TEMPLATE_LOCK,complete_original_template_source_gate=gate,preparer_source_gate=own_gate);save(a.record,result)
 print(json.dumps(dict(status=result['status'],source_files=result['source_files'],record=pin(read(a.record)),native_executed=False,Torch_executed=False),sort_keys=True))
if __name__=='__main__':main()
