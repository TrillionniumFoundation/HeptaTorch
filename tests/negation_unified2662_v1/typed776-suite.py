"""Fresh unchanged fixed-wheel references, complete native776, and independent full pure replay."""
import argparse,fcntl,importlib.util,json,os,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry,admission,reference_custody
need,identity,encoded=entry.need,entry.identity,entry.encoded
def save(path,value):
    with path.open('xb') as f:f.write(encoded(value))
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--admission-config',type=Path,required=True);a=p.parse_args()
    cfg=json.loads(entry.stable(a.admission_config));entry.configure_scratch(cfg)
    repo=Path(cfg['repository']);out=Path(cfg['execution_directory']);out.mkdir(exist_ok=False);(out/'processes').mkdir()
    prefix=Path(cfg['private_prefix']);python=prefix/'bin/python3.12';process_path=repo/'tests/current_runtime_process.py'
    process=entry.module(entry.stable(process_path,'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),process_path,'typedrelu776_original_process_supervisor')
    result=dict(schema='heptatorch.typed-relu776.unified2662.actual-suite.v1',status='FAIL_INCOMPLETE',source_sha256=admission.SOURCE,native_sha256=admission.IMAGE,
        original_cases=776,explicit_unary_cases=15,native_AD_structure_controls=1,AD_factory_Torch_compatibility_claimed=False,
        original_failure_reclassified=False,previous_image_qualification_transferred=False,full_project_status='HOLD',full_pytorch_rewrite_complete=False)
    def run(label,argv,timeout):
        directory=out/'processes'/label;directory.mkdir();argv=[str(x) for x in argv]
        save(directory/'request.json',dict(argv=argv,cwd=str(repo),timeout_seconds=timeout))
        receipt=process.execute(argv,directory,timeout,cwd=repo);save(directory/'process.json',receipt)
        need(json.loads(entry.stable(directory/'runner.json'))==receipt,'whole original supervisor receipt')
        for channel in ('stdout','stderr'):
            raw=entry.stable(directory/('runner.'+channel),receipt[channel+'_sha256']);need(len(raw)==receipt[channel+'_bytes'],'complete original process streams')
        need(receipt['started'] is True and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0
            and not receipt['forced_cleanup'] and not receipt.get('timed_out') and not receipt.get('execution_error') and not receipt.get('error')
            and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups'],'clean complete process '+label)
        return receipt
    try:
        need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'all original isolated predicates enabled')
        for key,value in dict(ATEN_CPU_CAPABILITY='avx2',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1').items():os.environ[key]=value
        references={}
        with (prefix/'strict-oracle.lock').open('rb') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            before=reference_custody.verify(repo,prefix);save(out/'complete-private-before.json',before)
            try:
                for role,relative,script,timeout in (
                    ('relu','relu-reference','tests/typed_relu/reference.py',300),
                    ('unary','unary-reference','tests/triangle_write_views_typedrelu776_unary15_successor_v1/unary_reference.py',600)):
                    references[role]=run(role+'-reference',[python,'-B',repo/script,'--output',out/relative],timeout)
            finally:
                after=reference_custody.verify(repo,prefix);save(out/'complete-private-after.json',after)
                need(before==after,'all17481 actual private inputs and12567 complete official wheel members unchanged')
        save(out/'reference-custody.json',dict(status='PASS_TWO_FRESH_ORIGINAL_REFERENCES_WITH_COMPLETE_CUSTODY',before=identity(encoded(before)),after=identity(encoded(after)),
            processes=references,original_reference_producers_unchanged=True,native_executed=False,Torch_executed=True,ReLU_cases=776,unary_cases=15))
        print(json.dumps(dict(event='BOTH_FRESH_REFERENCES_COMPLETE',cases=776,unary_cases=15,private_files=17481,official_wheel_members=12567)),flush=True)
        flags=[sys.executable,'-I','-S','-B'];build=Path(cfg['build_directory']);build_sha=identity(entry.stable(build/'build.json'))['sha256']
        native=run('native776',flags+[HERE/'entry.py','--admission-config',a.admission_config,'--build-directory',build,'--expected-build-sha256',build_sha,
            '--torch-python',python,'--output',out/'native','--reference-directory',out/'relu-reference','--reference-execution',out/'processes/relu-reference',
            '--unary-reference-directory',out/'unary-reference','--unary-reference-execution',out/'processes/unary-reference'],3600)
        result['native_process']=native
        original=json.loads(entry.stable(out/'native/report.json'));counts=json.loads(entry.stable(out/'native/physical-qualification.json'))
        need(original['status']=='PASS' and counts['cases']==776 and counts['native_sessions']==776 and counts['protocol_controls']==90
             and counts['actual_allocation_refusals']==4 and counts['unary_control_successors']['explicit_numerical_successors']==15
             and counts['native_AD_structure_controls']==1 and counts['AD_factory_control_Torch_compatibility_claimed'] is False,'complete native and original qualification population')
        print(json.dumps(dict(event='COMPLETE_NATIVE776_QUALIFIER_PASS',frames=counts['frames'],assertions=counts['assertions'],owner_snapshots=counts['owner_snapshots'])),flush=True)
        pure=run('independent-pure',flags+[HERE/'read.py','--admission-config',a.admission_config,'--records',out/'native','--output',cfg['pure_directory']],3600)
        result['pure_process']=pure;pure_raw=entry.stable(Path(cfg['pure_directory'])/'report.json');p=json.loads(pure_raw)
        need(p['status']=='PASS_COMPLETE_TYPEDRELU776_UNARY15_SUCCESSOR_RAW_REPLAY_ON_UNIFIED2662'
            and p['original_qualifier_result']==counts and p['all_original_files_and_modes_unchanged'] and p['all_inputs_unchanged'],'separate entire physical pure replay')
        after_build=admission.recheck(Path(cfg['paired_build_report']),Path(cfg['source_package']));save(out/'complete-build-after.json',after_build)
        need(after_build==json.loads(entry.stable(cfg['complete_build_before']['path'],cfg['complete_build_before']['sha256'])),'every complete current paired source/product/process input unchanged')
        result.update(status='PASS_COMPLETE_TYPEDRELU776_UNARY15_NATIVE_AND_PURE_ON_UNIFIED2662',counts=counts,native_executed=True,Torch_executed=True,
            complete_pure_report=identity(pure_raw),all_inputs_unchanged=True,complete_build_files=1891)
    except BaseException as error:result.update(status='FAIL',error=repr(error),traceback=traceback.format_exc())
    save(out/'suite-report.json',result);print(json.dumps(dict(status=result['status'],error=result.get('error'))),flush=True)
    return 0 if result['status']=='PASS_COMPLETE_TYPEDRELU776_UNARY15_NATIVE_AND_PURE_ON_UNIFIED2662' else 1
if __name__=='__main__':raise SystemExit(main())
