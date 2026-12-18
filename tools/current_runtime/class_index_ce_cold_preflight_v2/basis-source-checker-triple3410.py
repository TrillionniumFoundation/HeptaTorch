"""Read every frozen source and replay whole-file inverses and resource boundary controls."""
import argparse, ast, copy, hashlib, importlib.util, json, sys
from pathlib import Path
def need(v,m):
 if not v: raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def inverse(original,current,record):
 need(pin(original)==record['original'] and pin(current)==record['derived'],'whole inverse identities')
 a=original
 for e in record['edits']:
  before,after=e['before'].encode(),e['after'].encode()
  need(before and after and a.count(before)==e['count'],'whole forward cardinality')
  a=a.replace(before,after)
 b=current
 for e in reversed(record['edits']):
  before,after=e['before'].encode(),e['after'].encode()
  need(b.count(after)==e['count'],'whole reverse cardinality')
  b=b.replace(after,before)
 need(a==current and b==original and record['whole_original_inverse'] is True,'both entire files restored')
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--repository',required=True,type=Path);p.add_argument('--report',required=True,type=Path);p.add_argument('--physical-source',action='store_true');a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'full checked isolated source gate')
 root=a.repository;here=root/'tests/training_f32_triple3410_shared_v1';wrapper=root/'tools/current_runtime/rankn_f32_triple3410_resource_cold_v1';cold=root/'tools/current_runtime/rankn_f32_triple3410_cold_v1'
 lock=json.loads((here/'source-lock.json').read_bytes());inputs={}
 def read(path):
  import stat
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not path.is_symlink(),'ordinary complete source')
  raw=path.read_bytes();z=path.lstat();need(len(raw)==s.st_size and all(getattr(s,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable entire source')
  need(inputs.setdefault(str(path),pin(raw))==pin(raw),'unchanged repeated full input')
  return raw
 for rel,wanted in lock['files'].items():
  path=root/rel;raw=read(path);need(pin(raw)==wanted,'complete frozen source '+rel)
  if path.suffix=='.py':ast.parse(raw)
 inverse(read(here/'basis-paired-admission-double3395.py'),read(here/'paired_admission.py'),json.loads(read(here/'paired-admission-inverse.json')))
 inverse(read(wrapper/'basis-bootstrap-triple3410.py'),read(wrapper/'run.py'),json.loads(read(wrapper/'wrapper-inverse.json')))
 inverse(read(cold/'basis-run-portable-double.py'),read(cold/'run.py'),json.loads(read(cold/'controller-inverse.json')))
 reader=load(here/'paired_admission.py','complete_triple_admission_source_gate')
 need(reader.COLD_FILES==json.loads(read(here/'cold-lock.json')) and reader.WRAPPER_FILES==json.loads(read(here/'resource-lock.json')),'all cold and wrapper exact source populations')
 for directory,files in ((cold,reader.COLD_FILES),(wrapper,reader.WRAPPER_FILES)):
  # Git publication manifests live outside these immutable copied execution directories.
  for name,wanted in files.items():need(pin(read(directory/name))==wanted,'all complete helper bytes')
 original=ast.parse(read(here/'basis-paired-admission-double3395.py'));current=ast.parse(read(here/'paired_admission.py'))
 def bodies(tree):
  return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(tree) if isinstance(n,ast.FunctionDef)}
 old,new=bodies(original),bodies(current)
 protected=('_process','bind','load','inventory')
 need(all(old[n]==new[n] for n in protected),'whole original process physical-read loader and inventory functions unchanged')
 oldmod=load(here/'basis-paired-admission-double3395.py','whole_old_paired_source_gate')
 need(reader.LIMITS==oldmod.LIMITS and reader.BAD_PROCESS==oldmod.BAD_PROCESS and reader.FLAGS_FALSE==oldmod.FLAGS_FALSE and reader.FLAGS_TRUE==oldmod.FLAGS_TRUE,'all original limits and complete process and scope predicates')
 x=dict(reader.RESOURCE_LIMITS);x['schema']=oldmod.RESOURCE_LIMITS['schema']
 need(x==oldmod.RESOURCE_LIMITS,'all original numeric resource limits')
 need(pin(read(wrapper/'resource.py'))==reader.RESOURCE and pin(read(wrapper/'current_runtime_process.py'))==reader.SUPERVISOR,'whole original7709 and9586 bytes')
 res=load(wrapper/'resource.py','whole_resource_controls')
 controls=[]
 for startup in (False,True):
  base=dict(disk_free_bytes=reader.RESOURCE_LIMITS['startup_disk_bytes' if startup else 'disk_reserve_bytes'],memory_available_bytes=reader.RESOURCE_LIMITS['startup_memory_bytes' if startup else 'memory_reserve_bytes'],group_logical_bytes=reader.RESOURCE_LIMITS['stop_before_group_bytes']-1,group_allocated_bytes=0)
  need(res.violation(base,reader.RESOURCE_LIMITS,startup=startup) is None,'exact admitted resource boundary')
  for field,expected in (('disk_free_bytes','HOSTED_DISK_RESERVE'),('memory_available_bytes','HOSTED_MEMORY_RESERVE'),('group_logical_bytes','HOSTED_GROUP_OUTPUT_BOUND'),('group_allocated_bytes','HOSTED_GROUP_OUTPUT_BOUND')):
   bad=dict(base);bad[field]=reader.RESOURCE_LIMITS['stop_before_group_bytes'] if field.startswith('group_') else bad[field]-1
   need(res.violation(bad,reader.RESOURCE_LIMITS,startup=startup)==expected,'actual original predicate rejects boundary')
   controls.append(dict(startup=startup,field=field,status='PASS_EXPECTED_REJECTION',reason=expected))
 # Reject one real source-predicate loss using the complete independently frozen inverse.
 damaged=read(here/'paired_admission.py').replace(b'row["stdout_EOF"] is True',b'True',1)
 need(damaged!=read(here/'paired_admission.py'),'one complete source mutation')
 try:inverse(read(here/'basis-paired-admission-double3395.py'),damaged,json.loads(read(here/'paired-admission-inverse.json')))
 except ValueError:controls.append(dict(field='complete_actual_stdout_EOF_gate_removed',status='PASS_EXPECTED_REJECTION'))
 else:raise ValueError('removed original process gate accepted')
 physical=None
 if a.physical_source:
  config=json.loads(read(wrapper/'basis-config.json'))
  need(read(reader.OLD_CONFIG)==read(wrapper/'basis-config.json'),'all original physical3410 config bytes')
  source=read(config['source']);proof_raw=read(config['source_report']);proof=json.loads(proof_raw)
  need(pin(source)==config['source_pin'] and pin(proof_raw)==config['source_report_pin'],'whole actual initial FMA source/proof')
  need(proof['status']=='PASS_COMPLETE_F32_TANH_VJP_FMA_SOURCE_ONLY' and proof['functions']==3395 and proof['source']==pin(source) and proof['all_complete_inputs_unchanged'],'whole actual FMA source status')
  need(all(proof['graft'][k] for k in ('whole_parent_inverse','all3394_other_functions_unchanged','whole_original_vjp_inverse','sigmoid_block_unchanged','outer_gradient_multiply_unchanged')) and proof['complete_existing_fmaf_closure'] and len(proof['corruption_controls'])==8 and all(c['status']=='PASS_EXPECTED_REJECTION' for c in proof['corruption_controls']),'all whole FMA parent scalar and8 controls')
  portable=load(cold/'source_admission.py','complete_source_preflight_portable')
  custody=portable.admit(config,proof,source,inputs,read,pin,need)
  need(len(config['source_producer_inputs'])==9,'all9 original producer files')
  for rel,want in config['source_producer_inputs'].items():need(pin(read(Path(config['source_repository'])/rel))==want,'whole producer input')
  for kind in ('inputs','parents'):
   for path,want in proof[kind].items():need(pin(read(path))==want,'whole original proof input')
  double=load(cold/'double_admission.py','complete_source_preflight_double')
  source,doubleproof,dcustody=double.admit(config,source,inputs,read,pin,need)
  triple=load(cold/'triple_admission.py','complete_source_preflight_triple')
  source,tripleproof,tcustody=triple.admit(config,source,inputs,read,pin,need)
  need(pin(source)==reader.SOURCE and tcustody['parent_native']==reader.DOUBLE_NATIVE,'whole actual new source and original double native')
  physical=dict(source=pin(source),proof=pin(tripleproof),portable=custody,double=dcustody,triple=tcustody)
 need(all(pin(Path(k).read_bytes())==v for k,v in list(inputs.items())),'all complete inputs reread unchanged')
 report=dict(schema='heptatorch.f32-triple3410.strict-shared-source.v1',status='PASS_COMPLETE_SOURCE_AND_RESOURCE_BOUNDARIES',inputs=inputs,protected_whole_functions=list(protected),whole_file_inverses=3,corruption_controls=controls,physical_source=physical,actual_resource_pair_admitted=False,native_application_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
 with a.report.open('x') as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps(dict(status=report['status'],inputs=len(inputs),controls=len(controls),physical_source_checked=physical is not None)),flush=True)
if __name__=='__main__':main()

