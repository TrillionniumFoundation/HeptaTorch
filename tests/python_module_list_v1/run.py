"""Restore ModuleList sources and replay the complete finite execution record."""
import argparse
import base64
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import signal
import stat
import subprocess
import sys
import tarfile
import time

HERE = Path(__file__).resolve().parent

def pin(data): return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
def identity(path):
    info = path.lstat()
    assert stat.S_ISREG(info.st_mode) and not path.is_symlink()
    return {'physical': [info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_size,
                         info.st_mtime_ns, info.st_ctime_ns], **pin(path.read_bytes())}
def save(path, value):
    data = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with path.open('xb') as stream:
        stream.write(data); stream.flush(); os.fsync(stream.fileno())

def stage(output, name, command, expected_exit=0):
    folder = output / 'processes' / name
    folder.mkdir(parents=True, exist_ok=False)
    command = [str(item) for item in command]
    save(folder / 'request.json', {'argv': command, 'cwd': str(output), 'expected_exit': expected_exit})
    started = time.monotonic()
    process = subprocess.Popen(command, cwd=output, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    timed_out = False
    try: stdout, stderr = process.communicate(timeout=120)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(process.pid, signal.SIGKILL)
        stdout, stderr = process.communicate()
    for filename, data in [('stdout.bin', stdout), ('stderr.bin', stderr)]:
        with (folder / filename).open('xb') as stream:
            stream.write(data); stream.flush(); os.fsync(stream.fileno())
    terminal = {'exit_code': process.returncode, 'stdout_eof': True, 'stderr_eof': True,
                'process_stopped': process.poll() is not None, 'timed_out': timed_out,
                'elapsed_seconds': time.monotonic() - started, 'stdout': pin(stdout), 'stderr': pin(stderr)}
    save(folder / 'terminal.json', terminal)
    assert not timed_out and process.returncode == expected_exit and not stderr, (name, terminal)
    return {'name': name, 'terminal': terminal}

def restore(output):
    index = json.loads((HERE / 'archive/index.json').read_bytes())
    raw = bytearray()
    for row in index['parts']:
        data = (HERE / row['path']).read_bytes()
        assert pin(data) == row['encoded'] and row['offset'] == len(raw)
        chunk = base64.b64decode(data.strip(), validate=True)
        assert pin(chunk) == row['decoded']
        raw.extend(chunk)
    assert pin(raw) == index['archive']
    target = output / 'originals'
    target.mkdir()
    restored = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:xz') as archive:
        for member in archive.getmembers():
            name = PurePosixPath(member.name)
            assert member.isfile() and not name.is_absolute()
            assert name.as_posix() == member.name and all(x not in ('', '.', '..') for x in name.parts)
            assert member.name in index['originals'] and member.name not in restored
            old = index['originals'][member.name]
            data = archive.extractfile(member).read()
            assert member.size == len(data) == old['bytes'] and pin(data)['sha256'] == old['sha256']
            assert member.mode == stat.S_IMODE(old['physical'][3])
            path = target / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as stream:
                stream.write(data); stream.flush(); os.fsync(stream.fileno())
            path.chmod(member.mode)
            assert path.read_bytes() == data
            restored[member.name] = identity(path)
    assert set(restored) == set(index['originals']) and len(restored) == index['files']
    assert sum(row['bytes'] for row in restored.values()) == index['original_bytes']
    save(output / 'restored-identities.json', restored)
    return target, index, restored

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    output = args.output.resolve()
    assert output != HERE and HERE not in output.parents
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    public_before = {path.relative_to(HERE).as_posix(): identity(path)
                     for path in HERE.rglob('*') if path.is_file()}
    originals, index, restored = restore(output)
    python = [sys.executable, '-I', '-S', '-B']
    stages = []
    target = output / 'materialized/heptatorch'
    stages.append(stage(output, 'materialize', python + [originals / 'source/materialize.py',
        '--baseline', originals / 'baseline/bindings/python/heptatorch',
        '--class-source', originals / 'source/module_list.py', '--output', target]))
    assert (target / 'nn.py').read_bytes() == (HERE / 'production/nn.py').read_bytes()
    for path in target.glob('*.py'):
        assert path.read_bytes() == (originals / 'candidate/bindings/python/heptatorch' / path.name).read_bytes()
    stages.append(stage(output, 'replay-original-client', python + [originals / 'source/replay_native.py',
        '--root', originals, '--bindings', target, '--output', output / 'replay-original-client']))
    stages.append(stage(output, 'replay-alpha-client', python + [originals / 'source/replay_native.py',
        '--root', originals, '--bindings', originals / 'candidate-alpha/bindings/python/heptatorch',
        '--output', output / 'replay-alpha-client']))
    stages.append(stage(output, 'strict-Torch-comparison', python + [originals / 'source/compare_torch.py',
        '--root', originals, '--output', output / 'Torch-comparison'], expected_exit=1))
    compared = json.loads((output / 'Torch-comparison/report.json').read_bytes())
    assert compared['status'] == 'FAIL_DIFFERENTIAL' and compared['api_matched'] == 50
    assert compared['tensor_matched'] == 5
    assert [row['id'] for row in compared['tensor_results'] if not row['match']] == ['float64__gradients']
    for name in ('replay-original-client', 'replay-alpha-client'):
        report = json.loads((output / name / 'report.json').read_bytes())
        assert report['sessions'] == 6 and report['frames'] == 313
        assert report['all_requests_byte_identical'] and report['original_f64_chain_refusal_preserved']
    assert restored == {name: identity(originals / name) for name in restored}
    assert public_before == {path.relative_to(HERE).as_posix(): identity(path)
                             for path in HERE.rglob('*') if path.is_file()}
    report = {'schema': 'heptatorch.module-list.public-entry.v1',
              'status': 'PASS_MODULE_LIST_API_AND_RETAINED_OPEN_F64_CHAIN_RECORD',
              'api_reference_matches': 50, 'native_tensor_reference_matches': 5,
              'native_tensor_reference_cases': 6, 'remaining_tensor_failure': 'float64__gradients',
              'actual_recorded_sessions': 6, 'actual_recorded_frames': 313,
              'offline_replay_sessions': 12, 'offline_replay_frames': 626,
              'restored_files': index['files'], 'restored_bytes': index['original_bytes'],
              'all_originals_recovered': True, 'all_input_bytes_and_physical_identities_unchanged': True,
              'native_executed': False, 'Torch_executed': False, 'default_promoted': False,
              'full_neural_network_contract_closed': False, 'full_rewrite_complete': False,
              'processes': stages, 'elapsed_seconds': time.monotonic() - started}
    save(output / 'report.json', report)
    print(json.dumps({key: value for key, value in report.items() if key != 'processes'}, sort_keys=True))

if __name__ == '__main__':
    main()
