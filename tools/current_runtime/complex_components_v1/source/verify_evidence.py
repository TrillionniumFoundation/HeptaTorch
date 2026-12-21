"""Rebuild the complete source and replay saved finite observations without native execution."""
import argparse, ast, gc, hashlib, json, os, stat, struct, subprocess, sys, time, types
from pathlib import Path

ATTRS = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
SOURCE = 'abee96a87d96cea1aac9063ae7c4084dda9a7099ffbc42b2a66095b815e83439'
IMAGE = '829b4c8a3cddf8deccdf26218f181c0674516bd91311842b50d509ed85a92c92'
MATRIX = '70ea705cbb2fd9fa28972443ff4092ec1cea2e2c80d62af42f9fab2a719bbc73'

def pin(b):
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}

def enc(x):
    return (json.dumps(x, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('originals', 'index', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--replay', action='store_true')
    a = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    a.output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    seen, children, registrations = {}, [], []

    def read(path, expected=None):
        path = path.resolve(strict=True)
        s = path.lstat()
        assert stat.S_ISREG(s.st_mode) and not path.is_symlink()
        physical = {k: getattr(s, k) for k in ATTRS}
        raw = path.read_bytes()
        assert physical == {k: getattr(path.lstat(), k) for k in ATTRS}
        if expected is not None:
            assert pin(raw) == {k: expected[k] for k in ('bytes', 'sha256')}, str(path)
        row = {**pin(raw), 'physical': physical}
        assert str(path) not in seen or seen[str(path)] == row
        seen[str(path)] = row
        return raw

    def save(name, obj):
        path = a.output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        raw = enc(obj)
        with path.open('xb') as f:
            assert f.write(raw) == len(raw)
            f.flush()
            os.fsync(f.fileno())

    def run(label, argv, expected_exit=0):
        path = a.output / label
        path.mkdir()
        save(label + '/request.json', {'argv': argv, 'timeout_seconds': 120, 'stdin_bytes': 0})
        t = time.monotonic()
        with (path / 'stdout.bin').open('xb') as so, (path / 'stderr.bin').open('xb') as se:
            child = subprocess.run(argv, cwd='/tmp', stdin=subprocess.DEVNULL,
                                   stdout=so, stderr=se, timeout=120)
        terminal = {'label': label, 'exit_code': child.returncode, 'expected_exit_code': expected_exit,
                    'elapsed_seconds': time.monotonic() - t,
                    'stdout': pin(read(path / 'stdout.bin')), 'stderr': pin(read(path / 'stderr.bin')),
                    'stdout_EOF': True, 'stderr_EOF': True}
        save(label + '/terminal.json', terminal)
        children.append(terminal)
        assert child.returncode == expected_exit, terminal

    W = a.originals / 'task'
    T = a.originals / 'candidate-build'
    B = a.originals / 'basis'
    BN = a.originals / 'basis-native'
    F = a.originals / 'fill-inputs'
    C = T / 'materialized-v3/candidate'
    S = C / 'tools/current_runtime/source'
    N = T / 'cold-v3/native'
    index = json.loads(read(a.index))
    mapping = {r['original']: r for r in index['files']}
    assert len(mapping) == index['count']

    def original(path, expected):
        row = mapping[path]
        assert all(row[k] == expected[k] for k in ('bytes', 'sha256'))
        if 'physical' in expected:
            assert row['physical'] == expected['physical'], path
        return read(a.originals / row['logical'], expected)

    for root in (W, T):
        for ledger in sorted(root.rglob('inputs-before.json')):
            before = json.loads(read(ledger))
            after = ledger.with_name('inputs-after.json')
            if after.exists():
                assert json.loads(read(after)) == before, str(ledger)
            else:
                assert ledger == W / 'baseline-actual-v1/inputs-before.json'
            rows = before if isinstance(before, list) else [{'path': k, **v} for k, v in before.items()]
            for row in rows:
                original(row['path'], row)
                registrations.append({'ledger': str(ledger), 'path': row['path']})
    assert len(json.loads(read(W / 'cold-logs-v3/inputs-before.json'))) == 39

    build = json.loads(read(N / 'build.json'))
    assert build['status'] == 'PASS_NATIVE_BUILD_ONLY'
    assert build['source_sha256'] == SOURCE and build['native_sha256'] == IMAGE
    assert build['all_inputs_unchanged'] and not build['objects_reused']
    assert len(build['processes']) == 32 and len(build['units']) == 31
    for path, expected in build['inputs'].items():
        original(path, expected)
    bpath = C / 'tools/current_runtime/build.py'
    braw = read(bpath)
    assert pin(braw)['sha256'] == '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
    builder = types.ModuleType('original_builder')
    builder.__file__ = str(bpath)
    exec(compile(braw, str(bpath), 'exec'), builder.__dict__)
    manifest = json.loads(read(S / 'manifest.json'))
    runtime, units, source_summary = builder.check_sources(
        manifest, S, lambda p, h=None: read(p, {'bytes': p.stat().st_size, 'sha256': h}) if h else read(p))
    assert pin(runtime)['sha256'] == SOURCE and build['limits'] == builder.LIMITS
    iraw = read(C / 'tools/stack_budget/inspect_stack.py')
    assert pin(iraw)['sha256'] == builder.INSPECTOR
    inspector = types.ModuleType('original_inspector')
    exec(compile(iraw, '<original_inspector>', 'exec'), inspector.__dict__)
    objects, views = [], []
    for (entry, source, parsed), record, process in zip(units, build['units'], build['processes'][:-1], strict=True):
        name = entry['name']
        assert name == record['name'] == process['name']
        assert record['source_sha256'] == pin(source)['sha256']
        obj = read(N / (name + '.o'))
        assert pin(obj) == {'bytes': record['object_bytes'], 'sha256': record['object_sha256']}
        assert {'bytes': process['input_bytes'], 'sha256': process['input_sha256']} == pin(source)
        assert {'bytes': process['stdout_bytes'], 'sha256': process['stdout_sha256']} == pin(obj)
        assert read(N / (name + '.stderr')) == b''
        assert process['exit_code'] == 0 and process['stderr_bytes'] == 0
        assert process['started'] and process['stdout_EOF'] and process['stderr_EOF']
        objects.append(obj)
        views.append(inspector.inspect(source, obj))
    stack = inspector.longest(views)
    assert {k: v for k, v in stack.items() if k != 'per_function_path_bytes'} == build['stack']
    link = b'HIACGS01' + struct.pack('<3Q', 31, 4, 0) + b'step'
    link += b''.join(struct.pack('<Q', len(b)) + b for b in objects)
    assert read(N / 'link.request.bin') == link
    image = read(N / 'heptatorch', {'bytes': build['native_bytes'], 'sha256': IMAGE})
    lp = build['processes'][-1]
    assert lp['name'] == 'link' and lp['exit_code'] == 0 and lp['stderr_bytes'] == 0
    assert lp['started'] and lp['stdout_EOF'] and lp['stderr_EOF']
    assert {'bytes': lp['input_bytes'], 'sha256': lp['input_sha256']} == pin(link)
    assert {'bytes': lp['stdout_bytes'], 'sha256': lp['stdout_sha256']} == pin(image)
    assert read(N / 'link.stderr') == b'' and stat.S_IMODE((N / 'heptatorch').stat().st_mode) == 0o500
    source_pin, image_pin = pin(runtime), pin(image)
    del objects, views, link, runtime, image, units
    gc.collect()

    failed_build = json.loads(read(T / 'cold-v1/native/build.json'))
    assert failed_build['status'] != 'PASS_NATIVE_BUILD_ONLY'
    assert failed_build['processes'][-1]['name'] == 'scan3920v1_28'
    assert failed_build['processes'][-1]['exit_code'] == 2
    assert sum(p['exit_code'] == 0 for p in failed_build['processes']) == 29
    assert not (T / 'cold-v1/native/heptatorch').exists()
    placeholder = json.loads(read(W / 'baseline-control-v1/terminal.json'))
    assert placeholder['exit_code'] == 1
    for label, passed, frames in [('baseline-actual-v2', 2, 348), ('candidate-actual-v2', 11, 1728), ('candidate-actual-v3', 50, 2564)]:
        report = json.loads(read(W / label / 'report.json'))
        assert report['cases'] == 50 and report['passed'] == passed and report['frames'] == frames
        assert report['matrix']['sha256'] == MATRIX and report['all_inputs_unchanged']
        assert all(r['terminal']['clean_eof'] and r['terminal']['exit_code'] == 0 for r in report['rows'])

    py = [sys.executable, '-I', '-S', '-B']
    out = a.output / 'rematerialized'
    run('source-rebuild', py + [str(W / 'materialize_v1.py'), '--basis', str(B / 'candidate'),
        '--toolchain', str(B / 'toolchain'), '--generator', str(W / 'source/generate_v3.py'),
        '--delta', str(W / 'delta-v3'), '--output', str(out)])
    products = ['runtime.hepta', 'manifest.json'] + [u['path'] for u in manifest['units']]
    for relative in products:
        assert read(out / 'candidate/tools/current_runtime/source' / relative) == read(S / relative), relative
    reconstructed = json.loads(read(out / 'source-report.json'))
    assert reconstructed['unchanged_old_functions'] == 3779 and reconstructed['external_calls'] == 32129
    assert len(reconstructed['changed_functions']) == 9 and reconstructed['same_dtype_base_guard_blocks_preserved']

    fixture = a.output / 'fixture-regenerated'
    run('fixture-rebuild', py + [str(W / 'source/prepare_client_fixture_v1.py'),
        '--basis', str(F / 'client-v1/bindings/python/heptatorch'),
        '--reference', str(a.originals / 'torch24/restored-originals/actual-v1/report.json'), '--output', str(fixture)])
    assert read(fixture / 'matrix.json') == read(W / 'client-fixture-v1/matrix.json')
    for name in ['_tensor.before.py', '_tensor.after.py', 'properties.py', 'report.json']:
        assert read(fixture / 'delta' / name) == read(W / 'client-fixture-v1/delta' / name)
    for path in (W / 'client-fixture-v1/bindings/python/heptatorch').glob('*.py'):
        assert read(fixture / 'bindings/python/heptatorch' / path.name) == read(path)
    before = read(W / 'client-fixture-v1/delta/_tensor.before.py')
    after = read(W / 'client-fixture-v1/delta/_tensor.after.py')
    props = read(W / 'client-fixture-v1/delta/properties.py')
    assert after.count(props) == 1 and after.replace(props, b'', 1) == before
    tree = ast.parse(after)
    tc = next(x for x in tree.body if isinstance(x, ast.ClassDef) and x.name == 'Tensor')
    tc.body = [x for x in tc.body if not (isinstance(x, ast.FunctionDef) and x.name in ('real', 'imag'))]
    assert ast.dump(tree, include_attributes=False) == ast.dump(ast.parse(before), include_attributes=False)

    if a.replay:
        bindings = W / 'client-fixture-v1/bindings/python/heptatorch'
        common = ['--bindings', str(bindings), '--matrix', str(W / 'client-fixture-v1/matrix.json'), '--matrix-sha256', MATRIX]
        for label, native, source, observed, expected in [
            ('baseline50', BN, B / 'candidate/tools/current_runtime/source', W / 'baseline-actual-v2', 1),
            ('failed-v2-50', T / 'cold-v2/native', T / 'materialized-v2/candidate/tools/current_runtime/source', W / 'candidate-actual-v2', 1),
            ('final50', N, S, W / 'candidate-actual-v3', 0)]:
            run(label + '-replay-controller', py + [str(W / 'source/run_components_v1.py'), *common,
                '--image', str(native / 'heptatorch'), '--build', str(native / 'build.json'), '--source', str(source / 'runtime.hepta'),
                '--replay', str(observed), '--output', str(a.output / label)], expected)
            old = json.loads(read(observed / 'report.json'))
            new = json.loads(read(a.output / label / 'report.json'))
            assert new['rows'] == old['rows'] and new['all_wire_and_observations_consumed'] and not new['native_executed']
        fcommon = ['--bindings', str(F / 'client-v1/bindings/python/heptatorch'), '--image', str(N / 'heptatorch'),
                   '--source', str(S / 'runtime.hepta'), '--build', str(N / 'build.json')]
        run('fill44-replay-controller', py + [str(F / 'capture_native_fill_v1.py'), *fcommon,
            '--plan', str(F / 'reference-plan-v1.json'), '--replay', str(T / 'regressions-v3/fill44'), '--output', str(a.output / 'fill44-replay')])
        run('fill21-replay-controller', py + [str(F / 'run_fill_controls_v1.py'), *fcommon,
            '--matrix', str(F / 'native-boundaries-v1.json'), '--replay', str(T / 'regressions-v3/fill21'), '--output', str(a.output / 'fill21-replay')])
        run('fill44-compare-controller', py + [str(F / 'compare_fill_v2.py'),
            '--torch', str(F / 'torch44-recovered-v1/originals/actual-v1/report.json'),
            '--native', str(a.output / 'fill44-replay/report.json'), '--plan', str(F / 'reference-plan-v1.json'),
            '--output', str(a.output / 'fill44-comparison')])
        assert read(a.output / 'fill44-comparison/case-comparisons.json') == read(W / 'fill44-comparison-v3/case-comparisons.json')

    for path, row in list(seen.items()):
        read(Path(path), row)
    result = {'status': 'PASS', 'source': source_pin, 'image': image_pin, 'registered_input_occurrences': len(registrations),
              'complete_source_products_rebuilt': 33, 'complete_objects_checked': 31, 'actual_cold_processes_checked': 32,
              'native_products_checked': 66, 'stack_report_reproduced': True, 'original_14_limits_unchanged': True,
              'complete_body_and_unit_inverses': True, 'whole_binding_inverse': True, 'exact_frozen50_regenerated': True,
              'failed_iterations_retained': True, 'all_read_inputs_unchanged': True, 'offline_replay_requested': a.replay,
              'final_native_sessions': 115, 'final_native_frames': 4383, 'fixed_torch_prefix_cases': 8, 'analytical_component_cases': 42,
              'native_execution': False, 'torch_execution': False, 'torch_installation_closure': False,
              'source33_qualified': False, 'original35_qualified': False, 'default_changed': False,
              'complex_AD_qualified': False, 'component_late_AD_qualified': False,
              'children': children, 'elapsed_seconds': time.monotonic() - started}
    save('report.json', result)
    save('read-inputs.json', seen)
    save('registered-inputs.json', registrations)
    print(json.dumps(result, sort_keys=True))

if __name__ == '__main__':
    main()
