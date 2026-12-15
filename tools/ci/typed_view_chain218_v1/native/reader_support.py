"""Stable complete input reads for the independent217 record comparison."""
from pathlib import Path
import hashlib
import importlib.util
import json
import os
import stat
import sys


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def signature(row):
    return [row.st_dev, row.st_ino, row.st_size, row.st_mode,
            row.st_mtime_ns, row.st_ctime_ns, row.st_nlink]


class Inputs:
    def __init__(self):
        self.rows = {}

    def read(self, path, expected=None):
        path = Path(path)
        need(not path.is_symlink(), 'ordinary input, no final symlink: ' + str(path))
        path = path.resolve(strict=True)
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             'complete ordinary single-link input: ' + str(path))
        with path.open('rb') as stream:
            opened = os.fstat(stream.fileno())
            need(signature(opened) == signature(before), 'same complete opened input')
            raw = stream.read()
            closed = os.fstat(stream.fileno())
        after = path.lstat()
        need(signature(before) == signature(closed) == signature(after)
             and len(raw) == before.st_size, 'stable whole input through EOF')
        row = dict(bytes=len(raw), sha256=sha(raw), physical_metadata=signature(before))
        if expected is not None:
            need(row['bytes'] == expected['bytes'] and row['sha256'] == expected['sha256'],
                 ('complete declared input', str(path)))
        if str(path) in self.rows:
            need(row == self.rows[str(path)], 'complete input unchanged since previous read')
        self.rows[str(path)] = row
        return raw

    def json(self, path, expected=None):
        return json.loads(self.read(path, expected))

    def recheck(self):
        before = dict(self.rows)
        for path in before:
            self.read(path)
        need(self.rows == before, 'all whole input bodies and metadata rechecked')
        return before


def module(path, name, expected_sha, inputs):
    raw = inputs.read(path)
    need(sha(raw) == expected_sha, 'complete immutable Python reader: ' + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), result.__dict__)
    return result


def dump(path, value):
    path = Path(path)
    with path.open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')
