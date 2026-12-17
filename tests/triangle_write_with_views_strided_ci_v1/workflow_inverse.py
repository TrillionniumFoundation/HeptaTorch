#!/usr/bin/env python3
"""Prove that three added CI stages leave every original workflow byte recoverable."""
import argparse
import hashlib
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SPEC_SHA = '9c24323e7ca05c26edb02b64a7cc1621ac06c8cca8a00668d39c58c336f8fc65'
FILES = ('workflow_inverse.py', 'workflow-edits.json', 'stage.py', 'ci_report.py', 'README.md')


def need(value, message):
    if not value:
        raise ValueError('complete strided216 CI inverse: ' + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), 'ordinary whole source: ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         for key in fields), 'stable whole source: ' + str(path))
    return raw


def serialized(value):
    return (json.dumps(value, indent=2) + '\n').encode()


def step_identity(value):
    return identity((json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n').encode())


def verify(workflow, repository=ROOT):
    workflow, repository = Path(workflow).resolve(strict=True), Path(repository).resolve(strict=True)
    spec_raw = read(HERE / 'workflow-edits.json')
    need(identity(spec_raw)['sha256'] == SPEC_SHA, 'entire exact additive specification')
    spec = json.loads(spec_raw)
    need(spec['schema'] == 'heptatorch.strided216-ci.additive-workflow-inverse.v1', 'exact specification schema')
    raw = read(workflow)
    need(identity(raw) == spec['derived_workflow'], 'entire exact proposed workflow')
    new = json.loads(raw)
    need(serialized(new) == raw and list(new['jobs']) == [spec['job_name']], 'whole canonical single-job workflow')
    before = json.loads(raw)
    stages = before['jobs'][spec['job_name']]['steps']
    inserted = {}
    need(len(stages) == 23 and len(spec['added_steps']) == 3 and len(spec['original_steps']) == 20,
         'exact original and added stage denominators')
    for addition in reversed(spec['added_steps']):
        item = addition['step']
        need(stages.count(item) == 1, 'one whole exact added stage')
        # Keep the exact field order from the hash-pinned workflow. The sorted
        # JSON specification retains all values but sorts nested object keys.
        inserted[item['id']] = stages[stages.index(item)]
        stages.remove(item)
    need(len(stages) == 20, 'all twenty original stages retained')
    for actual, expected in zip(stages, spec['original_steps']):
        need(actual['name'] == expected['name'] and step_identity(actual) == expected['identity'],
             'entire original stage retained: ' + expected['name'])
    for path in reversed(spec['added_trigger_paths']):
        need(before['on']['push']['paths'].count(path) == 1, 'one exact additional trigger path')
        before['on']['push']['paths'].remove(path)
    original = serialized(before)
    need(identity(original) == spec['original_workflow'], 'every byte of the original whole workflow recovered')
    forward = json.loads(original)
    forward['on']['push']['paths'].extend(spec['added_trigger_paths'])
    forward_steps = []
    for item in forward['jobs'][spec['job_name']]['steps']:
        forward_steps.extend(inserted[x['step']['id']] for x in spec['added_steps']
                             if x['before_original_step'] == item['name'])
        forward_steps.append(item)
    forward['jobs'][spec['job_name']]['steps'] = forward_steps
    need(serialized(forward) == raw, 'entire forward reconstruction including exact insertion positions')
    old_binder = repository / spec['original_ci_report']['path']
    binder = read(old_binder)
    need(identity(binder) == {key: spec['original_ci_report'][key] for key in ('bytes', 'sha256')},
         'every original CI binder predicate retained byte for byte')
    inputs = {str(path.resolve()): identity(read(path))
              for path in (workflow, old_binder, *(HERE / name for name in FILES))}
    need(read(workflow) == raw and read(old_binder) == binder and read(HERE / 'workflow-edits.json') == spec_raw,
         'whole original and proposed inputs unchanged during proof')
    return dict(schema='heptatorch.strided216-ci.complete-workflow-inverse.v1',
        status='PASS_COMPLETE_ORIGINAL20_STEP_WORKFLOW_AND_BINDER_INVERSE',
        original_workflow=spec['original_workflow'], derived_workflow=spec['derived_workflow'],
        original_ci_report=identity(binder), complete_original_workflow_inverse=True,
        complete_forward_reconstruction=True, entire_original_steps_retained=20,
        additional_steps=3, additional_trigger_paths=spec['added_trigger_paths'],
        entire_original_ci_binder_unchanged=True, inputs=inputs,
        source_qualification_only=True, native_executed=False, torch_executed=False,
        ci_execution_claimed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workflow', type=Path, required=True)
    parser.add_argument('--repository', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.workflow, args.repository)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps({key: value for key, value in result.items() if key != 'inputs'}, sort_keys=True))


if __name__ == '__main__':
    main()
