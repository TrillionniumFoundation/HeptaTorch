"""Read and bind every original observation byte without a whole-file object."""
import hashlib
import json
import os
from pathlib import Path
import stat

from common import need
from record_io import Inputs, identity
from stream_rows import MAX_VALUE, RowEquality, decode, unique


class Cursor:
    def __init__(self, path):
        self.path = Path(path)
        state = self.path.lstat()
        need(stat.S_ISREG(state.st_mode) and state.st_nlink == 1, 'ordinary original observations')
        self.metadata = identity(state)
        fd = os.open(self.path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
        self.file = os.fdopen(fd, 'r', encoding='ascii', newline='')
        need(identity(os.fstat(self.file.fileno())) == self.metadata, 'original observations fd')
        self.buffer, self.position, self.base, self.eof = '', 0, 0, False
        self.decoder = json.JSONDecoder(object_pairs_hook=unique,
            parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))

    def more(self):
        if self.position:
            self.base += self.position
            self.buffer = self.buffer[self.position:]
            self.position = 0
        block = self.file.read(65536)
        self.buffer += block
        self.eof = not block
        need(len(self.buffer) <= MAX_VALUE, 'bounded complete original JSON value')

    def space(self):
        while True:
            while self.position < len(self.buffer) and self.buffer[self.position] in ' \t\r\n':
                self.position += 1
            if self.position < len(self.buffer) or self.eof:
                return
            self.more()

    def peek(self):
        self.space()
        return self.buffer[self.position:self.position+1]

    def take(self, token):
        need(self.peek() == token, 'original JSON delimiter ' + token)
        self.position += 1

    def value(self):
        self.space()
        while True:
            begin = self.base + self.position
            try:
                value, end = self.decoder.raw_decode(self.buffer, self.position)
            except json.JSONDecodeError:
                need(not self.eof, 'complete original JSON value')
                self.more()
                continue
            if end == len(self.buffer) and not self.eof:
                self.more()
                continue
            raw = self.buffer[self.position:end].encode('ascii')
            self.position = end
            return value, begin, len(raw), hashlib.sha256(raw).hexdigest()

    def close(self):
        try:
            need(identity(os.fstat(self.file.fileno())) == self.metadata
                 == identity(self.path.lstat()), 'original observations unchanged through parsing')
        finally:
            self.file.close()


class IndexedRows(RowEquality):
    def __init__(self, path, rows, expected_metadata):
        self.path, self.rows, self.expected_metadata = Path(path), rows, expected_metadata

    def __len__(self):
        return len(self.rows)

    def __iter__(self):
        need(identity(self.path.lstat()) == self.expected_metadata, 'original full observations identity')
        fd = os.open(self.path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
        with os.fdopen(fd, 'rb') as stream:
            need(identity(os.fstat(stream.fileno())) == self.expected_metadata, 'original observations fd')
            for start, size, digest in self.rows:
                need(0 < size <= MAX_VALUE, 'bounded whole indexed original proof')
                stream.seek(start)
                raw = stream.read(size)
                need(len(raw) == size and hashlib.sha256(raw).hexdigest() == digest,
                     'every original structural JSON byte independently reproduced')
                yield decode(raw)
            need(identity(os.fstat(stream.fileno())) == self.expected_metadata, 'original observations unchanged')
        need(identity(self.path.lstat()) == self.expected_metadata, 'same original observations pathname')


def observations(path):
    path = Path(path)
    cursor = Cursor(path)
    value = {}
    try:
        cursor.take('{')
        while cursor.peek() != '}':
            key, _, _, _ = cursor.value()
            need(type(key) is str and key not in value, 'unique original observation field')
            cursor.take(':')
            if key == 'structural':
                rows = []
                cursor.take('[')
                while cursor.peek() != ']':
                    item, start, size, digest = cursor.value()
                    need(isinstance(item, dict), 'whole original structural proof object')
                    rows.append((start, size, digest))
                    del item
                    if cursor.peek() == ']':
                        break
                    cursor.take(',')
                    need(cursor.peek() != ']', 'no trailing comma in original structural array')
                cursor.take(']')
                value[key] = IndexedRows(path, rows, cursor.metadata)
            else:
                value[key], _, _, _ = cursor.value()
            if cursor.peek() == '}':
                break
            cursor.take(',')
            need(cursor.peek() != '}', 'no trailing comma in original observation object')
        cursor.take('}')
        need(cursor.peek() == '' and cursor.eof, 'complete original JSON EOF without trailing data')
        need(set(value) == {'frames', 'owners', 'structural', 'readonly_bytes', 'rollback_bytes'},
             'all original complete observation fields')
        return value
    finally:
        cursor.close()


class StreamInputs(Inputs):
    def __init__(self, observation_paths):
        super().__init__()
        self.observation_paths = {Path(path).absolute() for path in observation_paths}

    def observe(self, path, expected=None):
        path = Path(path).absolute()
        need(path.parent.resolve(strict=True) == path.parent, 'canonical whole input parent')
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'ordinary single-link full input')
        digest = hashlib.sha256()
        git = hashlib.sha1(b'blob '+str(before.st_size).encode()+b'\0')
        total = 0
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
        with os.fdopen(fd, 'rb') as stream:
            need(identity(before) == identity(os.fstat(stream.fileno())), 'same full input fd')
            for block in iter(lambda: stream.read(1 << 20), b''):
                digest.update(block)
                git.update(block)
                total += len(block)
            need(identity(before) == identity(os.fstat(stream.fileno())) == identity(path.lstat()),
                 'all original input bytes and metadata stable')
        need(total == before.st_size, 'complete streamed input size')
        actual = dict(bytes=total, sha256=digest.hexdigest(), git_blob_sha1=git.hexdigest())
        target = {'sha256': expected} if isinstance(expected, str) else expected
        if target is not None:
            need(all(actual[k] == v for k, v in target.items() if k in actual), 'original full input pin')
        row = dict(actual, mode=stat.S_IMODE(before.st_mode), metadata=identity(before))
        name = str(path)
        need(name not in self.records or self.records[name] == row, 'same original input record')
        self.records[name] = row
        return row

    def json(self, path, expected=None):
        path = Path(path).absolute()
        if path in self.observation_paths:
            self.observe(path, expected)
            return observations(path)
        return super().json(path, expected)

    def recheck(self):
        errors = []
        for path, row in list(self.records.items()):
            try:
                self.observe(path, row)
            except BaseException as error:
                errors.append(dict(path=path, error=repr(error)))
        return errors


def census(root, inputs, *, exclude=()):
    root = Path(root).absolute()
    need(root.resolve(strict=True) == root and root.is_dir(), 'canonical complete record root')
    need(isinstance(inputs, StreamInputs), 'explicit full-stream input reader')
    excluded = set(exclude)
    rows, directories = {}, []
    for path in sorted(root.rglob('*')):
        state = path.lstat()
        relative = path.relative_to(root).as_posix()
        need(not stat.S_ISLNK(state.st_mode), 'complete census rejects aliases')
        if stat.S_ISDIR(state.st_mode):
            directories.append(relative)
            continue
        need(stat.S_ISREG(state.st_mode) and state.st_nlink == 1, 'complete census rejects special and multi-link files')
        if relative in excluded:
            continue
        inputs.observe(path)
        rows[relative] = dict(inputs.records[str(path)])
    need(all(name not in rows for name in excluded), 'exact manifest self-exclusion only')
    return dict(files=rows, directories=directories)
