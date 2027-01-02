#!/usr/bin/env python3
"""Count every imported call in all 64 pinned units before binding a new reader."""
import ast
import hashlib
import json
import types
from collections import Counter
from pathlib import Path

B = Path('/workspace/library-files/heptatorch-execution-cp175/root-integrated-runtime-v5')
P = Path('/tmp/heptatorch-precision-f32-sum-order-v1/complete113-v1/package')
OLD = B / 'durable-complete-machine'
NEW = B / 'machine-v2'

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_blob_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}

def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()

def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        assert f.write(raw) == len(raw)
    assert path.read_bytes() == raw

def main():
    assert not NEW.exists(), 'fresh metadata-bound reader only'
    profile_raw = (P / 'PROFILE.json').read_bytes()
    profile = json.loads(profile_raw)
    builder_path = P / profile['builder']['path']
    builder = builder_path.read_bytes()
    assert pin(builder)['sha256'] == profile['builder']['sha256']
    assert len(builder) == profile['builder']['bytes']
    mod = types.ModuleType('original_complete_builder_import_census')
    mod.__file__ = str(builder_path)
    exec(compile(builder, str(builder_path), 'exec', dont_inherit=True), mod.__dict__)
    inputs = {}
    def bind(path, expected=None):
        raw = mod.read_file(path, expected)
        assert path not in inputs or inputs[path] == raw
        inputs[path] = raw
        return raw
    manifest_path = P / profile['source_manifest']
    manifest_raw = bind(manifest_path)
    manifest = json.loads(manifest_raw, object_pairs_hook=mod.unique_object)
    runtime, units, summary = mod.check_sources(manifest, P / profile['source_roots']['source82'], bind)
    assert len(units) == 64
    rows = []
    for entry, source, parsed in units:
        imports = set(parsed['imports'])
        calls = Counter(target.decode('ascii') for target in mod.CALL.findall(source)
                        if target.decode('ascii') in imports)
        rows.append({'name': entry['name'], 'source': pin(source),
                     'imported_calls': sum(calls.values()), 'per_import_calls': dict(sorted(calls.items()))})
    total = sum(row['imported_calls'] for row in rows)
    for path, raw in inputs.items():
        assert path.read_bytes() == raw, str(path)
    assert builder_path.read_bytes() == builder
    assert (P / 'PROFILE.json').read_bytes() == profile_raw
    census = {'schema': 'heptatorch.integratede5b9115d.full64.imported-call-census.v2',
              'source': pin(runtime), 'source_counts': summary,
              'original_builder': pin(builder), 'original_profile': pin(profile_raw),
              'original_manifest': pin(manifest_raw), 'rows': rows,
              'imported_calls': total, 'all_inputs_unchanged': True,
              'compiler_or_linker_or_native_application_executed': False}
    write(B / 'ALL64_IMPORTED_CALL_CENSUS.v2.json', encode(census))
    original = (OLD / 'controls/RUN_MACHINE64_LOCAL.py').read_bytes()
    before = b'"external_calls":27455,'
    after = ('"external_calls":' + str(total) + ',').encode()
    assert original.count(before) == 1 and before != after
    candidate = original.replace(before, after)
    assert candidate.replace(after, before) == original
    ast.parse(candidate)
    copies = []
    for path in sorted((OLD / 'controls').iterdir()):
        if not path.is_file() or path.name == 'RUN_MACHINE64_LOCAL.py':
            continue
        raw = path.read_bytes()
        target = NEW / 'controls' / path.name
        write(target, raw)
        copies.append({'source': str(path), 'target': str(target), 'content': pin(raw)})
    wrapper = (OLD / 'RUN_MACHINE_ONCE.py').read_bytes()
    write(NEW / 'RUN_MACHINE_ONCE.py', wrapper)
    write(NEW / 'controls/RUN_MACHINE64_LOCAL.py', candidate)
    relation = {'schema': 'heptatorch.integratede5b9115d.machine-census-metadata-correction.v2',
                'original': {'path': str(OLD / 'controls/RUN_MACHINE64_LOCAL.py'),
                             'content': pin(original), 'text': original.decode()},
                'candidate': {'path': str(NEW / 'controls/RUN_MACHINE64_LOCAL.py'),
                              'content': pin(candidate), 'text': candidate.decode()},
                'edits': [{'before': before.decode(), 'after': after.decode(), 'occurrences': 1}],
                'whole_forward_inverse_equal': True, 'copied_controls': copies,
                'outer_unchanged': pin(wrapper), 'census': pin(encode(census)),
                'original_five_computation_blocks_and_all14_caps_unchanged': True,
                'original_machine49581_failure_unchanged': True,
                'native_runtime_image_and_source_unchanged': True}
    write(NEW / 'COMPLETE_CONTROL_RELATION.json', encode(relation))
    print(json.dumps({'status': 'PASS_COMPLETE64_CENSUS_AND_NARROW_METADATA_BINDING',
                      'imported_calls': total, 'units': len(rows),
                      'census': pin(encode(census)), 'controller': pin(candidate)}, sort_keys=True))

if __name__ == '__main__':
    main()
