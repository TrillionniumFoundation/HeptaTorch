"""Admit every original Generator131 source, whole current20 build and complete old ABI tools."""
import sys
ATTEMPTS=[]
def audit(event,args):
 if event.startswith(('subprocess.','os.exec','os.spawn','os.posix_spawn')) or event in ('os.system','os.fork','os.forkpty','pty.fork'):
  ATTEMPTS.append(event);raise RuntimeError('Generator source preflight cannot launch a process')
 if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):
  ATTEMPTS.append('import:'+args[0]);raise RuntimeError('Generator source preflight cannot import Torch')
sys.addaudithook(audit)
import hashlib,importlib.util,json,os,stat,tempfile,traceback,types
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-original9-generator131-unified2662-v1')
STAGE=ROOT/'stage';REPOSITORY=STAGE/'repository';HERE=REPOSITORY/'tests/original9_generator131_unified2662_v2'
CURRENT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
BUILD=CURRENT/'paired-v1/native-first'
BUILD_SHA='c86c1ce1324a3ba4d39aade55c161b157aa3df47392c52a8fe7df6245fdfb93b'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);raw=enc(v)
 with p.open('xb') as f:f.write(raw)
 return pin(raw)
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def main():
 assert __debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1 and sys.flags.optimize==0
 OUT=ROOT/'preflight-v2';OUT.mkdir();scratch=OUT/'scratch';scratch.mkdir();tempfile.tempdir=str(scratch);os.environ['TMPDIR']=str(scratch)
 binding=load(CURRENT/'source/tests/unified_sqrt_l9_original35_successor_v3/binding.py','generator2662_actual_complete_input_binding')
 inputs=binding.Inputs();inputs.bind(Path(__file__).resolve())
 report=dict(status='FAIL_SOURCE_PREFLIGHT',source_sha256=binding.SOURCE,native_sha256=binding.IMAGE,
  native_executed=False,Torch_executed=False,numerical_qualification_inferred=False,old_source_or_outcomes_modified=False,
  real_I_S_B=True,full_project_status='HOLD')
 try:
  failed=json.loads(inputs.bind(ROOT/'preflight-v1/report.json','fcefcbdc0fa3953010cb91ebb351ab468d3b177c230de74fbcae5e90868fc2e1'))
  assert failed['status']=='FAIL_SOURCE_PREFLIGHT' and not failed['native_executed'] and not failed['Torch_executed']
  original_stage=json.loads(inputs.bind(ROOT/'source-stage-v1.json'))
  for row in original_stage['files']:
   raw=inputs.bind(ROOT/row['path'],row['sha256']);assert len(raw)==row['bytes']
  copy=json.loads(inputs.bind(ROOT/'original842-copy-proof.json','c1d33800242ef58ede3b7499394276c9485b091a507aaca69dc5fe97247c348e'))
  assert copy['status']=='PASS_ALL842_ORIGINAL_GENERATOR_SOURCE_AND_TOOL_FILES_COPIED_ONLY' and copy['complete_files']==842 and copy['complete_bytes']==53643449 and not copy['hardlinks_created']
  for name,row in copy['files'].items():
   path=STAGE/name;raw=inputs.bind(path,row['sha256']);assert pin(raw)=={k:row[k] for k in ('bytes','sha256')} and stat.S_IMODE(path.stat().st_mode)==row['mode']
  inputs.bind(ROOT/'original2350-source-lock.json','6d7ebf3bf20b0484bb7f25fe80b3e7ac48eccd4c7cfa9a07f9d842b344d3e760')
  staged=json.loads(inputs.bind(ROOT/'source-stage-v2.json'))
  for row in staged['files']:
   path=ROOT/row['path'];raw=inputs.bind(path,row['sha256']);assert len(raw)==row['bytes'] and stat.S_IMODE(path.stat().st_mode)==row['mode']
  source=load(HERE/'source.py','generator2662_complete_qualifier_source')
  current_sources=source._SOURCE_INVERSE
  inputs.bind(HERE/'source-inverse.json')
  for name in current_sources['files']:inputs.bind(HERE/name)
  for path,row in current_sources['external_inputs'].items():
   raw=inputs.bind(Path(path),row['sha256']);assert len(raw)==row['bytes'] and stat.S_IMODE(Path(path).stat().st_mode)==row['mode']
  package=STAGE/'qualifier2662-v2'
  qualifier_proof=source.restore(STAGE/'qualifier2350-v1/parent2019',package,inputs)
  assert qualifier_proof['original_cases_and_controls_unchanged']
  coordinator=load(HERE/'coordinator.py','generator2662_whole_original_outer_source')
  outer,outer_inverse,pure_body=coordinator.module(REPOSITORY)
  save(OUT/'outer-original-source-inverse.json',outer_inverse)
  assert outer_inverse['whole_original_pure_block_inverse_exact'] and outer_inverse['worker_entire_original_bytes_equal']
  image_path=CURRENT/'source/tests/unified_sqrt_l9_original_groups_image_v1/image.py'
  image=load(image_path,'generator2662_unchanged_full_image')
  previous=Path('/data/heptatorch-26f138-original9-unified2662-v2/preflight-v2/complete-build-before.json')
  previous_raw=inputs.bind(previous);before=json.loads(previous_raw);image.validate(before,CURRENT/'paired-v1/report.json',inputs.bind)
  before_path=STAGE/'current2662-complete-build-before-v2.json'
  with before_path.open('xb') as f:f.write(previous_raw)
  inputs.bind(before_path)
  derivations=STAGE/'current2662-profile-derivations-v2';derivations.mkdir()
  producers={}
  for row in staged['files']:
   path=ROOT/row['path'];producers[str(path)]=pin(inputs.bind(path,row['sha256']))
  for path,row in current_sources['external_inputs'].items():producers[path]=pin(inputs.bind(Path(path),row['sha256']))
  for path in sorted(package.rglob('*')):
   if path.is_file():producers[str(path)]=pin(inputs.bind(path))
  for path in [ROOT/'original842-copy-proof.json',ROOT/'original2350-source-lock.json',Path(__file__).resolve(),OUT/'outer-original-source-inverse.json']:
   producers[str(path)]=pin(inputs.bind(path))
  cfg=dict(schema=image.CONFIG_SCHEMA,image_admission=image.KIND,original_repository=str(REPOSITORY),
   build_directory=str(BUILD),derivations_directory=str(derivations),producers=producers,
   paired_build_report=dict(path=str(CURRENT/'paired-v1/report.json'),**pin(inputs.bind(CURRENT/'paired-v1/report.json'))),
   complete_build_recheck=dict(path=str(before_path),**pin(inputs.bind(before_path))))
  config=STAGE/'current2662-profile-v2.json';save(config,cfg);inputs.bind(config)
  # This original admission executes full20 freshly, all51 source/objects,
  # whole800/712 inverses, all11 actual Generator closures and complete423 ABI inputs.
  admission=load(package/'admission.py','generator2662_complete_original_admission')
  args=types.SimpleNamespace(repository=REPOSITORY,candidate=STAGE/'candidate712',build_directory=BUILD,
   tool_build=STAGE/'abi16-pair',stack_build=Path('/data/heptatorch-26f138-generator2350-v1/abi16-cold-a-v1'),
   original_package_root=STAGE/'original26',expected_native_sha256=image.IMAGE,expected_build_sha256=BUILD_SHA,
   expected_tool_build_sha256=pin(inputs.bind(STAGE/'abi16-pair/build.json'))['sha256'])
  admitted=admission.admit(args,inputs)
  assert admitted['status']=='ADMITTED_NOT_RUN' and admitted['core_functions']==2662 and admitted['units']==51 and admitted['actual_cold_processes']==52
  assert inputs.recheck()==[] and not ATTEMPTS and 'torch' not in sys.modules
  files={}
  for p in sorted(STAGE.rglob('*')):
   if p.is_file():
    raw=inputs.bind(p);files[p.relative_to(STAGE).as_posix()]=dict(**pin(raw),mode=stat.S_IMODE(p.stat().st_mode))
  lock=dict(schema=coordinator.STAGE_SCHEMA,files=files);save(STAGE/'source-lock.json',lock);inputs.bind(STAGE/'source-lock.json')
  census=outer.source_census(STAGE);assert census['files']==files
  assert inputs.recheck()==[] and not ATTEMPTS
  report.update(status='PASS_ALL131_ORIGINAL_SOURCE_FULL20_CURRENT2662_AND_COMPLETE_ABI_TOOLS_ONLY',
   current_source_inverse=current_sources,original_qualifier_inverse=qualifier_proof,whole_original_outer_inverse=outer_inverse,
   original_admission=admitted,complete_source_census=census,original_case_groups=dict(oracle24=24,native11=11,entry59=59,dispatch=37),
   original_native_cases_not_run=True,private_parent_delegation_not_executed_by_preflight=True,
   actual_functions=2662,actual_units=51,config=str(config),source_lock=pin(inputs.bind(STAGE/'source-lock.json')))
 except BaseException as error:report.update(error=repr(error),traceback=traceback.format_exc())
 report['inputs']=inputs.records;report['process_launch_attempts']=ATTEMPTS
 identity=save(OUT/'report.json',report)
 print(json.dumps(dict(status=report['status'],report=identity,inputs=len(inputs.records),error=report.get('error')),sort_keys=True),flush=True)
 return 0 if report['status'].startswith('PASS_') else 1
if __name__=='__main__':raise SystemExit(main())

