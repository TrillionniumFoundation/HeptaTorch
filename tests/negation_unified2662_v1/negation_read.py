"""Independently replay every original negation frame and complete Owner archive."""
import argparse,json,lzma,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import negation_entry as entry
from negation_source import need,identity,encoded
def census(root,inputs):
    result={}
    for path in sorted(root.rglob('*')):
        st=path.lstat();need(not stat.S_ISLNK(st.st_mode),'ordinary original evidence tree')
        if stat.S_ISDIR(st.st_mode):continue
        need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,'complete uniquely owned original evidence file')
        result[path.relative_to(root).as_posix()]=dict(**identity(inputs.bind(path)),mode=stat.S_IMODE(st.st_mode))
    return result
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('admission-config','records','output'):parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args();records=args.records.resolve(strict=True);out=args.output.absolute()
    need(not out.is_relative_to(records) and not records.is_relative_to(out),'separate fresh independent replay output')
    out.mkdir(parents=True,exist_ok=False);attempts=[]
    def audit(event,arguments):
        if event in {'subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'}:
            attempts.append(event);raise RuntimeError('no process during full pure negation replay')
        if event=='import' and arguments and (arguments[0]=='torch' or arguments[0].startswith('torch.')):
            attempts.append('Torch import');raise RuntimeError('no Torch during complete raw replay')
    sys.addaudithook(audit)
    result=dict(schema='heptatorch.negation-unified2662.complete-physical-replay.v1',status='FAIL',
        native_executed=False,Torch_executed=False,numerical_qualification=False,full_pytorch_rewrite_complete=False)
    inputs=None;code=1
    try:
        cfg,profile,driver,controls,rectification,parent,admission_inputs=entry.install(args.admission_config)
        inputs=driver.Inputs();before=census(records,inputs);raw=inputs.bind(records/'report.json');report=json.loads(raw)
        build=profile.build_directory;build_sha=identity(inputs.bind(build/'build.json'))['sha256']
        need(report['cases']==cfg['cases']==len(report['results']) and report['status']=='PASS' and not report['failures']
             and report.get('error') is None and report['all_inputs_unchanged'],'whole actual original negation population passed')
        qualification=driver.qualify(report,profile.repository,build,build_sha,records,inputs)
        need(qualification==json.loads(inputs.bind(records/'physical-qualification.json'))
             and qualification['cases']==cfg['cases'] and qualification['native_sessions']==cfg['cases']
             and qualification['actual_allocation_refusals']==qualification['identical_request_recoveries']==2
             and qualification['protocol_controls']==46 and qualification['physical_replay'] is True
             and qualification['native_executed_by_qualifier'] is False and qualification['Torch_executed_by_qualifier'] is False,
             'entire original numerical/Owner/request/EOF/resource qualifier reapplied')
        successor=controls.qualify(report,rectification)
        need(successor==json.loads(inputs.bind(records/'explicit-successor-qualification.json')),
             'every actual unary and native-only leaf control preserved and independently checked')
        archives=[]
        for saved in report['results']:
            folder=records/saved['name'];inventory=json.loads(inputs.bind(folder/'owners.json'))
            names={row['sha256']+'.owner.xz' for row in inventory}
            need(names=={p.name for p in folder.glob('*.owner.xz')},'entire per-case whole Owner archive census')
            for name in sorted(names):
                packed=inputs.bind(folder/name);decoder=lzma.LZMADecompressor();body=decoder.decompress(packed,max_length=(64<<20)+1)
                digest=identity(body)['sha256']
                need(decoder.eof and not decoder.unused_data and len(body)<=64<<20 and name==digest+'.owner.xz'
                    and all(row['length']==len(body) for row in inventory if row['sha256']==digest),
                    'every complete original Owner byte, extent, SHA and single XZ EOF')
                archives.append(dict(path=(folder/name).relative_to(records).as_posix(),**identity(body)))
        need(before==census(records,inputs),'all complete original files and modes unchanged after replay')
        inputs.recheck();admission_inputs.recheck();need(not attempts and 'torch' not in sys.modules,'no tensor execution in pure reader')
        result.update(status='PASS_COMPLETE_NEGATION_UNIFIED2662_PHYSICAL_REPLAY',family=cfg['family'],cases=cfg['cases'],
            numerical_qualification=True,original_report=identity(raw),original_qualifier=qualification,
            explicit_successor_qualifier=successor,complete_file_inventory=before,complete_files=len(before),
            complete_original_bytes=sum(row['bytes'] for row in before.values()),complete_Owner_archives=archives,
            complete_Owner_archive_count=len(archives),complete_Owner_logical_bytes=sum(row['bytes'] for row in archives),
            source_sha256=report['source_sha256'],native_sha256=report['native_sha256'],
            complete_source_admission_inputs=admission_inputs.records,all_inputs_unchanged=True)
        code=0
    except BaseException as error:result.update(error=repr(error),traceback=traceback.format_exc())
    finally:
        if inputs is not None:
            try:inputs.recheck()
            except BaseException as error:result.update(status='FAIL',input_error=repr(error));code=1
            result['inputs']=inputs.records
        result['process_launch_attempts']=attempts
        with (out/'report.json').open('xb') as stream:stream.write(encoded(result))
    print(json.dumps({k:result.get(k) for k in ('status','family','cases','complete_files','complete_Owner_archive_count','error')}),flush=True)
    return code
if __name__=='__main__':raise SystemExit(main())
