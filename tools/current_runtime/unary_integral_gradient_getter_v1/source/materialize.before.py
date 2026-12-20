"""Apply five exact F64 ReLU/sqrt bodies and zero helpers with all original limits.

--memory-only runs the unchanged builder source admission on virtual complete
files and saves only the checked manifest/report. Normal mode additionally
writes the complete 33 source files to a fresh directory for the public builder.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import types

BASIS = '108770d918418be66e5fc09314c664cba33ea80ee02ccd41b54c55c60e17ff3e'
BASIS_MANIFEST = '1ebf06667138b66d7bdb66af983f90e1e999b4e3f1deddcb66aeb33431e87b37'
BUILDER = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
EXPECTED_NATIVE = '07fa83c5b60b717807390820a7675f86dd2047c1d66f1829648ca8ace8f06003'
MOVES = [('f64ad_compute', 'scan3920v1_05', 'scan3920v1_07'),
         ('native_f64_sqrt_word', 'scan3920v1_07', 'scan3920v1_05')]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()


def pin(path):
    assert not path.is_symlink()
    with path.open('rb') as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size,
                         s.st_mtime_ns, s.st_ctime_ns)
    assert stat.S_ISREG(before.st_mode) and fields(before) == fields(after)
    return raw, dict(bytes=len(raw), sha256=sha(raw), physical=list(fields(before)))


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--basis-source', type=Path, required=True)
    parser.add_argument('--basis-build', type=Path, required=True)
    parser.add_argument('--builder', type=Path, required=True)
    parser.add_argument('--delta', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--memory-only', action='store_true')
    args = parser.parse_args()
    assert not args.output.exists()
    inputs = {}

    def read(path, expected=None):
        raw, physical = pin(path)
        assert expected is None or sha(raw) == expected, str(path)
        inputs[str(path.resolve())] = physical
        return raw

    builder_raw = read(args.builder)
    assert len(builder_raw) == 18797 and sha(builder_raw) == BUILDER
    module = types.ModuleType('unchanged_complete_builder')
    module.__file__ = str(args.builder.resolve())
    exec(compile(builder_raw, str(args.builder), 'exec'), module.__dict__)
    assert module.LIMITS == {
        'source_bytes': 1048576, 'object_bytes': 1048576, 'functions': 256,
        'blocks': 2560, 'blocks_per_function': 256, 'instructions': 8192,
        'parameters': 16, 'results': 3, 'objects': 64, 'link_bytes': 33554432,
        'image_bytes': 16777216, 'stack_path_bytes': 8384512,
        'stack_bytes': 8388608, 'stack_reserve_bytes': 4096}
    source = args.basis_source.resolve()
    original_runtime = read(source / 'runtime.hepta', BASIS)
    original_manifest = read(source / 'manifest.json', BASIS_MANIFEST)
    manifest = json.loads(original_manifest)
    build = json.loads(read(args.basis_build))
    assert build['status'] == 'PASS_NATIVE_BUILD_ONLY'
    assert build['source_sha256'] == BASIS and build['native_sha256'] == EXPECTED_NATIVE
    assert build['all_inputs_unchanged'] and len(build['units']) == 31
    delta = json.loads(read(args.delta / 'source-change.json'))
    assert delta['basis_source_sha256'] == BASIS and delta['added_functions'] == 0
    pairs = []
    for row in delta['changes']:
        old = read(args.delta / row['before']['path'], row['before']['sha256'])
        new = read(args.delta / row['after']['path'], row['after']['sha256'])
        assert len(old) == row['before']['bytes'] and len(new) == row['after']['bytes']
        assert original_runtime.count(old) == 1
        pairs.append((row['function'], old, new))
    assert [item[0] for item in pairs] == ['halfgraph2914_previous_unary', 'f64ad_compute', 'f64mmad2806_previous_f64ad_node_valid', 'f64mmad2806_previous_f64ad_vjp_word', 'typedclone2711_previous_tensor_row_release']
    additions = []
    for row in delta['additions']:
        body = read(args.delta / row['path'], row['sha256'])
        assert len(body) == row['bytes']
        assert body.startswith(('fn ' + row['function'] + '(').encode())
        additions.append((row['function'], body, row['unit']))
    assert len(additions) == 0
    runtime = original_runtime
    for _, old, new in pairs:
        runtime = runtime.replace(old, new)
    runtime += b''.join(body for _, body, _ in additions)
    assert sha(runtime) == delta['result_source_sha256']
    parsed_runtime = module.parse_source(runtime)
    basis_parsed = module.parse_source(original_runtime)
    assert set(parsed_runtime['definitions']) == set(basis_parsed['definitions']) | {name for name, _, _ in additions}
    inverse = runtime
    for _, body, _ in reversed(additions):
        assert inverse.count(body) == 1
        inverse = inverse.replace(body, b'')
    for _, old, new in reversed(pairs):
        assert inverse.count(new) == 1
        inverse = inverse.replace(new, old)
    assert inverse == original_runtime
    target = copy.deepcopy(manifest)
    target['name'] = 'f64_relu_sqrt_ad_v1'
    target.pop('expected_native_sha256', None)
    target['runtime'].update(sha256=sha(runtime), **{
        key: parsed_runtime[key] for key in ('functions', 'blocks', 'instructions')})
    files = {'runtime.hepta': runtime}
    changed_units, added_imports = [], {}
    placements = {name: [] for name, _, _ in pairs}
    baseline_external_calls = candidate_external_calls = 0
    unit_envelopes = []
    unit_inverse_records = {}
    for entry in target['units']:
        relative = Path(entry['path'])
        assert not relative.is_absolute() and '..' not in relative.parts
        original = read(source / relative, entry['sha256'])
        original_unit = module.parse_source(original, unit=True)
        baseline_external_calls += sum(
            name.decode() not in original_unit['definitions']
            for body in original_unit['definitions'].values() for name in module.CALL.findall(body))
        changed = original
        operations = []
        def splice(offset, old, new, purpose):
            nonlocal changed
            assert changed[offset:offset + len(old)] == old
            operations.append((offset, old, new, purpose))
            changed = changed[:offset] + new + changed[offset + len(old):]
        def once(old, new, purpose):
            assert old and changed.count(old) == 1, (entry['name'], purpose)
            splice(changed.index(old), old, new, purpose)
        for name, old, new in pairs:
            occurrences = changed.count(old)
            assert occurrences in (0, 1)
            if occurrences:
                placements[name].append(entry['name'])
                once(old, new, 'replace body ' + name)
        away = [name for name, from_unit, to_unit in MOVES if from_unit == entry['name']]
        here = [name for name, from_unit, to_unit in MOVES if to_unit == entry['name']]
        local_additions = [(name, body) for name, body, unit in additions if unit == entry['name']]
        for name in away:
            assert name in original_unit['definitions']
            once(parsed_runtime['definitions'][name], b'', 'move whole body away ' + name)
        for name in here:
            assert name not in original_unit['definitions']
            declaration = re.search(rb'^fn ' + name.encode() + rb'\([^\n]*external\(\)\n', changed, re.M)
            if declaration:
                once(declaration.group(), b'', 'remove declaration now local ' + name)
        export_match = re.search(rb'^exports\(([^\n]*)\)\n', changed, re.M)
        assert export_match
        old_exports = export_match.group()
        export_names = export_match.group(1).decode().split(',')
        assert all(name in export_names for name in away)
        new_export_names = [name for name in export_names if name not in away]
        new_export_names += here + [name for name, _ in local_additions]
        assert len(new_export_names) == len(set(new_export_names))
        new_exports = ('exports(' + ','.join(new_export_names) + ')\n').encode()
        if new_exports != old_exports:
            once(old_exports, new_exports, 'exact export relocation')
        for name in here:
            body = parsed_runtime['definitions'][name]
            splice(len(changed), b'', body, 'append relocated whole body ' + name)
        for name, body in local_additions:
            splice(len(changed), b'', body, 'append new helper ' + name)
        local_names = (set(original_unit['definitions']) - set(away)) | set(here) | {name for name, _ in local_additions}
        signatures = (set(original_unit['signatures']) - set(away)) | set(here) | {name for name, _ in local_additions}
        all_calls = set()
        for name in local_names:
            match = re.search(rb'^fn ' + name.encode() + rb'\([^\n]*entry\(', changed, re.M)
            assert match
            end = changed.index(b'\nend\n', match.start()) + 5
            body = changed[match.start():end]
            all_calls.update(target.decode() for target in module.CALL.findall(body))
        missing = sorted(all_calls - signatures)
        if missing:
            headers = []
            for name in missing:
                body = parsed_runtime['definitions'][name]
                match = module.HEADER.match(body)
                assert match
                header = re.sub(rb'entry\([A-Za-z_][A-Za-z_0-9]*\)\n$', b'external()\n', match[0])
                headers.append(header)
            first = next(module.HEADER.finditer(changed)).start()
            splice(first, b'', b''.join(headers), 'declare exact provider signatures')
            added_imports[entry['name']] = missing
        parsed = module.parse_source(changed, unit=True)
        assert set(parsed['definitions']) == local_names
        candidate_external_calls += sum(
            name.decode() not in parsed['definitions']
            for body in parsed['definitions'].values() for name in module.CALL.findall(body))
        if changed != original:
            changed_units.append(entry['name'])
            entry.pop('expected_object_sha256', None)
        else:
            entry['expected_object_sha256'] = next(item['object_sha256'] for item in build['units']
                                                  if item['name'] == entry['name'])
        entry['sha256'] = sha(changed)
        files[entry['path']] = changed
        unit_envelopes.append(dict(name=entry['name'], source_bytes=len(changed),
            signatures=len(parsed['signatures']), functions=parsed['functions'],
            blocks=parsed['blocks'], instructions=parsed['instructions']))
        inverse_unit = changed
        for offset, old, new, purpose in reversed(operations):
            assert inverse_unit[offset:offset + len(new)] == new, (entry['name'], purpose)
            inverse_unit = inverse_unit[:offset] + old + inverse_unit[offset + len(new):]
        assert inverse_unit == original
        unit_inverse_records[entry['name']] = [
            dict(offset=offset, purpose=purpose, before_bytes=len(old), before_sha256=sha(old),
                 after_bytes=len(new), after_sha256=sha(new))
            for offset, old, new, purpose in operations]
    assert all(len(places) == 1 for places in placements.values())
    assert set(changed_units) == {place for places in placements.values() for place in places}
    assert baseline_external_calls == 32547
    assert candidate_external_calls <= 32768
    files['manifest.json'] = encoded(target)
    virtual_root = args.output.resolve()
    _, _, summary = module.check_sources(target, virtual_root,
        lambda path, expected: files[str(path.relative_to(virtual_root))]
        if sha(files[str(path.relative_to(virtual_root))]) == expected else (_ for _ in ()).throw(AssertionError(path)))
    assert summary['source_sha256'] == sha(runtime) and summary['units_planned'] == 31
    args.output.mkdir(parents=True, exist_ok=False)
    outputs = {}
    for relative, raw in sorted(files.items()):
        outputs[relative] = dict(bytes=len(raw), sha256=sha(raw), mode=384)
        if not args.memory_only or relative == 'manifest.json':
            path = args.output / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            path.chmod(0o600)
            assert path.read_bytes() == raw
    assert all(pin(Path(path))[1] == physical for path, physical in inputs.items())
    report = dict(schema='heptatorch.f64.relu-sqrt.source-materialization.v1',
        status='PASS_COMPLETE_SOURCE_CHECK_ONLY', memory_only=args.memory_only,
        inputs=inputs, all_inputs_unchanged=True, outputs=outputs, complete_source_inverse=True,
        complete_unit_inverses=True, complete_module_relocation_inverses=True, module_moves=MOVES, unit_inverse_records=unit_inverse_records, complete_body_placements=placements, changed_functions=[name for name, _, _ in pairs],
        changed_units=changed_units, added_imports=added_imports, added_functions=len(additions), additions=delta['additions'],
        baseline_external_calls=baseline_external_calls, external_calls=candidate_external_calls,
        external_call_limit=32768, limits=module.LIMITS, unit_envelopes=unit_envelopes,
        build_summary=summary, builder_sha256=sha(builder_raw), source_sha256=sha(runtime),
        manifest_sha256=sha(files['manifest.json']), native_executed=False,
        source33_qualified=False, original35_qualified=False, full_pytorch_rewrite_complete=False)
    (args.output / 'materialization.json').write_bytes(encoded(report))
    print(json.dumps({key: report[key] for key in ('status', 'source_sha256', 'manifest_sha256',
                                                'external_calls', 'changed_units', 'added_imports')}))


if __name__ == '__main__':
    main()
