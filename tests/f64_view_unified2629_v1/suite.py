#!/usr/bin/env python3
"""Run the whole frozen native population followed by complete pure replay."""
import argparse,hashlib,importlib.util,json,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry,admission
def save(path,value):
    with Path(path).open('xb') as stream:stream.write(entry.encoded(value))
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--admission-config',type=Path,required=True);args=parser.parse_args()
    config_path=args.admission_config.resolve(strict=True);cfg=json.loads(entry.stable(config_path));repo=Path(cfg['repository'])
    out=Path(cfg['execution_directory']);out.mkdir(parents=True,exist_ok=False)
    result=dict(schema='heptatorch.f64-view.unified2629.complete-suite.v1',status='FAIL',cases=1124,sessions=1175,
        original_controls_reclassified=False,prior_image_qualification_transferred=False,processes=[])
    def child(name,argv,timeout):
        folder=out/'processes'/name;folder.mkdir(parents=True);argv=list(map(str,argv))
        save(folder/'request.json',dict(argv=argv,cwd=str(repo),timeout_seconds=timeout))
        receipt=supervisor.execute(argv,folder,timeout,cwd=repo);save(folder/'process.json',receipt)
        result['processes'].append(dict(name=name,process=receipt))
        entry.need(receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
            and receipt['stderr_bytes']==0 and not receipt['forced_cleanup'] and not receipt.get('timed_out')
            and not receipt.get('error') and not receipt.get('execution_error') and not receipt['cleanup_errors']
            and not receipt['terminated_process_groups'] and not receipt['running_descendants_after_cleanup'],'whole original '+name+' process completed cleanly')
        print(json.dumps(dict(stage=name,exit_code=receipt['exit_code'],stdout_bytes=receipt['stdout_bytes'])),flush=True)
    try:
        p=repo/'tests/current_runtime_process.py';raw=entry.stable(p,'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
        spec=importlib.util.spec_from_file_location('view2629_frozen_supervisor',p);supervisor=importlib.util.module_from_spec(spec);spec.loader.exec_module(supervisor)
        build=Path(cfg['build_directory']);build_sha=entry.identity(entry.stable(build/'build.json'))['sha256']
        child('native',[sys.executable,'-I','-S','-B',HERE/'entry.py','--admission-config',config_path,
            '--build-directory',build,'--expected-build-sha256',build_sha,'--torch-python',Path(cfg['private_prefix'])/'bin/python3.12',
            '--output',out/'native'],7200)
        native=json.loads(entry.stable(out/'native/report.json'))
        entry.need(native['status']=='PASS_NATIVE_F64_VIEW' and native['cases']==1124 and native['native_sessions']==1175
            and len(native['results'])==1175 and native['failures']==[],'whole exact native1124/1175 population')
        child('pure',[sys.executable,'-I','-S','-B',HERE/'read.py','--admission-config',config_path,
            '--native-directory',out/'native','--output',out/'pure'],7200)
        pure=json.loads(entry.stable(out/'pure/report.json'))
        entry.need(pure['status']=='PASS_COMPLETE_F64_VIEW1124_RAW_REPLAY' and pure['numerical_qualified'],'whole complete native raw replay')
        profile=admission.Profile(config_path);after=admission.recheck(profile.paired,profile.source_package)
        entry.need(after==profile.complete,'complete paired build unchanged after suite');save(out/'complete-build-after.json',after)
        result.update(status='PASS_COMPLETE_UNIFIED2629_F64_VIEW1124',native=entry.identity(entry.stable(out/'native/report.json')),
            pure=entry.identity(entry.stable(out/'pure/report.json')),source_sha256=admission.SOURCE,native_sha256=admission.IMAGE,
            frames=native['frames'],owner_reads=native['owner_reads'],checks=native['checks'],all_inputs_unchanged=True)
    except BaseException as error:
        result['error']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
    save(out/'report.json',result)
    print(json.dumps({k:v for k,v in result.items() if k!='processes'}),flush=True)
    return 0 if result['status']=='PASS_COMPLETE_UNIFIED2629_F64_VIEW1124' else 1
if __name__=='__main__':raise SystemExit(main())
