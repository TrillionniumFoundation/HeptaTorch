#!/usr/bin/env python3
"""Preserve the complete original preparation checks and bind actual wheel mode."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError('complete wheel-mode preparation source: ' + message)


def check():
    need(not sys.flags.optimize and __debug__, 'all original source predicates enabled')
    records = {}
    fields = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')

    def read(path, expected=None):
        path = Path(path)
        before = path.stat()
        raw = path.read_bytes()
        after = path.stat()
        a = tuple(getattr(before, field) for field in fields)
        z = tuple(getattr(after, field) for field in fields)
        need(a == z and (expected is None or sha(raw) == expected), 'whole fixed physical source')
        row = (a, raw)
        need(str(path) not in records or records[str(path)] == row, 'repeat whole source identity')
        records[str(path)] = row
        return raw

    previous_path = HERE / 'check_repaired_preparation.py'
    previous_raw = read(previous_path, '482fd0b70e9812eec08ae40c90e1c37d01421f34484225282157549e2f33f4e5')
    previous = types.ModuleType('whole_original_FE_preparation_source_check')
    previous.__file__ = str(previous_path)
    exec(compile(previous_raw, str(previous_path), 'exec', dont_inherit=True, optimize=0), previous.__dict__)
    prior = previous.check()
    need(prior['status'] == 'PASS_COMPLETE_PREPARATION_AND_FE_SOURCE_INVERSES_ONLY',
         'entire previous complete preparation and FE source gate executes first')

    original = read(HERE / 'prepare_execution_generator_wheel_fe_v1.py',
                    '753e43738009c61c95d681cfe5ca6cd75268942ee7ee8e811efe2175394dbcb1')
    current = read(HERE / 'prepare_execution_generator_wheel_fe_v2.py',
                   '79fcfc421c58e4e2deb5e9f906a9dbf4c82b37e994d7fb9ffaedd02c2c3cea4f')
    inverse = json.loads(read(HERE / 'preparer-wheel-mode-inverse.json',
                             '33cabafae27a3df1cc7a2c813d582291910316fad6e632242bdd4ae1f9a59560'))
    need(inverse['basis'] == dict(bytes=len(original), sha256=sha(original))
         and inverse['candidate'] == dict(bytes=len(current), sha256=sha(current))
         and len(inverse['edits']) == 1, 'one explicit complete wheel-copy transition')
    edit = inverse['edits'][0]
    before, after = edit['before'].encode(), edit['after'].encode()
    need(edit['count'] == original.count(before) == current.count(after) == 1
         and original.replace(before, after, 1) == current
         and current.replace(after, before, 1) == original,
         'entire failed preparer recovered byte for byte, both directions')

    def definitions(raw):
        text = raw.decode()
        return {node.name: ast.get_source_segment(text, node) for node in ast.parse(text).body
                if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    old, new = definitions(original), definitions(current)
    need(old.keys() == new.keys() and [key for key in old if old[key] != new[key]] == ['prepare'],
         'no original definitions or other preparation code changed')
    compile(current, str(HERE / 'prepare_execution_generator_wheel_fe_v2.py'),
            'exec', dont_inherit=True, optimize=0)

    for path, (metadata, raw) in records.items():
        current_info = Path(path).stat()
        need(tuple(getattr(current_info, field) for field in fields) == metadata
             and Path(path).read_bytes() == raw, 'all complete sources unchanged')
    return dict(status='PASS_COMPLETE_PREPARATION_ACTUAL_WHEEL_MODE_SOURCE_ONLY',
                previous_complete_source_gate=prior, whole_preparer_inverse=inverse,
                physical_source_inputs=len(records), all_complete_source_inputs_unchanged=True,
                source_wheel_mode_assumed=False, source_wheel_modified=False,
                entire_preparer_executed=False, original33_executed=False,
                native_executed=False, Torch_executed=False, original35_qualified=False)


if __name__ == '__main__':
    print(json.dumps(check(), sort_keys=True))
