"""Restore all ModuleDict attempts and verify the final ordinary API increment."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time

def pin(raw): return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
def identity(path):
    s = path.lstat()
    assert path.is_file() and not path.is_symlink()
    return {**pin(path.read_bytes()), 'physical': [s.st_dev, s.st_ino, s.st_mode,
            s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]}
def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write((json.dumps(value, sort_keys=True, indent=2) + '\n').encode())
        f.flush(); os.fsync(f.fileno())
def read(path): return json.loads(path.read_bytes())

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    package = Path(__file__).resolve().parent
    manifest = read(package / 'manifest.json')
    files = sorted(p for p in package.rglob('*') if p.is_file() and p != package / 'manifest.json')
    assert {p.relative_to(package).as_posix() for p in files} == {r['path'] for r in manifest['files']}
    for row in manifest['files']:
        path = package / row['path']
        assert not path.is_symlink() and pin(path.read_bytes()) == {k: row[k] for k in ('bytes', 'sha256')}
        assert path.stat().st_mode & 0o777 == row['mode']
    public_before = {str(p): identity(p) for p in files + [package / 'manifest.json']}
    spec = importlib.util.spec_from_file_location('module_dict_final_recover', package / 'recover.py')
    recovery_module = importlib.util.module_from_spec(spec); spec.loader.exec_module(recovery_module)
    args.output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    root = args.output / 'originals'
    recovery = recovery_module.recover(package, root)
    save(args.output / 'recovery.json', recovery)
    recovery_derivation = read(package / 'evidence/recover-derivation.json')
    old_recover = (root / recovery_derivation['before_in_capsule']).read_bytes()
    new_recover = (package / 'recover.py').read_bytes()
    assert pin(old_recover) == recovery_derivation['before'] and pin(new_recover) == recovery_derivation['after']
    inverse_recover = new_recover.decode()
    for edit in reversed(recovery_derivation['edits']):
        assert inverse_recover.count(edit['new']) == edit['count']
        inverse_recover = inverse_recover.replace(edit['new'], edit['old'])
    assert inverse_recover.encode() == old_recover and recovery_derivation['complete_inverse']
    assert (package / 'run.py').read_bytes() == (root / 'source/public_run_v2.py').read_bytes()
    original_paths = sorted(p for p in root.rglob('*') if p.is_file())
    original_before = {str(p): identity(p) for p in original_paths}
    phases = []
    def execute(label, argv, expected_exit=0):
        folder = args.output / 'processes' / label; folder.mkdir(parents=True)
        save(folder / 'request.json', {'argv': argv, 'cwd': str(args.output),
                                     'timeout_seconds': 300, 'expected_exit': expected_exit, 'shell': False})
        begin = time.monotonic(); timed_out = False
        with (folder / 'stdout.bin').open('xb') as out, (folder / 'stderr.bin').open('xb') as err:
            child = subprocess.Popen(argv, cwd=args.output, stdin=subprocess.DEVNULL, stdout=out, stderr=err)
            try: code = child.wait(timeout=300)
            except subprocess.TimeoutExpired:
                timed_out = True; child.kill(); code = child.wait()
            out.flush(); err.flush(); os.fsync(out.fileno()); os.fsync(err.fileno())
        terminal = {'exit_code': code, 'expected_exit': expected_exit, 'elapsed_seconds': time.monotonic()-begin,
                    'process_stopped': child.poll() is not None, 'timed_out': timed_out,
                    'stdout_eof': True, 'stderr_eof': True,
                    'stdout': pin((folder / 'stdout.bin').read_bytes()),
                    'stderr': pin((folder / 'stderr.bin').read_bytes())}
        save(folder / 'terminal.json', terminal); phases.append({'label': label, **terminal})
        assert code == expected_exit and not timed_out and terminal['stderr']['bytes'] == 0, label
    def historical_terminal(name, expected_exit):
        folder = root / name; terminal = read(folder / 'terminal.json')
        assert terminal['exit_code'] == expected_exit and terminal['process_stopped'] and not terminal['timed_out']
        assert terminal['stdout_eof'] and terminal['stderr_eof']
        assert pin((folder / 'stdout.bin').read_bytes()) == terminal['stdout']
        assert pin((folder / 'stderr.bin').read_bytes()) == terminal['stderr'] and terminal['stderr']['bytes'] == 0
    for name in ('native-control-v1', 'native-control-v2', 'native-control-v3',
                 'replay-control-v1', 'replay-control-v2', 'comparison-control-v1', 'comparison-control-v2',
                 'materialize-control-v2', 'length-current-control-v2'):
        historical_terminal(name, 0)
    historical_terminal('length-baseline-control-v1', 1)
    historical_terminal('development-v1/public-control', 0)

    derivations = ('length-class-derivation-v2', 'length-materializer-derivation-v2',
                   'length-comparer-derivation-v2', 'length-reader-derivation-v2', 'length-sealer-derivation-v2')
    for label in derivations:
        row = read(root / 'review' / (label + '.json'))
        before = (root / row['before_path']).read_bytes()
        after = (root / row['after_path']).read_bytes()
        assert pin(before) == row['before'] and pin(after) == row['after']
        forward = before.decode()
        for edit in row['edits']:
            assert forward.count(edit['old']) == edit['count']
            forward = forward.replace(edit['old'], edit['new'])
        assert forward.encode() == after
        inverse = after.decode()
        for edit in reversed(row['edits']):
            assert inverse.count(edit['new']) == edit['count']
            inverse = inverse.replace(edit['new'], edit['old'])
        assert inverse.encode() == before and row['complete_inverse']
    old_profile = (root / 'plans/native-profile-v1.json').read_bytes()
    new_profile = (root / 'plans/native-profile-v2.json').read_bytes()
    derivation = read(root / 'review/length-profile-derivation-v2.json')
    assert pin(old_profile) == derivation['before'] and pin(new_profile) == derivation['after']
    inverse_profile = json.loads(new_profile)
    assert inverse_profile['bindings']['nn.py'] == derivation['new']
    inverse_profile['bindings']['nn.py'] = derivation['old']
    assert (json.dumps(inverse_profile, sort_keys=True, indent=2) + '\n').encode() == old_profile

    python = [sys.executable, '-I', '-S', '-B']
    execute('frozen-first-public-entry', python + [str(root / 'development-v1/public-package/run.py'),
            '--output', str(args.output / 'first-public-reproduction')])
    first = read(args.output / 'first-public-reproduction/report.json')
    assert first['status'] == 'PASS' and first['recorded_sessions_replayed'] == 16 and first['recorded_frames_replayed'] == 910
    assert first['original_two_attribute_errors_preserved'] and first['comparisons'] == 11342
    execute('current-source-inverse', python + [str(root / 'source/materialize_v2.py')])
    for label, bindings, directory, expected in (
        ('original-length-controls', 'candidate', 'length-baseline-v1', 1),
        ('current-length-controls', 'candidate-v2', 'length-current-v2', 0)):
        execute(label, python + [str(root / 'source/update_len_controls.py'), '--bindings',
                str(root / bindings / 'bindings/python/heptatorch'), '--upstream', str(root / 'upstream/container.py'),
                '--output', str(args.output / label)], expected_exit=expected)
        actual = read(args.output / label / 'report.json'); original = read(root / directory / 'report.json')
        for key in ('cases', 'passed', 'total', 'candidate_nn', 'fixed_container', 'complete_update_function',
                    'complete_update_AST_sha256', 'status'):
            assert actual[key] == original[key], (label, key)
        assert actual['passed'] == (1 if expected else 4) and actual['total'] == 4
        assert not actual['Torch_executed'] and not actual['native_executed']
    execute('current-wire-replay', python + [str(root / 'source/replay_current.py'),
            '--root', str(root), '--output', str(args.output / 'current-wire-replay')])
    execute('current-Torch-comparison', python + [str(root / 'source/compare_torch_v2.py'),
            '--root', str(root), '--output', str(args.output / 'current-Torch-comparison')])
    replay = read(args.output / 'current-wire-replay/report.json')
    comparison = read(args.output / 'current-Torch-comparison/report.json')
    assert replay['sessions'] == 8 and replay['frames'] == 474
    assert comparison['status'] == 'PASS' and comparison['passed_api'] == 71 and comparison['passed_tensor'] == 8
    assert comparison['comparisons'] == 11342 and not comparison['differences']
    assert (args.output / 'current-wire-replay/report.json').read_bytes() == (root / 'replay-v2/report.json').read_bytes()
    assert (args.output / 'current-Torch-comparison/report.json').read_bytes() == (root / 'comparison-v2/report.json').read_bytes()
    assert (package / 'bindings/python/heptatorch/nn.py').read_bytes() == (root / 'candidate-v2/bindings/python/heptatorch/nn.py').read_bytes()
    assert (package / 'source/module_dict.py').read_bytes() == (root / 'source/module_dict_v2.py').read_bytes()
    assert public_before == {str(p): identity(p) for p in files + [package / 'manifest.json']}
    assert original_before == {str(p): identity(p) for p in original_paths}
    result = {'schema': 'heptatorch.module-dict.public-reproduction.v2', 'status': 'PASS',
              'originals': recovery['originals'], 'original_bytes': recovery['original_bytes'],
              'api_cases': 71, 'tensor_cases': 8, 'comparisons': 11342, 'differences': 0,
              'length_callback_controls': 4, 'old_length_failures_preserved': 3,
              'recorded_sessions_replayed': 24, 'recorded_frames_replayed': 1384,
              'current_native_sessions': 8, 'current_native_frames': 474, 'acyclic_controls': 4,
              'old_two_attribute_errors_preserved': True, 'old_thirteen_file_package_preserved': True,
              'old_classes_AST_unchanged': 9, 'current_nn': pin((package / 'bindings/python/heptatorch/nn.py').read_bytes()),
              'new_native_execution': False, 'new_Torch_capture': False, 'HIA_changed': False,
              'public_real_fill_method_added': False, 'complete_installed_distribution_qualification': False,
              'source33_qualified': False, 'original35_qualified': False, 'default_promoted': False,
              'full_rewrite_complete': False, 'all_public_and_restored_inputs_unchanged': True,
              'elapsed_seconds': time.monotonic()-started, 'phases': phases}
    save(args.output / 'report.json', result)
    print(json.dumps(result))

if __name__ == '__main__': main()
