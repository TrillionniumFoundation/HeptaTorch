#!/usr/bin/env python3
"""Reapply every view1124 predicate to all original native frames and Owner bytes."""
import argparse,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry,admission
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('admission-config','native-directory','output'):parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args();out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
    result=dict(schema='heptatorch.f64-view.unified2629.complete-raw-replay.v2',status='FAIL',
        native_executed=False,Torch_executed=False,numerical_qualified=False)
    try:
        profile,driver,proof=entry.install(args.admission_config);cfg=profile.config
        native=args.native_directory.resolve(strict=True);entry.need(native==Path(cfg['execution_directory'])/'native','exact current original native directory')
        inputs=driver.Inputs();raw=inputs.bind(native/'report.json');report=json.loads(raw)
        build_sha=entry.identity(inputs.bind(profile.build_directory/'build.json'))['sha256']
        physical=driver.qualify(report,profile.repository,profile.build_directory,build_sha,native,inputs)
        after=admission.recheck(profile.paired,profile.source_package)
        entry.need(after==profile.complete,'all complete original build inputs unchanged after whole raw replay')
        inputs.recheck()
        result.update(status='PASS_COMPLETE_F64_VIEW1124_RAW_REPLAY',numerical_qualified=True,
            native_report=entry.identity(raw),physical=physical,whole_gate_inverse=proof,
            complete_build_after=after,complete_files_rechecked=len(inputs.records),inputs=inputs.records)
    except BaseException as error:
        result['error']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
    with (out/'report.json').open('xb') as stream:stream.write(entry.encoded(result))
    print(json.dumps({k:result.get(k) for k in ('status','numerical_qualified','complete_files_rechecked','error')}),flush=True)
    return 0 if result['numerical_qualified'] else 1
if __name__=='__main__':raise SystemExit(main())
