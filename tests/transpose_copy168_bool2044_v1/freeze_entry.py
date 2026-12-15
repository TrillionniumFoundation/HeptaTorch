#!/usr/bin/env python3
"""Freeze the new actual cold ELF identity into the finite transpose gate.

This source-only derivation reads the eleven frozen inputs. It creates a new
directory and never imports the gate, launches a child, or reads Torch.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
INPUTS = {
  "gate.py": {
    "bytes": 22952,
    "sha256": "f7dd5df0182d58a9fedee0f077c1746eab0311e4550d8df4055c7edf269f5d64",
    "git_blob_sha1": "89e2bc1843411fb487aaabb38fc7918b94ca530d"
  },
  "qualify.py": {
    "bytes": 12054,
    "sha256": "6c2a43f52723a102c2a33dbfc33d98280a3d5d2fa2cf2553b14ee75392ee0b42",
    "git_blob_sha1": "9dc10d2124abe9dcfff29d2b3a8a1c161a2ad792"
  },
  "compare-reference.py": {
    "bytes": 8076,
    "sha256": "3d00ce8829b5a70de9513886530fa91a1eec88aa8de28617fff1655682b99496",
    "git_blob_sha1": "6e46f876fa722fe8d4ade944533c7e39d26f44c4"
  },
  "support-lineage.json": {
    "bytes": 2376,
    "sha256": "cc6694ad38fef05a404afcb2f5393431c6d1f3f12f94e64cbd606f72eb0e4b29",
    "git_blob_sha1": "40a917a1f0eac48304241608ff9fa3ce902f178a"
  },
  "original-audit-memory.py": {
    "bytes": 2296,
    "sha256": "826fe2e4a18cab011225aa62114c992f0ecaa2b0113da5a748b642026a165891",
    "git_blob_sha1": "b617d96d80d2196da073db834e1f98db0e2cd0ef"
  },
  "original-validation-plan.json": {
    "bytes": 129508,
    "sha256": "bb511358c915f4d1ffbb162ee0bb904414eb649a8e3c65da96e3e55da5073b72",
    "git_blob_sha1": "9792ddb1174bf5d7da33daea175835a242529000"
  },
  "support/native.py": {
    "bytes": 11299,
    "sha256": "42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883",
    "git_blob_sha1": "43e2febb29e8934b90752ac278585158f385f4e1"
  },
  "support/observer.py": {
    "bytes": 6156,
    "sha256": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "git_blob_sha1": "6415e3e76c81a65e166edeacbcdbdfbeb94e8c1e"
  },
  "support/arena.py": {
    "bytes": 7010,
    "sha256": "9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45",
    "git_blob_sha1": "7aa2fdc71ebb4edb3bd5bd99a04ec60ce4d30579"
  },
  "support/wire/protocol.py": {
    "bytes": 4215,
    "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "git_blob_sha1": "89bae4e52991554e40824eb4abdafe2f6f9a29b7"
  },
  "support/wire/owner_client.py": {
    "bytes": 9780,
    "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "git_blob_sha1": "be3c2f608bea3971be3e0bd72a1322f5f64f2106"
  }
}

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def signature(value):
    return (value.st_dev, value.st_ino, value.st_size, value.st_mode,
            value.st_mtime_ns, value.st_ctime_ns, value.st_nlink)

def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), ('ordinary input', str(path)))
    with path.open('rb') as stream:
        need(signature(os.fstat(stream.fileno())) == signature(before), 'same opened input')
        raw = stream.read()
        need(signature(os.fstat(stream.fileno())) == signature(before), 'stable complete descriptor')
    need(signature(path.lstat()) == signature(before) and len(raw) == before.st_size,
         ('stable whole pathname', str(path)))
    return raw

def write_new(path, raw):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        os.fchmod(stream.fileno(), 0o444)
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(read(path) == raw and stat.S_IMODE(path.lstat().st_mode) == 0o444
         and path.lstat().st_nlink == 1, ('complete new single-link source', str(path)))

def replace_once(raw, before, after):
    need(raw.count(before) == 1, ('one declared binding', before.decode()))
    result = raw.replace(before, after, 1)
    need(result.count(after) == 1 and result.replace(after, before, 1) == raw,
         ('whole binding inverse', before.decode()))
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary-sha256', required=True)
    parser.add_argument('--binary-bytes', required=True, type=int)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    need(re.fullmatch('[0-9a-f]{64}', args.binary_sha256) is not None
         and 0 < args.binary_bytes <= 8 << 20, 'explicit actual cold identity')
    originals = {name: read(HERE / name) for name in INPUTS}
    need({name: pin(raw) for name, raw in originals.items()} == INPUTS,
         'all eleven complete frozen inputs')
    sources = dict(originals)
    sha_before = b'BINARY_SHA = None'
    sha_after = ('BINARY_SHA = ' + repr(args.binary_sha256)).encode()
    sources['qualify.py'] = replace_once(sources['qualify.py'], sha_before, sha_after)
    sources['qualify.py'] = replace_once(sources['qualify.py'], b'BINARY_BYTES = None',
        ('BINARY_BYTES = ' + str(args.binary_bytes)).encode())
    sources['compare-reference.py'] = replace_once(
        sources['compare-reference.py'], sha_before, sha_after)
    output = Path(os.path.abspath(args.output))
    need(output.parent.resolve(strict=True) == output.parent
         and not os.path.lexists(output), 'canonical parent and new output')
    output.mkdir(mode=0o700, exist_ok=False)
    for name, raw in sources.items():
        target = output / name
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        write_new(target, raw)
    need({name: pin(read(HERE / name)) for name in INPUTS} == INPUTS,
         'every derivation input remains unchanged')
    report = dict(schema='heptatorch.transpose-bool2044.freeze-native-entry.v1',
        status='FROZEN_SOURCE_ONLY', binary_sha256=args.binary_sha256,
        binary_bytes=args.binary_bytes, inputs=INPUTS,
        outputs={name: pin(raw) for name, raw in sources.items()},
        changed_files=['qualify.py', 'compare-reference.py'],
        exact_changed_fields=['qualify.BINARY_SHA', 'qualify.BINARY_BYTES',
                              'compare-reference.BINARY_SHA'],
        source_sha256='7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a',
        original_plan_preserved=True, observations_normalized=False,
        native_executed=False, upstream_reference_reexecuted=False)
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    write_new(output / 'derivation.json', raw)
    print(raw.decode(), end='')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
