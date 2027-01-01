#!/usr/bin/env python3
"""Read complete original four-stage results and compare the fresh image with the release."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import sys
import time
import traceback
import types

FORMAL_PIN = (13237, 'c14362a93cd9c417db0d8a6da51ac163c3818021e7a17c53de6902262faaedc4')


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('repo', 'prepared', 'ci-root', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    for name in ('head', 'suffix'):
        parser.add_argument('--' + name, required=True)
    args = parser.parse_args()
    path = Path(__file__).with_name('FORMAL_CONTROLS.py')
    raw = path.read_bytes()
    if (len(raw), hashlib.sha256(raw).hexdigest()) != FORMAL_PIN:
        raise ValueError('complete fixed formal helper')
    F = types.ModuleType('_release_formal_result')
    F.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), F.__dict__)
    C = F.C
    args.repo, args.prepared, args.ci_root, args.output = map(C.clean, (args.repo, args.prepared, args.ci_root, args.output))
    C.need(not args.output.exists() and args.output.parent == args.ci_root, 'fresh final result in this CI run')
    args.output.mkdir()
    report = {'schema': 'heptatorch.current88f4.complete-ci-result.v1', 'status': 'FAIL',
              'head': args.head, 'suffix': args.suffix, 'native_or_compiler_executed_by_reader': False,
              'runtime_qualified': False, 'full_pytorch_rewrite_complete': False, 'original_source_job11116': 'UNKNOWN'}
    started, cpu = time.monotonic(), time.process_time()
    failure = None
    try:
        resource.setrlimit(resource.RLIMIT_CPU, (90, 90))
        resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
        signal.alarm(120)
        os.nice(max(0, 19 - os.nice(0)))
        C.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
               'isolated assertion-enabled readback')
        own, own_row = C.committed(args.repo, args.head, F.PREFIX + '/CHECK_CI_RESULT.py')
        C.need(own == Path(__file__).read_bytes(), 'whole committed final reader')
        preparation, code, relation, preparation_row = F.prepared(args.repo, args.head, args.prepared)
        C.need(preparation['suffix'] == args.suffix, 'same actual preparation run and attempt')
        formal = args.prepared / 'formal'
        A, admission_row = C.module('_current_release_admission', formal / 'ADMIT_CURRENT_CI.py', C.pin(code['ADMIT_CURRENT_CI.py']))
        R, ci_row = C.module('_current_release_original_ci', formal / 'CI.py', C.pin(code['CI.py']))
        watched = {}
        original = A.admit_ci(args, R, watched)
        cold = args.ci_root / 'native/result/cold/heptatorch'
        fresh, fresh_row = C.read(cold, F.IMAGE_PIN)
        installed, installed_row = C.read(args.prepared / 'installed/bin/heptatorch', F.IMAGE_PIN)
        C.need(fresh == installed, 'entire newly compiled image equals the released executable')
        for row in [own_row, preparation_row, admission_row, ci_row, fresh_row, installed_row, *watched.values()]:
            C.same(row)
        report.update(status='PASS_CURRENT_RELEASE_FOUR_ORIGINAL_STAGES_AND_FRESH_IMAGE',
                      source_counts=F.COUNTS, source=F.SOURCE_PIN, native=F.IMAGE_PIN,
                      stages={name: {'status': value['status'], 'limits': value['limits'],
                                     'process': value['process']} for name, value in original['outer'].items()},
                      complete_machine_proof=original['proof_summary'],
                      all_original14_limits=original['all_original14_caps'],
                      whole_fresh_image_equal_installed=True, original_watched_files=watched,
                      all_complete_inputs_unchanged=True,
                      preparation=preparation_row, whole_controls=preparation['formal']['controls'])
    except BaseException:
        failure = traceback.format_exc()
        report['error'] = failure
    report.update(CPU_seconds=time.process_time() - cpu, wall_seconds=time.monotonic() - started)
    result_row = C.dump(args.output / 'REPORT.json', report)
    print(json.dumps({'status': report['status'], 'head': args.head, 'report': C.ident(result_row),
                      'full_pytorch_rewrite_complete': False}, sort_keys=True), flush=True)
    signal.alarm(0)
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0


if __name__ == '__main__':
    raise SystemExit(main())
