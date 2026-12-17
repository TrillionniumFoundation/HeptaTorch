import argparse, hashlib, importlib.util, json, sys, traceback
from pathlib import Path

HERE=Path(__file__).resolve().parent
WORK=HERE.parent
REPO=WORK/'HeptaTorch'
PACKAGE=REPO/'tests/rankn_strided_autograd_v1'
ENVIRONMENT=WORK/'build_integration/local-reference-recovery/environment-v1'
PREFIX=ENVIRONMENT/'private-reference'
MANIFEST=ENVIRONMENT/'evidence/private-copy-manifest.json'

def identity(path):
    raw=Path(path).read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def dump(path,value):
    with Path(path).open('x') as stream:
        json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write('\n')

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module)
    return module

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    (out/'processes').mkdir();(out/'producers').mkdir()
    process_path=REPO/'tests/current_runtime_process.py'
    assert identity(process_path)['sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
    process=load(process_path,'strided_ad_original_process')
    runner=load(PACKAGE/'reference.py','strided_ad_actual_reference_source')
    reader=load(PACKAGE/'reference_rows.py','strided_ad_actual_reference_reader')
    sources={name:identity(REPO/name) for name in runner.SOURCE_NAMES}
    for name in runner.SOURCE_NAMES:
        target=out/'producers'/name;target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes((REPO/name).read_bytes())
    (out/'producers/execute_reference.py').write_bytes(Path(__file__).read_bytes())
    (out/'producers/current_runtime_process.py').write_bytes(process_path.read_bytes())
    (out/'derived-reference.py').write_bytes(runner.derive())
    (out/'derived-reference-rows.py').write_bytes(reader.derive()[0])
    stages=[]
    result=dict(schema='heptatorch.strided-ad2088.complete-private-reference-local.v1',status='RUNNING',
        sources_before=sources,processes=stages,native_executed=False,
        native_strided_autograd_qualified=False,full_pytorch_rewrite_complete=False)
    def run(name,argv,budget=1800):
        directory=out/'processes'/name;directory.mkdir();argv=[str(x) for x in argv]
        receipt=process.execute(argv,directory,budget,cwd=REPO,mirror_stderr=False)
        stages.append(dict(name=name,receipt=receipt))
        assert receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
        assert not receipt['forced_cleanup'] and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
        assert not receipt.get('execution_error') and not receipt.get('timed_out') and receipt['stderr_bytes']==0
        for channel in ('stdout','stderr'):
            assert identity(directory/('runner.'+channel))==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256'])
        assert json.loads((directory/'runner.json').read_bytes())==receipt
        print(json.dumps(dict(phase=name,exit_code=0,elapsed_seconds=receipt['elapsed_seconds'])),flush=True)
    python=PREFIX/'bin/python3.12'
    environment_reader=REPO/'tests/rankn_float_copysign_v1/reference_environment.py'
    assert identity(environment_reader)['sha256']=='04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1'
    environment_args=[python,'-I','-B',environment_reader,'--prefix',PREFIX,
                      '--wheel',PREFIX/'pytorch-reference-wheel.whl','--copied-manifest',MANIFEST]
    result['private_support_sources']={str(p):identity(p) for p in (environment_reader,MANIFEST,python)}
    try:
        run('environment-before',environment_args+['--output',out/'environment-before.json'])
        run('actual-reference',[python,'-I','-B',PACKAGE/'reference.py','--output',out/'reference',
            '--wheel',PREFIX/'pytorch-reference-wheel.whl','--lock',PREFIX/'strict-oracle.lock'])
        run('pure-readback',[sys.executable,'-I','-S','-B',PACKAGE/'reference_rows.py',
            '--reference',out/'reference','--output',out/'pure-readback.json'])
        run('environment-after',environment_args+['--output',out/'environment-after.json'])
        before=json.loads((out/'environment-before.json').read_bytes())
        after=json.loads((out/'environment-after.json').read_bytes())
        assert before==after and before['status']=='PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION'
        assert before['wheel_members']==12567 and before['wheel_member_bytes']==751277549
        actual=json.loads((out/'reference/report.json').read_bytes());pure=json.loads((out/'pure-readback.json').read_bytes())
        assert actual['status']=='PASS_ACTUAL_PINNED_TORCH_STRIDED_AUTOGRAD_REFERENCE'
        assert pure['status']=='PASS_COMPLETE_ACTUAL_TORCH_STRIDED_AUTOGRAD_REFERENCE_READBACK'
        assert actual['cases']==pure['cases']==2088 and actual['counts']==pure['counts']
        assert actual['population_sha256']==pure['population_sha256']=='0c677bff7183c9de05798dc3b2fbeef11ecd5abb1ed9acdcfc7050bebbf4a53a'
        assert actual['process']['executable']==str(python.resolve()) and actual['process']['argv']==stages[1]['receipt']['argv']
        assert runner.derive()==(out/'derived-reference.py').read_bytes()
        assert reader.derive()[0]==(out/'derived-reference-rows.py').read_bytes()
        result.update(status='PASS_COMPLETE2088_ACTUAL_REFERENCE_PRIVATE_ENVIRONMENT_AND_PURE_READBACK',
            cases=2088,counts=actual['counts'],population_sha256=actual['population_sha256'],
            reference_report=identity(out/'reference/report.json'),observations=actual['observations'],
            pure_readback=identity(out/'pure-readback.json'),environment=before,
            all_processes_exit_zero_and_both_EOF=True,actual_torch_executed=True)
    except BaseException as error:
        result.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        raise
    finally:
        result['sources_after']={name:identity(REPO/name) for name in runner.SOURCE_NAMES}
        if result['sources_after']!=sources:result['status']='FAIL_SOURCES_CHANGED'
        dump(out/'report.json',result)
    print(json.dumps({k:result[k] for k in ('status','cases','counts','population_sha256')}))

if __name__=='__main__':main()
