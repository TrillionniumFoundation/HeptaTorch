#!/usr/bin/env python3
"""Run one explicit signbit profile, independent full replay, and final whole build recheck."""
import argparse,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry,admission
def save(path,value):
    with Path(path).open('xb') as f:f.write(entry.encoded(value))
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);p.add_argument('--admission-config',type=Path,required=True)
    args=p.parse_args();profile,driver,_,_=entry.install(args.admission_config)
    out=Path(profile.config['execution_directory']);out.mkdir(parents=True,exist_ok=False);(out/'processes').mkdir()
    inputs=driver.Inputs();stages=[];cfg=profile.config
    result=dict(schema='heptatorch.signbit97.exact2662.actual-suite.v1',status='FAIL_INCOMPLETE',variant=cfg['variant'],
        source_sha256=admission.SOURCE,native_sha256=admission.IMAGE,cases=97,numerical_qualification=False,
        original_failed_staging_reclassified=False,original_failures_reclassified=False,full_pytorch_rewrite_complete=False)
    try:
        profile.admit_build(profile.build_directory,inputs.bind)
        process_path=profile.repository/'tests/current_runtime_process.py'
        process=entry.module(inputs.bind(process_path,'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),process_path,'signbit2504_original_process')
        def run(label,argv,timeout):
            folder=out/'processes'/label;folder.mkdir();argv=[str(x) for x in argv]
            save(folder/'request.json',dict(argv=argv,cwd=str(profile.repository),timeout_seconds=timeout))
            receipt=process.execute(argv,folder,timeout,cwd=profile.repository);save(folder/'process.json',receipt)
            stages.append(dict(stage=label,receipt=receipt))
            for name in ('request.json','process.json','runner.json'):inputs.bind(folder/name)
            entry.need(json.loads(inputs.bind(folder/'runner.json'))==receipt,'entire actual child receipt')
            for stream in ('stdout','stderr'):
                data=inputs.bind(folder/('runner.'+stream),receipt[stream+'_sha256']);entry.need(len(data)==receipt[stream+'_bytes'],'complete original child stream')
            entry.need(receipt['started'] and receipt['exit_code'] in (0,1) and receipt['stdout_EOF'] and receipt['stderr_EOF']
                and receipt['stderr_bytes']==0 and not receipt['forced_cleanup'] and not receipt.get('timed_out')
                and not receipt.get('execution_error') and not receipt.get('error') and not receipt['cleanup_errors']
                and not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups'],'clean complete actual process '+label)
            print(json.dumps(dict(stage=label,exit_code=receipt['exit_code'],stdout_bytes=receipt['stdout_bytes'])),flush=True)
            return receipt
        flags=[sys.executable,'-I','-S','-B'];build=profile.build_directory
        build_sha=entry.identity(inputs.bind(build/'build.json'))['sha256']
        native=run('native',flags+[HERE/'entry.py','--admission-config',args.admission_config,
            '--build-directory',build,'--expected-build-sha256',build_sha,
            '--torch-python',Path(cfg['private_prefix'])/'bin/python3.12','--output',out/'native'],7200)
        actual=json.loads(inputs.bind(out/'native/report.json'))
        entry.need(actual['cases']==97 and actual.get('error') is None and len(actual['results'])==106,'entire original numerical and control population')
        pure=run('independent-pure',flags+[HERE/'read.py','--admission-config',args.admission_config,
            '--records',out/'native','--output',out/'pure'],7200)
        observed=json.loads(inputs.bind(out/'pure/report.json'))
        entry.need(observed['status'] in ('PASS_COMPLETE_SIGNBIT97_AND_PHYSICAL_REPLAY','PASS_COMPLETE_PHYSICAL_REPLAY_WITH_ORIGINAL_FAILURES')
            and pure['exit_code']==0,'complete independent physical replay')
        after=admission.recheck(profile.paired,profile.source_package)
        entry.need(after==profile.complete,'all complete build and source inputs unchanged after execution')
        save(out/'complete-build-after.json',after);inputs.bind(out/'complete-build-after.json')
        qualified=actual['status']=='PASS' and native['exit_code']==0 and observed['numerical_qualification'] is True
        result.update(status='PASS_COMPLETE_SIGNBIT97_AND_INDEPENDENT_REPLAY' if qualified else 'OPEN_WITH_ORIGINAL_FAILURES_AND_COMPLETE_REPLAY',
            numerical_qualification=qualified,native_status=actual['status'],native_failures=actual['failures'],pure_status=observed['status'],
            native_report=entry.identity(inputs.bind(out/'native/report.json')),pure_report=entry.identity(inputs.bind(out/'pure/report.json')),
            counts={k:observed[k] for k in ('cases','native_sessions','frames','owner_snapshots','assertions','mapping_snapshots','complete_files_read','complete_Owner_archives','complete_Owner_logical_bytes')},
            complete_current_build_unchanged=True)
    except BaseException as error:result.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    finally:
        try:inputs.recheck();result['all_inputs_unchanged']=True
        except BaseException as error:result.update(status='FAIL',input_error=repr(error))
        result.update(inputs=inputs.records,stages=stages);save(out/'report.json',result)
    print(json.dumps({k:result.get(k) for k in ('status','variant','native_status','native_failures','counts','error')}),flush=True)
    return 0 if result['status']=='PASS_COMPLETE_SIGNBIT97_AND_INDEPENDENT_REPLAY' else 1
if __name__=='__main__':raise SystemExit(main())
