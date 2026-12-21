"""Recover and replay the complete finite ParameterList/ParameterDict increment."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
IMAGE = {'bytes': 14041088, 'sha256': 'a3694c00ff6b36d35fd0878da80bc23ab436df922db04a381689753f68eabae2'}
FINAL_NN = {'bytes': 30446, 'sha256': '034362afb664cfb9100533a1e17b59d4e1ec4ee008b426d04ce63c57e88e4049'}

def pin(raw): return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
def encode(value): return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw); stream.flush(); os.fsync(stream.fileno())
def identity(path):
    raw = path.read_bytes(); s = path.stat()
    return {**pin(raw), 'physical': [s.st_dev, s.st_ino, s.st_mode, s.st_nlink,
                                  s.st_size, s.st_mtime_ns, s.st_ctime_ns]}
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module
def copy_exact(source, target):
    raw = source.read_bytes(); save(target, raw); target.chmod(source.stat().st_mode & 0o777)
    assert target.read_bytes() == raw
def assert_inverse(root, report_path, before_path, after_path):
    report = json.loads((root / report_path).read_bytes())
    before, after = (root / before_path).read_bytes(), (root / after_path).read_bytes()
    assert pin(before) == report['before'] and pin(after) == report['after']
    forward = before.decode()
    for edit in report['edits']:
        assert forward.count(edit['old']) == edit.get('count', 1)
        forward = forward.replace(edit['old'], edit['new'])
    assert forward.encode() == after
    inverse = after.decode()
    for edit in reversed(report['edits']):
        assert inverse.count(edit['new']) == edit.get('count', 1)
        inverse = inverse.replace(edit['new'], edit['old'])
    assert inverse.encode() == before

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--image', type=Path, help='Optionally execute the same pinned native image once more.')
    args = ap.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    output = args.output.resolve(); output.mkdir(parents=True, exist_ok=False)
    manifest = json.loads((HERE / 'manifest.json').read_bytes())
    listed = {row['path'] for row in manifest['files']}
    assert len(listed) == len(manifest['files'])
    actual = {p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}
    assert actual == listed | {'manifest.json'}
    inputs = {}
    for row in manifest['files']:
        path = HERE / row['path']; assert not path.is_symlink()
        assert pin(path.read_bytes()) == {k: row[k] for k in ('bytes', 'sha256')}
        assert path.stat().st_mode & 0o777 == row['mode']
        inputs[str(path)] = identity(path)
    inputs[str(HERE / 'manifest.json')] = identity(HERE / 'manifest.json')
    recovery_module = load('parameter_containers_recovery', HERE / 'recover.py')
    root = output / 'originals'
    recovery = recovery_module.recover(HERE, root)
    save(output / 'recovery.json', encode(recovery))
    original_paths = [p for p in root.rglob('*') if p.is_file()]
    before = {str(p): identity(p) for p in original_paths}
    commands = []
    supervisor = root / 'source/supervise.py'
    import subprocess
    def execute(label, command, expected=0):
        control = output / 'processes' / label
        invocation = [sys.executable, '-I', '-S', '-B', str(supervisor),
                      '--control', str(control), '--timeout', '300', '--'] + command
        result = subprocess.run(invocation, cwd=output, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, check=False)
        save(output / 'driver-streams' / (label + '.stdout.bin'), result.stdout)
        save(output / 'driver-streams' / (label + '.stderr.bin'), result.stderr)
        assert result.returncode == expected, (label, result.returncode, expected)
        terminal = json.loads((control / 'terminal.json').read_bytes())
        assert terminal['exit_code'] == expected and terminal['process_stopped'] and not terminal['timed_out']
        assert terminal['stdout_eof'] and terminal['stderr_eof']
        assert terminal['stderr']['bytes'] == 0 and (control / 'stderr.bin').read_bytes() == b''
        assert not result.stderr
        commands.append({'label': label, 'expected_exit': expected, 'terminal': terminal,
                         'invocation': invocation})
    def python(script, *rest): return [sys.executable, '-I', '-S', '-B', str(script)] + list(map(str, rest))

    execute('initial-source-inverse', python(root / 'source/materialize.py'))
    execute('current-source-inverse', python(root / 'source/materialize_v2.py'))
    for name in ('module-assignment-source-v2', 'module-assignment-materializer-v2', 'module-assignment-comparer-v2'):
        report = json.loads((root / 'review' / (name + '.json')).read_bytes())
        assert_inverse(root, 'review/' + name + '.json', report['before_path'], report['after_path'])
    assert_inverse(root, 'review/replay-derivation.json', 'review/replay_native_before.py', 'source/replay_native.py')
    assert_inverse(root, 'review/capture_native_derivation.json', 'review/capture_native_before.py', 'source/capture_native.py')
    assert_inverse(root, 'review/comparer-derivation.json', 'review/compare_torch_before.py', 'source/compare_torch.py')
    assert_inverse(root, 'review/probe-v2-label-derivation.json', 'development/population-label-v1/probe.py', 'source/probe_v2.py')
    final = root / 'candidate-v2/bindings/python/heptatorch/nn.py'
    assert pin(final.read_bytes()) == FINAL_NN
    assert final.read_bytes() == (HERE / 'source/nn.py').read_bytes()
    assert (root / 'delta-v2/production.patch').read_bytes() == (HERE / 'source/production.patch').read_bytes()
    source_report = json.loads((root / 'delta-v2/report.json').read_bytes())
    assert len(source_report['unchanged_old_class_AST']) == 10
    profile1 = json.loads((root / 'plans/native-profile-v1.json').read_bytes())
    profile2 = json.loads((root / 'plans/native-profile-v2.json').read_bytes())
    assert profile1['image'] == profile2['image'] == IMAGE
    inverse = json.loads(encode(profile2)); inverse['bindings']['nn.py'] = profile1['bindings']['nn.py']
    assert encode(inverse) == (root / 'plans/native-profile-v1.json').read_bytes()

    reference = output / 'reference-recovery'
    for relative in ('source/recover_reference.py', 'source/torch_producer.py', 'source/probe_v2.py',
                     'plans/frozen-plan-v1.json'):
        copy_exact(root / relative, reference / relative)
    for path in sorted((root / 'transport').glob('torch144-*-sdk.json.xz')):
        copy_exact(path, reference / 'transport' / path.name)
    assert len(list((reference / 'transport').iterdir())) == 4
    execute('single-reference-full-SDK-recovery', python(reference / 'source/recover_reference.py'))
    reference_originals = reference / 'torch-reference-v1/originals'
    assert len(list(reference_originals.iterdir())) == 6
    for path in reference_originals.iterdir():
        expected = root / 'torch-reference-v1/originals' / path.name
        assert path.read_bytes() == expected.read_bytes()
        assert path.stat().st_mode & 0o777 == expected.stat().st_mode & 0o777

    execute('complete-wire-replay', python(root / 'source/replay_native.py', '--root', root, '--output', output / 'wire-replay'))
    assert (output / 'wire-replay/report.json').read_bytes() == (root / 'replay-v1/report.json').read_bytes()
    execute('preserved-first-comparison-failure', python(root / 'source/compare_torch.py', '--root', root,
            '--output', output / 'first-comparison'), expected=1)
    assert (output / 'first-comparison/report.json').read_bytes() == (root / 'comparison-v1/report.json').read_bytes()
    execute('current-comparison', python(root / 'source/compare_torch_v2.py', '--root', root,
            '--output', output / 'current-comparison'))
    assert (output / 'current-comparison/report.json').read_bytes() == (root / 'comparison-v2/report.json').read_bytes()
    current = json.loads((output / 'current-comparison/report.json').read_bytes())
    assert current['passed_api'] == 136 and current['passed_tensor'] == 8
    assert current['comparisons'] == 6758 and current['differences'] == []
    for label, expected in (('native-control-v1', 0), ('native-control-v2', 0),
                            ('comparison-control-v1', 1), ('comparison-control-v2', 0),
                            ('replay-control-v1', 0), ('materialize-control-v2', 0)):
        directory = root / label; terminal = json.loads((directory / 'terminal.json').read_bytes())
        assert terminal['exit_code'] == expected and terminal['process_stopped'] and not terminal['timed_out']
        assert terminal['stdout_eof'] and terminal['stderr_eof']
        assert pin((directory / 'stdout.bin').read_bytes()) == terminal['stdout']
        assert pin((directory / 'stderr.bin').read_bytes()) == terminal['stderr']
        assert terminal['stderr']['bytes'] == 0
    optional = None
    if args.image is not None:
        image = args.image.resolve(); image_before = identity(image)
        assert pin(image.read_bytes()) == IMAGE
        fresh = output / 'optional-native'
        for relative in ('plans/frozen-plan-v1.json', 'plans/reference-pin.json',
                         'torch-reference-v1/originals/report.json'):
            copy_exact(root / relative, fresh / relative)
        execute('optional-current-native', python(root / 'source/capture_native.py',
                '--bindings', final.parent, '--image', image, '--probe', root / 'source/probe_v2.py',
                '--plan', root / 'plans/frozen-plan-v1.json', '--profile', root / 'plans/native-profile-v2.json',
                '--output', fresh / 'native-v2'))
        execute('optional-current-native-comparison', python(root / 'source/compare_torch_v2.py',
                '--root', fresh, '--output', fresh / 'comparison'))
        optional = json.loads((fresh / 'comparison/report.json').read_bytes())
        assert optional['status'] == 'PASS' and identity(image) == image_before
    assert before == {str(p): identity(p) for p in original_paths}
    assert inputs == {name: identity(Path(name)) for name in inputs}
    report = {'status': 'PASS_FINITE_PARAMETER_CONTAINERS_REPRODUCTION',
              'originals': recovery['originals'], 'original_bytes': recovery['original_bytes'],
              'final_nn': FINAL_NN, 'old_classes_AST_unchanged': 10,
              'recorded_native_sessions': 16, 'all_recorded_frames': 2664,
              'final_api': 136, 'final_tensor': 8, 'comparisons': 6758, 'differences': 0,
              'original_135_of_136_API_failure_reproduced': True,
              'single_Torch_capture_recovered_without_execution': True,
              'general_Module_setattr_class_method_difference_still_open': True,
              'originals_and_public_files_unchanged': True, 'commands': commands,
              'optional_native': optional, 'Torch_executed': False,
              'default_promoted': False, 'source33_qualified': False,
              'complete_installed_distribution_qualification': False,
              'original35_qualified': False, 'full_rewrite_complete': False}
    save(output / 'report.json', encode(report))
    print(json.dumps({k: report[k] for k in ('status', 'originals', 'original_bytes', 'final_api',
                     'final_tensor', 'comparisons', 'all_recorded_frames')}))
if __name__ == '__main__': main()
