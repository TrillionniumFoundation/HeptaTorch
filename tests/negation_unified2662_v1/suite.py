"""Fresh371/405 Torch references, common2662 native runs and full separate replay."""
import argparse,fcntl,json,os,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import negation_entry as entry
from negation_source import need,identity,encoded
def save(path,value):
    with path.open('xb') as stream:stream.write(encoded(value))
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--admission-config',type=Path,required=True);args=parser.parse_args()
    cfg=json.loads(entry.stable(args.admission_config));family=cfg['family'];repo=Path(cfg['repository'])
    out=Path(cfg['execution_directory']);out.mkdir(parents=True,exist_ok=False);(out/'processes').mkdir()
    parent=entry.parent_module();prefix=Path(cfg['private_prefix']);python=prefix/'bin/python3.12'
    process_path=repo/'tests/current_runtime_process.py'
    process=entry.module(entry.stable(process_path,'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),process_path,'negation_original_process_supervisor')
    result=dict(schema='heptatorch.negation-unified2662.actual-suite.v1',status='FAIL_INCOMPLETE',family=family,cases=cfg['cases'],
        numerical_qualification=False,original_failures_reclassified=False,all35_qualified=False,full_pytorch_rewrite_complete=False)
    stages=[]
    def run(label,argv,timeout):
        directory=out/'processes'/label;directory.mkdir();argv=[str(v) for v in argv]
        save(directory/'request.json',dict(argv=argv,cwd=str(repo),timeout_seconds=timeout))
        receipt=process.execute(argv,directory,timeout,cwd=repo);save(directory/'process.json',receipt);stages.append(dict(stage=label,receipt=receipt))
        need(json.loads(entry.stable(directory/'runner.json'))==receipt,'whole original process supervisor receipt')
        for channel in ('stdout','stderr'):
            raw=entry.stable(directory/('runner.'+channel),receipt[channel+'_sha256'])
            need(len(raw)==receipt[channel+'_bytes'],'every original process stream byte')
        need(receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0
            and not receipt['forced_cleanup'] and not receipt.get('timed_out') and not receipt.get('error') and not receipt.get('execution_error')
            and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups'],
            'complete successful actual process: '+label)
        print(json.dumps(dict(stage=label,exit_code=receipt['exit_code'],stdout_bytes=receipt['stdout_bytes'])),flush=True)
        return receipt
    try:
        need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real isolated supervisor predicates')
        os.environ.update(ATEN_CPU_CAPABILITY='avx2',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
        with (prefix/'strict-oracle.lock').open('rb') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            before=parent.reference_custody.verify(repo,prefix);save(out/'complete-private-before.json',before)
            try:
                run('actual-negation-reference',[python,'-B',repo/'tests'/family/'reference.py','--output',out/'reference'],1200)
            finally:
                after=parent.reference_custody.verify(repo,prefix);save(out/'complete-private-after.json',after)
                need(before==after,'every actual private17481 input and official12567 member unchanged')
        build=Path(cfg['build_directory']);build_sha=identity(entry.stable(build/'build.json'))['sha256']
        flags=[sys.executable,'-I','-S','-B'];shared=cfg['shared_references']['relu']
        run('native',flags+[HERE/'negation_entry.py','--admission-config',args.admission_config,
            '--build-directory',build,'--expected-build-sha256',build_sha,'--torch-python',python,'--output',out/'native',
            '--reference-directory',out/'reference','--reference-execution',out/'processes/actual-negation-reference',
            '--typed-relu-reference-directory',shared['directory'],'--typed-relu-reference-execution',shared['execution']],10800)
        run('independent-pure',flags+[HERE/'negation_read.py','--admission-config',args.admission_config,
            '--records',out/'native','--output',cfg['pure_directory']],10800)
        pure_path=Path(cfg['pure_directory'])/'report.json';pure_raw=entry.stable(pure_path);pure=json.loads(pure_raw)
        native_raw=entry.stable(out/'native/report.json');native=json.loads(native_raw)
        need(pure['status']=='PASS_COMPLETE_NEGATION_UNIFIED2662_PHYSICAL_REPLAY' and pure['numerical_qualification'] is True
            and pure['cases']==cfg['cases'] and pure['original_report']==identity(native_raw)
            and native['status']=='PASS' and not native['failures'] and pure['all_inputs_unchanged'],'whole new native and independent replay result')
        result.update(status='PASS_COMPLETE_NEGATION_UNIFIED2662_NATIVE_AND_PURE',numerical_qualification=True,
            source_sha256=native['source_sha256'],native_sha256=native['native_sha256'],native_report=identity(native_raw),
            pure_report=identity(pure_raw),counts=pure['original_qualifier'],explicit_successors=pure['explicit_successor_qualifier'],
            complete_files=pure['complete_files'],complete_Owner_archive_count=pure['complete_Owner_archive_count'],
            complete_Owner_logical_bytes=pure['complete_Owner_logical_bytes'],actual_private_before_after_equal=True,
            fresh_original_negation_Torch_reference=True,shared_actual_ReLU776_and_unary15_unchanged=True)
    except BaseException as error:result.update(status='FAIL',error=repr(error),traceback=traceback.format_exc())
    finally:
        result['stages']=stages;save(out/'suite-report.json',result)
    print(json.dumps({k:result.get(k) for k in ('status','family','cases','error')}),flush=True)
    return 0 if result['status']=='PASS_COMPLETE_NEGATION_UNIFIED2662_NATIVE_AND_PURE' else 1
if __name__=='__main__':raise SystemExit(main())
