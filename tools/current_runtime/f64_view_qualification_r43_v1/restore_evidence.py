#!/usr/bin/env python3
"""Verify the complete native evidence capsule; optionally restore regular files."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path, PurePosixPath
import tarfile


def need(value, message):
    if not value:
        raise ValueError(message)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive', type=Path, required=True)
    p.add_argument('--sha256', required=True)
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    digest = hashlib.sha256()
    with a.archive.open('rb') as stream:
        for raw in iter(lambda: stream.read(1048576), b''):
            digest.update(raw)
    need(digest.hexdigest() == a.sha256, 'exact complete archive SHA-256')
    output = a.output.absolute() if a.output is not None else None
    if output is not None:
        output.mkdir(parents=True, exist_ok=False)
    by_hash = defaultdict(list)
    seen = set()
    with tarfile.open(a.archive, 'r|xz') as archive:
        first = archive.next()
        need(first is not None and first.name == 'MEMBERS.json' and first.isfile(), 'one first complete index')
        index = json.loads(archive.extractfile(first).read())
        need(index['schema'] == 'heptatorch.complete-native-evidence-cas.v1', 'known capsule schema')
        for name, row in index['payloads'].items():
            path = PurePosixPath(name)
            need(not path.is_absolute() and '..' not in path.parts and str(path) == name,
                 'canonical relative output path')
            need(isinstance(row['mode'], int) and 0 <= row['mode'] <= 0o777, 'ordinary permission bits')
            by_hash[row['sha256']].append((name, row))
        while True:
            member = archive.next()
            if member is None:
                break
            need(member.isfile() and member.name.startswith('blobs/'), 'only ordinary immutable blob members')
            key = member.name.removeprefix('blobs/')
            need(key in by_hash and key not in seen, 'one member per exact expected content')
            raw = archive.extractfile(member).read()
            need(hashlib.sha256(raw).hexdigest() == key, 'complete payload digest')
            for name, row in by_hash[key]:
                need(len(raw) == row['bytes'], 'complete payload extent')
                if output is not None:
                    path = output / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with path.open('xb') as stream:
                        stream.write(raw)
                    path.chmod(row['mode'])
                    need(path.stat().st_nlink == 1, 'independent regular file, never an archive hard link')
            seen.add(key)
    need(seen == set(by_hash), 'every original payload and alias is represented')
    print(json.dumps(dict(status='PASS_ALL_ARCHIVED_PAYLOADS', paths=len(index['payloads']),
                          unique_payloads=len(seen), restored=output is not None,
                          original_physical_inodes_claimed=False,
                          frozen_reference_inputs_remain_external=True), sort_keys=True))


if __name__ == '__main__':
    main()
