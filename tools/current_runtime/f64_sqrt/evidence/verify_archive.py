#!/usr/bin/env python3
"""Verify all parts, member bytes and modes of retained view-arithmetic evidence."""
import argparse
import gzip
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile

# Keep every complete binary part small enough for the GitHub blob transport.
# The verifier still accepts older manifests with larger parts.
PART_BYTES = 2 << 20


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for raw in iter(lambda: stream.read(1 << 20), b''):
            h.update(raw)
    return h.hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')


class Parts:
    def __init__(self, output, compression="xz"):
        self.output = output
        self.suffix = "gz" if compression == "gzip" else "xz"
        self.stream = None
        self.count = 0
        self.current_bytes = 0
        self.bytes = 0
        self.sha = hashlib.sha256()
        self.paths = []

    def write(self, raw):
        original = len(raw)
        self.sha.update(raw)
        self.bytes += original
        view = memoryview(raw)
        while view:
            if self.stream is None or self.current_bytes == PART_BYTES:
                if self.stream is not None:
                    self.stream.close()
                path = self.output / ('integration.tar.' + self.suffix + '.part%03d' % self.count)
                self.stream = path.open('xb')
                self.paths.append(path)
                self.count += 1
                self.current_bytes = 0
            length = min(len(view), PART_BYTES - self.current_bytes)
            self.stream.write(view[:length])
            self.current_bytes += length
            view = view[length:]
        return original

    def flush(self):
        if self.stream is not None:
            self.stream.flush()

    def close(self):
        if self.stream is not None:
            self.stream.close()
            self.stream = None


class Joined:
    def __init__(self, paths):
        self.paths = iter(paths)
        self.stream = None

    def read(self, size=-1):
        if size < 0:
            return b''.join(iter(lambda: self.read(1 << 20), b''))
        result = bytearray()
        while len(result) < size:
            if self.stream is None:
                path = next(self.paths, None)
                if path is None:
                    break
                self.stream = path.open('rb')
            raw = self.stream.read(size - len(result))
            if raw:
                result.extend(raw)
            else:
                self.stream.close()
                self.stream = None
        return bytes(result)

    def close(self):
        if self.stream is not None:
            self.stream.close()


def verify(output, manifest):
    parts = manifest['parts']
    assert parts and len({row['path'] for row in parts}) == len(parts)
    assert all(Path(row['path']).name == row['path'] for row in parts)
    total, whole = 0, hashlib.sha256()
    for row in parts:
        path = output / row['path']
        assert path.is_file() and not path.is_symlink()
        assert path.stat().st_size == row['bytes'] and digest(path) == row['sha256']
        with path.open('rb') as stream:
            for raw in iter(lambda: stream.read(1 << 20), b''):
                total += len(raw)
                whole.update(raw)
    assert total == manifest['archive_bytes'] and whole.hexdigest() == manifest['archive_sha256']
    expected = {row['path']: row for row in manifest['files']}
    assert len(expected) == len(manifest['files'])
    observed = set()
    joined = Joined([output / row['path'] for row in parts])
    try:
        with tarfile.open(fileobj=joined, mode='r|*') as archive:
            for member in archive:
                path = PurePosixPath(member.name)
                assert not path.is_absolute() and '..' not in path.parts
                assert member.isfile() and member.name not in observed
                row = expected[member.name]
                assert member.size == row['bytes'] and stat.S_IMODE(member.mode) == row['mode']
                h = hashlib.sha256()
                stream = archive.extractfile(member)
                for raw in iter(lambda: stream.read(1 << 20), b''):
                    h.update(raw)
                assert h.hexdigest() == row['sha256'], member.name
                observed.add(member.name)
        assert observed == set(expected)
    finally:
        joined.close()
    return {'status': 'PASS_ARCHIVE_READBACK_ONLY', 'files': len(expected),
            'bytes': sum(row['bytes'] for row in expected.values()),
            'parts': len(parts), 'archive_sha256': whole.hexdigest(),
            'all_member_bytes_and_modes_verified': True,
            'native_run_status': manifest['native_run_status']}



def main():
    if sys.flags.optimize:
        raise ValueError("archive assertions must remain enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    report = verify(args.verify, json.loads((args.verify / "manifest.json").read_bytes()))
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
