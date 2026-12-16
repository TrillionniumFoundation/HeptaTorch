#!/usr/bin/env python3
"""Reapply every signbit recipe and read every captured file and complete Owner archive."""
import argparse,json,lzma,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry,admission
def census(directory,inputs):
    rows={}
    for p in sorted(Path(directory).rglob('*')):
        info=p.lstat();entry.need(not stat.S_ISLNK(info.st_mode),'ordinary complete evidence tree')
        if stat.S_ISDIR(info.st_mode):continue
        entry.need(stat.S_ISREG(info.st_mode) and info.st_nlink==1,'unique complete original evidence file')
        rows[p.relative_to(directory).as_posix()]=dict(**entry.identity(inputs.bind(p)),mode=stat.S_IMODE(info.st_mode))
    return rows
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('admission-config','records','output'):p.add_argument('--'+name,type=Path,required=True)
    args=p.parse_args();records=args.records.resolve(strict=True);out=args.output.absolute()
    entry.need(not out.is_relative_to(records) and not records.is_relative_to(out),'independent new pure output')
    out.mkdir(parents=True,exist_ok=False)
    entry.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'all isolated original pure predicates')
    attempts=[]
    def audit(event,arguments):
        if event in {'subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'}:
            attempts.append(event);raise RuntimeError('no process during independent signbit replay')
        if event=='import' and arguments and (arguments[0]=='torch' or arguments[0].startswith('torch.')):
            attempts.append('torch import');raise RuntimeError('no Torch during independent replay')
    sys.addaudithook(audit)
    profile,driver,native,proof=entry.install(args.admission_config);inputs=driver.Inputs()
    result=dict(schema='heptatorch.signbit97.exact2662.complete-physical-replay.v1',status='FAIL_INCOMPLETE',
        variant=profile.config['variant'],source_sha256=admission.SOURCE,native_sha256=admission.IMAGE,
        native_executed=False,Torch_executed=False,numerical_qualification=False,original_failure_reclassified=False)
    code=1
    try:
        before=census(records,inputs);raw=inputs.bind(records/'report.json');report=json.loads(raw)
        build=profile.build_directory;build_sha=entry.identity(inputs.bind(build/'build.json'))['sha256']
        built=driver.profile(profile.repository,build,build_sha,inputs)
        entry.need(report['schema']==proof['observation_schema'] and report['group']=='signbit'
            and report['cases']==report['expected_cases']==len(driver.CASES)==97
            and report['case_sha256']==driver.CASE_SHA256 and report['source_sha256']==built['source_sha256']
            and report['native_sha256']==built['native_sha256'] and report['actual_build_sha256']==build_sha
            and report['native_executed'] is True and report['Torch_executed'] is True
            and report['compiler_executed'] is False and report['host_expected_values_computed'] is False
            and report['original_reference_modified'] is False and report['all_inputs_unchanged'] is True
            and report['local_observed_oracle'] is False and report['full_installation_provenance_verified'] is True
            and report.get('error') is None,'complete actual original native observation')
        for path,pin in report['inputs'].items():
            b=inputs.bind(path,pin['sha256']);entry.need(len(b)==pin['bytes'] and stat.S_IMODE(Path(path).stat().st_mode)==pin['mode'],'all original bound inputs')
        fixed=driver.evidence.read(profile.repository,Path(report['reference_directory']),Path(report['reference_process_directory']),inputs.bind,False)
        entry.need(fixed['root']==records/'reference' and fixed['execution']==records/'reference-execution'
            and fixed['report_sha256']==report['reference_sha256'] and fixed['custody']==report['reference_custody'],
            'whole actual independent reference and complete original eleven-check custody')
        failures=[r['name'] for r in report['results'] if r['status']!='PASS']
        entry.need(report['failures']==failures and report['status']==('FAIL' if failures else 'PASS'),'retain original failure status')
        qualifier=None;qualifier_rejection=None
        if failures:
            try:driver.qualify(report,profile.repository,build,build_sha,records,inputs,False)
            except ValueError as error:
                entry.need(str(error)=='complete actual native observation identity and scope','unchanged original all-pass rejection')
                qualifier_rejection=dict(type=type(error).__name__,message=str(error))
            else:raise ValueError('original failed report cannot qualify')
        else:
            qualifier=driver.qualify(report,profile.repository,build,build_sha,records,inputs,False)
            entry.need(qualifier['cases']==97 and qualifier['physical_replay'] is True
                and qualifier['native_executed_by_qualifier'] is False and qualifier['Torch_executed_by_qualifier'] is False,
                'complete original all-pass qualifier')
        wire=native.load_wire(profile.repository,inputs.bind);recipes=native.recipes(fixed)
        entry.need(len(report['results'])==len(recipes)==106,'all97 plus packet6transaction2allocation sessions')
        frames=owners=checks=mappings=0;outcomes=[];archive_inventory=[]
        for saved,(name,recipe,parameters) in zip(report['results'],recipes):
            directory=records/name
            entry.need(saved==json.loads(inputs.bind(directory/'observation.json')) and saved['name']==name
                and 'finish' in saved and 'finish_error' not in saved,'whole original child and clean finish')
            session=native.Replay(build/'heptatorch',wire,directory,inputs.bind);observer=native.Observer(session,wire,fixed)
            observed=None;failure=None
            try:observed=recipe(observer,*parameters)
            except BaseException as error:failure=dict(type=type(error).__name__,message=str(error))
            finish=session.finish()
            entry.need(observer.checks==saved['checks'] and finish==saved['finish'],'complete comparisons and actual child finish')
            if saved['status']=='PASS':
                entry.need(failure is None and observed==saved['result'] and 'error' not in saved,'all original successful results equal')
            else:
                entry.need(failure=={k:saved['error'][k] for k in ('type','message')} and 'result' not in saved,'same original failure')
            frames+=finish['frames'];owners+=finish['owner_reads'];checks+=observer.checks;mappings+=finish['mapping_reads']
            outcomes.append(dict(name=name,original_status=saved['status'],checks=saved['checks'],reproduced_error=failure))
            inventory=json.loads(inputs.bind(directory/'owners.json'));names={v['sha256']+'.owner.xz' for v in inventory}
            entry.need(names=={p.name for p in directory.glob('*.owner.xz')},'all and only recorded whole Owner archives')
            for filename in sorted(names):
                packed=inputs.bind(directory/filename);decoder=lzma.LZMADecompressor();data=decoder.decompress(packed,max_length=(64<<20)+1)
                digest=entry.identity(data)['sha256']
                entry.need(decoder.eof and not decoder.unused_data and len(data)<=64<<20 and filename==digest+'.owner.xz'
                    and all(v['length']==len(data) for v in inventory if v['sha256']==digest),'entire Owner bytes and XZ EOF')
                archive_inventory.append(dict(path=(directory/filename).relative_to(records).as_posix(),**entry.identity(data)))
        entry.need((frames,owners,checks,mappings)==tuple(report[k] for k in ('frames','owner_reads','checks','mapping_reads')),
            'complete original frame Owner comparison and mapping census')
        entry.need(before==census(records,inputs),'all captured file bytes and modes remain unchanged')
        inputs.recheck();entry.need(not attempts and 'torch' not in sys.modules,'no native/Torch execution')
        result.update(status='PASS_COMPLETE_PHYSICAL_REPLAY_WITH_ORIGINAL_FAILURES' if failures else 'PASS_COMPLETE_SIGNBIT97_AND_PHYSICAL_REPLAY',
            numerical_qualification=not failures,original_status=report['status'],original_failures=failures,
            original_qualifier=qualifier,original_qualifier_rejection=qualifier_rejection,report_identity=entry.identity(raw),
            cases=97,native_sessions=106,frames=frames,owner_snapshots=owners,assertions=checks,mapping_snapshots=mappings,
            complete_file_inventory=before,complete_files_read=len(before),complete_file_bytes=sum(r['bytes'] for r in before.values()),
            complete_Owner_inventory=archive_inventory,complete_Owner_archives=len(archive_inventory),
            complete_Owner_logical_bytes=sum(v['bytes'] for v in archive_inventory),complete_outcomes=outcomes,
            every_native_frame_has_both_Owner_endpoints=False,unexecuted_controls_inferred=False)
        code=0
    except BaseException as error:result.update(status='FAIL',error=repr(error),traceback=traceback.format_exc())
    finally:
        try:inputs.recheck();entry.need(not attempts and 'torch' not in sys.modules,'pure read only');result['all_inputs_unchanged']=True
        except BaseException as error:result.update(status='FAIL',input_error=repr(error));code=1
        result.update(inputs=inputs.records,process_launch_attempts=attempts)
        with (out/'report.json').open('xb') as f:f.write(entry.encoded(result))
    print(json.dumps({k:result.get(k) for k in ('status','variant','cases','frames','owner_snapshots','assertions','complete_files_read','error')}),flush=True)
    return code
if __name__=='__main__':raise SystemExit(main())
