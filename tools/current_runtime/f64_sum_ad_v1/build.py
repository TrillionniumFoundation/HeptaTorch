"""Cold compile the F64 sum successor with explicit original-limit measurements.

The prior four-function builder stays unchanged. This successor pins its source
basis, checks every declared provider signature/effect, keeps all other imports,
exports, function partitions and original limits, and compiles all 31 units.
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import re
import struct
import subprocess
import sys
import time


BASIS_PIN = 'a55c76bcb9a8296a5506362817da77549dad69eb234c38f66754cfcfe04f6d57'
PARSER_PIN = 'ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a'
INSPECTOR_PIN = '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
IMPORT = dict(unit='scan3920v1_19', provider='scan3920v1_09', function='half_addsub_f64',
              declaration='fn half_addsub_f64(a:u64,b:u64,operation:u64,right_first:u64) -> (u64) effects(read,write,trap) external()')
EDITS = {'reduce': 'scan3920v1_19', 'f64ad_node_valid': 'scan3920v1_03',
         'f64ad_backward': 'scan3920v1_18',
         'typedclone2711_previous_tensor_row_release': 'scan3920v1_04',
         'unifiedhalf2876_previous_command_argument': 'scan3920v1_19'}


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def write(path, content):
    raw = content if isinstance(content, bytes) else (json.dumps(content, sort_keys=True, indent=2) + '\n').encode()
    with path.open('xb') as handle:
        handle.write(raw)


def acyclic(calls):
    missing = {target for targets in calls.values() for target in targets} - calls.keys()
    assert not missing, missing
    pending = {name: len(targets) for name, targets in calls.items()}
    parents = {}
    for name, targets in calls.items():
        for target in targets:
            parents.setdefault(target, set()).add(name)
    ready = [name for name, count in pending.items() if count == 0]
    done = set()
    while ready:
        node = ready.pop()
        done.add(node)
        for parent in parents.get(node, ()):
            pending[parent] -= 1
            if pending[parent] == 0:
                ready.append(parent)
    assert len(done) == len(calls), 'source call graph cycle: ' + repr(sorted(calls.keys() - done))


def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, 'use Python -I -S -B'
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--basis', type=Path, required=True)
    parser.add_argument('--change', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    basis, change = args.basis.resolve(strict=True), args.change.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    source_dir = output / 'sources'
    source_dir.mkdir()
    inputs = {}

    def read(path, digest=None):
        path = path.resolve(strict=True)
        raw = path.read_bytes()
        if digest is not None:
            assert pin(raw)['sha256'] == digest, str(path)
        assert path not in inputs or inputs[path] == raw
        inputs[path] = raw
        return raw

    def load(path, digest, name):
        raw = read(path, digest)
        module = importlib.util.module_from_spec(importlib.util.spec_from_file_location(name, path))
        exec(compile(raw, str(path), 'exec'), module.__dict__)
        return module

    own = Path(__file__).resolve()
    read(own)
    root = own.parents[3]
    P = load(root / 'tools/current_runtime/linker_input32_v1/portable.py', PARSER_PIN, 'fixed_sum_source_parser')
    I = load(root / 'tools/stack_budget/inspect_stack.py', INSPECTOR_PIN, 'fixed_sum_stack_inspector')
    bound = json.loads(read(own.with_name('basis.json'), BASIS_PIN))
    limits = bound['limits']
    spec = json.loads(read(change / 'source-change.json'))
    assert spec['added_functions'] == spec['added_exports'] == []
    assert spec['added_imports'] == [IMPORT]
    assert spec['reused_operation_kind'] == 7
    assert spec['original_projected_runtime_sha256'] == bound['runtime']['sha256']
    assert {e['function']: e['unit'] for e in spec['edits']} == EDITS
    assert len(spec['edits']) == len(EDITS)
    edits = []
    for entry in spec['edits']:
        old = read(change / entry['original_file'], entry['original_sha256'])
        new = read(change / entry['replacement_file'], entry['replacement_sha256'])
        assert old != new and old.splitlines()[0] == new.splitlines()[0]
        assert old.startswith(('fn ' + entry['function'] + '(').encode())
        edits.append(dict(function=entry['function'], unit=entry['unit'], old=old, new=new))

    def replace_functions(raw, selection):
        current = raw
        for edit in selection:
            assert current.count(edit['old']) == 1
            current = current.replace(edit['old'], edit['new'], 1)
        inverse = current
        for edit in reversed(selection):
            assert inverse.count(edit['new']) == 1
            inverse = inverse.replace(edit['new'], edit['old'], 1)
        assert inverse == raw
        return current

    prior_manifest = json.loads(read(basis / 'sources/manifest.json', bound['manifest']['sha256']))
    runtime = read(basis / 'sources/runtime.hepta', bound['runtime']['sha256'])
    prior = P.parse_source(runtime)
    current_runtime = replace_functions(runtime, edits)
    assert pin(current_runtime)['sha256'] == spec['replacement_projected_runtime_sha256']
    parsed = P.parse_source(current_runtime)
    assert parsed['signatures'] == prior['signatures']
    assert list(parsed['definitions']) == list(prior['definitions'])
    assert {n for n in prior['definitions'] if prior['definitions'][n] != parsed['definitions'][n]} == set(EDITS)
    full = read(basis / 'sources/full-aggregate.hepta', bound['full_aggregate']['sha256'])
    full_prior = P.parse_source(full)
    full_current = replace_functions(full, edits)
    full_parsed = P.parse_source(full_current)
    assert full_parsed['functions'] == full_prior['functions'] == 3924
    assert full_parsed['signatures'] == full_prior['signatures']
    assert all(full_parsed['definitions'][n] == body for n, body in parsed['definitions'].items())
    assert {n for n in full_prior['definitions'] if full_prior['definitions'][n] != full_parsed['definitions'][n]} == set(EDITS)
    # Reject source recursion before spending time in the compiler. The binary
    # stack inspector independently checks the compiled complete graph again.
    write(source_dir / 'runtime.hepta', current_runtime)
    write(source_dir / 'full-aggregate.hepta', full_current)
    write(output / 'source-change.json', spec)
    write(output / own.name, inputs[own])
    for index, edit in enumerate(edits):
        write(output / (str(index).zfill(2) + '-original.hepta'), edit['old'])
        write(output / (str(index).zfill(2) + '-replacement.hepta'), edit['new'])
    assert [e['name'] for e in prior_manifest['units']] == bound['unit_order']
    assert len(bound['unit_order']) == 31
    candidate_manifest = dict(prior_manifest)
    candidate_manifest['name'] = 'scan3924_f64_sum_ad_declared_import_v1'
    candidate_manifest['runtime'] = dict(prior_manifest['runtime'], sha256=pin(current_runtime)['sha256'],
                                        functions=parsed['functions'], blocks=parsed['blocks'], instructions=parsed['instructions'])
    candidate_manifest['units'] = []
    candidate_manifest.pop('expected_native_sha256', None)
    source_rows = []
    source_limits = []

    def check_unit_limits(raw, parsed_unit):
        signatures = parsed_unit['signatures'].values()
        blocks = [re.findall(rb'^block ' + P.NAME + rb'\(([^\n]*)\)$', body, re.M)
                  for body in parsed_unit['definitions'].values()]
        parameters = [len(signature[0]) for signature in signatures]
        parameters.extend(len(arguments.split(b',')) if arguments else 0
                          for group in blocks for arguments in group)
        measured = dict(source_bytes=len(raw), functions=len(parsed_unit['signatures']),
                        blocks=parsed_unit['blocks'], instructions=parsed_unit['instructions'],
                        blocks_per_function=max(map(len,blocks)), parameters=max(parameters),
                        results=max(len(signature[1]) for signature in parsed_unit['signatures'].values()))
        assert all(actual <= limits[key] for key,actual in measured.items()), measured
        return measured

    declarations = {}
    for entry in prior_manifest['units']:
        unit = entry['name']
        raw = read(basis / 'sources' / (unit + '.hepta'), bound['units'][unit]['source']['sha256'])
        before = P.parse_source(raw, unit=True)
        check_unit_limits(raw, before)
        declarations[unit] = before
        selection = [edit for edit in edits if edit['unit'] == unit]
        changed = replace_functions(raw, selection)
        if unit == IMPORT['unit']:
            assert IMPORT['function'] not in before['signatures']
            start = changed.index(b'\nfn ') + 1
            changed = changed[:start] + (IMPORT['declaration'] + '\n').encode() + changed[start:]
        after = P.parse_source(changed, unit=True)
        source_limits.append(dict(name=unit, measured=check_unit_limits(changed, after)))
        assert before['exports'] == after['exports']
        assert list(before['definitions']) == list(after['definitions'])
        assert {n for n in before['definitions'] if before['definitions'][n] != after['definitions'][n]} == {edit['function'] for edit in selection}
        if unit == IMPORT['unit']:
            assert set(after['imports']) - before['imports'].keys() == {IMPORT['function']}
            assert before['imports'].keys() <= after['imports'].keys()
            assert all(after['imports'][n] == v for n, v in before['imports'].items())
            assert set(after['signatures']) - before['signatures'].keys() == {IMPORT['function']}
            assert all(after['signatures'][n] == v for n, v in before['signatures'].items())
        else:
            assert before['imports'] == after['imports']
            assert before['signatures'] == after['signatures']
        write(source_dir / (unit + '.hepta'), changed)
        candidate_manifest['units'].append(dict(name=unit, path=unit + '.hepta', sha256=pin(changed)['sha256']))
        source_rows.append((unit, changed, after))
    provider = declarations[IMPORT['provider']]
    assert IMPORT['function'] in provider['exports']
    imported = next(p for unit, _, p in source_rows if unit == IMPORT['unit'])
    assert imported['imports'][IMPORT['function']] == provider['signatures'][IMPORT['function']]
    write(source_dir / 'manifest.json', candidate_manifest)
    # Complete body population, every provider signature/effect and module DAG.
    # portable.py's check_sources pins an earlier owners support revision. This
    # successor instead requires the exact unchanged owners/rng bytes in the
    # independently pinned four-repair basis, checked above for all 31 units.
    providers, core, dependencies = {}, {}, {}
    for unit, _, parsed_unit in source_rows:
        if unit not in ('rng03','owners'):
            assert set(parsed_unit['exports']) == parsed_unit['definitions'].keys()
            for name, body in parsed_unit['definitions'].items():
                assert name not in core and parsed['definitions'][name] == body
                core[name] = unit
        for name in parsed_unit['exports']:
            assert name not in providers
            providers[name] = (unit, parsed_unit['signatures'][name])
    assert core.keys() == parsed['definitions'].keys()
    for unit, _, parsed_unit in source_rows:
        dependencies[unit] = set()
        for name, signature in parsed_unit['imports'].items():
            assert name in providers
            source_unit, source_signature = providers[name]
            assert source_unit != unit and source_signature == signature
            dependencies[unit].add(source_unit)
    acyclic(dependencies)
    complete_calls = {}
    for unit, _, parsed_unit in source_rows:
        for name, targets in parsed_unit['calls'].items():
            key = (unit,name)
            assert key not in complete_calls
            complete_calls[key] = {(unit,target) if target in parsed_unit['definitions']
                                   else (providers[target][0],target) for target in targets}
    acyclic(complete_calls)
    external_calls = sum(target.decode() in p['imports'] for _, raw, p in source_rows for target in P.CALL.findall(raw))
    assert external_calls <= 32768
    assert len(source_rows) <= limits['objects']
    tool_dir = output / 'toolchain'
    tool_dir.mkdir()
    for tool, identity in bound['tools'].items():
        raw = read(basis / 'toolchain' / tool, identity['sha256'])
        write(tool_dir / tool, raw)
        (tool_dir / tool).chmod(0o500)
    records, objects, views = [], [], []
    start_time = time.monotonic()

    def run(label, tool, raw, suffix):
        before = time.monotonic()
        result = subprocess.run([str(tool)], input=raw, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, cwd=output, env={'PATH': ''}, timeout=120)
        write(output / (label + suffix), result.stdout)
        write(output / (label + '.stderr'), result.stderr)
        record = dict(name=label, input=pin(raw), output=pin(result.stdout), stderr=pin(result.stderr),
                      exit_code=result.returncode, elapsed_seconds=time.monotonic() - before)
        records.append(record)
        assert result.returncode == 0 and not result.stderr, record
        assert result.stdout[:6] == b'\x7fELF\x02\x01', record
        return result.stdout

    changed_units = set(EDITS.values())
    for unit, raw, parsed_unit in source_rows:
        obj = run(unit, tool_dir / 'stack-module-compiler', raw, '.o')
        assert len(obj) <= limits['object_bytes'] and struct.unpack_from('<H', obj, 16)[0] == 1
        if unit not in changed_units:
            assert pin(obj) == bound['units'][unit]['object']
        views.append(I.inspect(raw, obj))
        objects.append(obj)
        print(json.dumps(dict(unit=unit, status='PASS_NATIVE_COMPILE', changed=unit in changed_units)), flush=True)
    stack = I.longest(views)
    assert stack['maximum_path_bytes'] <= limits['stack_path_bytes']
    assert stack['reserved_helper_and_startup_bytes'] == limits['stack_reserve_bytes']
    assert stack['required_stack_bytes'] <= limits['stack_bytes']
    request = b'HIACGS01' + struct.pack('<3Q', len(objects), 4, 0) + b'step'
    request += b''.join(struct.pack('<Q', len(obj)) + obj for obj in objects)
    assert len(request) <= limits['link_bytes']
    write(output / 'link.request.bin', request)
    image = run('heptatorch', tool_dir / 'stack-linker-session', request, '')
    assert len(image) <= limits['image_bytes'] and struct.unpack_from('<H', image, 16)[0] == 2
    (output / 'heptatorch').chmod(0o500)
    assert all(path.read_bytes() == raw for path, raw in inputs.items())
    report = dict(schema='heptatorch.native.f64-sum-ad.cold-build.v1',
                  status='PASS_DECLARED_IMPORT_NATIVE_COLD_BUILD_ONLY',
                  source=pin(current_runtime), full_source=pin(full_current), native=pin(image),
                  basis_native=bound['native'], changed_functions=sorted(EDITS),
                  changed_units=sorted(changed_units), declared_added_imports=[IMPORT],
                  all_other_imports_unchanged=True, all_exports_unchanged=True,
                  all_function_signatures_unchanged=True, all_partitions_unchanged=True,
                  complete_source_inverse=True, all_provider_signatures_and_effects_checked=True,
                  all_inputs_unchanged=True, units=31, unchanged_objects=31-len(changed_units),
                  projected_functions=parsed['functions'], full_functions=3924,
                  limits=limits, source_limit_measurements=source_limits,
                  artifact_limit_measurements=dict(objects=len(objects),link_bytes=len(request),image_bytes=len(image),
                      stack_path_bytes=stack['maximum_path_bytes'],stack_bytes=stack['required_stack_bytes'],
                      stack_reserve_bytes=stack['reserved_helper_and_startup_bytes'],
                      maximum_object_bytes=max(len(obj) for obj in objects)),
                  all_fourteen_original_limits_explicitly_checked=True,
                  processes=records, external_calls=external_calls,
                  stack={key:value for key,value in stack.items() if key != 'per_function_path_bytes'},
                  inputs={str(path):pin(raw) for path,raw in inputs.items()},
                  elapsed_seconds=time.monotonic()-start_time,
                  numerical_qualification=False, full_pytorch_rewrite_complete=False)
    write(output / 'report.json', report)
    print(json.dumps({key:value for key,value in report.items() if key not in ('inputs','processes')}), flush=True)


if __name__ == '__main__':
    main()
