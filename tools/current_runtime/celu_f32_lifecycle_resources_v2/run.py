#!/usr/bin/env python3
"""Execute the admitted supplemental gate and pure reader once, without builds or retries."""
import argparse,hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def main(a):
    assert sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    assert 'torch' not in sys.modules and Path.cwd()==ROOT
    assert sha((HERE/'source-contract.json').read_bytes())==a.expected_source_contract_sha256
    contract=json.loads((HERE/'source-contract.json').read_bytes());frozen=json.loads((HERE/'input-contract.json').read_bytes())
    assert sha((HERE/'input-contract.json').read_bytes())==contract['local_inputs']['input-contract.json']
    for name,digest in contract['local_inputs'].items():assert sha((HERE/name).read_bytes())==digest
    oracle=Path(frozen['oracle_python']);lock=Path(frozen['oracle_lock']);base=oracle.parents[2]/'python-base/bin/python3.12'
    assert Path(sys.executable).resolve()==base.resolve()
    a.output.mkdir(parents=True,exist_ok=False);logs=a.output/'coordinator-logs';logs.mkdir()
    env=dict(os.environ,ATEN_CPU_CAPABILITY='avx2',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',PATH='/bin:/usr/bin',LANG='C.UTF-8',LC_ALL='C.UTF-8')
    assert not any(k.startswith('HEPTA_') for k in env)
    processes=[]
    def execute(name,argv):
        started=time.monotonic()
        with (logs/(name+'.stdout')).open('xb') as out,(logs/(name+'.stderr')).open('xb') as err:
            result=subprocess.run(argv,cwd=ROOT,env=env,stdout=out,stderr=err,timeout=21600,check=False)
        row=dict(name=name,argv=argv,exit_code=result.returncode,elapsed_seconds=time.monotonic()-started,stdout_sha256=sha((logs/(name+'.stdout')).read_bytes()),stderr_sha256=sha((logs/(name+'.stderr')).read_bytes()))
        (logs/(name+'.process.json')).write_text(json.dumps(row,sort_keys=True,indent=2)+'\n')
        processes.append(row);print(json.dumps(row,sort_keys=True),flush=True)
        assert result.returncode==0,(name,result.returncode)
    try:
        execute('actual86-and-four-resource',[str(oracle),'-I','-B',str(HERE/'qualify.py'),'--build',str(a.build),'--second-build',str(a.second_build),
            '--expected-first-build-sha256',a.expected_first_build_sha256,'--expected-second-build-sha256',a.expected_second_build_sha256,'--expected-native-sha256',a.expected_native_sha256,
            '--expected-qualifier-sha256',contract['local_inputs']['qualify.py'],'--expected-source-contract-sha256',a.expected_source_contract_sha256,
            '--reference-directory',str(a.reference_directory),'--oracle-lock',str(lock),'--output',str(a.output/'strict86')])
        native_raw=(a.output/'strict86/report.json').read_bytes();native=json.loads(native_raw)
        assert native['status']=='PASS_STRICT_86_LIFETIMES_AND_FOUR_REAL_RESOURCE_RECOVERIES'
        assert native['source_sha256']==contract['candidate_source_sha256'] and native['native_sha256']==a.expected_native_sha256
        execute('complete-pure-reader',[str(base),'-I','-S','-B',str(HERE/'read_record.py'),'--directory',str(a.output/'strict86'),'--expected-report-sha256',sha(native_raw),
            '--expected-reader-sha256',contract['local_inputs']['read_record.py'],'--expected-native-sha256',a.expected_native_sha256,'--output',str(a.output/'readback')])
        pure_raw=(a.output/'readback/report.json').read_bytes();pure=json.loads(pure_raw)
        assert pure['status']=='PASS_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY' and pure['native_report_sha256']==sha(native_raw) and pure['native_sha256']==a.expected_native_sha256
        assert pure['lifecycle_cases']==native['lifecycle_cases']==86 and pure['resource_cases']==native['resource_cases']==4
        result=dict(status='PASS_ACTUAL_SUPPLEMENT_AND_COMPLETE_PURE_REPLAY',source_sha256=native['source_sha256'],native_sha256=native['native_sha256'],functions=native['functions'],
            native_report_sha256=sha(native_raw),pure_report_sha256=sha(pure_raw),processes=processes,lifecycle_cases=86,successful_lifecycle_backwards=92,resource_cases=4,old_1612_reexecuted=False,cold_builds_started=0)
        (a.output/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True),flush=True)
    except BaseException:
        (a.output/'failure.json').write_text(json.dumps(dict(status='FAIL_ACTUAL_SUPPLEMENT',processes=processes,traceback=traceback.format_exc(),partial_results_qualified=False),sort_keys=True,indent=2)+'\n')
        raise
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('build','second-build','reference-directory','output'):p.add_argument('--'+name,type=lambda v:Path(v).resolve(),required=True)
    for name in ('expected-first-build-sha256','expected-second-build-sha256','expected-native-sha256','expected-source-contract-sha256'):p.add_argument('--'+name,required=True)
    main(p.parse_args())
