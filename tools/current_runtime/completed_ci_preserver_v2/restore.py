#!/usr/bin/env python3
"""Restore complete CI packets with bounded memory and full original-byte checks."""
import argparse
import base64
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import tarfile

CHUNK = 65536

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def file_pin(path):
    digest, count = hashlib.sha256(), 0
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(CHUNK), b''):
            count += len(block)
            digest.update(block)
    return dict(bytes=count, sha256=digest.hexdigest())

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()

def safe_name(name):
    relative = PurePosixPath(name)
    need(isinstance(name, str) and name and str(relative) == name
         and not relative.is_absolute() and '..' not in relative.parts
         and '\\' not in name, 'safe exact original member path')
    return relative

class Parts(io.RawIOBase):
    """A sequential compressed stream holding at most one decoded Git part."""
    def __init__(self, package, index):
        super().__init__()
        self.package, self.index = package, index
        self.rows, self.next_part = index['parts'], 0
        self.buffer, self.offset = b'', 0
        self.digest, self.count = hashlib.sha256(), 0
        names = [row['name'] for row in self.rows]
        need(names and len(names) == len(set(names)), 'all unique compressed parts')
        for row in self.rows:
            need(len(safe_name(row['name']).parts) == 1, 'local packet part')
            need(0 < row['raw']['bytes'] <= 1048576 and
                 0 < row['encoded']['bytes'] <= 2097152, 'bounded encoded part')

    def readable(self):
        return True

    def seekable(self):
        return False

    def read(self, size=-1):
        need(0 <= size <= 1048576, 'bounded sequential compressed read')
        result = bytearray()
        while len(result) < size:
            if self.offset == len(self.buffer):
                if self.next_part == len(self.rows):
                    break
                row = self.rows[self.next_part]
                path = self.package / row['name']
                need(not path.is_symlink() and path.is_file(), 'ordinary packet part')
                text = path.read_bytes()
                need(pin(text) == row['encoded'], 'whole encoded Git part')
                raw = base64.b64decode(text, validate=True)
                need(pin(raw) == row['raw'], 'whole compressed part')
                self.digest.update(raw)
                self.count += len(raw)
                self.buffer, self.offset = raw, 0
                self.next_part += 1
            count = min(size - len(result), len(self.buffer) - self.offset)
            result.extend(self.buffer[self.offset:self.offset + count])
            self.offset += count
        return bytes(result)

    def verify_complete(self):
        need(self.next_part == len(self.rows) and self.offset == len(self.buffer),
             'every compressed part completely consumed')
        need(dict(bytes=self.count, sha256=self.digest.hexdigest()) == self.index['compressed'],
             'whole compressed archive identity')

class Counted:
    def __init__(self, stream):
        self.stream, self.digest, self.count = stream, hashlib.sha256(), 0

    def read(self, size):
        need(0 <= size <= 1048576, 'bounded decompressed read')
        raw = self.stream.read(size)
        self.digest.update(raw)
        self.count += len(raw)
        return raw

    def identity(self):
        return dict(bytes=self.count, sha256=self.digest.hexdigest())

def restore(package, output):
    package, output = Path(package).resolve(strict=True), Path(output).absolute()
    index = json.loads((package / 'payload-index.json').read_bytes())
    manifest_raw = (package / 'manifest.json').read_bytes()
    need(pin(manifest_raw) == index['manifest'], 'whole original artifact member manifest')
    manifest = json.loads(manifest_raw)
    members, declared = manifest['members'], manifest['cas']
    need(len(members) == manifest['files'] and members, 'complete member population')
    need(len({row['path'] for row in members}) == len(members), 'unique original member paths')
    need(sum(row['bytes'] for row in members) == manifest['logical_bytes'], 'whole logical bytes')
    by_digest = {}
    for key, size in declared.items():
        need(re.fullmatch('[0-9a-f]{64}', key) is not None
             and isinstance(size, int) and size >= 0, 'complete declared content identity')
    for row in members:
        safe_name(row['path'])
        key = row['sha256']
        need(key in declared and row['bytes'] == declared[key], 'member joins complete content')
        by_digest.setdefault(key, []).append(row)
    need(set(by_digest) == set(declared), 'every declared object has original members')
    output.mkdir(parents=True, exist_ok=False)
    packed = Parts(package, index)
    seen = set()
    with lzma.LZMAFile(packed, 'rb') as decompressed:
        counted = Counted(decompressed)
        with tarfile.open(fileobj=counted, mode='r|') as archive:
            for entry in archive:
                need(entry.isfile() and entry.name.startswith('cas/'), 'ordinary content object')
                key = entry.name[4:]
                need(key in declared and key not in seen
                     and entry.name == 'cas/' + key and entry.size == declared[key],
                     'unique exact declared content object')
                seen.add(key)
                first = by_digest[key][0]
                target = output.joinpath(*safe_name(first['path']).parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                digest, total = hashlib.sha256(), 0
                body = archive.extractfile(entry)
                need(body is not None, 'complete ordinary content stream')
                with target.open('xb') as stream:
                    while True:
                        block = body.read(CHUNK)
                        if not block:
                            break
                        total += len(block)
                        need(total <= entry.size, 'bounded whole content object')
                        digest.update(block)
                        stream.write(block)
                wanted = dict(bytes=declared[key], sha256=key)
                need(dict(bytes=total, sha256=digest.hexdigest()) == wanted,
                     'whole original content digest')
                target.chmod(0o644)
                need(file_pin(target) == wanted, 'first full materialized object readback')
                for member in by_digest[key][1:]:
                    copied = output.joinpath(*safe_name(member['path']).parts)
                    copied.parent.mkdir(parents=True, exist_ok=True)
                    with target.open('rb') as src, copied.open('xb') as dst:
                        shutil.copyfileobj(src, dst, CHUNK)
                    copied.chmod(0o644)
                    need(file_pin(copied) == wanted, 'every aliased original member complete readback')
        while counted.read(CHUNK):
            pass
        need(counted.identity() == index['tar'], 'whole decompressed archive identity')
    packed.verify_complete()
    need(seen == set(declared), 'all original content objects recovered')
    rows = []
    for member in members:
        path = output.joinpath(*safe_name(member['path']).parts)
        actual = file_pin(path)
        need(actual == {key: member[key] for key in ('bytes', 'sha256')},
             'second complete physical member readback')
        need(path.stat().st_nlink == 1 and path.stat().st_mode & 0o7777 == 0o644,
             'independent ordinary member file, ZIP mode remains metadata')
        rows.append(dict(path=member['path'], **actual))
    actual_paths = {path.relative_to(output).as_posix() for path in output.rglob('*') if path.is_file()}
    need(actual_paths == {row['path'] for row in members}, 'exact final physical population')
    result = dict(status='PASS_COMPLETE_ORIGINAL_ARTIFACT_MEMBER_BYTES',
        files=len(rows), logical_bytes=sum(row['bytes'] for row in rows),
        all_members=rows, metadata_preserved_in_manifest=True,
        original_source_filesystem_modes_inferred_from_ZIP=False,
        bounded_streaming=True, maximum_decoded_part_bytes=1048576,
        content_copy_buffer_bytes=CHUNK, compressed= index['compressed'],
        complete_tar=index['tar'], all_original_content_objects=len(seen),
        new_native_execution=False, Torch_imported=False,
        full_PyTorch_rewrite_complete=False)
    report = output.parent / (output.name + '-restore-report.json')
    with report.open('xb') as stream:
        stream.write(encoded(result))
    return result

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode, 'actual isolated Python with assertions')
    result = restore(args.package, args.output)
    print(json.dumps({key: result[key] for key in
          ('status', 'files', 'logical_bytes', 'bounded_streaming')}, sort_keys=True), flush=True)

if __name__ == '__main__':
    main()
