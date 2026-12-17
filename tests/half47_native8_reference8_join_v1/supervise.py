#!/usr/bin/env python3
"""Original pidfd supervision of the complete zero-process native/reference join."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback
HERE=Path(__file__).resolve().parent
if hashlib.sha256((HERE/'common.py').read_bytes()).hexdigest()!='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471':
    raise AssertionError('whole original common source')
spec=importlib.util.spec_from_file_location('half47_complete_join_supervisor_common',HERE/'common.py')
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    paths=('native-source','native-execution','reference-source','reference-execution','environment')
    hashes=('native-supervisor-sha256','reference-supervisor-sha256','environment-sha256')
    for name in paths:p.add_argument('--'+name,type=Path)
    for name in hashes:p.add_argument('--'+name)
    p.add_argument('--source-manifest-sha256',required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--bootstrap-only',action='store_true')
    a=p.parse_args()
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    report=dict(status='RUNNING',bootstrap_only=a.bootstrap_only,
        native_executed=False,Torch_executed=False,original47_qualified=False,original239_qualified=False)
    try:
        C.need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,
               'actual isolated unoptimized original join supervisor')
        inputs=C.source_manifest(HERE,a.source_manifest_sha256)
        process=C.module(HERE/'basis-process.py','half47_join_exact_original_pidfd',
            dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'))
        command=[sys.executable,'-I','-S','-B',str(HERE/'join.py')]
        if a.bootstrap_only:command+=['--help']
        else:
            for name in paths:
                value=getattr(a,name.replace('-','_'))
                C.need(value is not None,'all real physical input paths supplied')
                command+=['--'+name,str(value.resolve(strict=True))]
            for name in hashes:
                value=getattr(a,name.replace('-','_'))
                C.need(isinstance(value,str) and len(value)==64,'caller-fixed whole input hashes supplied')
                command+=['--'+name,value]
            command+=['--source-manifest-sha256',a.source_manifest_sha256,'--output',str(out/'join')]
        directory=out/'process';directory.mkdir()
        C.save(directory/'request-intent.json',dict(argv=command,cwd=str(HERE)))
        receipt=process.execute(command,directory,120 if a.bootstrap_only else 1800,
                                cwd=HERE,mirror_stderr=False)
        report['process']=receipt
        C.need(C.complete_receipt(receipt,command)
               and json.loads(C.read(directory/'runner.json'))==receipt,
               'actual exact complete child argv, terminal0, no forced cleanup and both EOF')
        for channel in ('stdout','stderr'):
            C.need(C.simple(C.identity(directory/('runner.'+channel)))==
                dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
                'whole complete actual join stdout and stderr')
        if not a.bootstrap_only:
            raw=C.read(out/'join/report.json');child=json.loads(raw)
            C.need(child['status']=='PASS_COMPLETE_ACTUAL_NATIVE8_FIXED_TORCH8_VALUES_METADATA_IDENTITIES_AND_LIFETIMES'
                   and child['native_cases']==child['reference_cases']==8
                   and child['complete_Tensor_endpoint_comparisons']==60
                   and child['audit']==dict(process_attempts=0,Torch_import_attempts=0),
                   'whole child join result and strict finite scope')
            report['complete_child_report']=C.bytes_pin(raw)
        C.unchanged(inputs)
        report.update(status='PASS_REAL_ISOLATED_NATIVE_REFERENCE_JOIN_CLI_BOOTSTRAP' if a.bootstrap_only else
            'PASS_ACTUAL_COMPLETE_NATIVE8_REFERENCE8_ZERO_PROCESS_JOIN',
            complete_source_inputs=inputs,all_complete_inputs_unchanged=True)
    except BaseException as error:
        report.update(status='FAIL_PRESERVED_COMPLETE_NATIVE_REFERENCE_JOIN_SUPERVISOR',
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    C.save(out/'report.json',report)
    print(json.dumps({key:report.get(key) for key in ('status','bootstrap_only','complete_child_report','error')}),flush=True)
    return 0 if report['status'].startswith('PASS_') else 1
if __name__=='__main__':raise SystemExit(main())
