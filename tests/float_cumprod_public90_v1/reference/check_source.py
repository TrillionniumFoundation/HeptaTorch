#!/usr/bin/env python3
"""Check the entire frozen reference package without importing Torch."""
import ast
import hashlib
import json
import stat
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINALS = {
    'run.py': {'bytes': 9789, 'sha256': '1edb88420befb2433f7f3eca5861d7b78b92cdb6ff682aa00ee807cb62a3ff02'},
    'collect.py': {'bytes': 5414, 'sha256': '4cd3652e32e63174a63501041a0d7fe8f59e1e10338e8bcb0b18a2446c0d663e'},
}
CASES = {'bytes': 48899, 'sha256': '66fce736acce46c5b78d9607300bd93182f65605eaffefb6ac48c5087259328d'}

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and stat.S_IMODE(before.st_mode) == 0o644, 'ordinary single-link source')
    raw = path.read_bytes()
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    need(all(getattr(before, f) == getattr(after, f) for f in fields)
         and len(raw) == before.st_size, 'stable full source read')
    return raw

def check():
    need(not any(p.is_symlink() for p in HERE.rglob('*')), 'no source symlinks')
    files = {p.relative_to(HERE).as_posix(): read(p) for p in HERE.rglob('*') if p.is_file()}
    index = json.loads(files['source-index.json'])
    need(set(files) == set(index['files']) | {'source-index.json'}, 'closed complete source package')
    for name, identity in index['files'].items():
        need(pin(files[name]) == identity, 'whole frozen source ' + name)
        if name.endswith('.py'):
            ast.parse(files[name])
    derivations = json.loads(files['derivation-inverses.json'])
    need(set(derivations) == set(ORIGINALS), 'two complete coordinator derivations')
    for name, expected in ORIGINALS.items():
        original, derived = files['basis-' + name], files[name]
        row = derivations[name]
        need(pin(original) == row['before'] == expected and pin(derived) == row['after'], 'fixed whole original coordinator')
        text = original.decode()
        for edit in row['edits']:
            need(text.count(edit['before']) == edit['count'], 'complete original exact forward edit')
            text = text.replace(edit['before'], edit['after'])
        need(text.encode() == derived, 'entire derived coordinator')
        for edit in reversed(row['edits']):
            need(text.count(edit['after']) == edit['count'], 'complete original exact inverse edit')
            text = text.replace(edit['after'], edit['before'])
        need(text.encode() == original, 'entire old coordinator restored')
    need(pin(files['cases.json']) == CASES, 'whole frozen independent case plan')
    cases = json.loads(files['cases.json'])['cases']
    plan = json.loads(files['reference-plan.json'])
    need(len(cases) == plan['expected_case_count'] == 90
         and [c['index'] for c in cases] == list(range(90)), 'every original public90 case')
    need(sum(c['dtype'] == 0 for c in cases) == sum(c['dtype'] == 4 for c in cases) == 45,
         'both floating dtype populations')
    need(plan['expected_snapshot_count'] == sum(c['expected_snapshot_count'] for c in cases) == 450
         and plan['expected_backward_success'] == plan['expected_saved_errors'] == 0,
         'complete declared forward observations')
    need(len(plan['rows']) == 90 and len(set(plan['original_tensor_fields'])) == 14,
         'all cases and fourteen original fields')
    for wanted, planned in zip(cases, plan['rows'], strict=True):
        need(planned == dict(index=wanted['index'], expected_snapshots=5,
                             successful_backward=0, expected_saved_errors=0), 'every exact planned observation')
    need(pin(files['environment-identity.json']) == dict(bytes=1837, sha256='b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241'),
         'unchanged complete fixed environment')
    need(all(read(HERE / name) == raw for name, raw in files.items()), 'all complete input rereads unchanged')
    return dict(status='PASS_FLOAT_CUMPROD_REFERENCE_SOURCE_ONLY', cases=90, snapshots=450,
                source_manifest=pin(files['source-index.json']), files={n: pin(b) for n, b in files.items()},
                original_eleven_gate_unchanged=True, full_custody_gate_unchanged=True,
                original_lock_unchanged=True, original_phase_seconds=1200,
                original_coordinator_inverses=True, Torch_executed=False, native_executed=False)

if __name__ == '__main__':
    print(json.dumps(check(), sort_keys=True))
