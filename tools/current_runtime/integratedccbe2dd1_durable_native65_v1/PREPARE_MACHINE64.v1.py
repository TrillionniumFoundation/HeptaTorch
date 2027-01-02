#!/usr/bin/env python3
"""Count all imported calls and bind the original complete machine reader."""
import argparse
import ast
import hashlib
import json
import types
from collections import Counter
from pathlib import Path

B = Path('/workspace/library-files/heptatorch-execution-cp175')
OLD_ROOT = B / 'root-integrated-runtime-v5/machine-v2'
OLD = OLD_ROOT / 'controls/RUN_MACHINE64_LOCAL.py'


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_blob_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


def identity(path):
    value = pin(path.read_bytes())
    return {key: value[key] for key in ('bytes', 'sha256')}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        assert stream.write(raw) == len(raw)
    assert path.read_bytes() == raw


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--package', required=True, type=Path)
    parser.add_argument('--entry', required=True, type=Path)
    parser.add_argument('--native-build', required=True, type=Path)
    parser.add_argument('--native-relation', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    assert not args.output.exists()
    for path in (args.package, args.entry, args.native_build, args.native_relation, args.output):
        assert path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents))
    profile_raw = (args.package / 'PROFILE.json').read_bytes()
    profile = json.loads(profile_raw)
    counts = profile['source_counts']
    assert counts['functions'] == 4682 and counts['units_planned'] == 64
    builder_path = args.package / profile['builder']['path']
    builder_raw = builder_path.read_bytes()
    assert identity(builder_path) == {k: profile['builder'][k] for k in ('bytes', 'sha256')}
    builder = types.ModuleType('original_complete_builder_candidate_call_census')
    builder.__file__ = str(builder_path)
    exec(compile(builder_raw, str(builder_path), 'exec', dont_inherit=True), builder.__dict__)
    observed = {}

    def bind(path, expected=None):
        raw = builder.read_file(path, expected)
        assert path not in observed or observed[path] == raw
        observed[path] = raw
        return raw

    manifest_path = args.package / profile['source_manifest']
    manifest_raw = bind(manifest_path)
    manifest = json.loads(manifest_raw, object_pairs_hook=builder.unique_object)
    runtime, units, summary = builder.check_sources(manifest, manifest_path.parent, bind)
    assert len(units) == 64
    assert all(summary[key] == counts[key] for key in counts)
    rows = []
    for unit, source, parsed in units:
        imported = set(parsed['imports'])
        calls = Counter(target.decode('ascii') for target in builder.CALL.findall(source)
                        if target.decode('ascii') in imported)
        rows.append({'name': unit['name'], 'source': pin(source),
                     'imported_calls': sum(calls.values()), 'per_import_calls': dict(sorted(calls.items()))})
    total = sum(row['imported_calls'] for row in rows)
    for path, raw in observed.items():
        assert path.read_bytes() == raw
    assert builder_path.read_bytes() == builder_raw
    assert (args.package / 'PROFILE.json').read_bytes() == profile_raw
    census = {'schema': 'heptatorch.integrated-runtime-v9.full64.imported-call-census.v1',
              'source': pin(runtime), 'source_counts': summary, 'rows': rows,
              'imported_calls': total, 'original_builder': pin(builder_raw),
              'original_profile': pin(profile_raw), 'original_manifest': pin(manifest_raw),
              'all_inputs_unchanged': True, 'compiler_linker_or_application_executed': False}
    native_relation_raw = args.native_relation.read_bytes()
    native_relation = json.loads(native_relation_raw)
    assert native_relation['source'] == pin(runtime)
    assert native_relation['profile'] == pin(profile_raw)
    native_report = json.loads((args.native_build / 'REPORT.json').read_bytes())
    assert native_report['status'] == 'PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY'
    assert native_report['schema'] == native_relation['native_report_schema']
    original_raw = OLD.read_bytes()
    original = original_raw.decode()
    candidate = original
    edits = []

    def change(before, after, occurrences=1):
        nonlocal candidate
        assert before != after
        assert candidate.count(before) == occurrences, (before, candidate.count(before), occurrences)
        candidate = candidate.replace(before, after)
        edits.append({'before': before, 'after': after, 'occurrences': occurrences})

    change('/tmp/heptatorch-precision-f32-sum-order-v1/complete113-v1/package', str(args.package))
    change('/tmp/heptatorch-root-integrated-runtime-v5/native65', str(args.native_build))
    new_counts = {k: counts[k] for k in ('functions', 'blocks', 'instructions')}
    new_counts.update(external_calls=total, unit_count=64)
    change('EXPECTED_COUNTS={"functions":4668,"blocks":45290,"instructions":215006,"external_calls":27456,"unit_count":64}',
           'EXPECTED_COUNTS=' + json.dumps(new_counts, separators=(',', ':')))
    old_source_counts = '{"functions":4668,"blocks":45290,"instructions":215006,"units_planned":64}'
    change(old_source_counts, json.dumps({k: counts[k] for k in ('functions', 'blocks', 'instructions', 'units_planned')}, separators=(',', ':')))
    change('J["complete_core_bodies_matched"]==4668',
           'J["complete_core_bodies_matched"]==' + str(counts['functions']))
    for label, path in (('ENTRY', args.entry), ('PROFILE', args.package / 'PROFILE.json'),
                        ('REPORT', args.native_build / 'REPORT.json'), ('BUILD', args.native_build / 'cold/build.json'),
                        ('IMAGE', args.native_build / 'cold/heptatorch')):
        lines = [line for line in candidate.splitlines() if line.startswith('EXPECTED_' + label + '=')]
        assert len(lines) == 1
        change(lines[0], 'EXPECTED_' + label + '=' + json.dumps(identity(path), separators=(',', ':')))
    change('heptatorch.integratede5b9115d-sum-order.new-local-original65-diagnostic.v1', native_relation['native_report_schema'])
    change('newe5b9115dsumorder', 'new' + pin(runtime)['sha256'][:8] + 'summeanconstant', original.count('newe5b9115dsumorder'))
    inverse = candidate
    for edit in reversed(edits):
        assert inverse.count(edit['after']) == edit['occurrences']
        inverse = inverse.replace(edit['after'], edit['before'])
    assert inverse == original
    for tag in ('BLOCK_SPEC=', 'EXPECTED_LIMITS='):
        assert [line for line in original.splitlines() if line.startswith(tag)] == [line for line in candidate.splitlines() if line.startswith(tag)]
    controls = args.output / 'controls'
    compile(candidate, str(controls / 'RUN_MACHINE64_LOCAL.py'), 'exec', dont_inherit=True)
    write(controls / 'RUN_MACHINE64_LOCAL.py', candidate.encode())
    copies = []
    for name in ('ORIGINAL_MACHINE64_CONTROLLER.py', 'ORIGINAL_SUPERVISED65.py', 'CHECK_COMPLETE_ORIGINAL_HEADER.py'):
        path = OLD.parent / name
        raw = path.read_bytes()
        write(controls / name, raw)
        copies.append({'source': str(path), 'target': str(controls / name), 'content': pin(raw)})
    entry_raw = args.entry.read_bytes()
    write(controls / 'ENTRY.py', entry_raw)
    wrapper_raw = (OLD_ROOT / 'RUN_MACHINE_ONCE.py').read_bytes()
    write(args.output / 'RUN_MACHINE_ONCE.py', wrapper_raw)
    write(args.output / 'ALL64_IMPORTED_CALL_CENSUS.json', encode(census))
    relation = {'schema': 'heptatorch.integrated-runtime-v9.machine64.binding-inverse.v1',
                'original': {'path': str(OLD), 'content': pin(original_raw), 'text': original},
                'candidate': {'content': pin(candidate.encode()), 'text': candidate},
                'edits': edits, 'whole_inverse_equal': True, 'copied_controls': copies,
                'entry': pin(entry_raw), 'outer_unchanged': pin(wrapper_raw), 'census': pin(encode(census)),
                'native_relation': pin(native_relation_raw),
                'original_five_computation_blocks_and_all14_caps_unchanged': True,
                'compiler_linker_or_application_executed': False}
    write(args.output / 'COMPLETE_CONTROL_RELATION.json', encode(relation))
    assert OLD.read_bytes() == original_raw and args.native_relation.read_bytes() == native_relation_raw
    print(json.dumps({'status': 'PASS_COMPLETE64_CENSUS_AND_ORIGINAL_MACHINE_BINDING',
                      'imported_calls': total, 'source_counts': summary,
                      'controller': pin(candidate.encode()), 'census': pin(encode(census))}, sort_keys=True))


if __name__ == '__main__':
    main()
