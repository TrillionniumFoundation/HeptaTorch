#!/usr/bin/env python3
"""Admit the complete original logical/resource libraries without native execution."""
import sys
ATTEMPTS=[]
def audit(event,args):
 if event.startswith(('subprocess.','os.exec','os.spawn','os.posix_spawn')) or event in ('os.system','os.fork','os.forkpty','pty.fork'):
  ATTEMPTS.append(event);raise RuntimeError('no process during original source preflight: '+event)
 if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):
  ATTEMPTS.append('import:'+args[0]);raise RuntimeError('no Torch during original source preflight')
sys.addaudithook(audit)
import hashlib,importlib.util,json,os,stat,tempfile,traceback
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-original9-unified2662-v2')
BASIS=Path('/data/heptatorch-26f138-original9-common2662-basis-v2/repository')
CANDIDATE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
ORIGINALS={'logical147':ROOT/'complete-logical147-library-v3/repository',
           'resource7':Path('/data/heptatorch-1b03-originalresource7-src-v1')}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def dump(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);b=encoded(v)
 with p.open('xb') as f:f.write(b)
 assert p.read_bytes()==b
 return pin(b)
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def main():
 assert __debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1 and sys.flags.optimize==0
 out=ROOT/'resource7-source-paths-preflight-v4';out.mkdir(exist_ok=False)
 scratch=out/'scratch';scratch.mkdir();tempfile.tempdir=str(scratch);os.environ['TMPDIR']=str(scratch)
 binding=load(CANDIDATE/'source/tests/unified_sqrt_l9_original35_successor_v3/binding.py','original9_two_library_input_binding')
 inputs=binding.Inputs();inputs.bind(Path(__file__).resolve())
 result=dict(status='FAIL_SOURCE_PREFLIGHT',native_executed=False,Torch_executed=False,
  numerical_gates_executed=False,original_libraries_modified=False,old_failed_reports_reclassified=False,
  prior_complete20_report_fully_rebound=True,new_complete20_source_inverse_executed_here=False,
  every_actual_native_and_pure_admission_still_requires_fresh_complete20=True,groups={})
 try:
  for path,sha in [(ROOT.parent/'heptatorch-26f138-original9-unified2662-v1/preflight-v1/report.json','d53b486415258941426e8b2b8bc8bc8fdae82f192cf3f8ef14c83c897323d8a5'),
                   (ROOT/'preflight-v2/report.json','636861d8df9e51134affb4258d3d7db8b94892bb92320d917b5b5fa5f85da0cf')]:
   prior=json.loads(inputs.bind(path,sha));assert prior['status']=='FAIL_SOURCE_PREFLIGHT' and not prior['native_executed']
  stage=json.loads(inputs.bind(ROOT/'source-stage-v2.json'));assert stage['source_files']==156 and stage['payload_sha256']=='6ae2cc98840fb4b116e27076468535ae730fa51069aa4da8068f13f410aa3e17'
  producers={}
  for row in stage['files']:
   path=ROOT/row['path'];raw=inputs.bind(path,row['sha256']);assert len(raw)==row['bytes'] and stat.S_IMODE(path.stat().st_mode)==row['mode'];producers[str(path)]=pin(raw)
  producers[str(Path(__file__).resolve())]=pin(inputs.bind(Path(__file__).resolve()))
  prior3=json.loads(inputs.bind(ROOT/'complete-original-libraries-preflight-v3/report.json','ccf1b7759abcf6e3327f41515fa2c1a625c6085c5236ad39c947762919406397'))
  assert prior3['status']=='FAIL_SOURCE_PREFLIGHT' and prior3['groups']['resource7']['status']=='FAIL_SOURCE_PREFLIGHT' and not prior3['native_executed']
  current_stage=json.loads(inputs.bind(ROOT/'resource7-source-stage-v3.json'))
  for record in current_stage['files']:
   path=ROOT/record['path'];raw=inputs.bind(path,record['sha256'])
   assert len(raw)==record['bytes'] and stat.S_IMODE(path.stat().st_mode)==record['mode']
   producers[str(path)]=pin(raw)
  copy_path=ROOT/'complete-logical147-library-v3/copy-report.json';copy=json.loads(inputs.bind(copy_path))
  assert copy['status']=='PASS_COMPLETE_LOGICAL147_ORIGINAL_SOURCE_LIBRARY_COPY_ONLY' and copy['all_original_sources_unchanged'] and not copy['hardlinks_created'] and not copy['native_executed']
  for relative,record in copy['complete_copied_files'].items():
   path=ORIGINALS['logical147']/relative;raw=inputs.bind(path,record['sha256'])
   assert len(raw)==record['bytes'] and stat.S_IMODE(path.stat().st_mode)==record['mode']
  producers[str(copy_path)]=pin(inputs.bind(copy_path))
  previous=ROOT/'preflight-v2/complete-build-before.json';complete=json.loads(inputs.bind(previous));before=out/'complete-build-before.json';dump(before,complete);inputs.bind(before)
  for group,original in [('resource7',ORIGINALS['resource7'])]:
   here=ROOT/'source/tests'/('original9_'+group+'_unified2662_v3');directory=out/group;directory.mkdir();derivations=directory/'derivations';derivations.mkdir()
   state=dict(sys.modules);paths=list(sys.path);meta=list(sys.meta_path);hooks=list(sys.path_hooks);cache=dict(sys.path_importer_cache)
   row=dict(status='FAIL_SOURCE_PREFLIGHT',native_executed=False,Torch_executed=False,original_repository=str(original))
   try:
    entry=load(here/'entry.py','original9_full_original_library_'+group);source=entry.SOURCE_GUARD.verify(here)
    complete_contract=entry.image.validate(complete,CANDIDATE/'paired-v1/report.json',inputs.bind)
    group_producers=dict(producers)
    for name in source['files']:
     path=here/name;raw=inputs.bind(path);group_producers[str(path)]=pin(raw)
    for path,identity in source['external_inputs'].items():
     raw=inputs.bind(Path(path),identity['sha256']);assert len(raw)==identity['bytes'] and stat.S_IMODE(Path(path).stat().st_mode)==identity['mode'];group_producers[path]=pin(raw)
    producer=BASIS if group=='resource7' else original
    planned={}
    for name,raw in entry.planned(producer).items():
     p=derivations/name;p.parent.mkdir(parents=True,exist_ok=True)
     with p.open('xb') as f:f.write(raw)
     assert p.read_bytes()==raw;inputs.bind(p);planned[name]=dict(path=str(p),**pin(raw));group_producers[str(p)]=pin(raw)
    config=dict(schema=entry.image.CONFIG_SCHEMA,image_admission=entry.image.KIND,original_repository=str(original),
      build_directory=str(CANDIDATE/'paired-v1/native-first'),derivations_directory=str(derivations),producers=group_producers,
      executed_derivations=planned,paired_build_report=dict(path=str(CANDIDATE/'paired-v1/report.json'),**pin(inputs.bind(CANDIDATE/'paired-v1/report.json'))),
      complete_build_recheck=dict(path=str(before),**pin(inputs.bind(before))))
    if group=='resource7':config['resource2019_producer_repository']=str(BASIS)
    config_path=directory/'admission-config.json';dump(config_path,config);inputs.bind(config_path)
    installed=entry.install(config_path);profile=installed[1]
    restored,inverse=profile.restore_800(inputs.bind(profile.build_directory/'runtime.hepta',entry.image.SOURCE),inputs.bind)
    assert inverse['whole_inverse_exact'] and inverse['complete_successor_roundtrip'] and inverse['actual_functions']==2662 and inverse['historical_functions']==800
    source_proof=None;route=None
    if group=='resource7':
     source_module,resource=installed[2],installed[3]
     source_proof=source_module.verify(inputs,original)
     route=resource.paths_module(inputs.bind).prove(inputs.bind(profile.build_directory/'runtime.hepta',entry.image.SOURCE),inputs.bind,original)
     dump(directory/'complete-original194-source-inverse.json',source_proof);inputs.bind(directory/'complete-original194-source-inverse.json')
     dump(directory/'actual2662-original59-source-paths.json',route);inputs.bind(directory/'actual2662-original59-source-paths.json')
    profile.bind_producers(inputs.bind);dump(directory/'complete800-source-inverse.json',inverse);inputs.bind(directory/'complete800-source-inverse.json')
    assert inputs.recheck()==[] and not ATTEMPTS
    row.update(status='PASS_COMPLETE_ORIGINAL_LIBRARY_AND_CURRENT_SOURCE_ONLY',config=str(config_path),source=source,
      complete20_prior_input_contract=complete_contract,whole800_inverse=inverse,original_resource_sources=source_proof,actual_resource59_paths=route,
      original_numerical_cases_not_run=True)
   except BaseException as error:row.update(error=repr(error),traceback=traceback.format_exc())
   finally:
    sys.modules.clear();sys.modules.update(state);sys.path[:]=paths;sys.meta_path[:]=meta;sys.path_hooks[:]=hooks;sys.path_importer_cache.clear();sys.path_importer_cache.update(cache)
    assert all(sys.modules[k] is v for k,v in state.items()) and not ATTEMPTS
   dump(directory/'source-preflight.json',row);result['groups'][group]=row
   print(json.dumps(dict(event='COMPLETE_ORIGINAL_LIBRARY',group=group,status=row['status'],error=row.get('error')),sort_keys=True),flush=True)
  assert all(x['status']=='PASS_COMPLETE_ORIGINAL_LIBRARY_AND_CURRENT_SOURCE_ONLY' for x in result['groups'].values())
  assert inputs.recheck()==[] and not ATTEMPTS
  result['status']='PASS_RESOURCE7_ALL59_CURRENT2662_SOURCE_ROUTES_ONLY'
 except BaseException as error:result.update(error=repr(error),traceback=traceback.format_exc())
 result['inputs']=inputs.records;result['process_launch_attempts']=ATTEMPTS
 identity=dump(out/'report.json',result)
 print(json.dumps(dict(status=result['status'],report=identity,inputs=len(inputs.records),process_launch_attempts=ATTEMPTS),sort_keys=True),flush=True)
 return 0 if result['status'].startswith('PASS_') else 1
if __name__=='__main__':raise SystemExit(main())
