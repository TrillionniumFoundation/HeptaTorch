"""Restore every original, reconstruct the source, and replay all 15,896 frames."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def physical(path):
    s = path.lstat()
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(encoded(value)); f.flush(); os.fsync(f.fileno())


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    packet = Path(__file__).resolve().parent
    config = json.loads((packet/'config.json').read_bytes())
    public = {str(path): {'physical': physical(path), **pin(path.read_bytes())}
              for path in sorted(packet.rglob('*')) if path.is_file()}
    a.output.mkdir(parents=True, exist_ok=False)
    index = json.loads((packet/'archive/index.json').read_bytes())
    available = os.statvfs(a.output)
    assert available.f_bavail * available.f_frsize >= index['file_bytes'] + 60_000_000
    spec = importlib.util.spec_from_file_location('complete_reduction_restore', packet/'restore.py')
    restorer = importlib.util.module_from_spec(spec); spec.loader.exec_module(restorer)
    restored = a.output/'restored'
    restoration = restorer.restore(packet, restored)
    def mapped(path):
        return restored/'files'/str(path).lstrip('/')
    R, S = mapped(config['reduction_root']), mapped(config['basis_root'])
    stages = []
    def run(name, argv, timeout=120):
        folder = a.output/'processes'/name; folder.mkdir(parents=True, exist_ok=False)
        save(folder/'request.json', {'argv': argv, 'timeout_seconds': timeout, 'cwd': str(a.output), 'stdin_bytes': 0})
        started, timed_out = time.monotonic(), False
        with (folder/'stdout.bin').open('xb') as out, (folder/'stderr.bin').open('xb') as err:
            child = subprocess.Popen(argv, cwd=a.output, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                     start_new_session=True)
            try:
                code = child.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                timed_out = True; os.killpg(child.pid, signal.SIGKILL); code = child.wait()
            for stream in (out, err): stream.flush(); os.fsync(stream.fileno())
        row = {'name': name, 'exit_code': code, 'timed_out': timed_out,
               'elapsed_seconds': time.monotonic()-started, 'stdout': pin((folder/'stdout.bin').read_bytes()),
               'stderr': pin((folder/'stderr.bin').read_bytes()), 'stdout_EOF': True, 'stderr_EOF': True,
               'process_stopped': True}
        save(folder/'terminal.json', row); stages.append(row)
        assert code == 0 and not timed_out and row['stderr']['bytes'] == 0, (name, row)
    py = [sys.executable, '-I', '-S', '-B']

    # Independently regenerate the fixed expected values and gradients from Fraction calculus.
    regenerated_fixture = a.output/'fraction-fixture.json'
    run('fraction-reference', py+[str(R/'source/freeze_cases_v1.py'), '--output', str(regenerated_fixture)])
    assert regenerated_fixture.read_bytes() == (R/'frozen-tests-v1/cases.json').read_bytes()

    generated = a.output/'delta-regenerated'
    run('whole-function-generator', py+[str(R/'source/generate_delta_v3.py'), '--basis',
        str(S/'materialized-v1/candidate'), '--output', str(generated)])
    original_request_raw = (R/'hia/generated-v3/request.json').read_bytes()
    original_request = json.loads(original_request_raw)
    regenerated_request = json.loads((generated/'request.json').read_bytes())
    body_rows = []
    for kind in ('modified', 'added'):
        for name, row in original_request[kind].items():
            current = Path(regenerated_request[kind][name]['path'])
            original = mapped(row['path'])
            assert current.read_bytes() == original.read_bytes()
            assert pin(current.read_bytes())['sha256'] == row['sha256']
            body_rows.append({'kind': kind, 'function': name, **pin(current.read_bytes())})
    assert len(body_rows) == 5
    save(a.output/'whole-function-generation-readback.json', {'status': 'PASS', 'bodies': body_rows})

    request = json.loads(original_request_raw); changes = []
    for kind in ('modified', 'added'):
        for name, row in request[kind].items():
            old = row['path']; row['path'] = str(mapped(old))
            changes.append({'kind': kind, 'name': name, 'before': old, 'after': row['path']})
    inverse = json.loads(json.dumps(request))
    for change in changes: inverse[change['kind']][change['name']]['path'] = change['before']
    assert encoded(inverse) == original_request_raw
    adapted = a.output/'materialization-request.json'; save(adapted, request)
    save(a.output/'materialization-request-inverse.json', {'changes': changes, 'whole_inverse': True})
    rebuilt = a.output/'source-rebuilt'
    run('source-materialization', py+[str(R/'source/materialize_v1.py'), '--basis',
        str(S/'materialized-v1/candidate'), '--toolchain', str(S/'materialized-v1/toolchain'),
        '--request', str(adapted), '--output', str(rebuilt)])
    production = []
    for prefix in ('candidate', 'toolchain', 'delta/before', 'delta/after', 'delta/added', 'delta/unit-before'):
        for original in sorted((R/'materialized-v3'/prefix).rglob('*')):
            if not original.is_file(): continue
            relative = original.relative_to(R/'materialized-v3'); current = rebuilt/relative
            assert original.read_bytes() == current.read_bytes()
            assert original.stat().st_mode & 0o777 == current.stat().st_mode & 0o777
            production.append({'path': str(relative), **pin(current.read_bytes())})
    assert len(production) == config['production_files']
    save(a.output/'complete-production-readback.json', {'files': production, 'all_bytes_and_modes_equal': True})

    adapter = packet/'source/public_reader_adapter.py'
    run('cold-products', py+[str(adapter), '--source', str(R/'source/verify_build_products_v1.py'),
        '--restored', str(restored), '--config', str(packet/'config.json'), '--receipt',
        str(a.output/'products-adapter.json'), '--mode', 'products', '--', '--native',
        str(R/'cold-v2/native'), '--output', str(a.output/'cold-products')])
    run('cold-resources', py+[str(adapter), '--source', str(R/'source/verify_resources_v1.py'),
        '--restored', str(restored), '--config', str(packet/'config.json'), '--receipt',
        str(a.output/'resources-adapter.json'), '--mode', 'resources', '--', '--root', str(R),
        '--baseline-native', str(S/'cold-v1/native'), '--output', str(a.output/'cold-resources')])
    run('reduction-history', py+[str(R/'source/replay_reduction_v1.py'), '--root', str(R),
        '--output', str(a.output/'reduction-history')])
    run('original-dag64', py+[str(R/'regression64-v1/source/replay_cases_v2.py'), '--root',
        str(R/'regression64-v1'), '--output', str(a.output/'original-dag64')])

    original_profile = json.loads((R/'component16-v1/profile.json').read_bytes())
    component_profile = json.loads(json.dumps(original_profile)); profile_changes = []
    for key in ('image', 'runtime', 'build'):
        old = component_profile[key]['path']; component_profile[key]['path'] = str(mapped(old))
        profile_changes.append({'key': key, 'before': old, 'after': component_profile[key]['path']})
    old_bindings = component_profile['bindings']; component_profile['bindings'] = str(mapped(old_bindings))
    reverse = json.loads(json.dumps(component_profile)); reverse['bindings'] = old_bindings
    for change in profile_changes: reverse[change['key']]['path'] = change['before']
    assert reverse == original_profile
    cp = a.output/'component16-profile.json'; save(cp, component_profile)
    save(a.output/'component16-profile-inverse.json', {'changes': profile_changes,
         'bindings_before': old_bindings, 'bindings_after': component_profile['bindings'], 'whole_inverse': True})
    run('component16', py+[str(R/'component16-v1/source/run_component_dag_boundaries_v1.py'), '--profile',
        str(cp), '--fixture', str(R/'component16-v1/frozen-component-dag-boundaries-v1/cases.json'),
        '--fixture-sha256', '5983205999d6ff43f025569adc07f8d6f9aea653ba688c4abbd81b0327af3c23',
        '--replay', str(R/'component16-v1/actual-v1'), '--output', str(a.output/'component16')])

    history = json.loads((a.output/'reduction-history/report.json').read_bytes())
    regression = json.loads((a.output/'original-dag64/report.json').read_bytes())
    component = json.loads((a.output/'component16/report.json').read_bytes())
    assert history['sessions'] == 130 and history['frames'] == 5837
    assert regression['sessions'] == 64 and regression['frames'] == 8363
    assert component['sessions'] == component['passed'] == 16 and component['frames'] == 1696
    baseline = json.loads((R/'baseline-native-v1/report.json').read_bytes())
    failures = [row for row in baseline['results'] if row['status'] == 'FAIL']
    assert baseline['passed'] == 6 and len(failures) == 59 and all(row['native_status'] == 5 for row in failures)
    assert public == {str(path): {'physical': physical(path), **pin(path.read_bytes())}
                      for path in sorted(packet.rglob('*')) if path.is_file()}
    save(a.output/'public-input-identities.json', public)
    report = {'status': 'PASS_COMPLETE_REDUCTION_DAG_PUBLIC_RESTORATION_AND_REPLAY',
        'restored_files': restoration['files'], 'restored_bytes': restoration['bytes'],
        'production_files': len(production), 'regenerated_function_bodies': 5,
        'fraction_fixture_reproduced_byte_for_byte': True, 'stages': stages,
        'sessions': 210, 'frames': 15896, 'current_sessions': 145, 'current_frames': 15089,
        'reduction_populations': history['populations'], 'original_dag64': regression['populations'],
        'component_controls': {'cases': 16, 'frames': 1696, 'component_as_AD_constant_supported': False},
        'historical_baseline65_remains_FAIL': True, 'all_public_inputs_unchanged': True,
        'original_physical_identity_inherited': False, 'native_executed': False,
        'compiler_executed': False, 'Torch_executed': False, 'source33_qualified': False,
        'original35_qualified': False, 'default_promoted': False, 'full_rewrite_complete': False}
    save(a.output/'report.json', report)
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
