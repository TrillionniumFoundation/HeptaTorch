#!/usr/bin/env python3
"""Bind the original 65-process controller to a complete, newly checked source."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

B = Path('/workspace/library-files/heptatorch-execution-cp175')
OLD = B / 'root-integrated-runtime-v5/RUN_NATIVE65.v1.py'


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_blob_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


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
    parser.add_argument('--runtime-sha256', required=True)
    parser.add_argument('--native-output', required=True, type=Path)
    parser.add_argument('--control-output', required=True, type=Path)
    args = parser.parse_args()
    for path in (args.package, args.entry, args.native_output, args.control_output):
        assert path.is_absolute()
        assert not any(part.is_symlink() for part in (path, *path.parents))
    assert not args.native_output.exists()
    assert not args.control_output.exists()
    profile_raw = (args.package / 'PROFILE.json').read_bytes()
    profile = json.loads(profile_raw)
    runtime_raw = (args.package / 'source82/tools/current_runtime/source/runtime.hepta').read_bytes()
    assert pin(runtime_raw)['sha256'] == args.runtime_sha256
    counts = profile['source_counts']
    assert counts['functions'] == 4671 and counts['units_planned'] == 64
    entry_raw = args.entry.read_bytes()
    entry_tree = ast.parse(entry_raw)
    expected_profile = [node.value for node in entry_tree.body
                        if isinstance(node, ast.Assign)
                        and any(isinstance(t, ast.Name) and t.id == 'EXPECTED_PROFILE' for t in node.targets)]
    assert len(expected_profile) == 1
    assert ast.literal_eval(expected_profile[0]) == {k: pin(profile_raw)[k] for k in ('bytes', 'sha256')}
    original_raw = OLD.read_bytes()
    original = original_raw.decode('utf-8')
    candidate = original
    edits = []

    def change(before, after, occurrences=1):
        nonlocal candidate
        assert before != after
        assert candidate.count(before) == occurrences, (before, candidate.count(before), occurrences)
        candidate = candidate.replace(before, after)
        edits.append({'before': before, 'after': after, 'occurrences': occurrences})

    change('/tmp/heptatorch-precision-f32-sum-order-v1/complete113-v1/package', str(args.package))
    change('/tmp/heptatorch-root-integrated-runtime-v5/native65', str(args.native_output))
    for label, raw in (('EXPECTED_PROFILE', profile_raw), ('SOURCE', runtime_raw)):
        lines = [line for line in candidate.splitlines() if line.startswith(label + '=')]
        assert len(lines) == 1
        wanted = {k: pin(raw)[k] for k in ('bytes', 'sha256')}
        change(lines[0], label + '=' + json.dumps(wanted, separators=(',', ':')))
    old_counts = '{"blocks":45290,"functions":4668,"instructions":215006,"units_planned":64}'
    new_counts = json.dumps({key: counts[key] for key in ('blocks', 'functions', 'instructions', 'units_planned')}, separators=(',', ':'))
    change(old_counts, new_counts, 2)
    change('build["complete_core_bodies_matched"]==4668',
           'build["complete_core_bodies_matched"]==' + str(counts['functions']))
    tag = args.runtime_sha256[:8]
    schema = 'heptatorch.integrated' + tag + '-sum-mean-constant.new-local-original65-diagnostic.v1'
    change('heptatorch.integratede5b9115d-sum-order.new-local-original65-diagnostic.v1', schema)
    change('exacte5b9115d integrated LinearLR variable-parent and sum-order runtime',
           'exact' + tag + ' integrated sum mean and ConstantLR runtime')
    inverse = candidate
    for edit in reversed(edits):
        assert inverse.count(edit['after']) == edit['occurrences']
        inverse = inverse.replace(edit['after'], edit['before'])
    assert inverse == original
    before_functions = {node.name: ast.dump(node, include_attributes=False)
                        for node in ast.parse(original).body if isinstance(node, ast.FunctionDef)}
    after_functions = {node.name: ast.dump(node, include_attributes=False)
                       for node in ast.parse(candidate).body if isinstance(node, ast.FunctionDef)}
    assert before_functions.keys() == after_functions.keys()
    changed = [key for key in before_functions if before_functions[key] != after_functions[key]]
    assert set(changed) <= {'inspect_inputs', 'audit_products', 'main'}
    assert [line for line in original.splitlines() if line.startswith('LIMITS=')] == [line for line in candidate.splitlines() if line.startswith('LIMITS=')]
    assert before_functions['limited_child'] == after_functions['limited_child']
    target = args.control_output / 'RUN_NATIVE65.v1.py'
    compile(candidate, str(target), 'exec', dont_inherit=True)
    write(target, candidate.encode())
    relation = {'schema': 'heptatorch.integrated-runtime-v7.original65.binding-inverse.v1',
                'original': {'path': str(OLD), 'content': pin(original_raw), 'text': original},
                'candidate': {'path': str(target), 'content': pin(candidate.encode()), 'text': candidate},
                'edits': edits, 'whole_inverse_equal': True,
                'source': pin(runtime_raw), 'profile': pin(profile_raw), 'entry': pin(entry_raw),
                'source_counts': counts, 'native_report_schema': schema,
                'changed_metadata_functions': changed,
                'original14_caps_600wall_120pertool_4GiB_unchanged': True,
                'compiler_linker_or_application_started': False,
                'original_execution_replayed': False}
    write(args.control_output / 'NATIVE65_CONTROL_RELATION.json', encode(relation))
    assert (args.package / 'PROFILE.json').read_bytes() == profile_raw
    assert args.entry.read_bytes() == entry_raw
    assert OLD.read_bytes() == original_raw
    print(json.dumps({'status': 'PASS_COMPLETE_ORIGINAL65_CONTROL_BINDING',
                      'controller': pin(candidate.encode()), 'source': pin(runtime_raw),
                      'source_counts': counts, 'native_report_schema': schema}, sort_keys=True))


if __name__ == '__main__':
    main()
