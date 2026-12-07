#!/usr/bin/env python3
"""Read every retained archive byte and member without extracting or executing."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile


def digest_file(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b''):
            value.update(chunk)
    return value.hexdigest()


class Parts(io.RawIOBase):
    def __init__(self, directory, names):
        self.directory, self.names = directory, iter(names)
        self.stream = None

    def readable(self):
        return True

    def read(self, size=-1):
        chunks = []
        while size != 0:
            if self.stream is None:
                name = next(self.names, None)
                if name is None:
                    break
                self.stream = (self.directory / name).open('rb')
            data = self.stream.read(size)
            if data:
                chunks.append(data)
                if size > 0:
                    size -= len(data)
            else:
                self.stream.close()
                self.stream = None
        return b''.join(chunks)

    def close(self):
        if self.stream is not None:
            self.stream.close()
            self.stream = None
        super().close()


def verify(directory):
    manifest = json.loads((directory / 'manifest.json').read_bytes())
    if manifest['schema'] != 'heptatorch.complete-execution-evidence.v1':
        raise ValueError('unsupported evidence manifest')
    combined = hashlib.sha256()
    total = 0
    for index, part in enumerate(manifest['parts']):
        if part['path'] != f'execution.tar.xz.part{index:03d}':
            raise ValueError('invalid archive part name/order')
        path = directory / part['path']
        if path.is_symlink() or not path.is_file():
            raise ValueError('archive part must be a regular file')
        if path.stat().st_size != part['bytes'] or digest_file(path) != part['sha256']:
            raise ValueError('archive part identity differs: ' + part['path'])
        with path.open('rb') as stream:
            for chunk in iter(lambda: stream.read(1 << 20), b''):
                combined.update(chunk)
                total += len(chunk)
    if total != manifest['archive_bytes'] or combined.hexdigest() != manifest['archive_sha256']:
        raise ValueError('complete archive identity differs')
    expected = {}
    for item in manifest['files']:
        name = item['path']
        normal = PurePosixPath(name)
        if normal.is_absolute() or '..' in normal.parts or str(normal) != name or name in expected:
            raise ValueError('invalid or duplicate expected member')
        expected[name] = item
    seen = set()
    expanded_bytes = 0
    with Parts(directory, [p['path'] for p in manifest['parts']]) as joined:
        with tarfile.open(fileobj=joined, mode='r|xz') as archive:
            for member in archive:
                item = expected.get(member.name)
                if item is None or member.name in seen or not member.isfile():
                    raise ValueError('unexpected or repeated archive member')
                if member.size != item['bytes'] or member.mode != item['mode']:
                    raise ValueError('member size or mode differs: ' + member.name)
                source = archive.extractfile(member)
                digest = hashlib.sha256()
                size = 0
                for chunk in iter(lambda: source.read(1 << 20), b''):
                    digest.update(chunk)
                    size += len(chunk)
                if size != item['bytes'] or digest.hexdigest() != item['sha256']:
                    raise ValueError('member bytes differ: ' + member.name)
                seen.add(member.name)
                expanded_bytes += size
    if seen != set(expected):
        raise ValueError('incomplete archive')
    return {'schema': 'heptatorch.complete-execution-readback.v1',
            'status': 'PASS_ARCHIVE_READBACK_ONLY',
            'archive_sha256': manifest['archive_sha256'],
            'files': len(seen), 'expanded_bytes': expanded_bytes,
            'parts': len(manifest['parts']), 'all_member_bytes_and_modes_verified': True,
            'archive_members_executed': False, 'full_pytorch_rewrite_complete': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    print(json.dumps(verify(args.directory), indent=2, sort_keys=True))
