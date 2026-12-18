#!/usr/bin/env python3
"""Source/selection checks only; no network, subprocess or archive execution."""
import ast
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def need(value, label):
    if not value:
        raise ValueError(label)


def inverse(actual, basis, edits):
    value = actual
    for row in reversed(edits):
        need(value.count(row['new']) == row['count'], 'inverse occurrence: ' + row['label'])
        value = value.replace(row['new'], row['old'])
    need(value == basis, 'whole original source inverse')
    return value


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())


def main():
    names = ('basis-run.py', 'basis-workflow.yml', 'run.py', 'workflow.yml', 'derivation.json')
    before = {name: (ROOT / name).read_bytes() for name in names}
    basis = before['basis-run.py'].decode()
    source = before['run.py'].decode()
    old_workflow = before['basis-workflow.yml'].decode()
    workflow = before['workflow.yml'].decode()
    derivation = json.loads(before['derivation.json'])
    need(pin(before['basis-run.py'])['git_blob'] == 'f0a2528b1106a8e781abdf0f160c533267c4c13c', 'successful original reader')
    need(pin(before['basis-workflow.yml'])['git_blob'] == '4c48ccb41ed893c17fc734cb15be6e5d7e67e9ba', 'successful original workflow')
    inverse(source, basis, derivation['source_edits'])
    inverse(workflow, old_workflow, derivation['workflow_edits'])
    ast.parse(source)
    w = json.loads(workflow)
    need(w['permissions'] == {'actions': 'read', 'contents': 'read'}, 'read-only GitHub token')
    need(w['on']['push']['branches'] == ['evidence/joint50235158158-artifact-diagnostic-v1'], 'independent diagnostic branch')
    need(w['jobs']['read_original']['timeout-minutes'] == 30, 'original workflow budget')
    need(w['concurrency']['cancel-in-progress'] is False, 'never cancel another attempt')
    os.environ['DIAGNOSTIC_OUTPUT'] = '/nonexistent-source-check-only/no-execution'
    scope = {'__name__': 'source_check_only'}
    exec(compile(source, str(ROOT / 'run.py'), 'exec'), scope)
    need(scope['ARTIFACT_ID'] == 17200865572 and scope['ARCHIVE_BYTES'] == 3555682195,
         'fixed existing original artifact')
    positives = ['whole source inverse', 'whole workflow inverse', 'AST and fixed workflow interface']
    required = (
        'report.json', 'original-F64/report.json', 'original-F64-argv.json',
        'original-F64/strict-two-control-reference/runner.stderr',
        'original-F64/strict-two-control-reference/runner.stdout',
        'original-F64/strict-two-control-reference/runner.json',
        'original-F64/strict-two-controls/reference-execution/runner.stderr',
        'original-F64/strict-two-controls/reference/report.json',
        'stages/06-original-F64-under-fixed-V5-ancestor/request.json',
        'complete-full35-inputs/candidate/tests/f64_half_controls/run.py',
    )
    for name in required:
        need(scope['safe_name'](name) == name and scope['selected'](name), 'required diagnostic selection: ' + name)
        positives.append('select original ' + name)
    excluded = (
        'reference-prefix/lib/python3.12/site-packages/torch/lib/libtorch_cpu.so',
        'original-F64-extra/report.json',
        'original-F64/strict-two-controls-other/report.json',
        'prepare-remaining/report.json',
        'stages/01-prepare-remaining/runner.stderr',
    )
    negative = []
    for name in excluded:
        need(scope['selected'](name) is False, 'unrelated member is not selected')
        negative.append({'name': name, 'boundary': 'selection', 'rejected': True})
    for name in ('/absolute', '../escape', 'a/../escape', 'nul\0member'):
        try:
            scope['safe_name'](name)
        except ValueError:
            negative.append({'name': repr(name), 'boundary': 'safe original member', 'rejected': True})
        else:
            raise ValueError('unsafe member accepted')
    mutations = (
        ('download deadline', 'p.wait(timeout=900)', 'p.wait(timeout=901)'),
        ('free-space floor', 'ARCHIVE_BYTES + 20 * 1024 ** 3', 'ARCHIVE_BYTES + 1 * 1024 ** 3'),
        ('whole manifest population', 'need(observed == original,', 'need(True,'),
        ('whole member bytes', 'need(n == member.size,', 'need(n <= member.size,'),
        ('whole ZIP size and SHA', 'and receipt["stdout"]["sha256"] == ARCHIVE_SHA', 'and True'),
        ('archive execution', 'def main():', 'def main():\n    exec("pass")'),
    )
    for label, old, new in mutations:
        need(source.count(old) == 1, 'unique semantic mutation target')
        altered = source.replace(old, new)
        try:
            inverse(altered, basis, derivation['source_edits'])
        except ValueError as e:
            negative.append({'name': label, 'boundary': 'whole source inverse', 'rejected': True, 'error': str(e)})
        else:
            raise ValueError('changed original gate accepted: ' + label)
    for name, raw in before.items():
        need((ROOT / name).read_bytes() == raw, 'all source inputs unchanged at end')
    report = dict(status='PASS_READ_ONLY_DIAGNOSTIC_SOURCE_AND_SELECTION_CONTROLS',
                  source_only=True, original_contents_executed=False, network_calls=0,
                  native_HIA_or_Torch_started=False, numerical_qualification_added=False,
                  files={name: pin(raw) for name, raw in before.items()},
                  source_inverse_edits=len(derivation['source_edits']),
                  workflow_inverse_edits=len(derivation['workflow_edits']),
                  positive_count=len(positives), positives=positives,
                  rejected_count=len(negative), rejected=negative)
    raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    target=ROOT/'source-controls-report.json'
    with target.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    print(json.dumps({k:report[k] for k in ('status','positive_count','rejected_count','native_HIA_or_Torch_started')},sort_keys=True))


if __name__ == '__main__':
    main()
