"""Restore source/products and replay all finite F64 depth-two evidence without native execution."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ORIGINAL = '/workspace/HeptaTorch-numeric-f64-module-backward-v1'
VIEW = '/workspace/scratch/d5c0a953b5f8/HeptaTorch-complex-same-dtype-view-v1'
ANCESTOR = '/workspace/HeptaTorch-complex-neg-vector-native-v2'
IMAGE = {'bytes': 14041088, 'sha256': 'a3694c00ff6b36d35fd0878da80bc23ab436df922db04a381689753f68eabae2'}
SOURCE = {'bytes': 12114923, 'sha256': '60f747ef99b4a689ec8cd7fc7ecb5a730e479a0979c3807d12758e312a605c60'}


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())


def identity(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink == 1
    return {'physical': [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size,
                         s.st_mtime_ns, s.st_ctime_ns], **pin(path.read_bytes())}


def child(output, name, argv):
    control = output / 'processes' / name; control.mkdir(parents=True, exist_ok=False)
    request = {'argv': argv, 'cwd': str(HERE), 'timeout_seconds': 120,
               'stdin': 'DEVNULL', 'automatic_retry': False}
    save(control / 'request.json', enc(request))
    started, timed_out = time.monotonic(), False
    with (control / 'stdout.bin').open('xb') as so, (control / 'stderr.bin').open('xb') as se:
        process = subprocess.Popen(argv, cwd=HERE, stdin=subprocess.DEVNULL,
                                   stdout=so, stderr=se, start_new_session=True)
        try:
            code = process.wait(timeout=120)
        except subprocess.TimeoutExpired:
            timed_out = True; os.killpg(process.pid, signal.SIGKILL); code = process.wait()
        so.flush(); se.flush(); os.fsync(so.fileno()); os.fsync(se.fileno())
    terminal = {**request, 'elapsed_seconds': time.monotonic() - started,
                'exit_code': code, 'timed_out': timed_out,
                'stdout': pin((control / 'stdout.bin').read_bytes()),
                'stderr': pin((control / 'stderr.bin').read_bytes()),
                'stdout_EOF': True, 'stderr_EOF': True}
    save(control / 'terminal.json', enc(terminal))
    assert code == 0 and not timed_out and terminal['stderr']['bytes'] == 0, (name, terminal)
    return terminal


def json_file(path):
    return json.loads(path.read_bytes())


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--compare-originals', action='store_true')
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    output = a.output.resolve(); assert output != HERE and HERE not in output.parents
    output.mkdir(parents=True, exist_ok=False)
    public_files = sorted(p for p in HERE.rglob('*') if p.is_file())
    before = {str(p): identity(p) for p in public_files}
    for row in json_file(HERE / 'public-inputs.json'):
        assert pin((HERE / row['path']).read_bytes()) == {k: row[k] for k in ('bytes', 'sha256')}
    interpreter = identity(Path(sys.executable).resolve())
    prefix = [sys.executable, '-I', '-S', '-B']; started = time.monotonic(); processes = []
    restored = output / 'restored'
    args = prefix + [str(HERE / 'restore.py'), '--output', str(restored)]
    if a.compare_originals:
        args.append('--compare-originals')
    processes.append(child(output, 'restore', args))
    actual = restored / 'originals/session'
    mapped = json_file(restored / 'path-map.json')
    def path(old):
        return Path(mapped[old]['path'])
    source_root = actual / 'materialized-v3/candidate/tools/current_runtime/source'
    native = actual / 'cold-v1/native'
    assert pin((native / 'heptatorch').read_bytes()) == IMAGE
    assert pin((source_root / 'runtime.hepta').read_bytes()) == SOURCE
    basis = path(VIEW + '/materialized-v2/candidate/tools/current_runtime/source/runtime.hepta').parents[3]
    ancestor = path(ANCESTOR + '/materialized-v1/candidate/tools/current_runtime/source/runtime.hepta')
    view_delta = path(VIEW + '/materialized-v2/delta/before/complex_command_refusal_v1.hepta').parents[1]
    toolchain = path(ANCESTOR + '/materialized-v1/toolchain/stack-module-compiler').parent
    materialized = output / 'source-rematerialized'
    assert (HERE / 'source/materialize_v3.py').read_bytes() == (actual / 'source/materialize_v3.py').read_bytes()
    processes.append(child(output, 'source-materialization', prefix + [str(HERE / 'source/materialize_v3.py'),
        '--basis', str(basis), '--ancestor', str(ancestor), '--view-delta', str(view_delta),
        '--toolchain', str(toolchain), '--helpers', str(actual / 'hia-v1'), '--output', str(materialized)]))
    source = json_file(materialized / 'source-report.json')
    original_source = json_file(actual / 'materialized-v3/source-report.json')
    assert {k: v for k, v in source.items() if k != 'elapsed_seconds'} == {
        k: v for k, v in original_source.items() if k != 'elapsed_seconds'}
    deterministic = []
    for folder in ('candidate', 'toolchain', 'delta', 'fusion'):
        for item in sorted((materialized / folder).rglob('*')):
            if item.is_file():
                rel = item.relative_to(materialized)
                original = actual / 'materialized-v3' / rel
                assert item.read_bytes() == original.read_bytes()
                assert stat.S_IMODE(item.stat().st_mode) == stat.S_IMODE(original.stat().st_mode)
                deterministic.append({'path': rel.as_posix(), **pin(item.read_bytes())})
    assert len(deterministic) == 62
    save(output / 'rematerialized-products.json', enc(deterministic))
    for name in ('verify_build_products.py', 'verify_resources.py'):
        inverse = json_file(HERE / 'source' / (name + '.inverse.json'))
        old = (actual / 'source' / name).read_bytes(); new = (HERE / 'source' / name).read_bytes()
        assert pin(old) == inverse['original'] and pin(new) == inverse['adapted']
        assert (HERE / 'source' / (name + '.original')).read_bytes() == old
        value = new
        for row in reversed(inverse['rows']):
            b, c = row['before_text'].encode(), row['after_text'].encode()
            assert value.count(c) == row['count']; value = value.replace(c, b)
        assert value == old
    processes.append(child(output, 'cold-products', prefix + [str(HERE / 'source/verify_build_products.py'),
        '--native', str(native), '--path-map', str(restored / 'path-map.json'), '--output', str(output / 'cold-products')]))
    baseline_native = path(VIEW + '/cold-v2/native/build.json').parent
    processes.append(child(output, 'cold-resources', prefix + [str(HERE / 'source/verify_resources.py'),
        '--root', str(actual), '--baseline-native', str(baseline_native),
        '--path-map', str(restored / 'path-map.json'), '--output', str(output / 'cold-resources')]))
    processes.append(child(output, 'depth2-history', prefix + [str(actual / 'source/replay_cases.py'),
        '--root', str(actual), '--output', str(output / 'depth2-history')]))
    bindings = actual / 'baseline-inputs/candidate/bindings/python/heptatorch'
    for label, script, scope in [
        ('module-history', 'module_replay_native.before.py', 'module-baseline-reader-root-v1'),
        ('module-current', 'module_replay_native.py', 'module-reader-root-v1')]:
        processes.append(child(output, label, prefix + [str(actual / 'source' / script),
            '--root', str(actual / scope), '--bindings', str(bindings), '--output', str(output / label)]))
    processes.append(child(output, 'module-Torch-comparison', prefix + [str(actual / 'source/module_compare_torch.py'),
        '--root', str(actual / 'module-reader-root-v1'), '--output', str(output / 'module-Torch-comparison')]))
    regressions = actual / 'regression-inputs-v1'
    for count in (44, 64):
        label = 'neg' + str(count)
        processes.append(child(output, label, prefix + [str(regressions / 'source/verify_torch_v3.py'),
            '--frozen', str(regressions / ('fixed' + str(count))), '--capture', str(actual / (label + '-capture-v1')),
            '--torch-report', str(regressions / ('torch' + str(count) + '-originals/actual-v1/report.json')),
            '--policy', str(regressions / ('torch-policy' + str(count) + '.json')), '--output', str(output / label)]))
    processes.append(child(output, 'view-lifecycle', prefix + [str(regressions / 'source/run_lifecycle_v2.py'),
        '--bindings', str(regressions / 'bindings/python/heptatorch'), '--image', str(native / 'heptatorch'),
        '--source', str(source_root / 'runtime.hepta'), '--build', str(native / 'build.json'),
        '--matrix', str(regressions / 'lifecycle/matrix.json'), '--replay', str(actual / 'view-lifecycle-v1'),
        '--output', str(output / 'view-lifecycle')]))

    finish(output, actual, restored, materialized, public_files, before, interpreter, processes, started)


def finish(output, actual, restored, materialized, public_files, before, interpreter, processes, started):
    products = json_file(output / 'cold-products/report.json')
    resources = json_file(output / 'cold-resources/report.json')
    history = json_file(output / 'depth2-history/report.json')
    old_module = json_file(output / 'module-history/report.json')
    new_module = json_file(output / 'module-current/report.json')
    module = json_file(output / 'module-Torch-comparison/report.json')
    assert products['product_count'] == 66 and products['process_count'] == 32
    assert resources['external_call_relocations'] == 31951 and resources['unchanged_source_and_objects'] == 29
    assert resources['stack']['maximum_path_bytes'] == 363328 and len(resources['limits']) == 14
    assert (history['sessions'], history['frames']) == (132, 3938)
    assert [r['passed'] for r in history['populations']] == [0, 4, 44]
    assert (old_module['sessions'], old_module['frames'], old_module['tensor_returned']) == (6, 313, 5)
    assert (new_module['sessions'], new_module['frames'], new_module['tensor_returned']) == (6, 372, 6)
    assert (module['status'], module['api_cases'], module['api_matched'],
            module['tensor_cases'], module['tensor_matched']) == ('PASS', 50, 50, 6, 6)
    life = json_file(output / 'view-lifecycle/report.json')
    assert (life['cases'], life['passed'], life['checks'], life['frames']) == (14, 14, 716, 510)
    populations = [
        {'name': 'ordinary-baseline-observer-v1', 'historical': True, 'sessions': 44, 'frames': 452,
         'original_passed': 0, 'original_status': 'FAIL', 'reference': 'independent Fraction model; 4 observer errors preserved'},
        {'name': 'ordinary-baseline-v2', 'historical': True, 'sessions': 44, 'frames': 568,
         'original_passed': 4, 'original_status': 'FAIL', 'reference': 'independent Fraction model; 40 second-forward status5 refusals'},
        {'name': 'ordinary-current', 'historical': False, 'sessions': 44, 'frames': 2918,
         'original_passed': 44, 'original_status': 'PASS', 'reference': 'independent Fraction model and explicit native controls'},
        {'name': 'ModuleList-baseline', 'historical': True, 'sessions': 6, 'frames': 313,
         'original_returned': 5, 'reference': 'fixed Torch56; F64 second-forward status5 preserved'},
        {'name': 'ModuleList-current', 'historical': False, 'sessions': 6, 'frames': 372,
         'original_returned': 6, 'reference': 'fixed Torch56: 50 API cases plus 6 tensor cases'},
    ]
    neg_rows = []
    for count, sessions, frames, fields, components in [(44, 58, 1648, 1752, 2396), (64, 78, 2240, 2532, 6376)]:
        capture = json_file(actual / ('neg' + str(count) + '-capture-v1/report.json'))
        comparison = json_file(output / ('neg' + str(count)) / 'report.json')
        assert capture['sessions'] == sessions and capture['frames'] == frames and not capture['captured_error_ids']
        assert comparison['status'] == 'PASS' and not comparison['failed_ids']
        assert comparison['positive_cases'] == comparison['positive_passed'] == count
        assert comparison['controls'] == comparison['controls_passed'] == 12
        assert comparison['real_ad_cases'] == comparison['real_ad_passed'] == 2
        assert (comparison['native_sessions'], comparison['native_frames'], comparison['field_comparisons'],
                comparison['exact_negative_components']) == (sessions, frames, fields, components)
        neg_rows.append({'positive_cases': count, 'controls': 12, 'real_ad_cases': 2,
                         'sessions': sessions, 'frames': frames, 'comparison_fields': fields,
                         'exact_negative_components': components,
                         'reference_report': comparison['reference_report'],
                         'comparison_report': pin((output / ('neg' + str(count)) / 'report.json').read_bytes())})
        populations.append({'name': 'neg' + str(count) + '-integration', 'historical': False,
                            'sessions': sessions, 'frames': frames, 'original_passed': sessions,
                            'reference': 'fixed Torch' + str(count) + ' positive cases plus 12 native controls and 2 analytic real AD cases'})
    populations.append({'name': 'view-lifecycle', 'historical': False, 'sessions': 14,
                        'frames': 510, 'original_passed': 14,
                        'reference': '14 native lifetime/rejection cases, 716 assertions'})
    assert sum(row['sessions'] for row in populations) == 294
    assert sum(row['frames'] for row in populations) == 9021
    assert sum(row['sessions'] for row in populations if row['historical']) == 94
    assert sum(row['frames'] for row in populations if row['historical']) == 1333
    preserved = []
    for label, expected in [('materialization-control-v1', 1), ('materialization-control-v2', 1),
                            ('materialization-control-v3', 0), ('baseline-control-v1', 1),
                            ('baseline-control-v2', 1), ('candidate-control-v1', 0),
                            ('cold-control-v1', 0), ('module-candidate-control-v1', 0),
                            ('neg44-capture-control-v1', 0), ('neg64-capture-control-v1', 0),
                            ('view-lifecycle-control-v1', 0)]:
        scope = actual / label; terminal = json_file(scope / 'terminal.json')
        assert terminal['exit_code'] == expected and not terminal['timed_out']
        assert terminal['stdout_EOF'] and terminal['stderr_EOF']
        assert terminal['stdout'] == pin((scope / 'stdout.bin').read_bytes())
        assert terminal['stderr'] == pin((scope / 'stderr.bin').read_bytes())
        if expected == 0:
            assert terminal['stderr']['bytes'] == 0
        preserved.append({'scope': label, 'expected_exit_code': expected, 'terminal': terminal})
    assert before == {str(p): identity(p) for p in public_files}
    assert interpreter == identity(Path(sys.executable).resolve())
    save(output / 'public-input-identities.json', enc(before))
    report = {'status': 'PASS_COMPLETE_BOUNDED_F64_DEPTH2_PUBLIC_REPLAY',
              'elapsed_seconds': time.monotonic() - started,
              'restore': json_file(restored / 'report.json'), 'deterministic_source_products': 62,
              'whole_runtime_unit_manifest_inverse': True, 'complex_view_fusion_retained': True,
              'cold_products': 66, 'cold_tools': 32, 'unchanged_source_and_objects': 29,
              'external_calls': 31951, 'external_call_limit': 32768,
              'maximum_stack_path': 363328, 'limits_unchanged': 14,
              'populations': populations, 'history_sessions': 94, 'history_frames': 1333,
              'new_recorded_sessions': 200, 'new_recorded_frames': 7688,
              'all_sessions': 294, 'all_frames': 9021,
              'ordinary_cases_passed': 44, 'ModuleList_API_cases': 50, 'ModuleList_tensor_cases': 6,
              'ModuleList_fixed_Torch': module['fixed_Torch'], 'neg_integration': neg_rows,
              'view_lifecycle_cases': 14, 'original_failures_preserved': True,
              'third_binary_layer_still_rejected': True,
              'originals_relocated_without_physical_identity_transfer': True,
              'public_inputs_physically_unchanged': True, 'image': IMAGE, 'source': SOURCE,
              'processes': processes, 'historical_terminals': preserved, 'interpreter': interpreter,
              'native_executed': False, 'compiler_executed': False, 'Torch_executed': False,
              'source33_qualified': False, 'original35_qualified': False,
              'default_promoted': False, 'full_rewrite_complete': False}
    save(output / 'report.json', enc(report))
    print(json.dumps({k: v for k, v in report.items() if k not in (
        'processes', 'historical_terminals', 'interpreter', 'restore')}, sort_keys=True))


if __name__ == '__main__':
    main()
