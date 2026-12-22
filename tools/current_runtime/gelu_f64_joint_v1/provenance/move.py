#!/usr/bin/env python3
"""Move complete HIA function definitions between existing compilation units."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
import shutil

from analyze import CALL, FUNCTION, read_units

BASE_SOURCE = '79519d09441065ea08160087a9cace1c6710243825a42c831b529b44cefde897'
BASE_MANIFEST = '48f67a4ecd6c54fa1b9c51737d6e6af5d8004e04806aadc32d49dd0a930a7b02'
RELATIVE_ROOT = Path('tools/current_runtime/source')
SOURCE_UNIT = 'scan3920v1_09'
DESTINATION_UNIT = 'scan3920v1_18'
MOVED = (
    'f64bcast_constant_seed_v1', 'f64bcast_lane_v1', 'f64bcast_partial_v1',
    'f64bcast_scalar_sum_v1', 'f64bcast_value_v1', 'f64binary_broadcast_vjp_v1',
    'half_addsub_f64', 'half_div_f64', 'half_mul_f64',
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_checked(root):
    require(sha((root / 'runtime.hepta').read_bytes()) == BASE_SOURCE,
            'aggregate HIA must be the frozen 3,852-function source')
    manifest_bytes = (root / 'manifest.json').read_bytes()
    manifest = json.loads(manifest_bytes)
    require(manifest['runtime']['sha256'] == BASE_SOURCE and manifest['runtime']['functions'] == 3852,
            'aggregate manifest identity differs')
    require(len(manifest['units']) == 31, 'expected the existing 31 units')
    for unit in manifest['units']:
        path = root / unit['path']
        require(not path.is_symlink() and path.is_file(), 'regular unit required')
        require(sha(path.read_bytes()) == unit['sha256'], 'unit identity differs: ' + unit['name'])
    return manifest, manifest_bytes


def exported_headers(root, manifest):
    headers = {}
    for unit in manifest['units']:
        text = (root / unit['path']).read_text()
        exported = re.search(r'^exports\(([^\n]*)\)$', text, re.M).group(1).split(',')
        bodies = {match.group(1): match.group(0) for match in FUNCTION.finditer(text)}
        for name in exported:
            require(name not in headers and name in bodies, 'invalid exported function: ' + name)
            headers[name] = bodies[name].splitlines()[0]
    return headers


def layout(text):
    """Keep declaration spelling and body ordering without copying function bodies."""
    result, cursor = [], 0
    for match in FUNCTION.finditer(text):
        result.append({'literal': text[cursor:match.start()]})
        result.append({'definition': match.group(1)})
        cursor = match.end()
    result.append({'literal': text[cursor:]})
    return result


def render(first_line, order, bodies, headers):
    names = set(order)
    dependencies = set().union(*(set(CALL.findall(bodies[name])) for name in order)) - names
    external = []
    for name in sorted(dependencies):
        require(name in headers, 'missing provider: ' + name)
        external.append(re.sub(r'entry\([^)]*\)$', 'external()', headers[name]) + '\n')
    text = first_line + '\nexports(' + ','.join(order) + ')\n'
    text += ''.join(external) + ''.join(bodies[name] for name in order)
    require(len(names) + len(dependencies) <= 256, 'function/import budget exceeded')
    require(len(re.findall(r'^  [^\n]* = ', text, re.M)) <= 8192, 'instruction budget exceeded')
    require(len(re.findall(r'^block ', text, re.M)) <= 2560, 'block budget exceeded')
    require(len(text.encode()) <= 1048576, 'source byte budget exceeded')
    return text


def apply(base, output):
    root = base / RELATIVE_ROOT
    manifest, manifest_bytes = read_checked(root)
    require(sha(manifest_bytes) == BASE_MANIFEST, 'predecessor manifest differs')
    _, units, bodies, owners, calls, metrics = read_units(root)
    require(len(bodies) == 3852, 'expected exactly 3,852 core bodies')
    require(all(owners[name] == SOURCE_UNIT for name in MOVED), 'cluster is not in its predecessor unit')
    headers = exported_headers(root, manifest)
    require(len(headers) == 3863, 'global export set differs')
    changed = {}
    new_manifest = copy.deepcopy(manifest)
    for unit in new_manifest['units']:
        if unit['name'] not in (SOURCE_UNIT, DESTINATION_UNIT):
            continue
        original = (root / unit['path']).read_text()
        original_order = [match.group(1) for match in FUNCTION.finditer(original)]
        if unit['name'] == SOURCE_UNIT:
            order = [name for name in original_order if name not in MOVED]
        else:
            aggregate_order = list(bodies)
            addition = [name for name in aggregate_order if name in MOVED]
            order = original_order + addition
        rewritten = render(original.splitlines()[0], order, bodies, headers)
        changed[unit['name']] = {
            'path': unit['path'], 'before_sha256': sha(original.encode()),
            'after_sha256': sha(rewritten.encode()), 'original_layout': layout(original),
            'original_definitions': len(original_order), 'new_definitions': len(order),
            'text': rewritten,
        }
        unit['sha256'] = sha(rewritten.encode())
        unit.pop('expected_object_sha256', None)
    require(len(changed) == 2, 'expected exactly two changed units')
    new_manifest['name'] += '-f64-broadcast-whole-function-placement-v1'
    new_manifest_bytes = (json.dumps(new_manifest, indent=2, sort_keys=True) + '\n').encode()
    require(not output.exists(), 'output must be a new path')
    shutil.copytree(base, output)
    target = output / RELATIVE_ROOT
    for item in changed.values():
        (target / item['path']).write_text(item['text'])
    (target / 'manifest.json').write_bytes(new_manifest_bytes)
    read_checked(target)
    _, moved_units, after_bodies, _, after_calls, _ = read_units(target)
    require(after_bodies == bodies, 'a function body changed during placement')
    require(sha((target / 'runtime.hepta').read_bytes()) == BASE_SOURCE, 'aggregate source changed')
    def external_count(groups, mapping):
        return sum(count for names in groups.values() for name in names
                   for callee, count in mapping[name].items() if callee not in names)
    before_calls = external_count(units, calls)
    after_count = external_count(moved_units, after_calls)
    opaque_calls = 0
    for unit in manifest['units']:
        if unit['name'] not in ('owners', 'rng03'):
            continue
        special = (root / unit['path']).read_text()
        local = {match.group(1) for match in FUNCTION.finditer(special)}
        opaque_calls += sum(name not in local for name in CALL.findall(special))
    require(before_calls + opaque_calls == 32727, 'predecessor external-call count differs')
    require(after_count - before_calls == -10, 'unexpected cross-unit call delta')
    record = {
        'schema': 'heptatorch.whole-function-placement.v1',
        'aggregate_sha256': BASE_SOURCE, 'function_bodies_unchanged': 3852,
        'changed_function_bodies': [], 'unit_count': 31,
        'manifest_before_sha256': BASE_MANIFEST,
        'manifest_after_sha256': sha(new_manifest_bytes),
        'original_manifest_text': manifest_bytes.decode(),
        'source_unit': SOURCE_UNIT, 'destination_unit': DESTINATION_UNIT,
        'moved_functions': {name: sha(bodies[name].encode()) for name in MOVED},
        'external_call_change': after_count - before_calls,
        'external_calls_before': before_calls + opaque_calls,
        'external_calls_after': after_count + opaque_calls,
        'changed_units': {name: {key: value for key, value in item.items() if key != 'text'}
                          for name, item in changed.items()},
        'limits_changed': False, 'native_image_executed': False,
    }
    receipt = output.parent / 'placement.json'
    receipt.write_text(json.dumps(record, indent=2, sort_keys=True) + '\n')
    print(json.dumps({key: value for key, value in record.items()
                      if key not in ('original_manifest_text', 'changed_units')}, sort_keys=True))


def reverse(base, output, receipt):
    record = json.loads(receipt.read_text())
    root = base / RELATIVE_ROOT
    manifest, manifest_bytes = read_checked(root)
    require(sha(manifest_bytes) == record['manifest_after_sha256'], 'placement output manifest differs')
    original_bytes = record['original_manifest_text'].encode()
    require(sha(original_bytes) == BASE_MANIFEST, 'predecessor manifest in receipt differs')
    original_manifest = json.loads(original_bytes)
    original_units = {unit['name']: unit for unit in original_manifest['units']}
    _, _, bodies, _, _, _ = read_units(root)
    require(len(bodies) == 3852, 'expected unchanged core bodies')
    restored = {}
    for name, item in record['changed_units'].items():
        require(name in (SOURCE_UNIT, DESTINATION_UNIT), 'unexpected changed unit')
        require(item['path'] == original_units[name]['path'], 'unit path differs')
        require(sha((root / item['path']).read_bytes()) == item['after_sha256'], 'placed unit differs')
        text = ''.join(part['literal'] if 'literal' in part else bodies[part['definition']]
                       for part in item['original_layout'])
        require(sha(text.encode()) == item['before_sha256'] == original_units[name]['sha256'],
                'reverse reconstruction differs')
        restored[item['path']] = text
    require(len(restored) == 2, 'expected two reversible units')
    require(not output.exists(), 'reverse output must be a new path')
    shutil.copytree(base, output)
    target = output / RELATIVE_ROOT
    for name, text in restored.items():
        (target / name).write_text(text)
    (target / 'manifest.json').write_bytes(original_bytes)
    read_checked(target)
    require(sha((target / 'manifest.json').read_bytes()) == BASE_MANIFEST, 'reverse manifest differs')
    result = {'schema': 'heptatorch.whole-function-placement-reverse.v1',
              'status': 'PASS_EXACT_PREDECESSOR_SOURCE', 'aggregate_sha256': BASE_SOURCE,
              'manifest_sha256': BASE_MANIFEST, 'verified_unit_identities': 31}
    (output.parent / 'reverse-report.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps(result, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--reverse', action='store_true')
    parser.add_argument('--receipt', type=Path)
    args = parser.parse_args()
    if args.reverse:
        require(args.receipt is not None, 'reverse requires the placement receipt')
        reverse(args.base_source.resolve(), args.output.absolute(), args.receipt.resolve())
    else:
        require(args.receipt is None, 'receipt is only accepted for reverse')
        apply(args.base_source.resolve(), args.output.absolute())


if __name__ == '__main__':
    main()
