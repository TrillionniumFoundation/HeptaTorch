#!/usr/bin/env python3
"""Prepare seven whole original source wrappers against one fresh complete20 read."""
import sys
ATTEMPTS=[]
def audit(event,args):
    if event.startswith(('subprocess.','os.exec','os.spawn','os.posix_spawn')) or event in ('os.system','os.fork','os.forkpty','pty.fork'):
        ATTEMPTS.append(event);raise RuntimeError('no process during full source preflight: '+event)
    if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):
        ATTEMPTS.append('import:'+args[0]);raise RuntimeError('no Torch during full source preflight')
sys.addaudithook(audit)
import hashlib,importlib.util,json,os,stat,tempfile,traceback
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-original9-unified2662-v2')
BASIS=Path('/data/heptatorch-26f138-original9-common2662-basis-v2')
REPO=BASIS/'repository'
CANDIDATE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
SHARED=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_unified2662_common_v1')
GROUPS=['cat4','metadata10','asstrided16','logical147','bf16280','numeric485','resource7']
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+chr(10)).encode()
def dump(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    raw=encoded(value)
    with path.open('xb') as f:f.write(raw)
    assert path.read_bytes()==raw
    return pin(raw)
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module)
    return module
def main():
    assert __debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1 and sys.flags.optimize==0
    out=ROOT/'preflight-v2';out.mkdir(exist_ok=False)
    scratch=out/'scratch';scratch.mkdir();tempfile.tempdir=str(scratch);os.environ['TMPDIR']=str(scratch)
    checker=load(SHARED/'check_build.py','original9_six_preflight_complete20')
    binding=load(checker.BINDING,'original9_six_preflight_inputs')
    inputs=binding.Inputs();inputs.bind(Path(__file__).resolve())
    result=dict(schema='heptatorch.original9.common2662.seven-source-preflight.v2',status='FAIL_INCOMPLETE',
        native_executed=False,Torch_executed=False,numerical_gates_executed=False,process_launch_attempts=ATTEMPTS,
        actual_pid=os.getpid(),actual_argv=sys.argv,actual_flags=dict(isolated=sys.flags.isolated,no_site=sys.flags.no_site,
        dont_write_bytecode=sys.flags.dont_write_bytecode,optimize=sys.flags.optimize),groups={})
    try:
        stage=json.loads(inputs.bind(ROOT/'source-stage-v2.json'))
        assert stage['source_files']==156 and stage['payload_sha256']=='6ae2cc98840fb4b116e27076468535ae730fa51069aa4da8068f13f410aa3e17'
        for row in stage['files']:
            path=ROOT/row['path'];raw=inputs.bind(path,row['sha256'])
            assert len(raw)==row['bytes'] and stat.S_IMODE(path.stat().st_mode)==row['mode']
        basis=json.loads(inputs.bind(BASIS/'report.json'))
        assert basis['status']=='PASS_COMPLETE_SOURCE_BYTES_WITH_EXPLICIT_PRESERVED_PREDECESSORS'
        for row in basis['source_files']:
            path=REPO/row['path'];raw=inputs.bind(path,row['sha256'])
            assert len(raw)==row['bytes'] and stat.S_IMODE(path.stat().st_mode)==row['mode'] and path.stat().st_nlink==1
        guard=load(SHARED/'source_guard.py','original9_seven_preflight_cheap_source_guard')
        for group in GROUPS:
            guard.verify(ROOT/'source/tests'/('original9_'+group+'_unified2662_v2'))
        prior=json.loads(inputs.bind(Path('/data/heptatorch-26f138-original9-unified2662-v1/preflight-v1/report.json'),
            'd53b486415258941426e8b2b8bc8bc8fdae82f192cf3f8ef14c83c897323d8a5'))
        assert prior['status']=='FAIL_SOURCE_PREFLIGHT' and prior['native_executed'] is False
        result['preserved_v1_failure']=dict(path='/data/heptatorch-26f138-original9-unified2662-v1/preflight-v1/report.json',
            bytes=753424,sha256='d53b486415258941426e8b2b8bc8bc8fdae82f192cf3f8ef14c83c897323d8a5',reclassified=False)
        complete=checker.recheck(CANDIDATE/'paired-v1/report.json')
        before=out/'complete-build-before.json';dump(before,complete);inputs.bind(before)
        for path,row in complete['inputs'].items():
            raw=inputs.bind(Path(path),row['sha256']);assert len(raw)==row['bytes'] and stat.S_IMODE(Path(path).stat().st_mode)==row['mode']
        stage_producers={str(ROOT/row['path']):{k:row[k] for k in ('bytes','sha256')} for row in stage['files']}
        basis_producers={str(REPO/row['path']):{k:row[k] for k in ('bytes','sha256')} for row in basis['source_files']}
        for group in GROUPS:
            directory=out/group;directory.mkdir();derivations=directory/'derivations';derivations.mkdir()
            here=ROOT/'source/tests'/('original9_'+group+'_unified2662_v2')
            group_result=dict(status='FAIL_SOURCE_PREFLIGHT',native_executed=False,Torch_executed=False)
            modules=dict(sys.modules);path_state=list(sys.path);meta=list(sys.meta_path);hooks=list(sys.path_hooks);cache=dict(sys.path_importer_cache)
            try:
                entry=load(here/'entry.py','original9_source_preflight_'+group)
                source=entry.SOURCE_GUARD.verify(here)
                producers=dict(stage_producers,**basis_producers)
                for path in source['external_inputs']:
                    raw=inputs.bind(Path(path),source['external_inputs'][path]['sha256']);producers[path]=pin(raw)
                producers[str(Path(__file__).resolve())]=pin(inputs.bind(Path(__file__).resolve()))
                planned={}
                for name,raw in entry.planned(REPO).items():
                    target=derivations/name;target.parent.mkdir(parents=True,exist_ok=True)
                    with target.open('xb') as f:f.write(raw)
                    assert target.read_bytes()==raw
                    producers[str(target)]=pin(raw);planned[name]=dict(path=str(target),**pin(raw));inputs.bind(target)
                config=dict(schema=entry.image.CONFIG_SCHEMA,image_admission=entry.image.KIND,original_repository=str(REPO),
                    build_directory=str(CANDIDATE/'paired-v1/native-first'),derivations_directory=str(derivations),producers=producers,
                    executed_derivations=planned,paired_build_report=dict(path=str(CANDIDATE/'paired-v1/report.json'),**pin(inputs.bind(CANDIDATE/'paired-v1/report.json'))),
                    complete_build_recheck=dict(path=str(before),**pin(inputs.bind(before))))
                if group=='resource7':config['resource2019_producer_repository']=str(REPO)
                config_path=directory/'admission-config.json';dump(config_path,config);inputs.bind(config_path)
                installed=entry.install(config_path);profile=installed[1]
                old,inverse=profile.restore_800(inputs.bind(profile.build_directory/'runtime.hepta',entry.image.SOURCE),inputs.bind)
                assert inverse['whole_inverse_exact'] and inverse['complete_successor_roundtrip'] and inverse['actual_functions']==2662 and inverse['historical_functions']==800
                profile.bind_producers(inputs.bind)
                if group=='resource7':
                    source_module,resource=installed[2],installed[3]
                    original_source=source_module.verify(inputs,REPO)
                    route=resource.paths_module(inputs.bind).prove(inputs.bind(profile.build_directory/'runtime.hepta',entry.image.SOURCE),inputs.bind,REPO)
                    dump(directory/'complete-original-resource-source-inverse.json',original_source)
                    inputs.bind(directory/'complete-original-resource-source-inverse.json')
                    dump(directory/'actual2662-resource-source-paths.json',route)
                    inputs.bind(directory/'actual2662-resource-source-paths.json')
                    group_result['complete_original_resource_source']=original_source
                    group_result['actual2662_source_paths']=route
                dump(directory/'complete800-source-inverse.json',inverse);inputs.bind(directory/'complete800-source-inverse.json')
                assert inputs.recheck()==[] and not ATTEMPTS and not checker.ATTEMPTS
                group_result.update(status='PASS_COMPLETE_CURRENT_WRAPPER_AND_ORIGINAL_SOURCE_ONLY',config=str(config_path),
                    current_source=source,executed_derivations=planned,complete_original800_inverse=inverse,
                    actual_functions=2662,actual_units=51,original_numerical_gate_run=False)
            except BaseException as error:
                group_result.update(error=repr(error),traceback=traceback.format_exc())
            finally:
                sys.modules.clear();sys.modules.update(modules);sys.path[:]=path_state;sys.meta_path[:]=meta;sys.path_hooks[:]=hooks
                sys.path_importer_cache.clear();sys.path_importer_cache.update(cache)
                assert all(sys.modules[k] is v for k,v in modules.items()) and sys.path==path_state and not ATTEMPTS
                group_result['complete_prior_module_objects_restored']=True
            dump(directory/'source-preflight.json',group_result)
            result['groups'][group]=group_result
            print(json.dumps(dict(event='SOURCE_GROUP_PREFLIGHT',group=group,status=group_result['status'],error=group_result.get('error')),sort_keys=True),flush=True)
        assert all(x['status']=='PASS_COMPLETE_CURRENT_WRAPPER_AND_ORIGINAL_SOURCE_ONLY' for x in result['groups'].values()),'every requested source preflight must pass'
        assert inputs.recheck()==[] and not ATTEMPTS and not checker.ATTEMPTS
        result.update(status='PASS_COMPLETE_SEVEN_WRAPPER_SOURCE_AND_FRESH20_ZERO_PROCESS_PREFLIGHT_ONLY',
            complete_build_before=pin(inputs.bind(before)),all_input_files_unchanged=True,
            all_seven_native_and_pure_gates_still_pending=True)
    except BaseException as error:result.update(status='FAIL_SOURCE_PREFLIGHT',error=repr(error),traceback=traceback.format_exc())
    finally:
        result['inputs']=inputs.records;result['process_launch_attempts']=ATTEMPTS
        identity=dump(out/'report.json',result)
    print(json.dumps(dict(status=result['status'],report=identity,groups={k:v['status'] for k,v in result['groups'].items()},
        inputs=len(inputs.records),process_attempts=len(ATTEMPTS),error=result.get('error')),sort_keys=True),flush=True)
    return 0 if result['status'].startswith('PASS_') else 1
if __name__=='__main__':raise SystemExit(main())
