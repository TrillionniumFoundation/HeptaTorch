#!/usr/bin/env python3
"""Consume six fixed Library ZIP parts without retaining a second compressed archive."""
from pathlib import Path, PurePosixPath
import hashlib
import io
import json
import lzma
import os
import stat
import tarfile
import time
import types
import zipfile

HERE = Path(__file__).resolve().parent
RAM = Path('/dev/shm/heptatorch-full35-inputs-c10d-v3')
DOWNLOADS = Path('/tmp/heptatorch-full35-validation-downloads-c10d-v2')
FIXED = HERE.parent / 'full35-fixed-readers/tools/current_runtime/successor_admission'


def need(value, message):
    if not value:
        raise ValueError(message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def identity(path):
    s = path.lstat()
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def fullsha(path):
    h = hashlib.sha256()
    count = 0
    with path.open('rb') as stream:
        while block := stream.read(1 << 20):
            h.update(block)
            count += len(block)
    return count, h.hexdigest()


class Parts(io.RawIOBase):
    def __init__(self, index, libraries):
        self.index, self.libraries = index, libraries
        self.at, self.current, self.archive = 0, None, None
        self.full_hash, self.full_bytes, self.proof = hashlib.sha256(), 0, []
        self.deadline = time.monotonic() + 3600

    def readable(self):
        return True

    def seekable(self):
        return False

    def begin(self):
        if self.at == len(self.index['parts']):
            need(self.full_bytes == self.index['archive']['bytes']
                 and self.full_hash.hexdigest() == self.index['archive']['sha256'], 'whole original XZ identity')
            return False
        part = self.index['parts'][self.at]
        ready = HERE / ('part-%02d.ready.json' % part['index'])
        while not ready.exists():
            need(time.monotonic() < self.deadline, 'fixed part was not supplied before restoration deadline')
            time.sleep(.2)
        transfer = json.loads(ready.read_bytes())
        path = Path(transfer['path'])
        library = self.libraries[self.at]
        need(path.parent == DOWNLOADS and path.resolve(strict=True) == path
             and path.name == library['file_name'], 'one intended owned local Library copy')
        ident = identity(path)
        need(stat.S_ISREG(ident[2]) and ident[3] == 1, 'one ordinary downloaded ZIP')
        count, digest = fullsha(path)
        need(count == library['bytes'] and digest == library['sha256'], 'complete Library ZIP SHA and length')
        need(os.getxattr(path, 'user.library-file-id').decode() == library['library_file_id']
             and os.getxattr(path, 'user.library-file-version').decode() == str(library['version']),
             'official materialization Library identity and version')
        archive = zipfile.ZipFile(path)
        infos = archive.infolist()
        need(len(infos) == 2 and {x.filename for x in infos} == {'complete-validation2829.part', 'transport-index.json'},
             'both exact original ZIP members')
        need(archive.read('transport-index.json') == (HERE / 'transport-index.json').read_bytes(),
             'whole original fixed transport index')
        info = archive.getinfo('complete-validation2829.part')
        need(info.file_size == part['bytes'] and info.external_attr >> 16 == 0o100644,
             'complete fixed part length and original mode')
        need(identity(path) == ident, 'unchanged ZIP during complete admission')
        self.path, self.ident, self.library = path, ident, library
        self.archive, self.current = archive, archive.open(info)
        self.part_hash, self.part_bytes = hashlib.sha256(), 0
        return True

    def finish(self):
        part = self.index['parts'][self.at]
        self.current.close()
        self.archive.close()
        need(self.part_bytes == part['bytes'] and self.part_hash.hexdigest() == part['sha256'],
             'whole part SHA and ZIP member CRC/EOF')
        need(identity(self.path) == self.ident, 'downloaded ZIP unchanged across full consumption')
        row = dict(index=part['index'], offset=part['offset'], bytes=self.part_bytes,
                   sha256=self.part_hash.hexdigest(), library=self.library,
                   local_path=str(self.path), local_identity=list(self.ident),
                   ZIP_CRC_EOF=True, library_xattrs_verified=True,
                   temporary_download_retired_after_complete_read=True)
        (HERE / ('part-%02d.complete.json' % part['index'])).write_bytes(encoded(row))
        self.proof.append(row)
        # This is only the newly downloaded, fully verified temporary copy.
        # The exact original remains in its fixed Library version.
        self.path.unlink()
        self.at += 1
        self.current, self.archive = None, None
        print(json.dumps(dict(part_complete=part['index'], compressed_bytes=self.full_bytes)), flush=True)

    def read(self, size=-1):
        need(type(size) is int and size >= 0, 'bounded compressed-stream read')
        result = bytearray()
        while len(result) < size:
            if self.current is None and not self.begin():
                break
            raw = self.current.read(size - len(result))
            if not raw:
                self.finish()
                continue
            self.part_hash.update(raw)
            self.part_bytes += len(raw)
            self.full_hash.update(raw)
            self.full_bytes += len(raw)
            result.extend(raw)
        return bytes(result)


def main():
    need(not RAM.exists(), 'one new isolated RAM restoration directory')
    RAM.mkdir()
    target = RAM / 'restored-fixed-validation'
    target.mkdir()
    libraries = json.loads((HERE / 'source-library-readback.json').read_bytes())['files'][1:]
    index_raw = (HERE / 'transport-index.json').read_bytes()
    need(hashlib.sha256(index_raw).hexdigest() == '2c048590b2f7dd21179829a3803f85c54bc92845f852da511a381d4411553b6f',
         'fixed whole original transport index')
    index = json.loads(index_raw)
    reader_raw = (FIXED / 'validation_inputs.py').read_bytes()
    need(hashlib.sha256(reader_raw).hexdigest() == '24ce4627ea27fbf4d299d71676a7e3253e5571ad9a77c301b55fe63c3b091c8a',
         'unchanged whole original validation reader')
    reader = types.ModuleType('original2829_stream_restore_reader')
    reader.__file__ = str(FIXED / 'validation_inputs.py')
    exec(compile(reader_raw, reader.__file__, 'exec'), reader.__dict__)
    manifest_raw = (FIXED / 'frozen-validation-tree.json').read_bytes()
    need(hashlib.sha256(manifest_raw).hexdigest() == '95f8b75a195b26c0cdb046d7eaa1b9f440d20e3c437b9fea9b067d5e7adac3fd',
         'whole complete original2829 Git tree manifest')
    manifest = json.loads(manifest_raw)
    pins = reader.verify_manifest(manifest)
    directories = {x['path'] for x in manifest['entries'] if x['type'] == 'tree'}
    rows, seen_dirs, root_seen = {}, set(), False
    compressed = Parts(index, libraries)
    with lzma.LZMAFile(compressed, 'rb') as decoded:
        with tarfile.open(fileobj=decoded, mode='r|') as archive:
            for member in archive:
                name = member.name
                relative = PurePosixPath(name)
                need(relative.as_posix() == name and not relative.is_absolute() and '..' not in relative.parts,
                     'canonical original tar path')
                if member.isdir() and name == '.':
                    need(not root_seen and member.mode == 0o755 and member.size == 0,
                         'one exact original archive root directory')
                    root_seen = True
                    continue
                if member.isdir():
                    need(name in directories and name not in seen_dirs, 'only declared original directories')
                    (target / name).mkdir(parents=True, exist_ok=True)
                    seen_dirs.add(name)
                    continue
                need(member.isfile() and name in pins and name not in rows, 'every complete original file exactly once')
                pin = pins[name]
                mode = int(pin['mode'], 8) & 0o777
                need(member.size == pin['size'] and member.mode == mode, 'whole original file length and Git mode')
                path = target / name
                path.parent.mkdir(parents=True, exist_ok=True)
                digest, git, count = hashlib.sha256(), hashlib.sha1(b'blob ' + str(member.size).encode() + b'\0'), 0
                with archive.extractfile(member) as source, path.open('xb') as destination:
                    while block := source.read(1 << 20):
                        destination.write(block)
                        digest.update(block)
                        git.update(block)
                        count += len(block)
                path.chmod(mode)
                need(count == pin['size'] and git.hexdigest() == pin['sha'], 'complete original Git blob bytes')
                rows[name] = dict(bytes=count, sha256=digest.hexdigest(), git_blob_sha1=git.hexdigest(), mode=mode)
        while decoded.read(1 << 20):
            pass
    need(compressed.at == 6 and compressed.current is None and root_seen and set(rows) == set(pins),
         'all six fixed compressed parts, XZ EOF and all2829 complete files')
    need(sum(row['bytes'] for row in rows.values()) == 708963896, 'complete original byte denominator')
    _, matched, original = reader.inventory(target)
    need(not original['missing'] and not original['mismatched'] and len(matched) == 2829,
         'unchanged original reader accepts the complete physical restoration')
    report = dict(schema='heptatorch.original2829.fixed-library-stream-restore.v1',
        status='PASS_FULL_ORIGINAL2829_STREAM_AND_ORIGINAL_READER_ONLY', target=str(target),
        files=rows, file_count=len(rows), bytes=sum(row['bytes'] for row in rows.values()),
        fixed_XZ=index['archive'], library_parts=compressed.proof, original_reader=original,
        source_commit=reader.COMMIT, source_tree=reader.TREE,
        native_executed=False, Torch_executed=False, historical_qualification_transferred=False)
    (HERE / 'complete-restoration.json').write_bytes(encoded(report))
    print(json.dumps({key:report[key] for key in ('status', 'target', 'file_count', 'bytes')}), flush=True)


if __name__ == '__main__':
    main()
