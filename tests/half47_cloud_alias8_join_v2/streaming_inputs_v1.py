"""Bounded-memory, full-byte binding for inputs whose bytes are not consumed.

The original Inputs.bind remains byte-for-byte unchanged. This explicit
subclass adds bind_stream and rechecks all prior rows with the same exact row
schema, stat identity, hash, size, and original mode. It does not sample files.
"""
import hashlib
import stat
from pathlib import Path

CHUNK_BYTES = 1 << 20


def make(original):
    class Inputs(original.Inputs):
        def bind_stream(self, path, expected=None, size=None, mode=None):
            path = Path(path).absolute()
            original.require(not path.is_symlink(), 'input-is-not-symlink', path=str(path))
            before = path.stat()
            original.require(stat.S_ISREG(before.st_mode), 'regular-input', path=str(path))
            count = 0
            digest = hashlib.sha256()
            with path.open('rb') as stream:
                while block := stream.read(CHUNK_BYTES):
                    count += len(block)
                    digest.update(block)
            after = path.stat()
            original.require(original.identity(before) == original.identity(after),
                             'input-changed-during-read', path=str(path))
            original.require(count == after.st_size, 'complete-input-eof', path=str(path))
            row = dict(bytes=count, sha256=digest.hexdigest(), mode=stat.S_IMODE(after.st_mode),
                       identity=list(original.identity(after)))
            original.require(expected is None or row['sha256'] == expected, 'input-sha256',
                             path=str(path), expected=expected, actual=row['sha256'])
            original.require(size is None or count == size, 'input-size', path=str(path))
            original.require(mode is None or row['mode'] == mode, 'input-mode', path=str(path))
            original.require(str(path) not in self.rows or self.rows[str(path)] == row,
                             'inconsistent-input-binding', path=str(path))
            self.rows[str(path)] = row
            return row

        def unchanged(self):
            for name, row in list(self.rows.items()):
                self.bind_stream(name, row['sha256'], row['bytes'], row['mode'])
            return True

    return Inputs
