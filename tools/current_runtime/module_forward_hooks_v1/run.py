"""Rebuild and check the bounded eager forward-hook client from full sources."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def physical(path):
    s = path.stat()
    return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_mode)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root, out = Path(__file__).resolve().parent, args.output.resolve()
    assert not out.exists(), 'output must be absent'
    manifest = json.loads((root / 'manifest.json').read_bytes())
    sources = {}
    for row in manifest['files']:
        path = root / row['path']
        raw = path.read_bytes()
        assert pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}, row['path']
        assert path.stat().st_mode & 0o777 == row['mode'], row['path']
        sources[row['path']] = physical(path)
    actual = {str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()}
    assert actual == set(sources) | {'manifest.json'}
    sources['manifest.json'] = physical(root / 'manifest.json')
    out.mkdir(parents=True)
    processes = []
    def run(label, argv):
        control = out / 'processes' / label
        command = [sys.executable, '-I', '-S', '-B', str(root / 'supervise.py'),
                   '--control', str(control), '--', *argv]
        request = {'argv': command, 'label': label}
        (out / (label + '-request.json')).write_text(json.dumps(request, indent=2) + '\n')
        with (out / (label + '-stdout.bin')).open('xb') as stdout, (
                out / (label + '-stderr.bin')).open('xb') as stderr:
            result = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=stdout,
                                    stderr=stderr, check=False, timeout=130)
        assert result.returncode == 0, label
        terminal = json.loads((control / 'terminal.json').read_bytes())
        assert terminal['exit_code'] == 0 and not terminal['timed_out']
        assert terminal['stdout_eof'] and terminal['stderr_eof'] and terminal['process_stopped']
        assert terminal['stderr']['bytes'] == 0
        assert pin((control / 'stdout.bin').read_bytes()) == terminal['stdout']
        assert pin((control / 'stderr.bin').read_bytes()) == terminal['stderr']
        processes.append({'label': label, 'terminal': terminal})
    run('materialize', [sys.executable, '-I', '-S', '-B', str(root / 'materialize.py'),
        '--inputs', str(root), '--output', str(out / 'candidate')])
    assert (out / 'candidate/change.json').read_bytes() == (
        root / 'originals/change.json').read_bytes()
    for filename in ('nn.py', '_hooks.py'):
        assert (out / 'candidate/heptatorch' / filename).read_bytes() == (
            root / 'production' / filename).read_bytes()
    run('ordinary-api', [sys.executable, '-I', '-S', '-B', str(root / 'probe.py'),
        '--client', str(out / 'candidate'), '--plan', str(root / 'frozen-plan.json'),
        '--output', str(out / 'observed.json')])
    now = json.loads((out / 'observed.json').read_bytes())
    before = json.loads((root / 'originals/observed.json').read_bytes())
    assert now['source'] == str(root / 'probe.py')
    assert before['source'].endswith('/HeptaTorch-root-forward-hooks-v1/probe.py')
    del now['source']; del before['source']
    assert now == before
    assert now['status'] == 'PASS' and now['cases'] == now['passed'] == 27
    assert now['failed'] == 0 and now['process_creation_forbidden']
    for label in ('materialize', 'probe'):
        control = root / 'originals' / (label + '-control-v1')
        terminal = json.loads((control / 'terminal.json').read_bytes())
        assert terminal['exit_code'] == 0 and terminal['process_stopped']
        assert terminal['stdout_eof'] and terminal['stderr_eof'] and not terminal['timed_out']
        for stream in ('stdout', 'stderr'):
            assert pin((control / (stream + '.bin')).read_bytes()) == terminal[stream]
        assert terminal['stderr']['bytes'] == 0
    for path, expected in sources.items():
        assert physical(root / path) == expected, path
    report = {'status': 'PASS_COMPLETE_BOUNDED_EAGER_FORWARD_HOOK_ENTRY',
              'input_files': len(sources), 'input_bytes': sum(
                  (root / path).stat().st_size for path in sources),
              'all_inputs_physically_unchanged': True,
              'complete_source_regenerated': True,
              'whole_file_inverse_and_fixed_upstream_projection': True,
              'ordinary_api_cases': 27, 'ordinary_api_passed': 27,
              'ordinary_api_failed': 0, 'original_observations_reproduced': True,
              'normalized_observation_field': 'source: relocated probe path only',
              'processes': processes,
              'new_Torch_execution': False, 'new_native_execution': False,
              'new_compiler_execution': False, 'default_promoted': False,
              'full_rewrite_complete': False, 'acceptance_status': 'HOLD'}
    (out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in (
        'status', 'input_files', 'ordinary_api_cases', 'ordinary_api_failed')}))

if __name__ == '__main__':
    main()
