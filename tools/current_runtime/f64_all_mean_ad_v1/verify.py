"""Verify/restore complete finite-mean originals and optionally reproduce them."""
import argparse
import base64
import hashlib
import json
import lzma
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tarfile
import time
import zlib


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def identity(path):
    assert not path.is_symlink()
    s = path.stat()
    assert stat.S_ISREG(s.st_mode)
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def read_stable(path):
    before = identity(path)
    raw = path.read_bytes()
    assert identity(path) == before and len(raw) == before[4]
    return raw, before


def check(raw, row):
    assert len(raw) == row['bytes'] and sha(raw) == row['sha256']


def safe(root, relative):
    p = Path(relative)
    assert not p.is_absolute() and '..' not in p.parts and p.parts
    target = root / p
    assert root.resolve() in target.resolve().parents
    return target


def assemble(root, spec, destination):
    digest, count = hashlib.sha256(), 0
    with destination.open('xb') as stream:
        for row in spec['parts']:
            raw, _ = read_stable(safe(root, row['path']))
            check(raw, row)
            assert raw.endswith(b'\n')
            data = base64.b64decode(raw[:-1], validate=True)
            assert base64.b64encode(data) + b'\n' == raw
            assert len(data) == row['decoded_bytes'] and sha(data) == row['decoded_sha256']
            stream.write(data)
            digest.update(data)
            count += len(data)
    assert count == spec['bytes'] and digest.hexdigest() == spec['sha256']


class XzReader:
    def __init__(self, path):
        self.stream = path.open('rb')
        self.decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
        self.pending = b''
        self.done = False
        self.hash = hashlib.sha256()
        self.count = 0

    def read(self, size):
        assert size >= 0
        while len(self.pending) < size and not self.done:
            data = self.stream.read(65536) if self.decoder.needs_input else b''
            if self.decoder.needs_input and not data:
                raise EOFError('incomplete XZ stream')
            expanded = self.decoder.decompress(data, max_length=65536)
            self.hash.update(expanded)
            self.count += len(expanded)
            self.pending += expanded
            if self.decoder.eof:
                assert self.decoder.check == lzma.CHECK_CRC64
                assert not self.decoder.unused_data and self.stream.read(1) == b''
                self.done = True
        result, self.pending = self.pending[:size], self.pending[size:]
        return result

    def drain(self):
        while self.read(65536):
            pass
        assert self.done and not self.pending
        self.stream.close()


def verify_archive(archive, index, spec, restored):
    expected = {row['path']: row for row in index['members']}
    assert len(expected) == index['members_count']
    seen = set()
    reader = XzReader(archive)
    actual_bytes = 0
    with tarfile.open(fileobj=reader, mode='r|') as tar:
        for header in tar:
            assert header.isfile() and header.name in expected and header.name not in seen
            row = expected[header.name]
            assert header.size == row['bytes'] and header.mode == row['mode']
            assert row['mode'] & ~0o777 == 0
            source = tar.extractfile(header)
            digest, count = hashlib.sha256(), 0
            output = None
            if restored is not None:
                path = safe(restored, header.name)
                path.parent.mkdir(parents=True, exist_ok=True)
                output = path.open('xb')
            try:
                while True:
                    data = source.read(1048576)
                    if not data:
                        break
                    digest.update(data)
                    count += len(data)
                    if output:
                        output.write(data)
            finally:
                if output:
                    output.close()
            assert count == row['bytes'] and digest.hexdigest() == row['sha256']
            if restored is not None:
                path.chmod(row['mode'])
                raw, _ = read_stable(path)
                check(raw, row)
                assert stat.S_IMODE(path.stat().st_mode) == row['mode']
            actual_bytes += count
            seen.add(header.name)
    reader.drain()
    assert seen == set(expected) and actual_bytes == index['original_bytes']
    assert reader.count == spec['tar_bytes'] and reader.hash.hexdigest() == spec['tar_sha256']
    return dict(original_members=len(seen), original_bytes=actual_bytes,
                single_complete_xz_crc64=True, tar_sha256=reader.hash.hexdigest(),
                all_original_bytes_and_modes_verified=True, restored=restored is not None,
                restored_identity='new physical files; historical identities remain recorded only')


def replay(restored, output):
    task = restored / 'task'
    basis = restored / 'basis'
    candidate = output / 'candidate'
    controls = output / 'processes'
    controls.mkdir()
    for original, relative in [(basis/'tools/build.py', 'tools/current_runtime/build.py'),
                               (basis/'tools/inspect_stack.py', 'tools/stack_budget/inspect_stack.py')]:
        target = candidate / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(original, target)
    stages = []

    def run(name, command, timeout=1200):
        command = [str(value) for value in command]
        receipt = controls / name
        wrapped = [sys.executable, '-I', '-S', '-B', str(task/'execute_command.py'),
                   '--output', str(receipt), '--cwd', str(output), '--timeout', str(timeout), '--'] + command
        result = subprocess.run(wrapped, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout+45)
        (controls/(name+'.controller.stdout')).write_bytes(result.stdout)
        (controls/(name+'.controller.stderr')).write_bytes(result.stderr)
        assert result.returncode == 0, name
        terminal = json.loads((receipt/'terminal.json').read_bytes())
        assert terminal['exit_code'] == 0 and not terminal['timed_out'] and terminal['all_inputs_unchanged']
        stages.append(dict(name=name, elapsed_seconds=terminal['elapsed_seconds'], exit_code=0))

    py = [sys.executable, '-I', '-S', '-B']
    source = candidate/'tools/current_runtime/source'
    run('materialize', py + [task/'source/materialize.py', '--basis-source', basis/'source',
        '--basis-build', basis/'strict-build/build.json', '--builder', candidate/'tools/current_runtime/build.py',
        '--delta', task/'delta-v4', '--output', source])
    original = task/'candidate-v4/tools/current_runtime/source'
    for path in original.rglob('*'):
        if path.is_file() and path.name != 'materialization.json':
            assert path.read_bytes() == (source/path.relative_to(original)).read_bytes()
    native = output/'native'
    run('cold', py + [candidate/'tools/current_runtime/build.py', '--manifest', source/'manifest.json',
        '--source-root', source, '--compiler', basis/'toolchain/stack-module-compiler',
        '--linker', basis/'toolchain/stack-linker-session', '--output', native])
    image = native/'heptatorch'
    image_sha = '7cf5f7b088a2a97d7515bbf910b5addaa547e145ded6d74b8c84e6580c887bae'
    assert sha(image.read_bytes()) == image_sha
    build = json.loads((native/'build.json').read_bytes())
    assert build['status'] == 'PASS_NATIVE_BUILD_ONLY' and not build['objects_reused']
    assert len(build['processes']) == 32 and all(p['exit_code'] == 0 and p['stdout_EOF'] and p['stderr_EOF'] for p in build['processes'])
    run('mean41', py + [task/'tests/run_mean.py', '--binary', image, '--sha256', image_sha,
        '--bindings', task/'frozen/bindings/python', '--output', output/'mean41'], 600)
    test_root = output/'regression-root'
    test_root.mkdir()
    shutil.copyfile(task/'execute_command.py', test_root/'execute_command.py')
    shutil.copytree(task/'frozen/bindings', test_root/'frozen/bindings')
    specifications = json.loads((task/'frozen/regression-inputs.json').read_bytes())
    mappings = []
    for row in specifications:
        script = task/'frozen/regressions'/row['name']/'run.py'
        assert sha(script.read_bytes()) == row['sha256']
        mappings.append(dict(before=row['path'], after=str(script), sha256=row['sha256']))
        row['path'] = str(script)
    (test_root/'frozen/regression-inputs.json').write_bytes(encoded(specifications))
    (test_root/'path-rebinding.json').write_bytes(encoded(dict(exact_test_sources_unchanged=True, mappings=mappings)))
    run('regressions168', py + [task/'tests/run_regressions.py', '--root', test_root,
        '--binary', image, '--sha256', image_sha, '--output', output/'regressions168'])
    for name, total in [('mean41', 41), ('regressions168', 168)]:
        report = json.loads((output/name/'report.json').read_bytes())
        assert report['status'] == 'PASS' and report['passed'] == report['total'] == total
    return dict(status='PASS_NEW_COLD_AND_209_FINITE_TESTS', stages=stages, native_sha256=image_sha,
                independent_peer_10='separate frozen peer publication, not rerun here',
                source33_qualified=False, original35_qualified=False, default_qualified=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--package', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--restore', action='store_true')
    parser.add_argument('--replay', action='store_true')
    parser.add_argument('--local-archive', type=Path)
    parser.add_argument('--local-index', type=Path)
    parser.add_argument('--local-seal', type=Path)
    args = parser.parse_args()
    assert not args.output.exists() and (not args.replay or args.restore)
    args.output.mkdir(parents=True)
    started = time.monotonic()
    before = {}
    public_rows = []
    local = args.local_archive is not None
    if local:
        assert args.local_index is not None and args.local_seal is not None
        for path in (args.local_archive, args.local_index, args.local_seal):
            before[str(path)] = identity(path)
        seal = json.loads(args.local_seal.read_bytes())
        archive = args.local_archive
        digest, count = hashlib.sha256(), 0
        with archive.open('rb') as stream:
            while True:
                chunk = stream.read(1048576)
                if not chunk:
                    break
                digest.update(chunk)
                count += len(chunk)
        assert count == seal['archive']['bytes'] and digest.hexdigest() == seal['archive']['sha256']
        index_raw, _ = read_stable(args.local_index)
        check(index_raw, seal['index'])
        spec = seal
    else:
        assert args.local_index is None and args.local_seal is None
        root = args.package.resolve()
        manifest_raw, physical = read_stable(root/'publication-manifest.json')
        before[str(root/'publication-manifest.json')] = physical
        manifest = json.loads(manifest_raw)
        public_rows = manifest['files']
        for row in public_rows:
            path = safe(root, row['path'])
            raw, physical = read_stable(path)
            check(raw, row)
            before[str(path)] = physical
        payload = json.loads((root/'payload-manifest.json').read_bytes())
        archive = args.output/'complete-originals.tar.xz'
        assemble(root, payload['archive'], archive)
        compressed_index = args.output/'complete-originals-index.json.gz'
        assemble(root, payload['index_compressed'], compressed_index)
        decoder = zlib.decompressobj(31)
        index_raw = decoder.decompress(compressed_index.read_bytes()) + decoder.flush()
        assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
        check(index_raw, payload['index'])
        (args.output/'complete-originals-index.json').write_bytes(index_raw)
        spec = payload['archive']
    index = json.loads(index_raw)
    restored = args.output/'restored' if args.restore else None
    if restored is not None:
        restored.mkdir()
    result = verify_archive(archive, index, spec, restored)
    if not local:
        import importlib.util
        observer_spec = importlib.util.spec_from_file_location('payload_sdk', args.package.resolve()/'verification/verify_payload_observations.py')
        observer_module = importlib.util.module_from_spec(observer_spec)
        observer_spec.loader.exec_module(observer_module)
        result['git_payload_observations'] = observer_module.verify(args.package.resolve())
    if args.replay:
        result['replay'] = replay(restored, args.output)
    assert all(identity(Path(path)) == physical for path, physical in before.items())
    for row in public_rows:
        raw, _ = read_stable(safe(args.package.resolve(), row['path']))
        check(raw, row)
    result.update(status='PASS_COMPLETE_CUSTODY_ONLY' if not args.replay else 'PASS_COMPLETE_CUSTODY_AND_FINITE_REPLAY',
                  public_package_verified=not local, all_inputs_physically_unchanged=True,
                  elapsed_seconds=time.monotonic()-started,
                  source33_qualified=False, original35_qualified=False, default_qualified=False,
                  full_pytorch_rewrite_complete=False)
    (args.output/'report.json').write_bytes(encoded(result))
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
