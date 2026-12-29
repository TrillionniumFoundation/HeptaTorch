#!/usr/bin/env python3
"""Compose both complete named-SGD clients over the unchanged R53 HIA image source."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
BASE_SHA = '6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5'


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def need(value, message):
    if not value:
        raise ValueError(message)


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         'use unoptimized Python -I -S -B')
    base, output = args.base.resolve(), args.output.resolve()
    need(not output.exists() and not output.is_relative_to(base), 'fresh separate composition output')
    raw = (base / 'SOURCE_INDEX.json').read_bytes()
    need(pin(raw)['sha256'] == BASE_SHA and raw == (HERE / 'BASE_INDEX.json').read_bytes(),
         'complete original integrated base index')
    index = json.loads(raw)
    spec_raw = (HERE / 'PATCH_SPEC.json').read_bytes()
    spec = json.loads(spec_raw)
    need(spec['base_index'] == pin(raw), 'complete base composition identity')
    sys.path.insert(0, str(REPO / 'tests/integrated_compat_r53_v1'))
    import common as C
    original, _ = C.frozen_inputs()
    need(index['limits'] == original['limits'], 'all fourteen original limits')
    C.source_tree(base / 'candidate', index['files'])
    files = {name: (base / 'candidate' / name).read_bytes() for name in index['files']}
    inputs = {str(HERE / 'PATCH_SPEC.json'): pin(spec_raw), str(HERE / 'BASE_INDEX.json'): pin(raw),
              str(Path(__file__)): pin(Path(__file__).read_bytes())}
    inverse = dict(files)
    for name, record in spec['files'].items():
        before = (HERE / record['before']['path']).read_bytes()
        after = (HERE / record['after']['path']).read_bytes()
        for phase, value in (('before', before), ('after', after)):
            expected = record[phase]
            need(pin(value) == {k: expected[k] for k in ('bytes', 'sha256')}, 'complete client replacement identity')
            inputs[str(HERE / expected['path'])] = pin(value)
        need(files[name] == before, 'whole original client preimage: ' + name)
        compile(after, name, 'exec')
        files[name] = after
        inverse[name] = before
    need({name: pin(value) for name, value in inverse.items()} == index['files'],
         'complete 110-file inverse restores original base')
    primary = files['client14/heptatorch/optim.py'].decode()
    restored = primary
    helper_path = HERE / 'functions/_check_group_names.added.py'
    helper = helper_path.read_bytes()
    need(pin(helper) == spec['new_helper'] and restored.count(helper.decode() + '\n') == 1,
         'entire added group-name helper')
    inputs[str(helper_path)] = pin(helper)
    restored = restored.replace(helper.decode() + '\n', '', 1)
    for record in reversed(spec['complete_primary_methods']):
        values = {}
        for phase in ('before', 'after'):
            path = HERE / record[phase]['path']
            value = path.read_bytes()
            need(pin(value) == {k: record[phase][k] for k in ('bytes', 'sha256')},
                 'entire method identity: ' + record['function'])
            inputs[str(path)] = pin(value)
            values[phase] = value.decode()
        need(restored.count(values['after']) == 1, 'unique complete modified method')
        restored = restored.replace(values['after'], values['before'], 1)
    need(restored.encode() == inverse['client14/heptatorch/optim.py'],
         'only four complete primary methods and one helper changed')
    marker = 'class Adam:\n'
    old_canonical = inverse['canonical-client14/heptatorch/optim.py'].decode()
    expected_canonical = primary[:primary.index(marker)] + old_canonical[old_canonical.index(marker):]
    need(files['canonical-client14/heptatorch/optim.py'] == expected_canonical.encode(),
         'complete canonical SGD promotion preserves all Adam bytes')
    need(all(pin(value) == index['files'][name] for name, value in files.items() if name.startswith('source82/')),
         'all eighty-two native source and legacy staging files unchanged')
    for name, value in files.items():
        target = output / 'candidate' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(value)
    result = dict(index)
    result.update(parent_index=pin(raw), files={name: pin(value) for name, value in files.items()},
                  extension={'schema': spec['schema'], 'specification': pin(spec_raw),
                             'changed_clients': sorted(spec['files']), 'HIA_source_unchanged': True},
                  actual_cold=None, actual_native=None, runtime_qualified=False)
    C.source_tree(output / 'candidate', result['files'])
    C.source_tree(base / 'candidate', index['files'])
    need(not C.unchanged(inputs), 'all complete composition inputs unchanged')
    write(output / 'SOURCE_INDEX.json', result)
    write(output / 'COMPOSITION.json', {
        'schema': spec['schema'], 'status': 'PASS_SOURCE_COMPOSITION_ONLY',
        'base_index': pin(raw), 'source_index': pin((output / 'SOURCE_INDEX.json').read_bytes()),
        'changed_files': sorted(spec['files']), 'complete_files': 110,
        'complete_inverse_verified': True, 'canonical_Adam_bytes_unchanged': True,
        'HIA_source_unchanged': True, 'all_inputs_unchanged': True, 'inputs': inputs,
        'native_execution_performed': False, 'full_pytorch_rewrite_complete': False})
    print(json.dumps({'status': 'PASS_SOURCE_COMPOSITION_ONLY',
                      'source_index': pin((output / 'SOURCE_INDEX.json').read_bytes())}), flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
