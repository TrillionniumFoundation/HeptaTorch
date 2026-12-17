#!/usr/bin/env python3
"""Collect and wholly reread four unchanged actual Half reference populations."""
import argparse,fcntl,hashlib,importlib.util,json,sys,traceback
from pathlib import Path

EXPECTED={'half_mul':(312,'33fb836f2a1b556a3a4575f0f99d2e416b2c2ed1fdc525e9b7468001c766765b'),
 'half_neg':(371,'b6f7ee4cd1ec107800abb650ce0aabbd63fd7edbbbb642a2290c5ae4d178a2bf'),
 'half_addsub':(1006,'32e026c2447610afd1f5128d827c02f8f47ae85c3bad596c9f8969224bddfdf9'),
 'half_div':(1196,'d662b6146d7e4b5191a1130d3c567ec4ade0114ec2655f72864564e2f7e4eb66')}
SUPERVISOR='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
VALIDATOR='3a5ff459c59be588b67a2e98ee0d1f963cde534394435762f2bdad3ef51ce954'
PRIVATE_READER='04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1'
MANIFEST='95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3'
def need(ok,reason):
    if not ok:raise ValueError(reason)
def pin(path):
    path=Path(path);before=path.stat();raw=path.read_bytes();after=path.stat()
    fields=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in fields),'stable whole source')
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def module(path,name):
    before=pin(path);spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    need(pin(path)==before,'whole source unchanged through import');return result
def dump(path,value):
    with Path(path).open('x') as stream:json.dump(value,stream,sort_keys=True,indent=2);stream.write('\n')
def complete(p):
    return p['started'] is True and p['exit_code']==0 and p['stdout_EOF'] is True and p['stderr_EOF'] is True \
        and not p['forced_cleanup'] and not p.get('timed_out') and not p.get('error') \
        and not p.get('execution_error') and not p['cleanup_errors'] \
        and not p['running_descendants_after_cleanup'] and not p['terminated_process_groups'] and p['stderr_bytes']==0
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('repository','private-prefix','private-manifest','private-validator','lock','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated full original supervision')
    repo,prefix,manifest,validator,lock=(p.resolve(strict=True) for p in
        (args.repository,args.private_prefix,args.private_manifest,args.private_validator,args.lock))
    output=args.output.absolute();output.mkdir(parents=True,exist_ok=False)
    executable=prefix/'bin/python3.12'
    validator_source=validator.parents[2]/'tests/rankn_float_copysign_v1/reference_environment.py'
    need(pin(validator)['sha256']==VALIDATOR and pin(validator_source)['sha256']==PRIVATE_READER
         and pin(manifest)['sha256']==MANIFEST,'whole frozen private supervisor and copied manifest')
    process_path=repo/'tests/current_runtime_process.py'
    need(pin(process_path)['sha256']==SUPERVISOR,'whole original process and terminal supervisor')
    paths={Path(__file__).resolve(),process_path,validator,validator_source,manifest,
           repo/'tests/pytorch_oracle.py',repo/'tests/current_runtime_half_div_controls.py',
           repo/'tests/current_runtime_typed_relu_controls.py',repo/'compatibility/pytorch-oracle-lock.json',
           repo/'compatibility/upstream-lock.json',repo/'build/pytorch-install.json'}
    for family in (*EXPECTED,'numeric_predicates'):paths.update((repo/'tests'/family).glob('*.py'))
    original={str(path):pin(path) for path in sorted(paths)}
    process_module=module(process_path,'half47_exact_original_process_supervisor')
    for family,(_,digest) in EXPECTED.items():
        need(pin(repo/'tests'/family/'reference.py')['sha256']==digest,'whole unchanged collector '+family)
    report=dict(schema='heptatorch.exact2350.half47.four-fresh-reference-cohort.v1',status='RUNNING',
        repository=str(repo),private_prefix=str(prefix),private_manifest=pin(manifest),sources_before=original,
        cohorts={},failures=[],native_executed=False,original_reference_producers_modified=False,
        original_reference_readers_modified=False,historical_native_PASS_transferred=False,
        Torch_executed=False,complete_expected_cases=2885,private_lock=dict(path=str(lock),mode='LOCK_EX'))
    def custody(phase):
        directory=output/('private-'+phase+'-execution');directory.mkdir()
        command=[str(executable),'-I','-B',str(validator),'--prefix',str(prefix),
                 '--manifest',str(manifest),'--output',str(output/('private-'+phase+'.json'))]
        receipt=process_module.execute(command,directory,600,cwd=repo,mirror_stderr=False)
        dump(directory/'process.json',receipt)
        need(complete(receipt),'whole private '+phase+' process and terminal streams')
        private=json.loads((output/('private-'+phase+'.json')).read_bytes())
        need(private['status']=='PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION' and private['wheel_members']==12567
             and private['complete_wheel_member_bytes_and_modes_verified'] is True,'all complete official private member bytes')
        report['private_'+phase]=pin(output/('private-'+phase+'.json'))
    try:
        print(json.dumps(dict(status='WAITING_FOR_EXISTING_PRIVATE_REFERENCE_LOCK',path=str(lock))),flush=True)
        with lock.open('rb') as locked:
            fcntl.flock(locked.fileno(),fcntl.LOCK_EX)
            custody('before')
            for family,(count,_) in EXPECTED.items():
                destination=output/family;destination.mkdir()
                reference=destination/'reference';execution=destination/'execution';execution.mkdir()
                command=[str(executable),'-B',str(repo/'tests'/family/'reference.py'),'--output',str(reference)]
                receipt=process_module.execute(command,execution,300,cwd=repo,mirror_stderr=False)
                dump(execution/'process.json',receipt)
                item=dict(reference=str(reference),execution=str(execution),process=receipt,expected_cases=count,status='FAIL')
                try:
                    need(complete(receipt),'original complete '+family+' collector completed')
                    reader=module(repo/'tests'/family/'run.py','half47_original_'+family+'_reference_reader')
                    inputs=reader.Inputs();actual=reader.read_reference(reference,execution,inputs);inputs.recheck()
                    need(len(actual['report']['rows'])==count,'entire original actual population')
                    item.update(status='PASS_COMPLETE_FRESH_REFERENCE_AND_UNCHANGED_READER',report=pin(reference/'report.json'),
                        case_sha256=actual['report']['case_sha256'],complete_cases=count,
                        complete_original_reader_inputs=inputs.records,no_host_expected_values_computed=True)
                    report['Torch_executed']=True
                except BaseException as error:
                    item.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
                    report['failures'].append(family)
                report['cohorts'][family]=item;dump(destination/'readback.json',item)
                print(json.dumps({'family':family,'status':item['status'],'expected_cases':count}),flush=True)
            custody('after')
            need((output/'private-before.json').read_bytes()==(output/'private-after.json').read_bytes(),
                 'every complete private byte and mode unchanged across all collectors')
        after={str(path):pin(path) for path in sorted(paths)}
        need(after==original,'all complete original collectors and readers unchanged')
        report.update(sources_after=after,all_complete_original_inputs_unchanged=True,
            private_environment_whole_before_after_equal=True)
        need(len(report['cohorts'])==4 and not report['failures'],'all four fixed populations and unchanged readers')
        report['status']='PASS_ALL_FOUR_ORIGINAL_FRESH_REFERENCE_POPULATIONS_AND_COMPLETE_PRIVATE_CUSTODY'
        report['complete_cases']=sum(x['complete_cases'] for x in report['cohorts'].values())
        need(report['complete_cases']==2885,'whole original reference census')
    except BaseException as error:
        report.update(status='FAIL_FOUR_ORIGINAL_REFERENCE_COHORT',error_type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc())
    dump(output/'report.json',report)
    print(json.dumps({k:report.get(k) for k in ('status','complete_cases','failures','error')}),flush=True)
    return 0 if report['status'].startswith('PASS_') else 1
if __name__=='__main__':raise SystemExit(main())
