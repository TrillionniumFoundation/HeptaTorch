#!/usr/bin/env python3
"""Preserve the original failed native trials without treating them as a pass."""
import hashlib
import io
import json
import lzma
from pathlib import Path
import stat
import tarfile

BASE = Path('/tmp/heptatorch-20261208')
OUT = BASE / 'archives/leaky-development'
NAMES = (
    'leaky-ci3', 'leaky-ci4', 'leaky-diag-new-direct', 'leaky-diag-new-view',
    'leaky-diag-old-neg-view', 'leaky-native1', 'leaky-native2', 'leaky-native3',
    'leaky-predecessor', 'leaky-qualification1', 'leaky-qualification2',
    'leaky-round27-collision', 'leaky-source1', 'leaky-source2', 'leaky-source3',
)
ROOTS = {name: BASE / name for name in NAMES}
ROOTS['executed-leaky-source'] = BASE / 'HeptaTorch/tools/current_runtime/leaky_relu_f32'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


class Sink(io.RawIOBase):
    def __init__(self):
        self.digest = hashlib.sha256()
        self.size = 0
    def writable(self):
        return True
    def write(self, raw):
        self.digest.update(raw)
        self.size += len(raw)
        return len(raw)


def main():
    files, directories = {}, {}
    for prefix, root in ROOTS.items():
        assert root.is_dir() and not root.is_symlink(), str(root)
        for path in [root] + sorted(root.rglob('*')):
            relative = path.relative_to(root).as_posix()
            name = prefix if relative == '.' else prefix + '/' + relative
            info = path.lstat()
            assert not path.is_symlink(), str(path)
            if stat.S_ISDIR(info.st_mode):
                directories[name] = stat.S_IMODE(info.st_mode)
            else:
                assert stat.S_ISREG(info.st_mode), str(path)
                files[name] = {'path': path, 'bytes': info.st_size,
                               'mode': stat.S_IMODE(info.st_mode), 'sha256': sha(path)}
    manifest = {'schema': 'heptatorch.leaky-development-archive.v1',
                'status': 'FAILED_DEVELOPMENT_EVIDENCE_ONLY',
                'runtime_qualified': False, 'canonical_credit': False,
                'full_pytorch_rewrite_complete': False,
                'base_git_commit': '4d37bd44a564aa9727489e32f711596d83b7d51b',
                'file_count': len(files), 'total_bytes': sum(row['bytes'] for row in files.values()),
                'roots': {name: str(root) for name, root in ROOTS.items()},
                'files': [{**{key: value for key, value in row.items() if key != 'path'}, 'path': name}
                          for name, row in sorted(files.items())]}
    raw = (json.dumps(manifest, indent=2, sort_keys=True) + '\n').encode()
    manifest_path = OUT / 'failed-development-manifest.json'
    with manifest_path.open('xb') as stream:
        stream.write(raw)
    print(json.dumps({'phase': 'manifest', 'files': len(files), 'bytes': manifest['total_bytes']}), flush=True)

    def validate():
        for row in files.values():
            path = row['path']; info = path.lstat()
            assert stat.S_ISREG(info.st_mode) and info.st_size == row['bytes']
            assert stat.S_IMODE(info.st_mode) == row['mode'] and sha(path) == row['sha256'], str(path)

    def write(sink):
        with lzma.LZMAFile(sink, 'w', format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=6) as compressed:
            with tarfile.open(fileobj=compressed, mode='w|', format=tarfile.USTAR_FORMAT) as archive:
                for name in sorted(set(files) | set(directories)):
                    info = tarfile.TarInfo(name)
                    info.uid = info.gid = info.mtime = 0
                    info.uname = info.gname = ''
                    if name in directories:
                        info.type = tarfile.DIRTYPE; info.mode = directories[name]
                        archive.addfile(info)
                    else:
                        row = files[name]
                        info.type = tarfile.REGTYPE; info.mode = row['mode']; info.size = row['bytes']
                        with row['path'].open('rb') as stream:
                            archive.addfile(info, stream)
                info = tarfile.TarInfo('MANIFEST.json')
                info.mode = 0o644; info.size = len(raw)
                archive.addfile(info, io.BytesIO(raw))

    validate()
    output = OUT / 'failed-development.tar.xz'
    with output.open('xb') as stream:
        write(stream)
    print(json.dumps({'phase': 'archive', 'bytes': output.stat().st_size, 'sha256': sha(output)}), flush=True)
    seen_files, seen_directories = set(), set()
    with tarfile.open(output, 'r|xz') as archive:
        for entry in archive:
            assert entry.uid == entry.gid == entry.mtime == 0
            if entry.name == 'MANIFEST.json':
                assert archive.extractfile(entry).read() == raw
            elif entry.isdir():
                assert entry.name in directories and entry.name not in seen_directories
                assert entry.mode == directories[entry.name]
                seen_directories.add(entry.name)
            else:
                assert entry.isfile() and entry.name in files and entry.name not in seen_files
                row = files[entry.name]
                assert entry.size == row['bytes'] and entry.mode == row['mode']
                with archive.extractfile(entry) as stream:
                    assert hashlib.file_digest(stream, 'sha256').hexdigest() == row['sha256'], entry.name
                seen_files.add(entry.name)
    assert seen_files == files.keys() and seen_directories == directories.keys()
    full_stream = Sink()
    with lzma.open(output, 'rb') as stream:
        while data := stream.read(1 << 20):
            full_stream.write(data)
    repeated = Sink()
    write(repeated)
    assert repeated.size == output.stat().st_size and repeated.digest.hexdigest() == sha(output)
    validate()
    report = {'schema': 'heptatorch.leaky-development-archive-verification.v1',
              'status': 'PASS_ARCHIVE_INTEGRITY_ONLY', 'runtime_qualified': False,
              'archive_bytes': output.stat().st_size, 'archive_sha256': sha(output),
              'manifest_sha256': hashlib.sha256(raw).hexdigest(),
              'archived_files': len(seen_files), 'archived_directories': len(seen_directories),
              'uncompressed_source_bytes': manifest['total_bytes'],
              'uncompressed_tar_bytes': full_stream.size,
              'uncompressed_tar_sha256': full_stream.digest.hexdigest(),
              'every_file_size_mode_sha256_verified': True,
              'source_files_unchanged': True, 'full_xz_integrity_checked': True,
              'second_generation_byte_identical': True,
              'archive_creator_sha256': sha(Path(__file__)),
              'full_pytorch_rewrite_complete': False}
    with (OUT / 'failed-development-verification.json').open('x') as stream:
        stream.write(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
