"""Actual whole48 native execution and independent complete physical replay on the same2662 image."""
import json,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry,admission,derive
need,identity,encoded=derive.need,derive.identity,derive.encoded
def save(path,value):
    with path.open('xb') as f:f.write(encoded(value))
def main():
    entry.configure_scratch();cfg=json.loads(entry.stable(entry.CONFIG));repo=entry.REPOSITORY;out=Path(cfg['execution_directory']);out.mkdir(exist_ok=False);(out/'processes').mkdir();pure=Path(cfg['pure_directory']);pure.mkdir(exist_ok=False)
    supervisor=entry.module(repo/'tests/current_runtime_process.py','original48_complete_supervisor','36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
    build=Path(cfg['build_directory']);build_sha=identity(entry.stable(build/'build.json'))['sha256'];reference=Path(cfg['references']['original33']['root'])/'actual-v1/reference'
    wide,mixed,view=[cfg['shared_references'][key] for key in ('wide_neg','arithmetic','view')]
    flags=[sys.executable,'-I','-S','-B'];native_argv=flags+[str(HERE/'entry.py'),'--reader-directory',str(entry.FROZEN),'--candidate',str(repo),'--build-directory',str(build),
        '--reference',str(reference/'report.json'),'--expected-source-sha256',admission.SOURCE,'--expected-native-sha256',admission.IMAGE,'--expected-build-sha256',build_sha,
        '--expected-reference-sha256',derive.REFERENCE,'--wide-neg-reference-directory',wide['root'],'--wide-neg-reference-execution',wide['execution'],
        '--public-f64-arithmetic-reference-directory',mixed['root'],'--public-f64-arithmetic-reference-execution',mixed['execution'],
        '--f64-view-reference',view['root'],'--f64-view-reference-execution',view['execution'],'--output',str(out/'native')]
    def run(name,argv,timeout):
        directory=out/'processes'/name;directory.mkdir();argv=[str(x) for x in argv];save(directory/'request.json',dict(argv=argv,cwd=str(repo),timeout_seconds=timeout))
        python=Path(argv[0]).resolve(strict=True);raw=entry.stable(python)
        if name=='native48':save(directory/'intent.json',dict(argv=argv,observer_python=dict(path=str(python),**identity(raw),mode=stat.S_IMODE(python.stat().st_mode))))
        process=supervisor.execute(argv,directory,timeout,cwd=repo);save(directory/'process.json',process)
        need(json.loads(entry.stable(directory/'runner.json'))==process,'complete original process receipt')
        for channel in ('stdout','stderr'):
            need(identity(entry.stable(directory/('runner.'+channel)))==dict(bytes=process[channel+'_bytes'],sha256=process[channel+'_sha256']),'all actual process stream bytes')
        need(process['started'] and process['exit_code']==0 and process['stdout_EOF'] and process['stderr_EOF'] and process['stderr_bytes']==0
            and not process['forced_cleanup'] and not process.get('timed_out') and not process.get('error') and not process.get('execution_error')
            and not process['cleanup_errors'] and not process['running_descendants_after_cleanup'] and not process['terminated_process_groups'],'complete clean '+name+' process')
        return process
    result=dict(schema='heptatorch.f6448.unified2662.actual-native-pure-suite.v1',status='FAIL_INCOMPLETE',source_sha256=admission.SOURCE,native_sha256=admission.IMAGE,
        cases=48,original_numeric_groups=33,original_boundary_cases=12,original_entry_requests=87,original_OOM_controls=2,original_numeric_values=1798174,
        prior_image_PASS_transferred=False,historical_missing_reference_argv_reconstructed=False,AD_factory_Torch_compatibility_claimed=False,full_project_status='HOLD')
    try:
        result['native_process']=run('native48',native_argv,cfg['native_outer_budget_seconds']);report=json.loads(entry.stable(out/'native/report.json'))
        need(report['status']=='PASS' and report['native_children']==48 and not report['failures'],'all original48 complete actual native children')
        print(json.dumps(dict(event='COMPLETE_ACTUAL_NATIVE48_PASS',frames=report['frames'],reference_sha256=derive.REFERENCE)),flush=True)
        argv=flags+[str(HERE/'read.py'),'--repository',str(repo),'--build-directory',str(build),'--expected-build-sha256',build_sha,'--directory',str(out/'native'),
            '--reader-directory',str(entry.FROZEN),'--reference-directory',str(reference),'--execution-directory',str(out/'processes/native48'),'--output',str(pure/'report.json')]
        result['pure_process']=run('independent-pure',argv,cfg['pure_outer_budget_seconds']);raw=entry.stable(pure/'report.json');proof=json.loads(raw)
        need(proof['status']=='PASS_PHYSICAL_F64_48' and proof['cases']==48 and proof['retained_refusals']==57 and proof['actual_numeric_successors']==25
            and proof['actual_view_successors']==2 and proof['actual_alias_successors']==2 and proof['native_AD_structure_controls']==1
            and proof['AD_factory_Torch_compatibility_claimed'] is False and proof['all_physical_inputs_unchanged'],'complete independent full original physical replay')
        after=admission.recheck(cfg['paired_build_report'],cfg['source_package']);save(out/'complete-build-after.json',after)
        need(after==json.loads(entry.stable(cfg['complete_build_before']['path'],cfg['complete_build_before']['sha256'])),'all complete paired2662 source/products/process inputs unchanged')
        result.update(status='PASS_COMPLETE_ORIGINAL48_NATIVE_AND_PURE_ON_UNIFIED2662',native_executed=True,Torch_executed_by_suite=False,
            pure_report=identity(raw),frames=proof['frames'],checks=proof['checks'],original_native_report=identity(entry.stable(out/'native/report.json')),
            actual_refusals=57,numerical_successors=25,view_successors=2,alias_successors=2,native_only_factory_controls=1,all_inputs_unchanged=True)
    except BaseException as error:result.update(status='FAIL',error=repr(error),traceback=traceback.format_exc())
    save(out/'suite-report.json',result);print(json.dumps({k:result.get(k) for k in ('status','frames','checks','error')}),flush=True)
    return 0 if result['status']=='PASS_COMPLETE_ORIGINAL48_NATIVE_AND_PURE_ON_UNIFIED2662' else 1
if __name__=='__main__':raise SystemExit(main())
