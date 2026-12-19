#!/usr/bin/env python3
"""Run the independent public gate with the whole original process supervisor."""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common

SUPERVISOR = Path('/data/heptatorch-root-unified257-inputs-r126-v1/fixtures/process.py')
SUPERVISOR_SHA = '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'


def clean(row):
    return (row.get('started') is True and row.get('exit_code') == 0
            and row.get('stdout_EOF') is True and row.get('stderr_EOF') is True
            and row.get('stderr_bytes') == 0 and not row.get('timed_out')
            and not row.get('forced_cleanup') and not row.get('cleanup_errors')
            and not row.get('running_descendants_after_cleanup') and not row.get('execution_error'))


def main():
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument('--phase', choices=('source', 'execute'), required=True)
    ap.add_argument('--repository', type=Path, required=True)
    ap.add_argument('--source-lock-sha256', required=True)
    ap.add_argument('--production-package', type=Path, required=True)
    ap.add_argument('--cold-root', type=Path, required=True)
    ap.add_argument('--parent', type=Path, required=True)
    ap.add_argument('--native-sha256', required=True)
    ap.add_argument('--native-bytes', type=int, required=True)
    ap.add_argument('--reference-root', type=Path)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    common.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
                and sys.version_info[:3] == (3, 12, 16), 'actual isolated original interpreter')
    common.need(args.reference_root is not None, 'complete admitted archived reference')
    output = args.output.absolute()
    common.need(output.resolve() == output and not output.exists(), 'new original-supervisor output')
    output.mkdir(parents=True)
    inputs = common.Inputs()
    common.source_admission(inputs, args.source_lock_sha256)
    supervisor = common.module(SUPERVISOR, inputs.bind(SUPERVISOR, SUPERVISOR_SHA), 'ordinary192_original_supervisor')
    report = dict(schema='heptatorch.public-tensor-inspection172.original-supervisor.v1', phase=args.phase,
                  status='RUNNING', stages=[], original35_qualification=False,
                  original_family_capture_qualification=False, Torch_executed=False)
    core = [sys.executable, '-I', '-S', '-B']
    base = ['--repository', str(args.repository), '--source-lock-sha256', args.source_lock_sha256]
    for name in ('production_package','cold_root','parent','native_sha256','native_bytes'):
        base += ['--'+name.replace('_','-'),str(getattr(args,name))]

    def stage(name, argv, timeout):
        directory = output/name
        directory.mkdir()
        print(json.dumps(dict(stage=name, state='starting', argv=argv)), flush=True)
        receipt = supervisor.execute(argv, directory, timeout, cwd=args.repository, mirror_stderr=False)
        proof = common.save(directory/'process.json', receipt)
        report['stages'].append(dict(name=name, argv=argv, timeout=timeout, process=proof, receipt=receipt))
        common.need(clean(receipt), 'whole original supervisor stage: '+name)
        print(json.dumps(dict(stage=name, state='completed', exit_code=receipt['exit_code'])), flush=True)

    code = 1
    try:
        if args.phase == 'source':
            stage('source-check', core+[str(HERE/'check_source.py'), '--source-lock-sha256', args.source_lock_sha256,
                                        '--output', str(output/'source-check-result')], 60)
            stage('source-and-reference', core+[str(HERE/'run.py'), '--phase', 'source', *base,
                                                '--reference-root',str(args.reference_root),
                                                '--output', str(output/'source-result')], 900)
            result = json.loads(inputs.bind(output/'source-result/report.json'))
            common.need(result['status'] == 'PASS_SOURCE_AND_COMPLETE_ARCHIVED_REFERENCE_ONLY'
                        and result['native_executed'] is False and result['Torch_executed'] is False,
                        'complete actual source/reference preparation')
            report['reference_root'] = result['reference_root']
            report['status'] = 'PASS_PUBLIC_INSPECTION172_SOURCE_REFERENCE_ONLY'
        else:
            reference = ['--reference-root', str(args.reference_root)]
            stage('native-public-protocol', core+[str(HERE/'run.py'), '--phase', 'native', *base, *reference,
                                                 '--output', str(output/'native')], 1200)
            stage('pure-public-replay', core+[str(HERE/'run.py'), '--phase', 'pure', *base, *reference,
                                              '--native-directory', str(output/'native'),
                                              '--output', str(output/'pure')], 1200)
            native = json.loads(inputs.bind(output/'native/report.json'))
            pure = json.loads(inputs.bind(output/'pure/report.json'))
            common.need(native['status'] == 'PASS_PUBLIC_INSPECTION172_NATIVE'
                        and pure['status'] == 'PASS_PUBLIC_INSPECTION172_PURE'
                        and native['cases'] == pure['cases'] and len(native['cases']) == 172,
                        'whole actual native and independent pure population')
            report.update(status='PASS_PUBLIC_INSPECTION172_NATIVE_AND_PURE', cases=172,
                          abi_cases=native['abi_cases'], leaf_cases=native['leaf_cases'], independent_leaf_snapshots=native['independent_leaf_snapshots'],
                          frames=native['frames'], checks=native['checks'])
        report['inputs_rechecked'] = inputs.recheck()
        code = 0
    except BaseException:
        report.update(status='FAIL_PUBLIC_INSPECTION172_CHAIN', error=traceback.format_exc())
    finally:
        report['inputs'] = inputs.records
        common.save(output/'report.json', report)
        print(json.dumps({k:report[k] for k in ('status','phase','original35_qualification')}, sort_keys=True), flush=True)
    return code


if __name__ == '__main__':
    raise SystemExit(main())
