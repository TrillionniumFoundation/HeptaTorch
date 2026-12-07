#!/usr/bin/env python3
"""Archive one complete integrated execution without omitting native or observer bytes."""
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

PART_BYTES = 8 << 20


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


def archive(args):
    run = json.loads((args.native_run / 'run.json').read_bytes())
    assert run['status'] in ('SCOPED_PASS', 'FAIL')
    assert Path(run.get('native_output', args.native_run)) == args.native_run
    assert Path(run.get('observer_output', args.observers)) == args.observers
    assert all(args.output != root and root not in args.output.parents for root in (args.native_run, args.observers))
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {}
    for prefix, root in (('native-run', args.native_run), ('observers', args.observers)):
        if prefix == 'observers' and args.observers == args.native_run:
            continue
        for path in sorted(root.rglob('*')):
            assert not path.is_symlink()
            if path.is_file():
                sources[prefix + '/' + path.relative_to(root).as_posix()] = path
    pinned = json.loads((args.repository / 'tools/current_runtime/native_integration/input-pins.json').read_bytes())
    for relative, sha in pinned.items():
        path = args.repository / 'tools/current_runtime' / relative
        assert digest(path) == sha
        sources['executed-source/tools/current_runtime/' + relative] = path
    for absolute, sha in run.get('source_inputs', {}).items():
        path = Path(absolute)
        assert path.is_file() and not path.is_symlink() and digest(path) == sha
        if path.is_relative_to(args.repository):
            name = 'executed-source/' + path.relative_to(args.repository).as_posix()
        else:
            name = 'fixed-inputs/' + path.relative_to(path.anchor).as_posix()
        sources[name] = path
    for root in args.extra:
        assert root.exists() and not root.is_symlink()
        paths = [root] if root.is_file() else sorted(path for path in root.rglob('*') if path.is_file())
        for path in paths:
            assert not path.is_symlink()
            name = 'additional-receipts/' + root.name
            if root.is_dir():
                name += '/' + path.relative_to(root).as_posix()
            assert name not in sources
            sources[name] = path
    files = []
    for name, path in sorted(sources.items()):
        st = path.stat()
        files.append({'path': name, 'bytes': st.st_size, 'mode': stat.S_IMODE(st.st_mode),
                      'sha256': digest(path), 'original_path': str(path)})
    parts = Parts(args.output, args.compression)
    dictionary_bytes = getattr(args, 'xz_dictionary_mib', 4) << 20
    try:
        compressed_stream = gzip.GzipFile(fileobj=parts, mode='wb', filename='', mtime=0, compresslevel=6) if args.compression == 'gzip' else lzma.LZMAFile(parts, mode='wb', format=lzma.FORMAT_XZ, filters=[{'id': lzma.FILTER_LZMA2, 'preset': 3, 'dict_size': dictionary_bytes}])
        with compressed_stream as compressed:
            with tarfile.open(fileobj=compressed, mode='w|', format=tarfile.PAX_FORMAT) as tar:
                for row in files:
                    info = tarfile.TarInfo(row['path'])
                    info.size = row['bytes']; info.mode = row['mode']; info.mtime = 0
                    info.uid = info.gid = 0
                    with sources[row['path']].open('rb') as stream:
                        tar.addfile(info, stream)
    finally:
        parts.close()
    for row in files:
        path = sources[row['path']]
        assert path.stat().st_size == row['bytes'] and digest(path) == row['sha256']
        assert stat.S_IMODE(path.stat().st_mode) == row['mode']
    manifest = {'schema': 'heptatorch.native-integration-full-archive.v1',
                'native_run_status': run['status'], 'native_sha256': run.get('native_sha256'),
                'source_sha256': run.get('source_sha256'), 'required_suites': run['required_suites'],
                'native_run_json_sha256': digest(args.native_run / 'run.json'),
                'compression': args.compression, 'archive_bytes': parts.bytes, 'archive_sha256': parts.sha.hexdigest(),
                'compression_settings': {'lzma2_preset': 3, 'dictionary_bytes': dictionary_bytes}
                    if args.compression == 'xz' else {'gzip_level': 6},
                'part_maximum_bytes': PART_BYTES,
                'parts': [{'path': path.name, 'bytes': path.stat().st_size, 'sha256': digest(path)}
                          for path in parts.paths],
                'files': files, 'original_inputs_unchanged_after_archive': True,
                'canonical_credit': False, 'full_pytorch_rewrite_complete': False}
    save(args.output / 'manifest.json', manifest)
    receipt = verify(args.output, manifest)
    save(args.output / 'verification.json', receipt)
    print(json.dumps(receipt, sort_keys=True))


def main():
    if sys.flags.optimize:
        raise ValueError('archive assertions must remain enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--compression', choices=('xz', 'gzip'), default='xz')
    p.add_argument('--xz-dictionary-mib', type=int, choices=(4, 8, 16, 32, 64), default=4,
                   help='XZ dictionary for repeated native builds; larger values use more memory. Default: 4 MiB')
    p.add_argument('--verify', type=lambda value: Path(value).absolute(),
                   help='Verify an existing multipart evidence directory without native execution')
    for name in ('native-run', 'observers', 'repository', 'output'):
        p.add_argument('--' + name, type=lambda value: Path(value).absolute())
    p.add_argument('--extra', type=lambda value: Path(value).absolute(), action='append', default=[])
    args = p.parse_args()
    if args.verify:
        assert not args.extra and all(getattr(args, name) is None for name in
                                      ('native_run', 'observers', 'repository', 'output'))
        result = verify(args.verify, json.loads((args.verify / 'manifest.json').read_bytes()))
        print(json.dumps(result, sort_keys=True))
    else:
        assert all(getattr(args, name) is not None for name in ('native_run', 'observers', 'repository', 'output'))
        archive(args)


if __name__ == '__main__':
    main()
