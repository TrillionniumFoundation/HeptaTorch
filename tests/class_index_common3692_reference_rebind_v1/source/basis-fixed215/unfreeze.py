#!/usr/bin/env python3
"""Restore complete CI evidence using only immutable packet files."""
import argparse
import hashlib
import importlib.util
import io
import json
import lzma
from pathlib import Path
import stat
import tarfile

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('fixed215_unfreeze_common', HERE / 'common.py')
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
need = common.need

class Parts(io.RawIOBase):
    def __init__(self, root, rows):
        self.root, self.rows, self.index, self.current = root, rows, 0, None
        self.hash = hashlib.sha256()
        self.count = 0
    def readable(self):
        return True
    def readinto(self, destination):
        while self.index < len(self.rows):
            if self.current is None:
                self.current = (self.root / self.rows[self.index]['path']).open('rb')
            count = self.current.readinto(destination)
            if count:
                self.hash.update(memoryview(destination)[:count])
                self.count += count
                return count
            self.current.close()
            self.current = None
            self.index += 1
        return 0
    def close(self):
        if self.current is not None:
            self.current.close()
        super().close()

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--manifest-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, 'assertions enabled')
    package = args.package.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    raw = common.read(package / 'archive.json')
    need(common.bytes_pin(raw)['sha256'] == args.manifest_sha256, 'complete caller-pinned archive manifest')
    archive = json.loads(raw)
    files = json.loads(common.read(package / 'files.json', archive['files_manifest']))
    need(files['file_count'] == archive['file_count'] == len(files['files'])
         and files['logical_bytes'] == archive['logical_bytes'], 'complete physical member population')
    names = [row['path'] for row in files['files']]
    need(names == sorted(set(names)), 'every exact unique complete member')
    inputs = {}
    for row in archive['parts']:
        path = package / common.safe(row['path'])
        found = common.identity(path)
        need(common.simple(found) == common.simple(row), 'whole immutable compressed part')
        inputs[str(path)] = found
    source = Parts(package, archive['parts'])
    checked = []
    with io.BufferedReader(source, buffer_size=common.CHUNK) as packed:
        with lzma.LZMAFile(packed, 'rb') as decoded:
            with tarfile.open(fileobj=decoded, mode='r|') as tar:
                for index, member in enumerate(tar):
                    need(index < len(files['files']), 'no extra physical member')
                    wanted = files['files'][index]
                    need(member.isfile() and member.name == wanted['path']
                         and member.size == wanted['bytes'] and member.mode == wanted['mode']
                         and member.uid == member.gid == 0 and member.mtime == 0
                         and member.uname == member.gname == '', 'exact whole canonical member and original mode')
                    path = output / common.safe(member.name)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    h = hashlib.sha256()
                    size = 0
                    original = tar.extractfile(member)
                    need(original is not None, 'complete physical member source')
                    with original, path.open('xb') as target:
                        while block := original.read(common.CHUNK):
                            h.update(block)
                            size += len(block)
                            target.write(block)
                    need(dict(bytes=size, sha256=h.hexdigest()) == common.simple(wanted), 'every entire original byte')
                    path.chmod(wanted['mode'])
                    restored = common.identity(path)
                    need(common.simple(restored) == common.simple(wanted) and restored['mode'] == wanted['mode'],
                         'all physically restored bytes and captured original modes reread')
                    checked.append(dict(path=member.name, mode=restored['mode'], **common.simple(restored)))
            while block := decoded.read(common.CHUNK):
                need(not any(block), 'only canonical zero tar padding after the complete member census')
        while packed.read(common.CHUNK):
            pass
    need(dict(bytes=source.count, sha256=source.hash.hexdigest()) == archive['compressed_archive'],
         'all compressed archive bytes consumed through complete EOF')
    need(len(checked) == archive['file_count']
         and sum(row['bytes'] for row in checked) == archive['logical_bytes'], 'all original physical files recovered')
    common.unchanged(inputs)
    result = dict(status='PASS_COMPLETE_CAPTURED_BYTES_AND_ORIGINAL_MODES_FROM_PACKET_ONLY',
        files=len(checked), logical_bytes=archive['logical_bytes'], members=checked,
        original_absolute_paths_read=False, qualification_replayed=False,
        native_executed=False, Torch_executed=False)
    common.save(output.parent / (output.name + '-restore-report.json'), result)
    print(json.dumps({key: result[key] for key in ('status', 'files', 'logical_bytes')}), flush=True)

if __name__ == '__main__':
    main()
