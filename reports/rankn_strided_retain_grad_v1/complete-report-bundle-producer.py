#!/usr/bin/env python3
"""Preserve complete retained1908 report bytes and independently recover every one."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess

B = Path('/data/heptatorch-26f138-recovery/native_gap')
D = B / 'retained2478-gates-draft-v1'
C = B / 'retained2478-candidate01'
O = B / 'retained1908-baseline2436-v2'
E = B / 'retained1908-reference-v1/actual-reference-v1'
OUT = B / 'retained2478-complete-report-bundle-xz-v1'


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    source = OUT / 'source'
    need(source.is_dir() and not (OUT / 'selection.json').exists(), 'fresh report-bundle execution')
    plan = json.loads((source / 'report-bundle-xz-derivation.json').read_bytes())
    for row in plan['files']:
        original = (source / row['original']).read_bytes()
        derived = (source / row['successor']).read_bytes()
        need(identity(source / row['original'])['sha256'] == row['original_sha256'], 'whole original bundle codec')
        need(identity(source / row['successor'])['sha256'] == row['successor_sha256'], 'whole derived XZ bundle codec')
        text = original.decode()
        for edit in row['edits']:
            need(text.count(edit['before']) == edit['count'], 'whole codec forward edit')
            text = text.replace(edit['before'], edit['after'])
        need(text.encode() == derived, 'complete derived codec bytes')
        for edit in reversed(row['edits']):
            need(text.count(edit['after']) == edit['count'], 'whole codec inverse edit')
            text = text.replace(edit['after'], edit['before'])
        need(text.encode() == original, 'all original codec predicates retained')
        ast.parse(derived)

    reports = {
        'build/paired.json': C / 'paired-v1/report.json',
        'build/native-first.json': C / 'paired-v1/native-first/build.json',
        'build/native-second.json': C / 'paired-v1/native-second/build.json',
        'build/final-recheck.json': D / 'qualification1908-v1/final-build-recheck.json',
        'retained1908/native.json': D / 'native1908-v1/report.json',
        'retained1908/pure.json': D / 'pure1908-v1/report.json',
        'retained1908/negative.json': D / 'negative1908-v1/report.json',
        'retained1908/negative-source-inverse.json': D / 'negative1908-v1/whole-source-inverse.json',
        'retained1908/qualification.json': D / 'qualification1908-v1/qualification.json',
        'retained1908/processes.json': B / 'retained2478-complete1908-processes-v1.json',
        'old2436-baseline/native.json': O / 'native-v1/report.json',
        'old2436-baseline/pure.json': O / 'pure-v1/report.json',
        'controls12/initial-native.json': D / 'controls12-native-v1/report.json',
        'controls12/native.json': D / 'controls12-native-v2/report.json',
        'controls12/pure.json': D / 'controls12-pure-v2/report.json',
        'resources4/native.json': D / 'resources4-native-v1/report.json',
        'resources4/pure.json': D / 'resources4-pure-v2.json',
        'resources4/reader-inverse.json': D / 'resources4-pure-v2-source-inverse.json',
        'controls-resources/qualification.json': D / 'controls-resources-qualification-v1/qualification.json',
        'controls-resources/processes.json': B / 'retained2478-control-resource-processes-v1.json',
    }
    # This entire actual-reference root is already frozen. Every JSON document is
    # included; the separately retained cases gzip and raw binaries are not renamed
    # or represented as if this report bundle were the whole raw evidence archive.
    for path in sorted(E.rglob('*.json')):
        name = 'actual-reference/' + path.relative_to(E).as_posix()
        need(name not in reports, 'unique reference document name')
        reports[name] = path
    for path in reports.values():
        need(path.is_file() and not path.is_symlink(), 'complete existing immutable report source')
    qualification = json.loads(reports['retained1908/qualification.json'].read_bytes())
    need(qualification['status'] == 'PASS_COMPLETE_RETAINED1908_ACTUAL_NATIVE_PURE_AND_NEGATIVE',
         'complete final retained1908 qualification exists')
    need(qualification['counts']['full_agreements'] == 1908 and
         qualification['old2436_failure_baseline']['counts']['actual_mismatches'] == 103890,
         'new full success and unchanged old failure are both preserved')
    scope = ('Complete original bytes of the explicitly enumerated retained1908 native, pure, '
             'two-private-copy negative, old2436 baseline, lifecycle12, resources4, actual '
             'reference custody, and exact2478 build reports. Raw Owner streams, cases gzip, '
             'and inherited4984 evidence remain independent frozen evidence roots.')
    selection = dict(schema='heptatorch.retained2478.complete-report-selection.v1', scope=scope,
                     reports={name: str(path) for name, path in reports.items()})
    (OUT / 'selection.json').write_text(json.dumps(selection, sort_keys=True, indent=2) + '\n')
    commands = [
        ['/usr/bin/python3', '-I', '-S', '-B', str(source / 'report_bundle_xz.py'),
         '--selection', str(OUT / 'selection.json'), '--output', str(OUT / 'bundle.json')],
        ['/usr/bin/python3', '-I', '-S', '-B', str(source / 'report_bundle_read_xz.py'),
         '--bundle', str(OUT / 'bundle.json'), '--output', str(OUT / 'readback.json'),
         '--check-originals', '--extract', str(OUT / 'independent-recovery')],
    ]
    calls = []
    for index, command in enumerate(commands):
        process = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        for name, raw in [('stdout', process.stdout), ('stderr', process.stderr)]:
            (OUT / ('process-%d.%s' % (index, name))).write_bytes(raw)
        calls.append(dict(command=command, exit_code=process.returncode, both_EOF=True,
                          stdout=identity(OUT / ('process-%d.stdout' % index)),
                          stderr=identity(OUT / ('process-%d.stderr' % index))))
        (OUT / 'processes.json').write_text(json.dumps(calls, sort_keys=True, indent=2) + '\n')
        need(process.returncode == 0 and process.stderr == b'', 'actual whole codec process completed')
        print(process.stdout.decode(), end='', flush=True)
    result = json.loads((OUT / 'readback.json').read_bytes())
    need(result['status'] == 'PASS_ALL_ORIGINAL_REPORT_BYTES_INDEPENDENTLY_RECOVERED' and
         result['report_count'] == len(reports) and result['current_originals_compared'] is True,
         'all and only selected report bytes independently recovered and compared')
    report = dict(schema='heptatorch.retained2478.complete-report-bundle-qualification.v1',
                  status='PASS_COMPLETE_RETAINED1908_REPORT_BUNDLE_AND_INDEPENDENT_READBACK',
                  scope=scope, report_count=len(reports),
                  total_original_report_bytes=result['total_original_report_bytes'],
                  bundle=dict(path=str(OUT / 'bundle.json'), **identity(OUT / 'bundle.json')),
                  readback=dict(path=str(OUT / 'readback.json'), **identity(OUT / 'readback.json')),
                  source_inverse=dict(path=str(source / 'report-bundle-xz-derivation.json'),
                                      **identity(source / 'report-bundle-xz-derivation.json')),
                  original_reports_modified=False, all_selected_original_bytes_recovered=True,
                  native_or_Torch_execution=False, whole_raw_archive_claimed=False,
                  processes=calls)
    (OUT / 'qualification.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
