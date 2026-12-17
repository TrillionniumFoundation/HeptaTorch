#!/usr/bin/env python3
"""Supervise one real isolated bootstrap or complete connector restoration process."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback
HERE=Path(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('fixed-producer','repository','transport-config','environment-output','output'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--transport-sha256',required=True)
    p.add_argument('--source-manifest-sha256',required=True)
    p.add_argument('--bootstrap-only',action='store_true')
    a=p.parse_args()
    fixed=a.fixed_producer.resolve(strict=True)
    path=fixed/'common.py'
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'
    spec=importlib.util.spec_from_file_location('connector_supervisor_common',path)
    common=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(common)
    need=common.need
    out=a.output.absolute()
    out.mkdir(parents=True,exist_ok=False)
    report=dict(status='RUNNING',bootstrap_only=a.bootstrap_only,Torch_executed=False,native_executed=False)
    try:
        need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
             'real original supervisor isolation')
        inputs=common.source_manifest(HERE,a.source_manifest_sha256)
        inputs.update(common.source_manifest(fixed,'39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'))
        inputs[str(a.transport_config.resolve(strict=True))]=common.identity(a.transport_config)
        need(inputs[str(a.transport_config.resolve(strict=True))]['sha256']==a.transport_sha256,'whole transport config')
        original=common.module(fixed/'basis-process.py','connector_original_complete_pidfd',
            dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'))
        command=[sys.executable,'-I','-S','-B',str(HERE/'execute.py')]
        if a.bootstrap_only:
            command+=['--help']
        else:
            command+=['--fixed-producer',str(fixed),'--repository',str(a.repository.resolve(strict=True)),
                      '--transport-config',str(a.transport_config.resolve(strict=True)),
                      '--transport-sha256',a.transport_sha256,'--source-manifest-sha256',a.source_manifest_sha256,
                      '--output',str(a.environment_output.absolute())]
        directory=out/'process'
        directory.mkdir()
        common.save(directory/'request-intent.json',dict(argv=command,cwd=str(HERE)))
        receipt=original.execute(command,directory,120 if a.bootstrap_only else 3600,cwd=HERE,mirror_stderr=False)
        report['actual_process']=receipt
        need(common.complete_receipt(receipt,command)
             and json.loads(common.read(directory/'runner.json'))==receipt,'complete original pidfd child terminal')
        for channel in ('stdout','stderr'):
            need(common.simple(common.identity(directory/('runner.'+channel)))==
                 dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
                 'both complete actual output streams')
        if not a.bootstrap_only:
            child=common.read(a.environment_output/'connector-execution-report.json')
            found=json.loads(child)
            need(found['status']=='PASS_COMPLETE17467_12567_CONNECTOR_RESTORATION_AND_INITIAL_PURE_CUSTODY'
                 and found['actual_process']['argv']==command
                 and found['actual_process']['pid']==receipt['pid'],'one same actual restored process and whole custody report')
            report['complete_child_report']=common.bytes_pin(child)
            report['environment']=found['environment']
        common.unchanged(inputs)
        report.update(status='PASS_ACTUAL_ISOLATED_RESTORE_CLI_BOOTSTRAP' if a.bootstrap_only else
            'PASS_ACTUAL_COMPLETE_CONNECTOR_RESTORE_PROCESS_AND17467_12567_CUSTODY',
            original_complete_inputs=inputs,all_inputs_unchanged=True,actual_new_GitHub_CI_execution_claimed=False)
    except BaseException as error:
        report.update(status='FAIL_ACTUAL_CONNECTOR_RESTORE_SUPERVISOR',
            error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    common.save(out/'report.json',report)
    print(json.dumps({k:report.get(k) for k in ('status','bootstrap_only','environment','error')}),flush=True)
    return 0 if report['status'].startswith('PASS_') else 1
if __name__=='__main__':
    raise SystemExit(main())
