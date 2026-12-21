"""Apply whole-function changes and exact co-location under the original limits."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types

BASIS = '7a0cdc0214b34de98621567605010a518e9e48d48e27f85983082b13e3b7313d'
MANIFEST = 'cbdac0a0a3b1244dbd16f743083ec769ae3cebeb1e8df1a351f26be558f2e13a'
BUILDER = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
INSPECTOR = '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
LIMITS = {'source_bytes': 1048576, 'object_bytes': 1048576, 'functions': 256,
          'blocks': 2560, 'blocks_per_function': 256, 'instructions': 8192,
          'parameters': 16, 'results': 3, 'objects': 64, 'link_bytes': 33554432,
          'image_bytes': 16777216, 'stack_path_bytes': 8384512,
          'stack_bytes': 8388608, 'stack_reserve_bytes': 4096}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()


def physical(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink()
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def put(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    path.chmod(mode)


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('basis', 'toolchain', 'request', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    a.output.mkdir(parents=True, exist_ok=False)
    ledger = {}
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        before = physical(path)
        raw = path.read_bytes()
        assert physical(path) == before
        if expected is not None: assert sha(raw) == expected, str(path)
        row = {'path': str(path), 'bytes': len(raw), 'sha256': sha(raw), 'physical': before}
        assert str(path) not in ledger or ledger[str(path)] == row
        ledger[str(path)] = row
        return raw
    read(Path(__file__))
    request_raw = read(a.request)
    request = json.loads(request_raw)
    assert request['basis_runtime_sha256'] == BASIS
    builder_path = a.basis / 'tools/current_runtime/build.py'
    builder_raw = read(builder_path, BUILDER)
    B = types.ModuleType('frozen_original_builder'); B.__file__ = str(builder_path)
    exec(compile(builder_raw, str(builder_path), 'exec'), B.__dict__)
    assert B.LIMITS == LIMITS
    source = a.basis / 'tools/current_runtime/source'
    manifest_raw = read(source / 'manifest.json', MANIFEST)
    manifest = json.loads(manifest_raw)
    assert encode(manifest) == manifest_raw and 'expected_native_sha256' not in manifest
    runtime, units, _ = B.check_sources(manifest, source, read)
    assert sha(runtime) == BASIS and len(units) == 31
    old = B.parse_source(runtime)
    assert old['functions'] == 3804
    core_units = {e['name']: p for e, _, p in units if e['name'] not in B.SUPPORT}
    providers = {name: unit for unit, parsed in core_units.items() for name in parsed['definitions']}
    assert set(providers) == set(old['definitions'])
    before, modified, added = {}, {}, {}
    for name, row in request['modified'].items():
        before[name] = old['definitions'][name]
        assert sha(before[name]) == row['before_sha256']
        modified[name] = read(Path(row['path']), row['sha256'])
    for name, row in request['added'].items():
        assert name not in old['definitions'] and row['unit'] in core_units
        added[name] = read(Path(row['path']), row['sha256'])
    for name, body in {**modified, **added}.items():
        parsed = B.parse_source(b'hia-asm.v1 hepta.hia.program.v8 dag_delta\n' + body)
        assert parsed['definitions'] == {name: body}
    moves = request['moves']
    assert len({r['function'] for r in moves}) == len(moves)
    placement = dict(providers)
    for row in moves:
        name = row['function']
        assert providers[name] == row['from'] and row['to'] in core_units
        assert row['from'] != row['to']
        placement[name] = row['to']
    for name, row in request['added'].items(): placement[name] = row['unit']
    changed = runtime
    for name, body in modified.items():
        assert changed.count(before[name]) == 1
        changed = changed.replace(before[name], body, 1)
    changed += b''.join(added.values())
    inverse = changed
    for body in reversed(list(added.values())):
        assert inverse.endswith(body); inverse = inverse[:-len(body)]
    for name in reversed(list(modified)):
        assert inverse.count(modified[name]) == 1
        inverse = inverse.replace(modified[name], before[name], 1)
    assert inverse == runtime
    current = B.parse_source(changed)
    assert set(current['definitions']) == set(old['definitions']) | set(added)
    assert all(current['definitions'][n] == b for n, b in old['definitions'].items() if n not in modified)
    opcode = lambda b: {x.split(b' = ', 1)[1].split(b'(', 1)[0] for x in b.splitlines() if b' = ' in x}
    assert opcode(changed) <= opcode(runtime)
    # Every imported function resolves through its actual exported provider.
    export_bodies = {n: parsed['definitions'][n] for _, _, parsed in units for n in parsed['exports']}
    export_bodies.update(current['definitions'])
    old_entries = {e['name']: (e, r, p) for e, r, p in units}
    changed_units = {providers[n] for n in modified} | {r['unit'] for r in request['added'].values()}
    changed_units |= {r['from'] for r in moves} | {r['to'] for r in moves}
    target = a.output / 'candidate/tools/current_runtime/source'
    results, inverse_rows = [], []
    for entry, raw, parsed in units:
        unit = entry['name']
        if unit not in changed_units:
            result = raw
        else:
            order = [n for n in parsed['definitions'] if placement[n] == unit]
            order += [r['function'] for r in moves if r['to'] == unit]
            order += [n for n, r in request['added'].items() if r['unit'] == unit]
            assert len(order) == len(set(order))
            bodies = {n: current['definitions'][n] for n in order}
            targets = {x.decode() for body in bodies.values() for x in B.CALL.findall(body)} - set(bodies)
            import_order = [n for n in parsed['imports'] if n in targets]
            import_order += sorted(targets - set(import_order))
            headers = []
            for name in import_order:
                header = B.HEADER.match(export_bodies[name]); assert header is not None
                headers.append(header[0].replace(header[5], b'external()'))
            exports = [n for n in parsed['exports'] if placement[n] == unit]
            exports += [r['function'] for r in moves if r['to'] == unit]
            exports += [n for n, r in request['added'].items() if r['unit'] == unit]
            assert set(exports) == set(bodies)
            prefix = raw.split(b'\n', 1)[0] + b'\n' + b'exports(' + ','.join(exports).encode() + b')\n' + b''.join(headers)
            result = prefix + b''.join(bodies.values())
            # Restore the exact old ordering, import bytes and original whole bodies.
            old_body = b''.join(parsed['definitions'].values())
            assert raw.endswith(old_body)
            old_prefix = raw[:-len(old_body)]
            rebuilt = old_prefix + b''.join(old['definitions'][n] for n in parsed['definitions'])
            assert rebuilt == raw
            for n, body in bodies.items(): assert body == current['definitions'][n]
            put(a.output / 'delta/unit-before' / (unit + '.hepta'), raw)
            inverse_rows.append({'unit': unit, 'before_sha256': sha(raw), 'after_sha256': sha(result),
                                 'old_order': list(parsed['definitions']), 'new_order': order,
                                 'old_imports': list(parsed['imports']), 'new_imports': import_order,
                                 'old_prefix_hex': old_prefix.hex(), 'whole_inverse': True})
        B.parse_source(result, unit=True)
        put(target / entry['path'], result, stat.S_IMODE((source / entry['path']).stat().st_mode))
        results.append((entry, result))
    new_manifest = copy.deepcopy(manifest)
    new_manifest['name'] += '-linear-f32-gradient-' + request['name']
    new_manifest['runtime'] = {'path': 'runtime.hepta', 'sha256': sha(changed), **{k: current[k] for k in ('functions','blocks','instructions')}}
    for entry, (_, raw) in zip(new_manifest['units'], results):
        if entry['name'] in changed_units:
            entry['sha256'] = sha(raw); entry.pop('expected_object_sha256', None)
    reverse_manifest = copy.deepcopy(new_manifest)
    reverse_manifest['name'] = manifest['name']; reverse_manifest['runtime'] = manifest['runtime']
    for i, entry in enumerate(reverse_manifest['units']):
        if entry['name'] in changed_units: reverse_manifest['units'][i] = manifest['units'][i]
    assert encode(reverse_manifest) == manifest_raw
    put(target / 'runtime.hepta', changed)
    put(target / 'manifest.json', encode(new_manifest))
    put(a.output / 'candidate/tools/current_runtime/build.py', builder_raw)
    inspector = read(a.basis / 'tools/stack_budget/inspect_stack.py', INSPECTOR)
    put(a.output / 'candidate/tools/stack_budget/inspect_stack.py', inspector)
    for name, expected in [('stack-module-compiler', B.COMPILER), ('stack-linker-session', B.LINKER)]:
        put(a.output / 'toolchain' / name, read(a.toolchain / name, expected), 0o500)
    def reread(path, expected=None):
        raw = Path(path).read_bytes()
        if expected is not None: assert sha(raw) == expected
        return raw
    reconstructed, new_units, summary = B.check_sources(new_manifest, target, reread)
    assert reconstructed == changed
    reverse_definitions = {n: body for e, _, p in new_units if e['name'] not in B.SUPPORT
                           for n, body in p['definitions'].items()}
    assert reverse_definitions == current['definitions']
    for name, body in added.items():
        assert reverse_definitions.pop(name) == body
    for name, body in modified.items():
        assert reverse_definitions[name] == body
        reverse_definitions[name] = before[name]
    assert reverse_definitions == old['definitions']
    for entry, original, parsed in units:
        if entry['name'] in B.SUPPORT:
            assert next(r for e, r, _ in new_units if e['name'] == entry['name']) == original
            continue
        old_body = b''.join(parsed['definitions'].values())
        restored = original[:-len(old_body)] + b''.join(reverse_definitions[n] for n in parsed['definitions'])
        assert restored == original
    global_exports = {n: (e['name'], n) for e, _, p in new_units for n in p['exports']}
    graph = {(e['name'], n): {(e['name'], callee) if callee in p['definitions'] else global_exports[callee] for callee in targets}
             for e, _, p in new_units for n, targets in p['calls'].items()}
    visiting, done = set(), set()
    def visit(node):
        assert node not in visiting, ('recursive call graph', node)
        if node in done: return
        visiting.add(node)
        for other in graph[node]: visit(other)
        visiting.remove(node); done.add(node)
    for node in graph: visit(node)
    stats = []
    for entry, raw, parsed in new_units:
        stats.append({'unit': entry['name'], 'bytes': len(raw), 'sha256': sha(raw),
                      'definitions': len(parsed['definitions']), 'signatures': len(parsed['signatures']),
                      'instructions': parsed['instructions'], 'blocks': parsed['blocks'],
                      'external_calls': sum(x.decode() not in parsed['definitions'] for x in B.CALL.findall(raw))})
    calls = sum(r['external_calls'] for r in stats)
    assert calls <= 32768
    for name, raw in before.items(): put(a.output / 'delta/before' / (name + '.hepta'), raw)
    for name, raw in modified.items(): put(a.output / 'delta/after' / (name + '.hepta'), raw)
    for name, raw in added.items(): put(a.output / 'delta/added' / (name + '.hepta'), raw)
    put(a.output / 'delta/before/manifest.json', manifest_raw)
    put(a.output / 'delta/request.json', request_raw)
    put(a.output / 'delta/whole-unit-inverse.json', encode(inverse_rows))
    for path, row in ledger.items():
        assert physical(Path(path)) == row['physical'] and sha(Path(path).read_bytes()) == row['sha256']
    put(a.output / 'inputs.json', encode(list(ledger.values())))
    report = {'status': 'PASS_SOURCE_AND_WHOLE_INVERSE', 'basis': BASIS,
              'runtime': {'bytes': len(changed), 'sha256': sha(changed)},
              'manifest': {'bytes': len(encode(new_manifest)), 'sha256': sha(encode(new_manifest))},
              'functions': current['functions'], 'modified': list(modified), 'added': list(added), 'moves': moves,
              'units': stats, 'external_calls': calls, 'limits': LIMITS, 'inputs': len(ledger),
              'all_inputs_unchanged': True, 'whole_runtime_inverse': True, 'whole_manifest_inverse': True,
              'whole_unit_inverse': True, 'call_graph_acyclic': True,
              'complete_source_summary': summary, 'native_executed': False, 'Torch_executed': False,
              'default_promoted': False, 'source33_qualified': False, 'original35_qualified': False}
    put(a.output / 'report.json', encode(report))
    print(json.dumps({k: report[k] for k in ('status', 'runtime', 'manifest', 'functions', 'external_calls','inputs')}, sort_keys=True))


if __name__ == '__main__': main()
