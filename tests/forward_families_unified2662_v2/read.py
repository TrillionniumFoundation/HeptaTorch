#!/usr/bin/env python3
"""Read every raw frame and Owner with the unchanged original numerical predicates."""
import argparse,json,lzma,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry,admission
def census(directory,inputs):
    rows={}
    for path in sorted(Path(directory).rglob('*')):
        info=path.lstat();entry.need(not stat.S_ISLNK(info.st_mode),'ordinary original evidence tree')
        if stat.S_ISDIR(info.st_mode):continue
        entry.need(stat.S_ISREG(info.st_mode) and info.st_nlink==1,'ordinary unique complete evidence file')
        rows[path.relative_to(directory).as_posix()]=dict(**entry.identity(inputs.bind(path)),mode=stat.S_IMODE(info.st_mode))
    return rows
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('admission-config','records','output'):parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args();records=args.records.resolve(strict=True);out=args.output.absolute()
    entry.need(not out.is_relative_to(records) and not records.is_relative_to(out),'independent new pure output')
    out.mkdir(parents=True,exist_ok=False)
    entry.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'all isolated predicates enabled')
    profile,driver,_,proof=entry.install(args.admission_config);cfg=profile.config;family=cfg['family'];inputs=driver.Inputs();attempts=[]
    def audit(event,arguments):
        if event in {'subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'}:
            attempts.append(event);raise RuntimeError('no process during independent raw replay')
        if event=='import' and arguments and (arguments[0]=='torch' or arguments[0].startswith('torch.')):
            attempts.append('torch import');raise RuntimeError('no Torch during independent raw replay')
    sys.addaudithook(audit)
    result=dict(schema='heptatorch.forward-families-unified2662.complete-physical-replay.v1',status='FAIL_INCOMPLETE',family=family,
        source_sha256=admission.SOURCE,native_sha256=admission.IMAGE,native_executed=False,Torch_executed=False,
        numerical_qualification=False,original_failures_reclassified=False)
    code=1
    try:
        before=census(records,inputs);raw=inputs.bind(records/'report.json');report=json.loads(raw)
        build=profile.build_directory;build_sha=entry.identity(inputs.bind(build/'build.json'))['sha256']
        built=driver.profile(profile.repository,build,build_sha,inputs)
        entry.need(report['schema']==proof['observation_schema'] and report['group']==family
            and report['cases']==report['expected_cases']==len(driver.CASES)==proof['cases']
            and report['case_sha256']==driver.CASE_SHA256==proof['case_sha256']
            and report['source_sha256']==built['source_sha256'] and report['native_sha256']==built['native_sha256']
            and report['actual_build_sha256']==build_sha and report['native_executed'] is True and report['Torch_executed'] is True
            and report['compiler_executed'] is False and report['host_expected_values_computed'] is False
            and report['original_reference_modified'] is False and report['all_inputs_unchanged'] is True
            and report['allow_unverified_local'] is False and report['production_oracle_qualified'] is True
            and report['full_installation_provenance_verified'] is True and report.get('error') is None,
            'complete actual native observation and unchanged frozen population')
        for path,pin in report['inputs'].items():
            data=inputs.bind(path,pin['sha256']);entry.need(len(data)==pin['bytes'] and stat.S_IMODE(Path(path).stat().st_mode)==pin['mode'],'every original bound input')
        fixed=driver.reference(profile.repository,Path(report['reference_directory']),Path(report['reference_process_directory']),inputs,False)
        entry.need(fixed['root']==records/'reference' and fixed['execution']==records/'reference-execution'
            and fixed['report_sha256']==report['reference_sha256']
            and ((family=='spatial_forward' and 'reference_custody' not in report
                  and fixed['custody']['original_eleven_checks_recomputed_from_raw_inputs'] is True
                  and fixed['custody']['full_installation_provenance_verified'] is True)
                 or (family!='spatial_forward' and fixed['custody']==report['reference_custody'])),
            'complete actual independent reference and original eleven-check custody')
        failures=[row['name'] for row in report['results'] if row['status']!='PASS']
        entry.need(report['failures']==failures and report['status']==('FAIL' if failures else 'PASS'),'original failure status retained')
        qualification=None;qualification_rejection=None
        if failures:
            try:driver.qualify(report,profile.repository,build,build_sha,records,inputs,False)
            except ValueError as error:
                entry.need(str(error)=='exact actual independent observation identity and qualification scope','original all-pass rejection')
                qualification_rejection=dict(type=type(error).__name__,message=str(error))
            else:raise ValueError('original failed observation cannot qualify')
        else:
            qualification=driver.qualify(report,profile.repository,build,build_sha,records,inputs,False)
            entry.need(qualification['cases']==proof['cases'] and qualification['physical_replay'] is True
                and qualification['native_executed_by_qualifier'] is False and qualification['Torch_executed_by_qualifier'] is False,
                'entire unchanged original all-pass mathematical qualifier')
        wire=driver.load_wire(profile.repository,inputs.bind);recipes=driver.recipes(fixed)
        entry.need(len(report['results'])==len(recipes)==proof['sessions'],'every original numerical and resource recipe')
        totals=dict(frames=0,owner_reads=0,checks=0,mapping_reads=0);outcomes=[];archives=[]
        for saved,(name,recipe,parameters) in zip(report['results'],recipes):
            directory=records/name
            entry.need(saved==json.loads(inputs.bind(directory/'observation.json')) and saved['name']==name
                and 'finish' in saved and 'finish_error' not in saved,'complete original child observation and clean finish')
            session=driver.Replay(build/'heptatorch',wire,directory,inputs.bind);observer=driver.Observer(session,wire,fixed)
            observed=failure=None
            try:observed=recipe(observer,parameters)
            except BaseException as error:failure=dict(type=type(error).__name__,message=str(error))
            finish=session.finish()
            entry.need(observer.checks==saved['checks'] and finish==saved['finish'],'complete original checks and physical session finish')
            if saved['status']=='PASS':entry.need(failure is None and observed==saved['result'] and 'error' not in saved,'every successful result reproduced')
            else:entry.need(failure=={k:saved['error'][k] for k in ('type','message')} and 'result' not in saved,'same original failure reproduced')
            for key in totals:totals[key]+=observer.checks if key=='checks' else finish[key]
            outcomes.append(dict(name=name,original_status=saved['status'],checks=saved['checks'],reproduced_error=failure))
            inventory=json.loads(inputs.bind(directory/'owners.json'));names={row['sha256']+'.owner.xz' for row in inventory}
            entry.need(names=={path.name for path in directory.glob('*.owner.xz')},'all and only original whole Owner archives')
            for filename in sorted(names):
                packed=inputs.bind(directory/filename);decoder=lzma.LZMADecompressor();data=decoder.decompress(packed,max_length=(64<<20)+1)
                digest=entry.identity(data)['sha256']
                entry.need(decoder.eof and not decoder.unused_data and len(data)<=64<<20 and filename==digest+'.owner.xz'
                    and all(row['length']==len(data) for row in inventory if row['sha256']==digest),'entire original Owner bytes and XZ EOF')
                archives.append(dict(path=(directory/filename).relative_to(records).as_posix(),**entry.identity(data)))
        entry.need(totals==report['totals'] and all(totals[k]==report[k] for k in totals),'complete original frame and Owner census')
        entry.need(before==census(records,inputs),'all original evidence bytes and modes unchanged')
        inputs.recheck();entry.need(not attempts and 'torch' not in sys.modules,'pure reader executes no native code or Torch')
        result.update(status='PASS_COMPLETE_RAW_REPLAY_WITH_ORIGINAL_FAILURES' if failures else 'PASS_COMPLETE_FAMILY_AND_PHYSICAL_REPLAY',
            numerical_qualification=not failures,original_status=report['status'],original_failures=failures,
            independently_recomputed_reference_custody=fixed['custody'],
            original_qualifier=qualification,original_qualifier_rejection=qualification_rejection,original_report=entry.identity(raw),
            cases=proof['cases'],native_sessions=proof['sessions'],frames=totals['frames'],owner_snapshots=totals['owner_reads'],
            assertions=totals['checks'],mapping_snapshots=totals['mapping_reads'],complete_file_inventory=before,
            complete_files_read=len(before),complete_file_bytes=sum(row['bytes'] for row in before.values()),
            complete_Owner_inventory=archives,complete_Owner_archives=len(archives),
            complete_Owner_logical_bytes=sum(row['bytes'] for row in archives),complete_outcomes=outcomes,
            every_native_frame_has_both_Owner_endpoints=False,unexecuted_controls_inferred=False)
        code=0
    except BaseException as error:result.update(status='FAIL',error=repr(error),traceback=traceback.format_exc())
    finally:
        try:inputs.recheck();entry.need(not attempts and 'torch' not in sys.modules,'pure read only');result['all_inputs_unchanged']=True
        except BaseException as error:result.update(status='FAIL',input_error=repr(error));code=1
        result.update(inputs=inputs.records,process_launch_attempts=attempts)
        with (out/'report.json').open('xb') as stream:stream.write(entry.encoded(result))
    print(json.dumps({k:result.get(k) for k in ('status','family','cases','frames','owner_snapshots','assertions','complete_files_read','error')}),flush=True)
    return code
if __name__=='__main__':raise SystemExit(main())
