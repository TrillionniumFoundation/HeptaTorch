#!/usr/bin/env python3
"""Verify every derived control, then exec the original stage under the same service PID."""
import argparse
import hashlib
import os
from pathlib import Path
import sys
import types

FORMAL_PIN = (13237, 'c14362a93cd9c417db0d8a6da51ac163c3818021e7a17c53de6902262faaedc4')


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('stage', choices=('source', 'toolchain', 'native', 'machine'))
    for name in ('repo', 'prepared', 'ci-root'):
        parser.add_argument('--' + name, type=Path, required=True)
    for name in ('head', 'suffix', 'unit'):
        parser.add_argument('--' + name, required=True)
    args = parser.parse_args()
    path = Path(__file__).with_name('FORMAL_CONTROLS.py')
    raw = path.read_bytes()
    if (len(raw), hashlib.sha256(raw).hexdigest()) != FORMAL_PIN:
        raise ValueError('complete fixed formal helper')
    F = types.ModuleType('_release_formal_launcher')
    F.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), F.__dict__)
    C = F.C
    args.repo, args.prepared, args.ci_root = map(C.clean, (args.repo, args.prepared, args.ci_root))
    C.need(args.unit == 'heptatorch-current110-' + args.stage + '-' + args.suffix, 'original exact service identity')
    own, _ = C.committed(args.repo, args.head, F.PREFIX + '/LAUNCH_CI.py')
    C.need(own == Path(__file__).read_bytes(), 'whole committed launcher')
    report, code, relation, row = F.prepared(args.repo, args.head, args.prepared)
    C.need(report['suffix'] == args.suffix, 'same actual run and attempt preparation')
    formal = args.prepared / 'formal'
    command = [sys.executable, '-I', '-S', '-B', str(formal / 'CI.py'), args.stage,
               '--unit', args.unit, '--repo', str(args.repo), '--head', args.head,
               '--output', str(args.ci_root / args.stage)]
    if args.stage == 'native':
        fixed = report['formal']['controls']['SUPERVISED65.py']
        command += ['--toolchain', str(args.ci_root / 'toolchain/build'), '--supervisor', str(formal / 'SUPERVISED65.py'),
                    '--supervisor-bytes', str(fixed['bytes']), '--supervisor-sha256', fixed['sha256']]
    elif args.stage == 'machine':
        command += ['--native-report', str(args.ci_root / 'native/result/REPORT.json')]
    C.same(row)
    C.dump(args.prepared / 'launches' / (args.stage + '.json'),
           {'argv': command, 'same_service_PID': os.getpid(), 'preparation': row,
            'whole_controls': report['formal']['controls'], 'complete_new_derivation': relation,
            'exec_replaces_launcher': True, 'qualification_inherited': False})
    os.execv(sys.executable, command)


if __name__ == '__main__':
    main()
