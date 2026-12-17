#!/usr/bin/env python3
"""Retain a portable actual resource execution for local runs and independent CI."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('resource_portable_execution',HERE/'run.py')
execution=importlib.util.module_from_spec(spec);spec.loader.exec_module(execution)


def identity(path):
    raw=Path(path).read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('runtime','build-report','reference','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    execution.admission.arguments(parser);args=parser.parse_args()
    execution.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                   'isolated assertion-enabled portable supervisor')
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    process_path=ROOT/'tests/current_runtime_process.py'
    execution.need(identity(process_path)['sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523',
                   'entire original process and terminal-stream supervisor')
    execution.admission.configure(args)
    initial_build=execution.admission.bind(args.runtime,args.build_report)
    paths=sorted(set(execution.producer_paths())|{Path(__file__).resolve(),process_path})
    sources={str(path):identity(path) for path in paths}
    for path in paths:
        target=out/'supervisor-producers'/path.relative_to(ROOT.parent)
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(path.read_bytes())
    spec=importlib.util.spec_from_file_location('resource_original_process_supervision',process_path)
    process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
    directory=out/'process';directory.mkdir()
    command=[str(value) for value in [sys.executable,'-I','-S','-B',HERE/'run.py',
        '--runtime',args.runtime.resolve(),'--build-report',args.build_report.resolve(),
        '--reference',args.reference.resolve(),'--source-sha256',args.source_sha256,
        '--native-sha256',args.native_sha256,'--output',out/'native']]
    receipt=process.execute(command,directory,1800,cwd=ROOT,mirror_stderr=False)
    after={str(path):identity(path) for path in paths}
    execution.need(after==sources,'every complete actual supervisor and native producer unchanged')
    for channel in ('stdout','stderr'):
        execution.need(identity(directory/('runner.'+channel))==
            dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
            'both complete actual runner streams')
    terminated=receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup'] \
        and not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
    passed=receipt['exit_code']==0 and receipt['stderr_bytes']==0 and terminated
    child_result=out/'native'/('report.json' if passed else 'failure.json')
    if passed:
        native_report=json.loads(child_result.read_bytes())
        execution.need(native_report['build']==initial_build==native_report['post_execution_build'],
                       'same complete admitted image before and after all actual resource children')
    result=dict(schema='heptatorch.strided-autograd.resources.actual-supervisor.v1',
        initial_complete_build=initial_build,
        status='PASS_ACTUAL_NATIVE_RESOURCE_EXECUTION' if passed else 'FAIL_ACTUAL_NATIVE_RESOURCE_EXECUTION',
        sources_before=sources,sources_after=after,process=receipt,
        native_result=identity(child_result) if child_result.is_file() else None,
        complete_original_streams_retained=True,native_executed=True,fresh_Torch_executed=False)
    with (out/'supervisor-report.json').open('x') as stream:
        json.dump(result,stream,sort_keys=True,indent=2);stream.write('\n')
    print(json.dumps(dict(status=result['status'],exit_code=receipt['exit_code'],
        stdout_EOF=receipt['stdout_EOF'],stderr_EOF=receipt['stderr_EOF'],elapsed_seconds=receipt['elapsed_seconds'])))
    if not passed:raise SystemExit(1)


if __name__=='__main__':main()
