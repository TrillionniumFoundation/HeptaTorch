#!/usr/bin/env python3
"""Install the current release and derive formal controls in one observed preparation group."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time
import traceback
import types

FORMAL_PIN = (13237, 'c14362a93cd9c417db0d8a6da51ac163c3818021e7a17c53de6902262faaedc4')
INSTALL_PIN = {'bytes': 8036, 'sha256': 'a19734a61c47192f2fe91cc40a1094102728639262d9a366a52f82c27bbba20d'}


def boot():
    path = Path(__file__).with_name('FORMAL_CONTROLS.py')
    raw = path.read_bytes()
    if (len(raw), hashlib.sha256(raw).hexdigest()) != FORMAL_PIN:
        raise ValueError('complete fixed formal derivation')
    module = types.ModuleType('_release_formal')
    module.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('repo', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    for name in ('head', 'suffix', 'unit'):
        parser.add_argument('--' + name, required=True)
    args = parser.parse_args()
    F = boot()
    C = F.C
    C.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
           'isolated assertion-enabled standard-library preparation')
    args.repo, args.output = C.clean(args.repo), C.clean(args.output)
    C.need(not args.output.exists() and args.output != args.repo
           and args.repo not in args.output.parents and args.output not in args.repo.parents,
           'fresh preparation output outside checkout')
    C.need(args.unit == 'heptatorch-af72-source-prepare-' + args.suffix, 'original preparation observer service grammar')
    args.output.mkdir(parents=True)
    report = {'schema': 'heptatorch.current88f4.offline-ci-preparation.v1', 'status': 'FAIL',
              'head': args.head, 'suffix': args.suffix, 'native_executed': False, 'compiler_executed': False,
              'historical_artifact_used': False, 'historical_source_job11116': 'UNKNOWN',
              'full_pytorch_rewrite_complete': False, 'runtime_qualified': False}
    C.dump(args.output / 'START.json', report)
    watched = []
    started = time.monotonic()
    failure = None
    try:
        resource.setrlimit(resource.RLIMIT_CPU, (120, 120))
        resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
        signal.alarm(180)
        report['limits_before'] = C.observed_group(args.unit, 2 << 30, 180, 120, 19)
        own, row = C.committed(args.repo, args.head, F.PREFIX + '/PREPARE_CI.py')
        C.need(own == Path(__file__).read_bytes(), 'whole committed preparation code')
        watched.append(row)
        actual_head = subprocess.check_output(['/usr/bin/git', '-C', str(args.repo), 'rev-parse', 'HEAD'],
                                             timeout=10, env={'PATH': '/usr/bin:/bin', 'LC_ALL': 'C'}).decode().strip()
        C.need(actual_head == args.head, 'same actual checkout commit')
        _, row = C.committed(args.repo, args.head, F.PREFIX + '/FORMAL_CONTROLS.py',
                             {'bytes': FORMAL_PIN[0], 'sha256': FORMAL_PIN[1]})
        watched.append(row)
        _, row = C.committed(args.repo, args.head, F.PREFIX + '/basis/AF72_CI_COMMON.py', F.COMMON_PIN)
        watched.append(row)
        manifest_raw, row = C.committed(args.repo, args.head, F.RELEASE + '/MANIFEST.json', F.MANIFEST_PIN)
        watched.append(row)
        manifest = C.parse(manifest_raw)
        for item in manifest['parts']:
            _, row = C.committed(args.repo, args.head, F.RELEASE + '/' + item['path'], item)
            watched.append(row)
        _, row = C.committed(args.repo, args.head, F.RELEASE + '/INSTALL.py', INSTALL_PIN)
        watched.append(row)
        command = [sys.executable, '-I', '-S', '-B', str(args.repo / F.RELEASE / 'INSTALL.py'),
                   '--output', str(args.output / 'installed')]
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   cwd=args.repo, env={'PATH': '/usr/bin:/bin', 'LC_ALL': 'C'}, start_new_session=True)
        began = time.monotonic()
        timed_out = False
        try:
            stdout, stderr = process.communicate(timeout=100)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate(timeout=5)
        stdout_row = C.put(args.output / 'installer.stdout.original.log', stdout)
        stderr_row = C.put(args.output / 'installer.stderr.original.log', stderr)
        report['installer_process'] = {'argv': command, 'cwd': str(args.repo),
                                       'env': {'PATH': '/usr/bin:/bin', 'LC_ALL': 'C'}, 'pid': process.pid,
                                       'exit_code': process.returncode, 'stdout_EOF': True, 'stderr_EOF': True,
                                       'child_reaped': process.returncode is not None, 'timed_out': timed_out,
                                       'elapsed_seconds': time.monotonic() - began,
                                       'stdout': stdout_row, 'stderr': stderr_row}
        C.dump(args.output / 'INSTALLER_PROCESS.json', report['installer_process'])
        C.need(process.returncode == 0 and not stderr and not timed_out, 'complete successful actual installer')
        installed_report = C.parse(stdout)
        saved, saved_row = C.read(args.output / 'installed/INSTALLATION.json')
        C.need(C.parse(saved) == installed_report, 'whole original installer stdout and saved result agree')
        report['installation'] = saved_row
        report['formal'] = F.materialize(args.repo, args.head, args.output / 'installed', args.output / 'formal')
        for row in watched:
            C.same(row)
        report['limits_after'] = C.observed_group(args.unit, 2 << 30, 180, 120, 19)
        report['aggregate_preparation_CPU_usec'] = C.same_preparation(report['limits_before'], report['limits_after'])
        report['all_complete_inputs_unchanged'] = True
        report['status'] = 'PASS_COMPLETE130_OFFLINE_INSTALL_AND_FORMAL_CONTROLS'
    except BaseException:
        failure = traceback.format_exc()
        report['error'] = failure
    report.update(input_files=watched, wall_seconds=time.monotonic() - started)
    pin = C.dump(args.output / 'REPORT.json', report)
    print(json.dumps({'status': report['status'], 'report': C.ident(pin), 'head': args.head}, sort_keys=True), flush=True)
    signal.alarm(0)
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0


if __name__ == '__main__':
    raise SystemExit(main())
