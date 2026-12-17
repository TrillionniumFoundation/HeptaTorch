#!/usr/bin/env python3
"""Pinned complete actual reference, fresh common2662 native cases and full physical replay."""
import argparse,fcntl,json,os,sys,traceback
from pathlib import Path
HERE=Path('/data/heptatorch-26f138-f64-arithmetic-unified2662-v1/source/tests/f64_arithmetic_unified2662_v1')
sys.path.insert(0,str(HERE))
import entry,admission,derive,derive_read,prepare
def save(path,value):
    with Path(path).open('xb') as stream:stream.write(entry.encoded(value))
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--admission-config',type=Path,required=True)
    parser.add_argument('--family',choices=tuple(derive.PINS),required=True)
    args=parser.parse_args()
    entry.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'all original isolated predicates')
    profile,driver,package,native=entry.install(args.admission_config,args.family)
    config=profile.config;repo=profile.repository;build=profile.build_directory
    out=Path(config['execution_directory']);out.mkdir(parents=True,exist_ok=False);(out/'processes').mkdir()
    inputs=driver.Inputs();stages=[]
    result=dict(schema='heptatorch.exact2662.'+args.family+'.u64max-alias4-successor-suite.v1',status='FAIL_INCOMPLETE',
        source_sha256=admission.SOURCE,native_sha256=admission.IMAGE,cases=derive.COUNTS[args.family],
        old_unknown_suffix_opcode=125,new_unknown_suffix_opcode=(1<<64)-1,expected_unknown_status=4,
        original_nine_failures_reclassified=False,all_arithmetic_expected_bits_and_metadata_unchanged=True,
        numerical_qualification=False,previous_PASS_transferred=False,full_pytorch_rewrite_complete=False)
    try:
        profile.admit_build(build,inputs.bind)
        for relative,pin in prepare.HELPERS.items():inputs.bind(repo/relative,pin)
        process_path=repo/'tests/current_runtime_process.py'
        process=entry.module(inputs.bind(process_path,prepare.HELPERS['tests/current_runtime_process.py']),
            process_path,'arithmetic_successor_original_process')
        def run(label,argv,timeout,allow_failure=False,directory=None):
            directory=out/'processes'/label if directory is None else directory;directory.mkdir()
            argv=[str(v) for v in argv];save(directory/'request.json',dict(argv=argv,cwd=str(repo),timeout_seconds=timeout))
            receipt=process.execute(argv,directory,timeout,cwd=repo);save(directory/'process.json',receipt)
            stages.append(dict(stage=label,receipt=receipt))
            for name in ('request.json','process.json','runner.json'):inputs.bind(directory/name)
            entry.need(json.loads(inputs.bind(directory/'runner.json'))==receipt,'whole original actual process record')
            for stream in ('stdout','stderr'):
                raw=inputs.bind(directory/('runner.'+stream),receipt[stream+'_sha256'])
                entry.need(len(raw)==receipt[stream+'_bytes'],'whole actual stream')
            entry.need(receipt['started'] and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0
                and not receipt['forced_cleanup'] and not receipt.get('timed_out') and not receipt.get('execution_error')
                and not receipt.get('error') and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
                and not receipt['terminated_process_groups'] and (receipt['exit_code']==0 or allow_failure and receipt['exit_code']==1),
                'clean complete original supervised process: '+label)
            print(json.dumps(dict(stage=label,exit_code=receipt['exit_code'],stdout_bytes=receipt['stdout_bytes'])),flush=True)
            return receipt
        prefix=Path(config['private_prefix']).resolve(strict=True);manifest=Path(config['copied_manifest']).resolve(strict=True)
        inputs.bind(manifest);python=prefix/'bin/python3.12'
        original_custodian=repo/'tests/rankn_float_copysign_v1/reference_environment.py'
        custodian=Path(config['custody_successor']['custodian'])
        custody_helper=entry.module(inputs.bind(custodian,config['producers'][str(custodian)]['sha256']),custodian,'arithmetic_exact_four_alias_custodian')
        os.environ.update(ATEN_CPU_CAPABILITY='avx2',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
        def custody(phase):
            target=out/('private-'+phase+'.json')
            run('private-'+phase,[python,'-I','-B',custodian,'--prefix',prefix,'--wheel',prefix/'pytorch-reference-wheel.whl',
                '--copied-manifest',manifest,'--original-source',original_custodian,'--output',target],1200)
            observed=json.loads(inputs.bind(target))
            entry.need(observed['status']=='PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION'
                and observed['wheel_members']==12567 and observed['installation_files']==17482
                and observed['complete_wheel_member_bytes_and_modes_verified'] is True,'every actual private reference file and wheel member')
            for historical_name in ('private-before.json','private-after.json'):
                historical_path=Path(config['reference_directory']).parent/historical_name
                historical=json.loads(inputs.bind(historical_path,config['producers'][str(historical_path)]['sha256']))
                entry.need(custody_helper.historical_equal(historical,observed),'all original installation results unchanged; exact current wheel aliases explicit')
            return observed
        reference=Path(config['reference_directory']);reference_process=Path(config['reference_execution'])
        with (prefix/'strict-oracle.lock').open('rb') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX);before=custody('before')
            try:
                pin=config['retained_actual_reference_report']
                entry.need(str(reference/'report.json')==pin['path'] and
                    entry.identity(inputs.bind(reference/'report.json',pin['sha256']))=={k:pin[k] for k in ('bytes','sha256')},
                    'full pinned prior actual Torch reference, never recreate its values')
                actual_prior=driver.read_reference(reference,reference_process,inputs)
                entry.need(actual_prior['report_sha256']==pin['sha256'],'all original actual-reference predicates unchanged')
            finally:
                after=custody('after');entry.need(before==after,'complete private installation unchanged across fresh actual reference')
                result['private_before_after_equal']=True;result['private_environment']=before
        actual_reference=driver.read_reference(reference,reference_process,inputs)
        result.update(fresh_actual_Torch_reference=False,prior_actual_Torch_reference_fully_rechecked=True,reference_report=actual_reference['report_sha256'])
        flags=[sys.executable,'-I','-S','-B'];build_sha=entry.identity(inputs.bind(build/'build.json'))['sha256']
        native_receipt=run('native',flags+[HERE/'entry.py','--admission-config',args.admission_config,'--family',args.family,
            '--build-directory',build,'--expected-build-sha256',build_sha,'--torch-python',python,
            '--reference-directory',reference,'--reference-execution',reference_process,'--output',out/'native'],10800,allow_failure=True)
        native_raw=inputs.bind(out/'native/report.json');actual=json.loads(native_raw)
        entry.need(actual['group']==args.family and actual['cases']==len(actual['results'])==derive.COUNTS[args.family]
            and actual.get('error') is None and actual['all_inputs_unchanged'],'all fixed native cases completed with original observations')
        pure_receipt=run('independent-pure',flags+[HERE/('read_'+args.family+'.py'),'--admission-config',args.admission_config,
            '--records',out/'native','--output',out/'pure'],10800,allow_failure=True)
        pure_raw=inputs.bind(out/'pure/report.json');pure=json.loads(pure_raw)
        label='PUBLIC2541' if args.family=='public_f64_arithmetic' else 'SAME5088'
        successful=pure['status']=='PASS_COMPLETE_NEW_'+label+'_U64MAX_ON_EXACT2662' and pure['numerical_qualification_PASS'] is True
        full_after=admission.recheck(profile.paired,profile.source_package)
        entry.need(full_after==profile.complete,'every source product process and report unchanged after actual execution')
        save(out/'complete-build-after.json',full_after);inputs.bind(out/'complete-build-after.json')
        result.update(status='PASS_COMPLETE_EXACT2662_ARITHMETIC_AND_INDEPENDENT_REPLAY' if successful
            and native_receipt['exit_code']==pure_receipt['exit_code']==0 and actual['status']=='PASS' else 'OPEN_WITH_COMPLETE_ORIGINAL_OBSERVATIONS',
            numerical_qualification=successful and native_receipt['exit_code']==pure_receipt['exit_code']==0 and actual['status']=='PASS',
            native_report=entry.identity(native_raw),pure_report=entry.identity(pure_raw),native_status=actual['status'],
            native_failures=actual['failures'],pure_status=pure['status'],counts=pure.get('counts'),
            original_qualifier_result=pure.get('original_qualifier_result'),complete_files_read=pure.get('complete_files_read'),
            complete_owner_archives=pure.get('complete_captured_Owner_archives'),
            complete_owner_logical_bytes=pure.get('complete_captured_Owner_logical_bytes'),
            complete_current_build_unchanged=True)
    except BaseException as error:
        result.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    finally:
        try:
            entry.need(inputs.recheck() in (None,[]),'all complete inputs unchanged');result['all_inputs_unchanged']=True
        except BaseException as error:result.update(status='FAIL',input_error=repr(error))
        result.update(inputs=inputs.records,stages=stages);save(out/'report.json',result)
    print(json.dumps({k:result.get(k) for k in ('status','cases','native_status','pure_status','counts','error')}),flush=True)
    return 0 if result['status']=='PASS_COMPLETE_EXACT2662_ARITHMETIC_AND_INDEPENDENT_REPLAY' else 1
if __name__=='__main__':raise SystemExit(main())
