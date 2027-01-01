#!/usr/bin/env python3
"""Check the complete new CI derivation and shell syntax without claiming runner execution."""
import ast
import hashlib
import json
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import sys
import time
import traceback
import types


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def main():
    base = Path(__file__).resolve().parent
    output = base / 'ci-preflight-v1'
    assert not output.exists()
    output.mkdir()
    report = {'schema': 'heptatorch.current88f4.local-ci-binding-check.v1', 'status': 'FAIL',
              'native_or_compiler_or_Torch_executed': False, 'formal_systemd_stages_executed': False,
              'original_source_job11116': 'UNKNOWN', 'full_pytorch_rewrite_complete': False}
    started, cpu = time.monotonic(), time.process_time()
    error = None
    try:
        resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
        resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
        signal.alarm(90)
        os.nice(max(0, 19 - os.nice(0)))
        repo = output / 'repository'
        controls = repo / 'tools/current_runtime/current88f4_release_ci_v1'
        controls.mkdir(parents=True)
        source_rows = []
        script_count = 0
        for source in sorted((base / 'ci-v1').rglob('*')):
            if not source.is_file():
                continue
            assert not source.is_symlink()
            relative = source.relative_to(base / 'ci-v1')
            target = repo / '.github/workflows/current-hia-release.yml' if source.name == 'current-hia-release.yml' else controls / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            raw = source.read_bytes()
            if source.suffix == '.py':
                ast.parse(raw, filename=str(source))
                script_count += 1
            with target.open('xb') as stream:
                assert stream.write(raw) == len(raw)
            assert target.read_bytes() == raw
            source_rows.append({'source': str(source), 'target': target.relative_to(repo).as_posix(), **pin(raw)})
        for name in ('MANIFEST.json', 'ENTRY.py'):
            target = repo / 'runtime/current88f4_release_v1' / name
            target.parent.mkdir(parents=True, exist_ok=True)
            source = base / 'release-v1' / name
            raw = source.read_bytes()
            with target.open('xb') as stream:
                assert stream.write(raw) == len(raw)
            source_rows.append({'source': str(source), 'target': target.relative_to(repo).as_posix(), **pin(raw)})
        environment = {'PATH': '/usr/bin:/bin', 'LC_ALL': 'C', 'GIT_CONFIG_NOSYSTEM': '1'}
        for command in (['/usr/bin/git', 'init', '--quiet'], ['/usr/bin/git', 'add', '--all'],
                        ['/usr/bin/git', '-c', 'user.name=Local validation', '-c', 'user.email=local-validation@invalid',
                         'commit', '--quiet', '-m', 'Freeze current release CI preflight inputs']):
            result = subprocess.run(command, cwd=repo, env=environment, capture_output=True, timeout=10)
            assert result.returncode == 0 and not result.stdout and not result.stderr
        head = subprocess.check_output(['/usr/bin/git', 'rev-parse', 'HEAD'], cwd=repo,
                                       env=environment, timeout=10).decode().strip()
        report['local_head'] = head
        path = controls / 'FORMAL_CONTROLS.py'
        raw = path.read_bytes()
        F = types.ModuleType('_release_formal_local_binding')
        F.__file__ = str(path)
        exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), F.__dict__)
        formal = output / 'formal'
        observed = F.materialize(repo, head, base / 'installed-v1', formal)
        repeated, relation = F.generate(repo, head, base / 'installed-v1', formal)
        for name, raw in repeated.items():
            actual, row = F.C.read(formal / name)
            assert actual == raw and row == observed['controls'][name]
        assert (formal / 'COMPLETE_CONTROL_RELATION.json').read_bytes() == F.C.enc(relation)
        assert len(repeated) == 6 and all(row['complete_forward_inverse'] for row in relation['controls'].values())
        workflow = json.loads((repo / '.github/workflows/current-hia-release.yml').read_bytes())
        commands = [step['run'] for step in workflow['jobs']['release-cold-build']['steps'] if 'run' in step]
        for command in commands:
            result = subprocess.run(['/usr/bin/bash', '-n'], input=command.encode(), capture_output=True,
                                    env=environment, timeout=10)
            assert result.returncode == 0 and not result.stdout and not result.stderr
        drivers = json.loads((controls / 'ORIGINAL_SYSTEMD_DRIVERS.json').read_bytes())
        assert len(drivers['stages']) == 4 and all(row['original_systemd_driver_prefix_unchanged'] for row in drivers['stages'])
        for row in drivers['stages']:
            assert row['before'].split('  /usr/bin/python3')[0] == row['after'].split('  /usr/bin/python3')[0]
        assert drivers['preparation']['original_prefix'] == drivers['preparation']['new_prefix']
        for row in source_rows:
            raw = Path(row['source']).read_bytes()
            assert pin(raw) == {key: row[key] for key in ('bytes', 'sha256')}
            assert raw == (repo / row['target']).read_bytes()
        report.update(status='PASS_LOCAL_COMPLETE130_FORMAL_INVERSES_AND_WORKFLOW_SYNTAX',
                      source_rows=source_rows, parsed_Python_sources=script_count, checked_shell_commands=len(commands),
                      formal=observed, complete_control_relation=relation, all_original_systemd_driver_prefixes_equal=True,
                      all_complete_inputs_unchanged=True, all130_installed_files_checked=True)
    except BaseException:
        error = traceback.format_exc()
        report['error'] = error
    report.update(CPU_seconds=time.process_time() - cpu, wall_seconds=time.monotonic() - started,
                  limits={'CPU_seconds': 60, 'wall_seconds': 90, 'AS_bytes': 2 << 30, 'nice': 19})
    raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with (output / 'REPORT.json').open('xb') as stream:
        assert stream.write(raw) == len(raw)
    print(json.dumps({'status': report['status'], 'report': pin(raw), 'CPU_seconds': report['CPU_seconds'],
                      'wall_seconds': report['wall_seconds'], 'error': error}, sort_keys=True), flush=True)
    signal.alarm(0)
    return 1 if error else 0


if __name__ == '__main__':
    raise SystemExit(main())
