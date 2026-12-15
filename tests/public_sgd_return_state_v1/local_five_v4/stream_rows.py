"""Retain every complete structural proof with bounded parent-memory use."""
import hashlib
import itertools
import json
import os
from pathlib import Path
import shutil
import stat
import struct
import zlib

from common import need
from record_io import identity

MAX_VALUE = 64 << 20
HEADER = struct.Struct('<QQ32s')


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, 'no duplicate original JSON member')
        result[key] = value
    return result


def decode(raw):
    value = json.loads(raw, object_pairs_hook=unique,
        parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
    return value


class RowEquality:
    def __eq__(self, other):
        if not isinstance(other, (list, tuple, RowEquality)) or len(self) != len(other):
            return False
        sentinel = object()
        for left, right in itertools.zip_longest(self, other, fillvalue=sentinel):
            if left is sentinel or right is sentinel or left != right:
                return False
        return True


class DiskRows(RowEquality):
    """Append all complete rows. Retain scalar counts, not their dictionaries."""
    def __init__(self, path):
        self.path = Path(path).absolute()
        need(self.path.parent.resolve(strict=True) == self.path.parent, 'canonical journal parent')
        fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        os.fchmod(fd, 0o600)
        self.file = os.fdopen(fd, 'wb')
        self.count = self.raw_bytes = 0

    def __len__(self):
        return self.count

    def append(self, value):
        raw = json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
        need(0 < len(raw) <= MAX_VALUE, 'one complete bounded structural proof')
        compressed = zlib.compress(raw, 1)
        self.file.write(HEADER.pack(len(compressed), len(raw), hashlib.sha256(raw).digest()))
        self.file.write(compressed)
        self.file.flush()
        os.fsync(self.file.fileno())
        self.count += 1
        self.raw_bytes += len(raw)

    def finish(self):
        if not self.file.closed:
            self.file.flush()
            os.fsync(self.file.fileno())
            self.file.close()

    def __iter__(self):
        if not self.file.closed:
            self.file.flush()
        before = self.path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'ordinary unique journal')
        fd = os.open(self.path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
        with os.fdopen(fd, 'rb') as stream:
            need(identity(before) == identity(os.fstat(stream.fileno())), 'journal fd identity')
            for _ in range(self.count):
                header = stream.read(HEADER.size)
                need(len(header) == HEADER.size, 'complete journal header')
                size, original, digest = HEADER.unpack(header)
                need(0 < size <= MAX_VALUE and 0 < original <= MAX_VALUE, 'bounded complete journal row')
                compressed = stream.read(size)
                need(len(compressed) == size, 'complete compressed journal row')
                parser = zlib.decompressobj()
                raw = parser.decompress(compressed, original + 1)
                need(len(raw) == original and parser.eof and not parser.unconsumed_tail
                     and not parser.unused_data and hashlib.sha256(raw).digest() == digest,
                     'entire one-member structural row and independent digest')
                yield decode(raw)
            need(not stream.read(1), 'no unindexed journal tail')
            need(identity(before) == identity(os.fstat(stream.fileno())), 'journal unchanged through full read')
        need(identity(before) == identity(self.path.lstat()), 'same journal pathname')


def json_chunks(value, level=0):
    """Original json.dumps(indent=2, sort_keys=True, allow_nan=False) encoding."""
    if isinstance(value, dict):
        if not value:
            yield '{}'
            return
        need(all(isinstance(key, str) for key in value), 'original string JSON member names')
        yield '{\n'
        for index, key in enumerate(sorted(value)):
            if index:
                yield ',\n'
            yield '  ' * (level + 1) + json.dumps(key) + ': '
            yield from json_chunks(value[key], level + 1)
        yield '\n' + '  ' * level + '}'
    elif isinstance(value, (list, tuple, RowEquality)):
        if len(value) == 0:
            yield '[]'
            return
        yield '[\n'
        count = 0
        for item in value:
            if count:
                yield ',\n'
            yield '  ' * (level + 1)
            yield from json_chunks(item, level + 1)
            count += 1
        need(count == len(value), 'full original sequence length while serializing')
        yield '\n' + '  ' * level + ']'
    else:
        yield json.dumps(value, sort_keys=True, allow_nan=False)


def encoded(value):
    for chunk in json_chunks(value):
        yield chunk.encode()
    yield b'\n'


def write_json(path, value):
    path = Path(path)
    need(path.parent.resolve(strict=True) == path.parent, 'canonical result parent')
    expected_hash, expected_size = hashlib.sha256(), 0
    for chunk in encoded(value):
        expected_hash.update(chunk)
        expected_size += len(chunk)
    if path.exists() or path.is_symlink():
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'original result remains ordinary')
        actual, size = hashlib.sha256(), 0
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
        with os.fdopen(fd, 'rb') as stream:
            need(identity(before) == identity(os.fstat(stream.fileno())), 'same completed result fd')
            for block in iter(lambda: stream.read(1 << 20), b''):
                actual.update(block)
                size += len(block)
            need(identity(before) == identity(os.fstat(stream.fileno())) == identity(path.lstat()),
                 'complete original result identity unchanged')
        need(size == expected_size and actual.digest() == expected_hash.digest(),
             'completed original capture cannot be changed')
        return
    need(shutil.disk_usage(path.parent).free >= expected_size + (64 << 20),
         'enough space for every complete proof, no truncation fallback')
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
    actual, size = hashlib.sha256(), 0
    with os.fdopen(fd, 'wb') as stream:
        os.fchmod(stream.fileno(), 0o644)
        for chunk in encoded(value):
            stream.write(chunk)
            actual.update(chunk)
            size += len(chunk)
        stream.flush()
        os.fsync(stream.fileno())
    need(size == expected_size and actual.digest() == expected_hash.digest(), 'entire exact original JSON written')
