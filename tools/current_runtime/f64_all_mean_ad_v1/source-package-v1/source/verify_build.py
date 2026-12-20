"""Bind the F64 mean cold build to four complete-function inverses and original14 limits."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import struct

ROOT = Path(__file__).resolve().parents[1]
R = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-numeric-clone-release-recovery-v1')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load_module(name, path, expected):
    assert sha(path.read_bytes()) == expected
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


def external_calls(source):
    imported = set(re.findall(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* external\(\)$', source, re.M))
    targets = re.findall(rb'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}', source)
    return sum(target in imported for target in targets)


def relocations(raw):
    table = struct.unpack_from('<Q', raw, 40)[0]
    count = struct.unpack_from('<H', raw, 60)[0]
    assert count == 9
    sections = [struct.unpack_from('<IIQQQQIIQQ', raw, table + i*64) for i in range(count)]
    count = 0
    for row in sections:
        if row[1] == 4:
            assert row[9] == 24 and row[5] % 24 == 0
            count += row[5] // 24
    return count


def main():
    helpers = load_module('freeze_helpers', R/'freeze_candidate.py',
                          sha((R/'freeze_candidate.py').read_bytes()))
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('candidate', 'native', 'delta', 'basis_build', 'terminal', 'output'):
        parser.add_argument('--' + name.replace('_', '-'), type=Path, required=True)
    parser.add_argument('--expected-image', required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    basis = R/'candidate-v2'
    candidate = args.candidate
    output = args.native
    delta = json.loads((args.delta/'source-change.json').read_bytes())
    report = json.loads((output/'build.json').read_bytes())
    old = json.loads(args.basis_build.read_bytes())
    terminal = json.loads(args.terminal.read_bytes())
    assert terminal['exit_code'] == 0 and not terminal['timed_out'] and terminal['all_inputs_unchanged']
    assert report['status'] == old['status'] == 'PASS_NATIVE_BUILD_ONLY'
    assert report['limits'] == old['limits'] and len(report['limits']) == 14
    assert report['all_inputs_unchanged'] and not report['objects_reused']
    assert len(report['processes']) == 32 and len(report['units']) == 31
    assert all(row['started'] and row['exit_code'] == 0 and row['stdout_EOF'] and row['stderr_EOF']
               and row['stderr_bytes'] == 0 for row in report['processes'])
    inputs = {}
    for path, expected in report['inputs'].items():
        raw, physical = helpers.pin(Path(path))
        assert len(raw) == expected['bytes'] and sha(raw) == expected['sha256']
        inputs[path] = physical
    builder = load_module('fixed_builder', candidate/'tools/current_runtime/build.py',
                          '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46')
    inspector = load_module('fixed_inspector', candidate/'tools/stack_budget/inspect_stack.py',
                            '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92')
    manifest_raw = (candidate/'tools/current_runtime/source/manifest.json').read_bytes()
    manifest = json.loads(manifest_raw, object_pairs_hook=builder.unique_object)
    runtime, units, summary = builder.check_sources(manifest, candidate/'tools/current_runtime/source', builder.read_file)
    assert sha(manifest_raw) == report['manifest_sha256']
    assert sha(runtime) == report['source_sha256'] == delta['result_source_sha256']
    assert summary['functions'] == report['functions'] == 3748
    inverse = runtime
    changed_functions = [row['function'] for row in delta['changes']]
    for row in delta['changes']:
        before = (args.delta/row['before']['path']).read_bytes()
        after = (args.delta/row['after']['path']).read_bytes()
        assert sha(before) == row['before']['sha256'] and len(before) == row['before']['bytes']
        assert sha(after) == row['after']['sha256'] and len(after) == row['after']['bytes']
        assert inverse.count(after) == 1
        inverse = inverse.replace(after, before)
    assert inverse == (basis/'tools/current_runtime/source/runtime.hepta').read_bytes()
    assert sha(inverse) == '36e91ef9c68841ced1b990c5408b280c41ecede770f32f0314c5f42daf7081f5'
    rows, objects, stack_views, changed_units = [], [], [], []
    for entry, source, parsed in units:
        name = entry['name']
        old_source = (basis/'tools/current_runtime/source'/entry['path']).read_bytes()
        old_entry = next(item for item in old['units'] if item['name'] == name)
        obj = (output/(name+'.o')).read_bytes()
        stored = next(item for item in report['units'] if item['name'] == name)
        assert sha(source) == stored['source_sha256'] and sha(obj) == stored['object_sha256']
        assert source == (output/(name+'.hepta')).read_bytes()
        process = next(item for item in report['processes'] if item['name'] == name)
        assert (process['input_bytes'], process['input_sha256']) == (len(source), sha(source))
        assert (process['stdout_bytes'], process['stdout_sha256']) == (len(obj), sha(obj))
        stderr = (output/(name+'.stderr')).read_bytes()
        assert (len(stderr), sha(stderr)) == (process['stderr_bytes'], process['stderr_sha256'])
        actual = relocations(obj)
        assert actual == external_calls(source)
        assert len(obj) <= report['limits']['object_bytes']
        if source != old_source:
            changed_units.append(name)
        else:
            assert sha(obj) == old_entry['object_sha256'] == entry['expected_object_sha256']
        stack_views.append(inspector.inspect(source, obj)); objects.append(obj)
        rows.append(dict(name=name, source_sha256=sha(source), object_sha256=sha(obj),
                         source_bytes=len(source), object_bytes=len(obj),
                         functions_with_imports=len(parsed['signatures']), blocks=parsed['blocks'],
                         instructions=parsed['instructions'], basis_external_calls=external_calls(old_source),
                         candidate_external_calls=actual, source_changed=source!=old_source))
    assert changed_units == ['scan3920v1_03', 'scan3920v1_04', 'scan3920v1_18', 'scan3920v1_19']
    assert next(row for row in rows if row['name']=='scan3920v1_04')['functions_with_imports'] == 256
    stack = {key:value for key,value in inspector.longest(stack_views).items() if key!='per_function_path_bytes'}
    assert stack == report['stack']
    assert stack['maximum_path_bytes'] <= report['limits']['stack_path_bytes']
    assert stack['required_stack_bytes'] <= report['limits']['stack_bytes']
    link = b'HIACGS01' + struct.pack('<3Q', len(objects), 4, 0) + b'step'
    link += b''.join(struct.pack('<Q', len(obj)) + obj for obj in objects)
    assert link == (output/'link.request.bin').read_bytes()
    assert len(link) <= report['limits']['link_bytes']
    image, image_pin = helpers.pin(output/'heptatorch')
    assert sha(image) == report['native_sha256'] == args.expected_image and len(image) == report['native_bytes']
    assert len(image) <= report['limits']['image_bytes'] and image_pin['mode'] == 0o500
    assert runtime == (output/'runtime.hepta').read_bytes()
    assert manifest_raw == (output/'manifest.json').read_bytes()
    linker = report['processes'][-1]
    assert (linker['input_bytes'], linker['input_sha256']) == (len(link), sha(link))
    assert (linker['stdout_bytes'], linker['stdout_sha256']) == (len(image), sha(image))
    stderr = (output/'link.stderr').read_bytes()
    assert (len(stderr), sha(stderr)) == (linker['stderr_bytes'], linker['stderr_sha256'])
    old_calls = sum(row['basis_external_calls'] for row in rows)
    new_calls = sum(row['candidate_external_calls'] for row in rows)
    assert old_calls == 32440 and new_calls <= 32768
    assert all(helpers.pin(Path(path))[1] == physical for path,physical in inputs.items())
    result = dict(status='PASS_SOURCE_BUILD_RESOURCE_BINDING_ONLY',
                  source_sha256=sha(runtime), manifest_sha256=sha(manifest_raw),
                  native_sha256=sha(image), native_bytes=len(image), native_physical=image_pin,
                  link_request_bytes=len(link), link_request_sha256=sha(link),
                  limits=report['limits'], stack=stack, inputs=inputs,
                  all_inputs_unchanged=True,
                  full_body_inverse_matches_36e91=True, changed_functions=list(changed_functions),
                  changed_units=changed_units, unchanged_objects=27,
                  cold_tool_processes=32, all_native_exit0_eof=True,
                  cold_elapsed_seconds=terminal['elapsed_seconds'],
                  basis_external_calls=old_calls, candidate_external_calls=new_calls,
                  external_call_limit=32768, external_call_headroom=32768-new_calls, units=rows,
                  source33_qualified=False, original35_qualified=False, full_pytorch_rewrite_complete=False)
    helpers.new(args.output, helpers.encoded(result))
    print(json.dumps({key:result[key] for key in ('status','native_sha256','native_bytes','candidate_external_calls','external_call_headroom')},sort_keys=True))


if __name__ == '__main__':
    main()
