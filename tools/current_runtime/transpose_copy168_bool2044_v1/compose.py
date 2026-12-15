#!/usr/bin/env python3
"""Reproduce the frozen Bool-copy successor by one complete dense-body change."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PINS = {
  "PARENT": {
    "bytes": 6412437,
    "sha256": "c068b18d6ac8c921d5b596874ce5d4e85b27cee13084cb6b2655931f76e6ba26",
    "git_blob_sha1": "38a4da8036c3298af01323ae1dce86ebe070f19b"
  },
  "BEFORE": {
    "bytes": 10689,
    "sha256": "a7c048020feb05fadbb29b3a0488db98138a8d070a120595f8e2fc4f0a58a00b",
    "git_blob_sha1": "90c57c73690c27a8573513dcb25b52fa6394a8b2"
  },
  "AFTER": {
    "bytes": 11810,
    "sha256": "66eadfec4aaf0c5f67f9856689bf65d4cee8ce5703f785d13fa72f12b21fcf0b",
    "git_blob_sha1": "c9374ee19a566250332139e0eae5b63c9213debc"
  },
  "CANDIDATE": {
    "bytes": 6413558,
    "sha256": "7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a",
    "git_blob_sha1": "932e2c1da47df1707e1fc9b56612204fa9a395a7"
  }
}
TARGET = 'rankn_transpose_copy_dense'

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def read(path, expected):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), ('regular input', str(path)))
    def identity(s):
        return (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    with path.open('rb') as stream:
        need(identity(os.fstat(stream.fileno())) == identity(before), 'same input descriptor')
        raw = stream.read()
        need(identity(os.fstat(stream.fileno())) == identity(before), 'stable input EOF')
    need(identity(path.lstat()) == identity(before) and pin(raw) == expected, 'entire frozen input')
    return raw

def definitions(raw):
    matches = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\(', raw, re.M))
    need(len(matches) == 2044, 'all 2044 ordered functions')
    prefix = raw[:matches[0].start()]
    need(prefix == b'hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n', 'exact program header')
    rows = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(raw)
        body = raw[match.start():end]
        name = match.group(1).decode('ascii')
        need(name not in rows and body.endswith(b'end\n'), 'complete unique function body')
        rows[name] = body
    return prefix, rows

def write_new(path, raw):
    path = Path(os.path.abspath(path))
    need(path.parent.resolve(strict=True) == path.parent and not os.path.lexists(path),
         'canonical output parent and absent output')
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(read(path, pin(raw)) == raw and path.lstat().st_nlink == 1, 'whole new source readback')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--report', required=True)
    args = parser.parse_args()
    parent = read(args.parent, PINS['PARENT'])
    before = read(HERE / 'dense.before.hepta', PINS['BEFORE'])
    after = read(HERE / 'dense.hepta', PINS['AFTER'])
    need(parent.count(before) == 1, 'one complete original dense body')
    candidate = parent.replace(before, after, 1)
    need(pin(candidate) == PINS['CANDIDATE'] and candidate.count(after) == 1
         and candidate.replace(after, before, 1) == parent, 'whole source forward and inverse')
    old_prefix, old = definitions(parent)
    new_prefix, new = definitions(candidate)
    need(old_prefix == new_prefix and list(old) == list(new), 'complete order and header unchanged')
    need([name for name in old if old[name] != new[name]] == [TARGET], 'only dense changes')
    need(old[TARGET] == before and new[TARGET] == after
         and before.splitlines()[0] == after.splitlines()[0], 'same full signature and effects')
    retained = [dict(name=name, **pin(old[name])) for name in old if name != TARGET]
    need(len(retained) == 2043, 'complete retained function population')
    report = dict(schema='heptatorch.transpose-bool2044.source-derivation.v1',
        status='SOURCE_DERIVED_ONLY', pins=PINS, changed_function=TARGET,
        unchanged_functions=retained, complete_parent_inverse=True,
        parser_executed=False, compiler_executed=False, native_executed=False)
    read(args.parent, PINS['PARENT'])
    read(HERE / 'dense.before.hepta', PINS['BEFORE'])
    read(HERE / 'dense.hepta', PINS['AFTER'])
    write_new(args.output, candidate)
    write_new(args.report, (json.dumps(report, sort_keys=True, indent=2) + '\n').encode())
    print(json.dumps(dict(source=PINS['CANDIDATE'], functions=2044,
                          unchanged=2043, changed_function=TARGET), sort_keys=True))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
