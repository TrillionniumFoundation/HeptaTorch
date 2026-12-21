"""Materialize the finite F64 depth-two delta on the frozen complex-view merge.

The original builder, HIA instruction set, 31-unit layout and all 14 limits
remain fixed. Three whole bodies change and five helpers are added. The
pre-existing complex-view delta is independently inverted to its 8d3 basis.
"""
import argparse
import copy
import hashlib
import json
import os
import re
import stat
import sys
import time
import types
from pathlib import Path

BUILDER = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
INSPECTOR = '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
BASIS = 'd979cf65fbb2d7fd0256beb864b3b3160f8d0c39ea71f86649ee126394c78ec7'
BASIS_MANIFEST = '49c33932ae611207ad1a8b473e67ff1750d07769beb4ae9393bddccbb4557ca7'
ANCESTOR = '8d3e40cb5e6920a83bfa67515ee9ffe6fb39d52cc03eb2305a4d69b4d00f02b7'
BEFORE = {
    'f64binaryad_node_valid': '19fd080826d38326bb8044608dcaf211c82b91666cdf348f9f5ba44134353506',
    'f64binaryad_backward': '88a200f752a6785b4809fb40c9f47b1e461ba29e2acfae9bb2eb4deeafa81ac3',
    'f64binary_broadcast_forward_v1': 'ada0687823e060d9e560b8703a6fe3f5d1e68438714626fbab89064bda8f6980',
}
AFTER = {
    'f64binaryad_node_valid': '71712de7624137313449b4ccd851fe759e2316b09563e39d82263de0dbd4671e',
    'f64binaryad_backward': 'f8be356ef8cf94e7542f3fb9a6be133bd4cc5f4781ac2de7abadf9ece7a8d63d',
    'f64binary_broadcast_forward_v1': 'ebf74ce55d309d574f09686142a8457f3a72d994e338f8b52204ff0ef83289c3',
}
ADDED = {
    'f64binary_depth1_valid_v1': ('scan3920v1_03', '1d666510be107d834f5ee3c8d19a080b10a493cfacbe9f7dfa1a80227e5359d4'),
    'f64binary_depth2_operand_v1': ('scan3920v1_03', 'dd15e198433270067f0243154ba658f1c3c4ff6ee68b5e2a553ff4c72bd8e42f'),
    'f64binary_depth1_backward_v1': ('scan3920v1_18', '7be0331df18bcb6ba81c2591c1843448d910d2d98174fc92cbff7ae274b83485'),
    'f64binary_depth2_saved_check_v1': ('scan3920v1_18', 'e5f7f0928ee8cea4de68a196562d6d295fce60d306748336f39de4e30af3e10c'),
    'f64binary_depth2_parent_backward_v1': ('scan3920v1_18', 'e784d90eab021e12a9006ef11c2e907fed377e7ff354c1874e201532bb6d3281'),
}
VIEW_MODIFIED = {'complex_command_refusal_v1', 'rankn_descriptor_valid',
                 'rankn_views_admit', 'to_strided_view'}
VIEW_ADDED = 'complex_same_dtype_view_state_v1'
EXPECTED_LIMITS = {'source_bytes': 1048576, 'object_bytes': 1048576,
                   'functions': 256, 'blocks': 2560, 'blocks_per_function': 256,
                   'instructions': 8192, 'parameters': 16, 'results': 3,
                   'objects': 64, 'link_bytes': 33554432, 'image_bytes': 16777216,
                   'stack_path_bytes': 8384512, 'stack_bytes': 8388608,
                   'stack_reserve_bytes': 4096}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def identity(path):
    s = path.lstat()
    assert stat.S_ISREG(s.st_mode) and not path.is_symlink()
    return {key: getattr(s, key) for key in ('st_dev', 'st_ino', 'st_mode', 'st_nlink',
                                            'st_size', 'st_mtime_ns', 'st_ctime_ns')}


def put(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as handle:
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())
    path.chmod(mode)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('basis', 'ancestor', 'view-delta', 'toolchain', 'helpers', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    ledger = {}

    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        physical = identity(path)
        raw = path.read_bytes()
        assert identity(path) == physical
        if expected is not None:
            assert sha(raw) == expected, str(path)
        row = {'path': str(path), 'bytes': len(raw), 'sha256': sha(raw), 'physical': physical}
        assert str(path) not in ledger or ledger[str(path)] == row
        ledger[str(path)] = row
        return raw

    read(Path(__file__))
    source = args.basis / 'tools/current_runtime/source'
    builder_path = args.basis / 'tools/current_runtime/build.py'
    builder_raw = read(builder_path, BUILDER)
    B = types.ModuleType('original_frozen_source_builder')
    B.__file__ = str(builder_path.resolve())
    exec(compile(builder_raw, str(builder_path), 'exec'), B.__dict__)
    assert B.LIMITS == EXPECTED_LIMITS and len(B.LIMITS) == 14
    manifest_raw = read(source / 'manifest.json', BASIS_MANIFEST)
    manifest = json.loads(manifest_raw)
    assert encoded(manifest) == manifest_raw and 'expected_native_sha256' not in manifest
    runtime, units, old_summary = B.check_sources(manifest, source, read)
    assert sha(runtime) == BASIS and len(runtime) == 12086761 and len(units) == 31
    old = B.parse_source(runtime)
    assert old['functions'] == 3781
    providers = {name: entry['name'] for entry, _, parsed in units if entry['name'] not in B.SUPPORT
                 for name in parsed['definitions']}
    assert set(providers) == set(old['definitions'])

    # Independently bind all five complex-view bodies and reconstruct the exact ancestor.
    ancestor = read(args.ancestor, ANCESTOR)
    ancestor_parsed = B.parse_source(ancestor)
    view_before, view_after = {}, {}
    for name in sorted(VIEW_MODIFIED):
        view_before[name] = read(args.view_delta / 'before' / (name + '.hepta'))
        view_after[name] = read(args.view_delta / 'after' / (name + '.hepta'))
        assert ancestor_parsed['definitions'][name] == view_before[name]
        assert old['definitions'][name] == view_after[name]
    view_added = read(args.view_delta / 'added' / (VIEW_ADDED + '.hepta'))
    assert old['definitions'][VIEW_ADDED] == view_added and VIEW_ADDED not in ancestor_parsed['definitions']
    assert set(old['definitions']) == set(ancestor_parsed['definitions']) | {VIEW_ADDED}
    assert all(old['definitions'][name] == body for name, body in ancestor_parsed['definitions'].items()
               if name not in VIEW_MODIFIED)
    view_inverse = runtime
    assert view_inverse.count(view_added) == 1
    view_inverse = view_inverse.replace(view_added, b'', 1)
    for name in sorted(VIEW_MODIFIED):
        assert view_inverse.count(view_after[name]) == 1
        view_inverse = view_inverse.replace(view_after[name], view_before[name], 1)
    assert view_inverse == ancestor
    assert not (VIEW_MODIFIED & set(BEFORE))

    originals = {name: old['definitions'][name] for name in BEFORE}
    assert all(sha(raw) == BEFORE[name] for name, raw in originals.items())
    modified = {name: read(args.helpers / (name + '.hepta'), expected) for name, expected in AFTER.items()}
    added = {name: read(args.helpers / (name + '.hepta'), expected) for name, (_, expected) in ADDED.items()}
    assert not (set(added) & set(old['definitions']))
    for name, body in {**modified, **added}.items():
        parsed = B.parse_source(b'hia-asm.v1 hepta.hia.program.v8 depth2_delta\n' + body)
        assert parsed['definitions'] == {name: body}
    derivation_raw = read(args.helpers / 'derivation.json')
    derivation = json.loads(derivation_raw)
    assert derivation['originals'] == BEFORE
    bases = {**originals, 'f64binary_depth1_valid_v1': originals['f64binaryad_node_valid'],
             'f64binary_depth1_backward_v1': originals['f64binaryad_backward']}
    for name, base in bases.items():
        transformations = derivation['rows'][name]['source_changes']
        current = base
        for row in transformations:
            a, b = row['before_text'].encode(), row['after_text'].encode()
            assert current.count(a) == row['count']
            current = current.replace(a, b)
        assert current == {**modified, **added}[name]
        for row in reversed(transformations):
            a, b = row['before_text'].encode(), row['after_text'].encode()
            assert current.count(b) == row['count']
            current = current.replace(b, a)
        assert current == base

    changed = runtime
    for name in modified:
        assert changed.count(originals[name]) == 1
        changed = changed.replace(originals[name], modified[name], 1)
    changed += b''.join(added.values())
    inverse = changed
    for body in reversed(list(added.values())):
        assert inverse.endswith(body)
        inverse = inverse[:-len(body)]
    for name in reversed(list(modified)):
        assert inverse.count(modified[name]) == 1
        inverse = inverse.replace(modified[name], originals[name], 1)
    assert inverse == runtime
    current = B.parse_source(changed)
    assert current['functions'] == 3786 and set(current['definitions']) == set(old['definitions']) | set(added)
    assert all(current['definitions'][name] == body for name, body in old['definitions'].items() if name not in modified)
    opcodes = lambda raw: {line.split(b' = ', 1)[1].split(b'(', 1)[0] for line in raw.splitlines() if b' = ' in line}
    assert opcodes(changed) == opcodes(runtime)
    for name in modified:
        put(out / 'delta/before' / (name + '.hepta'), originals[name])
        put(out / 'delta/after' / (name + '.hepta'), modified[name])
    for name, raw in added.items():
        put(out / 'delta/added' / (name + '.hepta'), raw)
    put(out / 'delta/before/manifest.json', manifest_raw)
    put(out / 'delta/derivation.json', derivation_raw)
    for name in sorted(VIEW_MODIFIED):
        put(out / 'fusion/before' / (name + '.hepta'), view_before[name])
        put(out / 'fusion/after' / (name + '.hepta'), view_after[name])
    put(out / 'fusion/added' / (VIEW_ADDED + '.hepta'), view_added)

    candidate = out / 'candidate'
    target = candidate / 'tools/current_runtime/source'
    products, unit_inverse = [], []
    changed_units = {providers[name] for name in modified} | {unit for unit, _ in ADDED.values()}
    assert changed_units == {'scan3920v1_03', 'scan3920v1_18'}
    for entry, raw, parsed in units:
        name = entry['name']
        if name not in changed_units:
            result = raw
        else:
            bodies = dict(parsed['definitions'])
            local_modified = {n: modified[n] for n in modified if n in bodies}
            local_added = {n: added[n] for n, (unit, _) in ADDED.items() if unit == name}
            bodies.update(local_modified)
            bodies.update(local_added)
            first = raw.split(b'\n', 1)[0] + b'\n'
            old_exports = b'exports(' + ','.join(parsed['exports']).encode() + b')\n'
            imports = [match[0] for match in B.HEADER.finditer(raw) if match[5] == b'external()']
            old_prefix = first + old_exports + b''.join(imports)
            assert old_prefix + b''.join(parsed['definitions'].values()) == raw
            targets = {callee.decode() for body in bodies.values() for callee in B.CALL.findall(body)} - set(bodies)
            missing = sorted(targets - set(parsed['imports']))
            new_imports = []
            for function in missing:
                header = B.HEADER.match(current['definitions'][function])
                assert header is not None and header[5].startswith(b'entry(')
                new_imports.append(header[0].replace(header[5], b'external()'))
            exports = b'exports(' + ','.join(parsed['exports'] + list(local_added)).encode() + b')\n'
            new_prefix = first + exports + b''.join(imports + new_imports)
            result = new_prefix + b''.join(bodies.values())
            inverted = result[len(new_prefix):]
            for body in reversed(list(local_added.values())):
                assert inverted.endswith(body)
                inverted = inverted[:-len(body)]
            for function in reversed(list(local_modified)):
                assert inverted.count(modified[function]) == 1
                inverted = inverted.replace(modified[function], originals[function], 1)
            assert old_prefix + inverted == raw
            put(out / 'delta/unit-before' / (name + '.hepta'), raw)
            unit_inverse.append({'unit': name, 'before': {'bytes': len(raw), 'sha256': sha(raw)},
                                 'after': {'bytes': len(result), 'sha256': sha(result)},
                                 'whole_inverse': True, 'old_imports_byte_identical': True,
                                 'added_imports': missing, 'added_exports': list(local_added)})
        B.parse_source(result, unit=True)
        put(target / entry['path'], result, stat.S_IMODE((source / entry['path']).stat().st_mode))
        products.append((entry, result))
    new_manifest = copy.deepcopy(manifest)
    new_manifest['name'] += '-f64-binary-depth2-v1'
    new_manifest['runtime'] = {'path': 'runtime.hepta', 'sha256': sha(changed),
                               **{key: current[key] for key in ('functions', 'blocks', 'instructions')}}
    for entry, (old_entry, result) in zip(new_manifest['units'], products):
        assert entry == old_entry
        if entry['name'] in changed_units:
            entry.pop('expected_object_sha256', None)
            entry['sha256'] = sha(result)
        else:
            assert sha(result) == entry['sha256']
    reversed_manifest = copy.deepcopy(new_manifest)
    reversed_manifest['name'] = manifest['name']
    reversed_manifest['runtime'] = manifest['runtime']
    for index, entry in enumerate(reversed_manifest['units']):
        if entry['name'] in changed_units:
            reversed_manifest['units'][index] = manifest['units'][index]
    assert encoded(reversed_manifest) == manifest_raw
    put(target / 'runtime.hepta', changed, stat.S_IMODE((source / 'runtime.hepta').stat().st_mode))
    new_manifest_raw = encoded(new_manifest)
    put(target / 'manifest.json', new_manifest_raw)
    put(candidate / 'tools/current_runtime/build.py', builder_raw, stat.S_IMODE(builder_path.stat().st_mode))
    inspector_path = args.basis / 'tools/stack_budget/inspect_stack.py'
    put(candidate / 'tools/stack_budget/inspect_stack.py', read(inspector_path, INSPECTOR),
        stat.S_IMODE(inspector_path.stat().st_mode))
    for name, expected in [('stack-module-compiler', B.COMPILER), ('stack-linker-session', B.LINKER)]:
        put(out / 'toolchain' / name, read(args.toolchain / name, expected), 0o500)

    def new_read(path, expected=None):
        raw = Path(path).read_bytes()
        if expected is not None:
            assert sha(raw) == expected
        return raw

    reconstructed, new_units, summary = B.check_sources(new_manifest, target, new_read)
    assert reconstructed == changed
    # Support modules contain private helpers whose names intentionally overlap
    # core functions. Resolve calls by the original unit/import scope.
    global_exports = {name: (entry['name'], name) for entry, _, parsed in new_units
                      for name in parsed['exports']}
    all_calls = {}
    for entry, _, parsed in new_units:
        for name, targets in parsed['calls'].items():
            all_calls[(entry['name'], name)] = {
                (entry['name'], callee) if callee in parsed['definitions'] else global_exports[callee]
                for callee in targets}
    visiting, done = set(), set()

    def visit(name):
        assert name not in visiting, 'recursive call graph: ' + repr(name)
        if name in done:
            return
        visiting.add(name)
        for target in all_calls[name]:
            assert target in all_calls
            visit(target)
        visiting.remove(name)
        done.add(name)

    for name in all_calls:
        visit(name)
    old_external = sum(callee.decode() not in parsed['definitions'] for _, raw, parsed in units for callee in B.CALL.findall(raw))
    rows = []
    for entry, raw, parsed in new_units:
        external = sum(callee.decode() not in parsed['definitions'] for callee in B.CALL.findall(raw))
        rows.append({'unit': entry['name'], 'bytes': len(raw), 'sha256': sha(raw),
                     'definitions': len(parsed['definitions']), 'signatures': len(parsed['signatures']),
                     'instructions': parsed['instructions'], 'blocks': parsed['blocks'], 'external_calls': external})
    total_external = sum(row['external_calls'] for row in rows)
    assert total_external <= 32768
    assert sum(a[1] == b[1] for a, b in zip(units, new_units)) == 29
    for path, row in ledger.items():
        assert identity(Path(path)) == row['physical'] and sha(Path(path).read_bytes()) == row['sha256']
    put(out / 'inputs.json', encoded(list(ledger.values())))
    put(out / 'delta/unit-inverse.json', encoded(unit_inverse))
    report = {'schema': 'heptatorch.f64-binary.depth2-source.v1', 'status': 'PASS_COMPLETE_SOURCE_INVERSE',
              'ancestor': ANCESTOR, 'baseline': {'runtime_sha256': BASIS, 'manifest_sha256': BASIS_MANIFEST},
              'runtime': {'bytes': len(changed), 'sha256': sha(changed)},
              'manifest': {'bytes': len(new_manifest_raw), 'sha256': sha(new_manifest_raw)},
              'changed_functions': list(modified), 'added_functions': {name: unit for name, (unit, _) in ADDED.items()},
              'unchanged_old_functions': 3778, 'unchanged_complete_units': 29,
              'complex_view_five_bodies_byte_identical': True, 'complex_view_ancestor_whole_inverse': True,
              'whole_runtime_inverse': True, 'whole_unit_inverse': True, 'whole_manifest_inverse': True,
              'old_imports_unchanged': True, 'support_units_unchanged': True,
              'old_function_placement_unchanged': True, 'call_graph_acyclic': True,
              'instruction_opcodes_unchanged': True, 'limits': B.LIMITS,
              'external_calls_before': old_external, 'external_calls_after': total_external,
              'external_calls_limit': 32768, 'complete_source_summary': summary, 'units': rows,
              'input_count': len(ledger), 'all_inputs_unchanged': True,
              'native_executed': False, 'torch_executed': False, 'source33_qualified': False,
              'original35_qualified': False, 'default_changed': False, 'elapsed_seconds': time.monotonic() - started}
    put(out / 'source-report.json', encoded(report))
    print(json.dumps({key: report[key] for key in ('status', 'runtime', 'manifest', 'external_calls_before',
                                                  'external_calls_after', 'input_count', 'elapsed_seconds')}, sort_keys=True))


if __name__ == '__main__':
    main()
