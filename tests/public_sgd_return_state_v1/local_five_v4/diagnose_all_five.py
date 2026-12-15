#!/usr/bin/env python3
"""Run all original five schedules through the new public-state consumer.

This is a local diagnostic over one existing pinned image, not a new cold build
or a substitute for same-run formal admission. It imports no Torch. The exact
original official observations supply the inputs and metadata expectations;
the unchanged original numerical Torch predicate remains a separate stage.
"""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import traceback


IMAGE = '061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14'
REFERENCE = '27aef9bc42178addbe119b38e7a94d987f926c1f7061b714c1265b52c3a4ddce'
CHANGED = {
    'state_binding.py': 'bf3dd06b92950f10c7bdc4045489c6edc814b2f72e84b09e77cb46ae88df8e10',
    'state_lifecycle.py': 'd0d1305ce4d6864833f3ce841792ebeeb2c2aa7cad2d6f4d08ad26b7eb819ff4',
    'schedule_native.py': '53bd1df070149fa1258d1525b11a25252ad078515a852df425fba8b5ad3c7498',
}


def identity(path):
    path = Path(path)
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda s: [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size,
                        s.st_mtime_ns, s.st_ctime_ns]
    assert fields(before) == fields(after) and len(raw) == after.st_size
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),
                metadata=fields(after))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('package', 'binary', 'reference', 'output'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    package = args.package.resolve(strict=True)
    binary = args.binary.resolve(strict=True)
    reference = args.reference.resolve(strict=True)
    image = identity(binary)
    original = identity(reference)
    assert image['bytes'] == 7864320 and image['sha256'] == IMAGE
    assert original['bytes'] == 3401363 and original['sha256'] == REFERENCE
    for name, expected in CHANGED.items():
        assert identity(package/name)['sha256'] == expected
    output = args.output.absolute()
    assert output.parent.resolve(strict=True) == output.parent
    assert not output.exists() and not output.is_symlink()
    assert not output.is_relative_to(package)
    frozen = {}
    for path in sorted(package.rglob('*')):
        item = path.lstat()
        assert stat.S_ISDIR(item.st_mode) or stat.S_ISREG(item.st_mode)
        if stat.S_ISREG(item.st_mode):
            frozen[str(path)] = identity(path)
    frozen[str(Path(__file__).resolve())] = identity(Path(__file__).resolve())
    frozen[str(binary)] = image
    frozen[str(reference)] = original
    output.mkdir()
    sys.path.insert(0, str(package))
    from common import plan, write
    from captured import framework
    from schedule_native import run
    specification = plan()['independent_groups']['original_schedule5']['schedules']
    observed = json.loads(reference.read_bytes())
    assert observed['status'] == 'OBSERVED' and observed['cases'] == 5 and observed['steps'] == 288
    assert [len(row['steps']) for row in observed['rows']] == [64, 64, 64, 64, 32]
    context = framework()
    report = dict(schema='heptatorch.public-state-migration.local-five-diagnostic.v1',
                  status='RUNNING', actual_original_argv=list(sys.orig_argv),
                  actual_native=image, actual_original_reference=original,
                  qualification=False, new_cold_executed=False, Torch_executed=False,
                  original_explicit_state_283_gap='OPEN_UNCHANGED', Version_exceptions_allowed=0,
                  official_numeric_comparison='PENDING_ORIGINAL_TORCH_ISCLOSE',
                  official_alias_saved_observations=None,
                  frozen_inputs=frozen, cases=[])
    try:
        for index, (recipe, expected) in enumerate(zip(specification, observed['rows']), 1):
            case_path = output/('case-'+str(index))
            actual, record = run(context, binary, case_path, index, recipe, expected)
            assert actual['status'] == 'PASS_PUBLIC_STATE_MIGRATION_STRUCTURE_VERSION_PENDING_OFFICIAL_NUMERIC'
            assert len(actual['steps']) == recipe['steps'] and record.session.poll() == 0
            assert actual['reclamation']['complete_eight_tables_reclaimed'] is True
            item = dict(index=index, case=recipe['case'], steps=recipe['steps'],
                        report=identity(case_path/'case-report.json'),
                        frames=actual['frames'], full_Owner_captures=actual['full_owner_captures'],
                        rollback_bytes=actual['rollback_bytes'],
                        actual_exit_code=record.session.poll(),
                        final_eight_tables_reclaimed=True)
            report['cases'].append(item)
            print(json.dumps(dict(case_complete=item), sort_keys=True), flush=True)
        assert [case['steps'] for case in report['cases']] == [64, 64, 64, 64, 32]
        report['counts'] = dict(cases=5, steps=288,
            frames=sum(case['frames'] for case in report['cases']),
            full_Owner_captures=sum(case['full_Owner_captures'] for case in report['cases']),
            rollback_bytes=sum(case['rollback_bytes'] for case in report['cases']))
        report['status'] = 'PASS_LOCAL_NATIVE_FIVE_ALL288_STRUCTURE_VERSION_LIFETIME_ONLY'
    except BaseException as error:
        report.update(status='FAIL', error=dict(type=type(error).__name__, message=str(error),
                                               traceback=traceback.format_exc()))
        traceback.print_exc(file=sys.stderr)
    finally:
        changed = []
        for path, expected in frozen.items():
            try:
                if identity(path) != expected:
                    changed.append(dict(path=path, error='complete identity changed'))
            except BaseException as error:
                changed.append(dict(path=path, error=repr(error)))
        report['changed_inputs'] = changed
        if changed:
            report['status'] = 'FAIL'
        result = write(output/'report.json', report)
        print(json.dumps(dict(status=report['status'], counts=report.get('counts'),
                              report=result, qualification=False)), flush=True)
    return 0 if report['status'] == 'PASS_LOCAL_NATIVE_FIVE_ALL288_STRUCTURE_VERSION_LIFETIME_ONLY' else 1


if __name__ == '__main__':
    raise SystemExit(main())
