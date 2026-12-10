#!/usr/bin/env python3
"""Whole-file inverse of the declared qualification framework derivation."""
import hashlib
import json
from pathlib import Path
import stat


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise AssertionError(message)


def restore(raw, row):
    need(sha(raw) == row['derived_sha256'], 'whole derived framework source')
    for edit in reversed(row['edits']):
        offset = edit['after_byte_offset']
        before, after = edit['before'].encode(), edit['after'].encode()
        need(raw[offset:offset + len(after)] == after, 'exact complete inverse segment')
        raw = raw[:offset] + before + raw[offset + len(after):]
    need(sha(raw) == row['original_sha256'] and len(raw) == row['original_bytes'],
         'whole original framework recovered')
    return raw


def verify(here, root, negative_controls=False):
    proof = json.loads((here / 'framework-derivation.json').read_bytes())
    need(proof['schema'] == 'heptatorch.nan-to-num-qualification.framework-inverse.v1'
         and proof['native_qualification_transferred'] is False,
         'one explicit source derivation without prior numeric PASS transfer')
    watched, refusals = {}, []
    for name, row in proof['files'].items():
        need(Path(name).name == name and Path(row['original_path']).parts[:2] == ('tools', 'current_runtime')
             and '..' not in Path(row['original_path']).parts, 'canonical source roles')
        original_path, derived_path = root / row['original_path'], here / name
        for path in (original_path, derived_path):
            info = path.lstat()
            need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and path.resolve() == path,
                 'complete regular single-link source')
        original, derived = original_path.read_bytes(), derived_path.read_bytes()
        need(sha(original) == row['original_sha256'] and restore(derived, row) == original,
             'every original framework byte independently read and recovered')
        watched[original_path] = original
        if negative_controls:
            for role, modified in (('append', derived + b'\n# altered\n'),
                                   ('truncate', derived[:-1]),
                                   ('change-first-byte', bytes([derived[0] ^ 1]) + derived[1:])):
                try:
                    restore(modified, row)
                except AssertionError as exc:
                    refusals.append(dict(file=name, role=role, error=str(exc)))
                else:
                    raise AssertionError('altered framework admitted: ' + name)
    return watched, dict(status='PASS_COMPLETE_SOURCE_INVERSE_ONLY', files=len(proof['files']),
                         actual_tamper_refusals=len(refusals), refusals=refusals,
                         native_executed=False, numerical_qualification=False)
