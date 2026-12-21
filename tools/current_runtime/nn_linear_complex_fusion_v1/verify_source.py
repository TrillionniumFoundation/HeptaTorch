"""Rebuild the fixed F64 Linear plus complex reshape program from ecb3."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys

BASIS = 'ecb3da6b225ec5d9eeb34ba1b76ff1d712d32c2800eb2b8f847771a21ec9f9db'
SOURCE = '6120f4f22f1cf22a50db53d165390e4193597d3645408caf6bfcdf6dc7672066'
MANIFEST = '81cebec2c9aa40bad64c9059cb44f879137c661061cdb9ad8ccfe2439f7c83bf'
BUILDER = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
MATERIALIZER = '9b69207828170fecbdcd4c1d1959a42a73b34e467f25ce9512ffdd888e74fabd'


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def physical(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink == 1
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def put(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    path.chmod(mode)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for key in ('materialized', 'materializer', 'output'):
        ap.add_argument('--' + key, type=Path, required=True)
    a = ap.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    m = a.materialized.resolve(strict=True)
    out = a.output.resolve(); out.mkdir(parents=True, exist_ok=False)
    ledger = {}
    def read(path):
        path = path.resolve(strict=True); before = physical(path); raw = path.read_bytes()
        assert physical(path) == before
        row = {**pin(raw), 'physical': before}
        assert str(path) not in ledger or ledger[str(path)] == row
        ledger[str(path)] = row
        return raw

    read(Path(__file__)); assert pin(read(a.materializer))['sha256'] == MATERIALIZER
    builder_path = m / 'candidate/tools/current_runtime/build.py'
    assert pin(read(builder_path))['sha256'] == BUILDER
    B = load('fixed_linear_v6_builder', builder_path)
    materializer = load('fixed_linear_v6_materializer', a.materializer)
    assert materializer.BASIS == BASIS and materializer.LIMITS == B.LIMITS and len(B.LIMITS) == 14
    src = m / 'candidate/tools/current_runtime/source'
    actual_raw = read(src / 'runtime.hepta')
    actual_manifest = read(src / 'manifest.json')
    assert pin(actual_raw) == {'bytes': 12347960, 'sha256': SOURCE}
    assert pin(actual_manifest) == {'bytes': 6388, 'sha256': MANIFEST}
    request_raw = read(m / 'delta/request.json'); request = json.loads(request_raw)
    assert encode(request) == request_raw and request['basis_runtime_sha256'] == BASIS
    assert len(request['modified']) == 2 and len(request['added']) == 1 and len(request['moves']) == 0
    current = B.parse_source(actual_raw)
    assert current['functions'] == 3829
    restored = actual_raw
    for name in reversed(request['added']):
        body = read(m / 'delta/added' / (name + '.hepta'))
        assert pin(body)['sha256'] == request['added'][name]['sha256']
        assert current['definitions'][name] == body and restored.endswith(body)
        restored = restored[:-len(body)]
    for name in reversed(request['modified']):
        before = read(m / 'delta/before' / (name + '.hepta'))
        after = read(m / 'delta/after' / (name + '.hepta'))
        assert pin(before)['sha256'] == request['modified'][name]['before_sha256']
        assert pin(after)['sha256'] == request['modified'][name]['sha256']
        assert current['definitions'][name] == after and restored.count(after) == 1
        restored = restored.replace(after, before, 1)
    assert pin(restored)['sha256'] == BASIS
    previous = B.parse_source(restored)
    assert previous['functions'] == 3828
    assert set(current['definitions']) == set(previous['definitions']) | set(request['added'])
    unchanged = set(previous['definitions']) - set(request['modified'])
    assert len(unchanged) == 3826
    assert all(current['definitions'][n] == previous['definitions'][n] for n in unchanged)

    old_manifest_raw = read(m / 'delta/before/manifest.json')
    old_manifest = json.loads(old_manifest_raw)
    assert pin(old_manifest_raw)['sha256'] == materializer.MANIFEST
    inverse_rows = json.loads(read(m / 'delta/whole-unit-inverse.json'))
    inverse_by_name = {r['unit']: r for r in inverse_rows}
    assert len(inverse_rows) == len(inverse_by_name) == 2
    basis = out / 'basis/candidate'
    base_source = basis / 'tools/current_runtime/source'
    put(base_source / 'runtime.hepta', restored)
    put(base_source / 'manifest.json', old_manifest_raw)
    for entry in old_manifest['units']:
        name = entry['name']; original = m / 'delta/unit-before' / (name + '.hepta')
        raw = read(original if name in inverse_by_name else src / entry['path'])
        assert pin(raw)['sha256'] == entry['sha256']
        parsed = B.parse_source(raw, unit=True)
        if name in inverse_by_name:
            row = inverse_by_name[name]
            assert list(parsed['definitions']) == row['old_order']
            assert bytes.fromhex(row['old_prefix_hex']) + b''.join(previous['definitions'][n] for n in row['old_order']) == raw
            assert pin(raw)['sha256'] == row['before_sha256']
            assert pin(read(src / entry['path']))['sha256'] == row['after_sha256']
        if name not in B.SUPPORT:
            assert all(previous['definitions'][n] == body for n, body in parsed['definitions'].items())
        put(base_source / entry['path'], raw, (src / entry['path']).stat().st_mode & 0o777)
    for rel in ('tools/current_runtime/build.py', 'tools/stack_budget/inspect_stack.py'):
        p = m / 'candidate' / rel; put(basis / rel, read(p), p.stat().st_mode & 0o777)
    for name in ('stack-module-compiler', 'stack-linker-session'):
        p = m / 'toolchain' / name; put(out / 'basis/toolchain' / name, read(p), p.stat().st_mode & 0o777)

    # Only the explicit filesystem locations change in this new execution request.
    mapped = json.loads(request_raw)
    for kind, directory in (('modified', 'after'), ('added', 'added')):
        for name in mapped[kind]:
            mapped[kind][name]['path'] = str(m / 'delta' / directory / (name + '.hepta'))
    reverse = json.loads(encode(mapped))
    for kind in ('modified', 'added'):
        for name in reverse[kind]: reverse[kind][name]['path'] = request[kind][name]['path']
    assert encode(reverse) == request_raw
    put(out / 'request.json', encode(mapped))
    del current, previous, actual_raw, restored
    sys.argv = [str(a.materializer), '--basis', str(basis), '--toolchain', str(out / 'basis/toolchain'),
                '--request', str(out / 'request.json'), '--output', str(out / 'rebuilt')]
    materializer.main()
    rebuilt = out / 'rebuilt'
    products = []
    for p in sorted((m / 'candidate').rglob('*')):
        if p.is_file():
            rel = p.relative_to(m); actual = rebuilt / rel; raw = read(p)
            assert actual.read_bytes() == raw and actual.stat().st_mode & 0o777 == p.stat().st_mode & 0o777
            products.append({'path': rel.as_posix(), **pin(raw)})
    assert len(products) == 35
    summary = json.loads((rebuilt / 'report.json').read_bytes())
    expected = json.loads(read(m / 'report.json'))
    for key in ('status', 'runtime', 'manifest', 'functions', 'modified', 'added', 'moves', 'units',
                'external_calls', 'limits', 'whole_manifest_inverse', 'whole_runtime_inverse',
                'whole_unit_inverse', 'call_graph_acyclic', 'complete_source_summary'):
        assert summary[key] == expected[key], key
    assert summary['external_calls'] == 32614 and summary['all_inputs_unchanged']
    for path, row in ledger.items():
        p = Path(path); assert physical(p) == row['physical'] and pin(p.read_bytes()) == {k: row[k] for k in ('bytes', 'sha256')}
    report = {'status': 'PASS_COMPLETE_F64_LINEAR_COMPLEX_SOURCE_RECONSTRUCTION', 'basis': BASIS,
              'runtime': summary['runtime'], 'manifest': summary['manifest'], 'products': products,
              'functions': 3829, 'modified_old_bodies': 2, 'added_bodies': 1, 'unchanged_old_bodies': 3826,
              'whole_function_moves': 0, 'whole_unit_inverses': 31, 'external_calls': 32614,
              'original_limits': B.LIMITS, 'request_path_rebinding_whole_inverse': True,
              'all_inputs_physically_unchanged': True, 'inputs': ledger,
              'native_executed': False, 'compiler_executed': False, 'Torch_executed': False,
              'source33_qualified': False, 'original35_qualified': False, 'default_promoted': False}
    put(out / 'report.json', encode(report))
    print(json.dumps({k: report[k] for k in ('status', 'runtime', 'functions', 'external_calls')}))


if __name__ == '__main__':
    main()
