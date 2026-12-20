#!/usr/bin/env python3
"""Stage an independent F64 source candidate; preserve all original predicates.

The only executions here are Python source checkers and the original strict
reader of an already-completed physical build. No native, compiler or Torch
process is launched. The remaining source33/FE gates are explicitly open.
"""
from pathlib import Path
import argparse, ast, hashlib, json, os, re, stat, sys, time, traceback, types

OLD_SOURCE='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
NEW_SOURCE='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3'
OLD_IMAGE='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'
NEW_IMAGE='866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac'
PROFILE_PIN='91fcab02439188474fd7d83c502c3532a4f5a5b0bc763ff8bc1929b3ebc886d7'
INPUTS={}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(path,digest=None):
 path=Path(path).absolute();need(path.resolve(strict=True)==path and not path.is_symlink(),'canonical regular input '+str(path))
 with path.open('rb') as stream:
  a=os.fstat(stream.fileno());need(stat.S_ISREG(a.st_mode),'regular input');raw=stream.read();b=os.fstat(stream.fileno())
 keys=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns','st_mode');need(tuple(getattr(a,k)for k in keys)==tuple(getattr(b,k)for k in keys),'stable full input '+str(path))
 need(digest is None or sha(raw)==digest,'complete input pin '+str(path))
 record=dict(pin(raw),mode=stat.S_IMODE(a.st_mode));need(str(path)not in INPUTS or INPUTS[str(path)]==record,'unchanged source input '+str(path));INPUTS[str(path)]=record;return raw

def write(path,value,mode=0o644,replace=False):
 path.parent.mkdir(parents=True,exist_ok=True);raw=value if isinstance(value,bytes)else enc(value)
 with path.open('wb'if replace else'xb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 path.chmod(mode);need(path.read_bytes()==raw,'whole output readback '+str(path));return raw

def module(path,raw,name):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m

def definitions(raw):
 matches=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',raw,re.M|re.S));result={m[1].decode():m[0]for m in matches};need(len(result)==len(matches),'unique whole functions');return result

def derive(raw,edits):
 new=raw
 for row in edits:
  before,after=row['before'].encode(),row['after'].encode();need(row['count']==1 and new.count(before)==1,'unique forward edit '+row['label']);new=new.replace(before,after,1)
 restored=new
 for row in reversed(edits):
  before,after=row['before'].encode(),row['after'].encode();need(restored.count(after)==1,'unique inverse edit '+row['label']);restored=restored.replace(after,before,1)
 need(restored==raw,'whole file inverse including all original assertions')
 return new,dict(original_sha256=sha(raw),derived_sha256=sha(new),replacements=edits,whole_file_inverse_exact=True)

def edit(label,before,after):return dict(label=label,before=before,after=after,count=1)

def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('old-candidate','direct','payload','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);candidate=a.output/'candidate';candidate.mkdir()
 report=dict(schema='heptatorch.original35.NG.F64-source-only.v1',status='RUNNING',native_executed=False,Torch_executed=False,compiler_executed=False,source33_complete=False,FE99_complete=False,full_pytorch_rewrite_complete=False);start=time.monotonic()
 try:
  old=a.old_candidate.resolve(strict=True);oldhere=old/'tools/current_runtime/successor_admission';direct=a.direct.resolve(strict=True)
  cfg=json.loads(read(oldhere/'run-config.json','703f0b442a1ef4d9caaa4f06780a3c87380dac5051ad465ed64743ab5aa39808'))
  original=json.loads(read(oldhere/'original-inputs.json','a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78'))
  derivation=json.loads(read(oldhere/'derivations.json','1fce40c38f90d41366857b8e7d495aa7436f86b1d89c07c47c7a0c5bc6264c2b'))
  registered={**original['original_files'],**cfg['additional_original_inputs']};need(len(registered)==206 and len(cfg['helper_inputs'])==503,'all206 originals and503 frozen helpers')
  need((original['original_group_count'],original['original_case_count'],original['additional_f64_view_cases'],original['additional_f64_view_sessions'])==(35,16365,1124,1175),'all original populations')
  for relative,digest in cfg['helper_inputs'].items():read(old/relative,digest)
  for relative,digest in registered.items():
   current=read(old/relative);row=derivation['files'].get(relative,dict(derived_sha256=digest,stages=[]));need(sha(current)==row['derived_sha256'],'actual derived or entirely unchanged observer '+relative);restored=current
   for stage in reversed(row['stages']):
    need(sha(restored)==stage['derived_sha256'],'whole inverse stage output')
    for change in reversed(stage['replacements']):
     before,after=change['before'].encode(),change['after'].encode();need(change['count']==1 and restored.count(after)==1,'whole observer inverse anchor');restored=restored.replace(after,before,1)
    need(sha(restored)==stage['original_sha256'],'whole inverse stage input')
   need(restored==read(Path(cfg['original_repository'])/relative,digest),'all original observer bytes '+relative)
  inventory=[];allowed={'.py','.json','.hepta','.txt','.md','.toml','.yaml','.yml','.sh','.c','.h','.cpp'}
  for root_name in ('tests','tools','compatibility'):
   root=old/root_name;need(root.is_dir(),'complete source tree '+root_name)
   for parent,dirs,files in os.walk(root,followlinks=False):
    dirs[:]=sorted(d for d in dirs if d not in ('__pycache__','.git'))
    for name in sorted(files):
     src=Path(parent)/name;relative=src.relative_to(old)
     if relative.parts[:4]==('tools','current_runtime','source','units')or relative.parts[:3]==('tools','current_runtime','source'):continue
     if src.suffix not in allowed and name not in ('Makefile','CMakeLists.txt'):continue
     need(not src.is_symlink(),'no ambiguous source link '+str(src))
     size=src.stat().st_size;inventory.append((src,relative,size));need(len(inventory)<=50000 and sum(x[2]for x in inventory)<=2*1024**3,'source staging capacity')
  build=old/'build'
  for src in sorted(build.iterdir()):
   if src.is_file()and src.suffix in('.json','.txt'):inventory.append((src,src.relative_to(old),src.stat().st_size))
  copied=[]
  for src,relative,_ in inventory:
   b=read(src);mode=stat.S_IMODE(src.stat().st_mode);write(candidate/relative,b,mode);copied.append(dict(path=relative.as_posix(),**pin(b),mode=mode,original=str(src)))
  here=candidate/'tools/current_runtime/successor_admission';changes=[]
  def replace_file(relative,new,label):
   path=candidate/relative;before=path.read_bytes();mode=stat.S_IMODE(path.stat().st_mode)
   write(a.output/'before'/relative,before,mode);write(path,new,mode,replace=True)
   changes.append(dict(path=relative,label=label,before=pin(before),after=pin(new),before_file='before/'+relative,whole_original_saved=True))
  def change_source(relative,edits):
   path=candidate/relative;raw=path.read_bytes();new,row=derive(raw,edits);replace_file(relative,new,'explicit whole-file source inverse')
   if relative in registered:
    record=derivation['files'].setdefault(relative,dict(original_sha256=registered[relative],derived_sha256=registered[relative],stages=[]));need(record['derived_sha256']==sha(raw),'exact preceding original derivation');record['stages'].append(row);record['derived_sha256']=sha(new)
   changes[-1]['inverse']=row
  for src in sorted((direct/'candidate').rglob('*')):
   if not src.is_file():continue
   relative=src.relative_to(direct/'candidate');data=read(src);target=candidate/relative
   if target.exists():
    prior=target.read_bytes();relative_text=relative.as_posix()
    if prior!=data and relative_text in registered:
     need(relative_text=='tools/current_runtime/qualification.py','only the explicit original strict build reader changes among direct original observers')
     original_qualification=read(Path(cfg['original_repository'])/relative,registered[relative_text])
     old_link=b'LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"'
     new_link=b'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"'
     need(original_qualification.count(old_link)==1 and original_qualification.replace(old_link,new_link,1)==data,'entire original strict qualification unchanged except exact current linker identity')
     old_tree,new_tree=ast.parse(original_qualification),ast.parse(data)
     old_body=next(n for n in old_tree.body if isinstance(n,ast.FunctionDef)and n.name=='admit_build')
     new_body=next(n for n in new_tree.body if isinstance(n,ast.FunctionDef)and n.name=='admit_build')
     need(ast.get_source_segment(original_qualification.decode(),old_body)==ast.get_source_segment(data.decode(),new_body),'entire admit_build implementation unchanged')
     change_source(relative_text,[edit('restore original strict actual31 build reader, complete whole-file inverse',prior.decode(),data.decode())])
    else:replace_file(relative_text,data,'exact new direct-builder source input')
   else:write(target,data,stat.S_IMODE(src.stat().st_mode))
  profile_raw=read(direct/'actual-profile.json',PROFILE_PIN);profile=json.loads(profile_raw)
  need(profile['source_sha256']==NEW_SOURCE and profile['native_sha256']==NEW_IMAGE and profile['functions']==3747 and profile['units']==31 and profile['build_metadata_projected']is False,'new physical source/image and original format build')
  for name in ('actual-profile.json','source-transition.json','delta.hepta','transition.py'):
   replace_file('tools/current_runtime/successor_admission/'+name,read(direct/name),'complete root direct-pair source input')
  source=read(Path(profile['build_directory'])/'runtime.hepta',NEW_SOURCE);bodies=definitions(source);need(len(bodies)==3747,'all actual source definitions')
  payload=json.loads(read(a.payload));need(payload['schema']=='heptatorch.NG.F64-source-adapter-payload.v1','explicit new helper payload')
  prefix='tools/current_runtime/successor_admission/ng_original35_source_v1'
  for relative,row in payload['files'].items():
   raw=row['text'].encode();need(pin(raw)=={k:row[k]for k in('bytes','sha256')},'complete new helper payload')
   dest=Path(prefix)/relative;need(not Path(relative).is_absolute()and'..'not in Path(relative).parts,'contained new helper');write(candidate/dest,raw,row['mode'])
  previous_profile=json.loads(read(oldhere/'actual-profile.json',cfg['actual_profile_sha256']))
  write(candidate/prefix/'basis/previous-runtime.hepta',read(Path(previous_profile['build_directory'])/'runtime.hepta',OLD_SOURCE))
  write(candidate/prefix/'basis/factory-contract.json',read(old/'tests/f64_grad_factory_control/source-contract.json','53e929f0b4daf2a1f618a8abffc07fe1a64b3bf91ff36d627cb0571dfb9c5eac'))
  change_source('tests/f64_view/run.py',[
   edit('actual NG source',"SOURCE = '"+OLD_SOURCE+"'","SOURCE = '"+NEW_SOURCE+"'"),
   edit('actual NG image',"IMAGE = '"+OLD_IMAGE+"'","IMAGE = '"+NEW_IMAGE+"'"),
   edit('actual whole function population',"built['functions'] == 3632","built['functions'] == 3747"),
   edit('same complete original Half reference at its real producer source root',"    original['f64_half_controls_reference'] = half_reader.read_locator(ROOT, inputs)","    original['f64_half_controls_reference'] = module(ROOT / 'tools/current_runtime/successor_admission/ng_original35_source_v1/reference_readers.py', 'NG_original_Half_reference_scope', inputs.bind).read_original('half', ROOT, inputs)"),
   edit('same complete original F64 factory reference at its real producer source root',"    original['f64_grad_factory_reference'] = constructor_reader.read_locator(ROOT, inputs)","    original['f64_grad_factory_reference'] = module(ROOT / 'tools/current_runtime/successor_admission/ng_original35_source_v1/reference_readers.py', 'NG_original_factory_reference_scope', inputs.bind).read_original('factory', ROOT, inputs)")])
  path='tools/current_runtime/successor_admission/remaining33_domains_v1/parameter_domain.py'
  change_source(path,[edit('actual parameter source', 'ACTUAL="'+OLD_SOURCE+'"','ACTUAL="'+NEW_SOURCE+'"'),edit('whole actual parameter population','need(len(a)==3632 and len(h)==800','need(len(a)==3747 and len(h)==800'),edit('actual parameter report count','source_sha256=sha(source),functions=3632,','source_sha256=sha(source),functions=3747,')])
  native='tests/f64_grad_factory_control/native.py'
  change_source(native,[edit('execute complete current factory SSA source domain',
   '    owner=admit_owner(inputs)\n',
   "    ng_path=ROOT/'tools/current_runtime/successor_admission/ng_original35_source_v1/api.py'\n    ng_spec=importlib.util.spec_from_file_location('NG_factory_complete_source_gate',ng_path)\n    ng_module=importlib.util.module_from_spec(ng_spec)\n    exec(compile(inputs.bind(ng_path),str(ng_path),'exec',dont_inherit=True,optimize=0),ng_module.__dict__)\n    ng_proof=ng_module.admit_factory(source,ROOT,inputs)\n    owner=admit_owner(inputs)\n"),
   edit('report current source-domain proof separately','        source_sha256=sha(source),native_sha256=contract[\'native_sha256\'],','        NG_actual_source_domain=ng_proof,source_sha256=sha(source),native_sha256=contract[\'native_sha256\'],')])
  contract_path='tests/f64_grad_factory_control/source-contract.json';contract=json.loads((candidate/contract_path).read_bytes())
  contract.update(source_sha256=NEW_SOURCE,source_bytes=len(source),native_sha256=NEW_IMAGE,native_bytes=13795328)
  for name,row in contract['source_functions'].items():row.update(bytes=len(bodies[name]),sha256=sha(bodies[name]),text=bodies[name].decode())
  replace_file(contract_path,enc(contract),'all13 exact current source bodies, original10 unchanged and3 complete SSA proofs')
  lock_path='tests/f64_grad_factory_control/source-lock.json';lock=json.loads((candidate/lock_path).read_bytes())
  for name,row in lock['files'].items():
   path=candidate/'tests/f64_grad_factory_control'/name;raw=path.read_bytes();row.update(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))
  replace_file(lock_path,enc(lock),'complete unchanged package population and new current body/source contract')
  replace_file('tools/current_runtime/successor_admission/derivations.json',enc(derivation),'all206 full observer inverses with one additional F64 stage')
  cfg['derivations_sha256']=sha(enc(derivation))
  keys={'actual-profile.json':'actual_profile_sha256','source-transition.json':'source_transition_sha256','delta.hepta':'delta_sha256','transition.py':'transition_implementation_sha256'}
  for name,key in keys.items():cfg[key]=sha((here/name).read_bytes())
  cfg['derived_qualification_sha256']=sha((candidate/'tools/current_runtime/qualification.py').read_bytes())
  cfg['actual_complete_source_admission_sha256']=sha(read(direct/'prepared-NG/source-report.json'))
  cfg['actual_source_partition_sha256']=sha(read(direct/'source-check/build.json'))
  for relative in list(cfg['helper_inputs']):cfg['helper_inputs'][relative]=sha((candidate/relative).read_bytes())
  for path in sorted((candidate/prefix).rglob('*')):
   if path.is_file():cfg['helper_inputs'][path.relative_to(candidate).as_posix()]=sha(path.read_bytes())
  for spelling,row in json.loads(read(direct/'inputs.json')).items():
   digest=row['sha256'];need(spelling not in cfg['component_admission_inputs']or cfg['component_admission_inputs'][spelling]==digest,'same existing component identity');cfg['component_admission_inputs'][spelling]=digest
  replace_file('tools/current_runtime/successor_admission/run-config.json',enc(cfg),'full original helper/component inventory plus explicit new source inputs')
  write(a.output/'source-changes.json',dict(schema='heptatorch.NG.F64-only.source-adapter-inverses.v1',changes=changes,original_observers=206,original_helpers=503,original_numeric_assertions_changed=False,original_reference_assertions_changed=False,source33_complete=False,FE99_complete=False))
  write(a.output/'copied-population.json',dict(files=copied,file_count=len(copied),complete_original_source_pins_checked=True))
  # Actual read-only source gates; no native process is started.
  sys.dont_write_bytecode=True;sys.path.insert(0,str(candidate/'tests'))
  run=module(candidate/'tests/f64_view/run.py',(candidate/'tests/f64_view/run.py').read_bytes(),'NG_actual_f64_original_runner')
  inputs=run.Inputs();built,proof=run.profile(candidate,Path(profile['build_directory']),profile['build_sha256'],inputs)
  write(a.output/'F64-current-profile-proof.json',proof)
  half=module(candidate/'tests/f64_half_controls/successor_native.py',(candidate/'tests/f64_half_controls/successor_native.py').read_bytes(),'NG_actual_original_Half_controls')
  half_proof=half.admit(inputs);write(a.output/'F64-half-source-proof.json',half_proof)
  factory=module(candidate/native,(candidate/native).read_bytes(),'NG_actual_original_F64_factory')
  factory_proof=factory.admit(inputs);write(a.output/'F64-factory-source-proof.json',factory_proof)
  runtime=run.current_admission;inverse_records=[]
  rebound,canonical,canonical_inverse=runtime.bind_actual_build(Path(profile['build_directory']),inputs)
  need(rebound==built and canonical_inverse['whole_source_inverse_exact']is True and canonical_inverse['whole_round_trip_exact']is True,'actual public bind_actual_build entry and whole canonical inverse')
  # Reapply all complete original derivations after the one additional stage.
  for relative in sorted(registered):
   actual=inputs.bind(candidate/relative);row=derivation['files'].get(relative,dict(derived_sha256=registered[relative],stages=[]));restored=actual
   need(sha(actual)==row['derived_sha256'],'complete final actual observer '+relative)
   for stage in reversed(row['stages']):
    need(sha(restored)==stage['derived_sha256'],'complete final observer stage')
    for e in reversed(stage['replacements']):
     b,c=e['before'].encode(),e['after'].encode();need(e['count']==1 and restored.count(c)==1,'entire final observer inverse anchor');restored=restored.replace(c,b,1)
    need(sha(restored)==stage['original_sha256'],'entire final observer stage inverse')
   original_bytes=inputs.bind(Path(cfg['original_repository'])/relative,registered[relative]);need(restored==original_bytes,'entire final original observer equality')
   inverse_records.append(dict(path=relative,original_sha256=sha(original_bytes),derived_sha256=sha(actual),whole_file_inverse_exact=True,stages=len(row['stages'])))
  write(a.output/'whole206-observer-inverses.json',dict(status='PASS_ALL206_COMPLETE_SOURCE_INVERSES',files=inverse_records,original_numeric_assertions_changed=False))
  inputs.recheck()
  report.update(status='PASS_COMPLETE_NG_F64_SOURCE_ADMISSION_ONLY',candidate=str(candidate),build_directory=profile['build_directory'],profile_sha256=PROFILE_PIN,source_sha256=NEW_SOURCE,native_sha256=NEW_IMAGE,build_sha256=profile['build_sha256'],original_cases=1124,original_sessions=1175,original_reference_cases=188,original_control_positions=19,whole_observer_inverses=206,helper_inputs=len(cfg['helper_inputs']),component_inputs=len(cfg['component_admission_inputs']),all_inputs_unchanged=True,source_gate_inputs=inputs.records,source_only_inputs=dict(INPUTS),elapsed_seconds=time.monotonic()-start)
  write(a.output/'source-gate.json',report);print(json.dumps({k:v for k,v in report.items()if k not in('source_gate_inputs','source_only_inputs')},sort_keys=True),flush=True);return 0
 except BaseException:
  report.update(status='FAIL_SOURCE_ADMISSION_ONLY',error=traceback.format_exc(),elapsed_seconds=time.monotonic()-start,source_only_inputs=dict(INPUTS));write(a.output/'source-gate.json',report);print(report['error'],file=sys.stderr,flush=True);return 1
if __name__=='__main__':raise SystemExit(main())
