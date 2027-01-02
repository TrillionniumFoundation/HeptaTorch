#!/usr/bin/env python3
"""Run the unchanged complete source ENTRY under the original source-check bounds."""
import hashlib, json, os, resource, signal, sys, time, types
from pathlib import Path

PACKAGE = Path('/tmp/heptatorch-owner-constant-on-d5-source-v1/result/package')
ENTRY = PACKAGE.parent/'ENTRY.py'
OUT = Path('/workspace/library-files/heptatorch-execution-cp175/root-integrated-runtime-v6/source-check-v1')
EXPECTED_ENTRY = {'bytes':11421,'sha256':'2dbe70674afcc66b9380728a090c598bb4a444adcba5fecfb974b799d5d05ec1'}
EXPECTED_PROFILE = {'bytes':81678,'sha256':'6d74aaad6542eef4f18d5acd27119e409d5493d15e982bb0aa9f3d8f25a2464b'}
EXPECTED_SOURCE = 'b7b7e8eba95c1c90fb5e28151e6c174c2e620f8ffa3b40e3dd50635b9d864d3b'
EXPECTED_COUNTS = {'functions':4668,'blocks':45304,'instructions':215077,'units_planned':64}

def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def save(name, value):
    raw=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    with (OUT/name).open('xb') as f:
        assert f.write(raw)==len(raw)

def expired(signum,frame):
    raise TimeoutError('original 15-second source worker bound')

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert resource.getrlimit(resource.RLIMIT_CPU)==(10,10)
    assert resource.getrlimit(resource.RLIMIT_AS)==(268435456,268435456)
    assert os.getpriority(os.PRIO_PROCESS,0)==19
    signal.signal(signal.SIGALRM,expired);signal.alarm(15)
    OUT.mkdir(parents=True,exist_ok=False)
    start=time.monotonic();cpu=time.process_time()
    record={'schema':'heptatorch.integratedb7b7e8eb.original113-source-check.v1','status':'STARTED',
            'source_construction53010_repeated':False,'native_compiler_linker_or_application_executed':False,
            'limits':{'CPU':10,'worker_wall':15,'outer_wall':20,'AS':268435456,'nice':19},
            'whole_source_core_or_PyTorch_qualification':False}
    try:
        entry=ENTRY.read_bytes();assert pin(entry)==EXPECTED_ENTRY
        profile=(PACKAGE/'PROFILE.json').read_bytes();assert pin(profile)==EXPECTED_PROFILE
        module=types.ModuleType('fixed_b7_complete113_entry');module.__file__=str(ENTRY)
        exec(compile(entry,str(ENTRY),'exec',dont_inherit=True),module.__dict__)
        context=module.load(PACKAGE)
        result=module.check(context)
        assert result['status']=='PASS_COMPLETE110_SOURCE_ONLY'
        assert result['source']['source_sha256']==EXPECTED_SOURCE
        assert all(result['source'][k]==v for k,v in EXPECTED_COUNTS.items())
        assert result['all_inputs_unchanged'] and not result['native_tools_executed']
        assert ENTRY.read_bytes()==entry and (PACKAGE/'PROFILE.json').read_bytes()==profile
        save('ORIGINAL_ENTRY_RESULT.json',result)
        record.update(status='PASS_COMPLETE113_ORIGINAL_SOURCE_GATE',source=result['source'],
                      entry=EXPECTED_ENTRY,profile=EXPECTED_PROFILE,
                      all_original_entry_and_builder_functions_unmodified=True,
                      complete_package_inputs_unchanged=True)
        code=0
    except BaseException as error:
        record.update(status='FAIL',error_type=type(error).__name__,error=str(error));code=1
    record.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,
                  observed_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),
                  observed_AS=list(resource.getrlimit(resource.RLIMIT_AS)),
                  maxrss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    save('REPORT.json',record);signal.alarm(0)
    print(json.dumps({'status':record['status'],'source':EXPECTED_SOURCE,'CPU_seconds':record['CPU_seconds'],'wall_seconds':record['wall_seconds']}))
    return code

if __name__=='__main__':
    raise SystemExit(main())
