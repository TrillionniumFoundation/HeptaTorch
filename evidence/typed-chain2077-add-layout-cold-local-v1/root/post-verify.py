import hashlib,json,sys,types
from pathlib import Path

HERE=Path('/tmp/heptatorch_scope_addlayout2077_v4/post-verification')
ROOT=HERE.parent

def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())

def load(path,expected,name):
    raw=path.read_bytes();assert hashlib.sha256(raw).hexdigest()==expected
    module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    assert path.read_bytes()==raw
    return module

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    C=load(ROOT/'build.py','246f047a0ad718b8e19aa4b45424ed58135f9ed0ea116042873d881185eb9c6c','original_2077_failed_postbind_controller')
    reader_raw,reader_receipt=C.read(HERE/'artifacts38.py')
    inverse_raw,inverse_receipt=C.read(HERE/'reader-whole-inverse.json');inverse=json.loads(inverse_raw)
    original_reader,original_reader_receipt=C.read(Path(C.ARTIFACT_READER),C.ARTIFACT_READER_PIN)
    assert inverse['before'].encode()==original_reader and inverse['after'].encode()==reader_raw
    assert original_reader.count(b'FUNCTIONS = 2075')==1
    assert original_reader.replace(b'FUNCTIONS = 2075',b'FUNCTIONS = 2077')==reader_raw
    assert reader_raw.replace(b'FUNCTIONS = 2077',b'FUNCTIONS = 2075')==original_reader
    A=load(HERE/'artifacts38.py',pin(reader_raw)['sha256'],'independent_2077_corrected_count_reader')
    failure_raw,failure_info=C.read(ROOT/'own-cold/failure.json');failure=json.loads(failure_raw)
    execution_raw,execution_info=C.read(ROOT/'execution-result.json');execution=json.loads(execution_raw)
    assert execution['supervisor_error'] is None and execution['actual']['exit_code']==1
    assert execution['actual']['stdout_EOF'] is True and execution['actual']['stderr_EOF'] is True
    assert not execution['actual']['forced_cleanup'] and not execution['actual']['cleanup_errors']
    assert not execution['actual']['running_descendants_after_cleanup'] and not execution['actual'].get('timed_out',False)
    assert failure['phase']=='complete120-artifacts' and failure['error_type']=='ValueError'
    assert failure['error']=='exact bounded typed-chain2073 image'
    assert 'need(functions == FUNCTIONS and prefix == PREFIX' in failure['traceback']
    for stream in ('stdout','stderr'):
        raw,info=C.read(ROOT/'process'/('runner.'+stream))
        assert info['bytes']==execution['actual'][stream+'_bytes']
        assert info['sha256']==execution['actual'][stream+'_sha256']
    assert json.loads(C.read(ROOT/'process/runner.json')[0])==execution['actual']
    assert [s['label'] for s in failure['stages']]==['partition','cold']
    for stage in failure['stages']:
        actual=C.bind_process(ROOT/'own-cold/processes'/stage['label'],stage['actual']['original'],stage['command'],stage['timeout_seconds'])
        assert actual==stage['actual']
    before_inputs={}
    for name,expected in failure['bound_inputs'].items():
        raw,observed=C.read(name,expected);assert observed==expected
        before_inputs[name]=observed
    archive_raw,archive_info=C.read(ROOT/'archive-manifest.json');archive=json.loads(archive_raw)
    assert archive['all_members_fully_read_and_verified'] is True and archive['files']==181
    source,_=C.read(C.CANDIDATE_SOURCE,C.CANDIDATE_PIN)
    parser=C.load_pinned(Path(C.REPOSITORY)/C.FIXED_BASE/'build_portable.py',C.FIXED[C.FIXED_BASE+'/build_portable.py'],'post_only_fixed_parser')
    parsed=parser.parse_source(source);assert parsed['functions']==2077
    expected_tools={}
    for name in C.TOOL_PINS:
        expected=archive['members']['own-cold/tools/'+name]
        expected_tools[name]=dict(path=str(ROOT/'own-cold/tools'/name),**expected)
    binding=C.validate_new_build(Path(C.REPOSITORY),ROOT/'own-cold',source,parsed,expected_tools,A)
    assert binding['objects']==38 and binding['tool_processes']==39
    assert binding['all120_artifacts']['units']==38 and len(binding['all120_artifacts']['artifacts'])==120
    for name,expected in before_inputs.items():
        assert C.read(name,expected)[1]==expected
    assert C.read(ROOT/'own-cold/failure.json')[0]==failure_raw
    assert C.read(C.ARTIFACT_READER)[0]==original_reader
    result=dict(schema='own2077-readonly-postbind-v1',status='PASS_ORIGINAL_38_NEW_OBJECTS_AND_LINK_WITH_CORRECTED_READER_ONLY',
        original_outer_exit_code=1,original_failure_preserved=True,original_failure=failure_info,
        original_execution=execution_info,original_archive_manifest=archive_info,
        exact_reader_inverse=inverse_receipt,corrected_reader=reader_receipt,original_reader=original_reader_receipt,
        full_native_binding=binding,original_inputs=before_inputs,post_source=pin(Path(__file__).read_bytes()),
        compiler_reexecuted=False,native_executable_executed=False,Torch_executed=False,qualification_transferred=False)
    C.dump_new(Path('/tmp/heptatorch_root_v326_cold/root-post-result.json'),result)
    print(json.dumps(dict(status=result['status'],report=C.read(Path('/tmp/heptatorch_root_v326_cold/root-post-result.json'))[1],native=binding['native'],objects=38,tool_processes=39,artifacts=120),sort_keys=True),flush=True)

if __name__=='__main__':
    main()
