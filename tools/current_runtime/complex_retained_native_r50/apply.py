#!/usr/bin/env python3
"""Compose retained complex casts with the frozen capacity source."""
import argparse, copy, hashlib, json, sys, types
from pathlib import Path, PurePosixPath
PACKAGES = Path(__file__).resolve().parent.parent
CAPACITY = PACKAGES / 'alpha_block_capacity_source_r47_v1'
PROPOSAL = PACKAGES / 'complex_tocopy_retained_gradient_r47_v1'
PARENT_PIN = 'fb1b2ab346a28937d548a711aa8249904ac05b1df814f8efd65e035d58eebd50'
SPEC_PIN = '9c9657e243a4381473345e1f1c832f15e0174a6f33197980bdf943245a4ccd67'
BUILDER_PIN = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
DECLARATIONS_PIN = '327c9000da85b879589a2553f80bb96a3050bfa881950228797c2a94cfa99ba3'
GROUPS = {'source82': 'source82', 'client14': 'client14', 'canonical_client14': 'canonical-client14'}
SOURCE = 'tools/current_runtime/source'
RUNTIME, MANIFEST = SOURCE + '/runtime.hepta', SOURCE + '/manifest.json'
BUILDER = 'tools/current_runtime/build.py'

def require(condition, message):
    if not condition: raise ValueError(message)
def identity(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
def read(path, expected=None):
    path = Path(path)
    require(path.is_file() and not any(p.is_symlink() for p in (path, *path.parents)), 'regular input required: ' + str(path))
    raw = path.read_bytes()
    if isinstance(expected, str): require(identity(raw)['sha256'] == expected, 'input digest: ' + str(path))
    elif expected is not None: require(identity(raw) == {k: expected[k] for k in ('bytes', 'sha256')}, 'input identity: ' + str(path))
    return raw
def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
def relative(name):
    path = PurePosixPath(name)
    require(isinstance(name, str) and name and not path.is_absolute() and '..' not in path.parts and '\\' not in name and str(path) == name, 'normalized relative member required')
    return Path(*path.parts)
def load_module(name, path, raw):
    module = types.ModuleType(name); module.__file__ = str(path); sys.modules[name] = module
    exec(compile(raw, str(path), 'exec'), module.__dict__)
    return module
def replace_once(raw, before, after):
    require(raw.count(before) == 1, 'exact preimage required')
    return raw.replace(before, after, 1)

def assemble(base, output, alias=False):
    base, output = base.resolve(strict=True), output.absolute()
    require(not output.exists() and base not in output.parents and output not in base.parents and PACKAGES not in output.parents, 'fresh output outside source packages required')
    parent_raw = read(CAPACITY / 'EXPECTED_SOURCE_INDEX.json', PARENT_PIN); parent = json.loads(parent_raw)
    spec_raw = read(PROPOSAL / 'source/PATCH_SPEC.json', SPEC_PIN); spec = json.loads(spec_raw)
    before = {}
    for group, directory in GROUPS.items():
        root = base / directory
        found = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
        require(found == set(parent[group]), 'complete parent membership: ' + group)
        before[group] = {n: read(root / relative(n), pin) for n, pin in parent[group].items()}
    builder = load_module('_complex_retained_builder', base / 'source82' / BUILDER, read(base / 'source82' / BUILDER, BUILDER_PIN))
    require(builder.LIMITS == parent['limits'], 'all original resource limits')
    old_manifest = json.loads(before['source82'][MANIFEST])
    old_runtime, old_units, _ = builder.check_sources(old_manifest, base / 'source82' / SOURCE, read)
    old_parsed = builder.parse_source(old_runtime)
    require(old_parsed['functions'] == parent['functions'] == 4455 and len(old_units) == 64, 'complete frozen source population')
    after = {group: dict(files) for group, files in before.items()}; changed = {}
    def install(name, owner, old, new):
        require(old_parsed['definitions'][name] == old, 'exact target body: ' + name)
        for member in (RUNTIME, owner): after['source82'][member] = replace_once(after['source82'][member], old, new)
        changed[name] = {'owner': owner, 'before': identity(old), 'after': identity(new)}
    for row in spec['functions']:
        old, new = row['whole_before'].encode(), row['whole_after'].encode()
        require(identity(old) == row['before'] and identity(new) == row['after'], 'frozen body identities')
        install(row['name'], row['owner'], old, new)
    for edit in spec['owner_exact_edits']:
        member = edit['owner']
        after['source82'][member] = replace_once(after['source82'][member], edit['before'].encode(), edit['after'].encode())
    edits_path = Path(__file__).with_name('edits.py')
    edits = load_module('_complex_retained_edits', edits_path, read(edits_path))
    for name, owner, old_snippet, new_snippet in edits.NATIVE_EDITS:
        old = old_parsed['definitions'][name]
        install(name, SOURCE + '/units/' + owner, old, replace_once(old, old_snippet, new_snippet))
    if alias:
        alias_path = Path(__file__).with_name('alias_edits.py')
        aliases = load_module('_complex_retained_alias_edits', alias_path, read(alias_path))
        alias_bodies = [('normalization_cast_copy_r46_v1', aliases.COPY_FUNCTION)]
        for name, old_snippet, new_snippet in aliases.EDITS:
            alias_bodies.append((name, replace_once(old_parsed['definitions'][name], old_snippet, new_snippet)))
        alias_backward = 'normalization_cast_backward_r46_v1'
        alias_bodies.append((alias_backward, aliases.backward_seed_storage(old_parsed['definitions'][alias_backward])))
        for name, new in alias_bodies:
            old = old_parsed['definitions'][name]
            owners = [member for member, raw in before['source82'].items()
                      if member.startswith(SOURCE + '/units/') and old in raw]
            require(len(owners) == 1, 'unique alias function owner: ' + name)
            install(name, owners[0], old, new)
        alias_owner = SOURCE + '/units/normalization_cast_forward_r46_v1.hepta'
        declaration = old_parsed['definitions']['bind_alias'].split(b' entry(', 1)[0] + b' external()\n'
        first_definition = b'fn normalization_cast_word_r46_v1('
        require(declaration not in after['source82'][alias_owner], 'fresh alias import')
        after['source82'][alias_owner] = replace_once(after['source82'][alias_owner], first_definition,
                                                     declaration + first_definition)
    client_changes = []
    for group in ('client14', 'canonical_client14'):
        matches = [name for name in after[group] if name.endswith('heptatorch/_tensor.py')]
        require(len(matches) == 1, 'one tensor module in each client'); name = matches[0]
        after[group][name] = replace_once(after[group][name], edits.CLIENT_BEFORE, edits.CLIENT_AFTER)
        client_changes.append({'group': group, 'path': name, 'before': identity(before[group][name]), 'after': identity(after[group][name])})
    parsed = builder.parse_source(after['source82'][RUNTIME])
    require(parsed['signatures'] == old_parsed['signatures'], 'unchanged full runtime ABI')
    require(set(parsed['definitions']) == set(old_parsed['definitions']), 'unchanged function population')
    for name, body in old_parsed['definitions'].items():
        if name not in changed: require(parsed['definitions'][name] == body, 'unmodified function: ' + name)
    require(parsed['instructions'] - old_parsed['instructions'] == 70 + (120 if alias else 0)
            and parsed['blocks'] - old_parsed['blocks'] == 11 + (10 if alias else 0), 'exact instruction and block delta')
    manifest = copy.deepcopy(old_manifest)
    require('expected_native_sha256' not in manifest, 'no inherited image qualification')
    manifest['name'] = 'current98_complex_retained_native_r50'
    manifest['runtime'].update(sha256=identity(after['source82'][RUNTIME])['sha256'], **{k: parsed[k] for k in ('functions', 'blocks', 'instructions')})
    for unit in manifest['units']:
        require('expected_object_sha256' not in unit, 'no inherited object qualification')
        unit['sha256'] = identity(after['source82'][SOURCE + '/' + unit['path']])['sha256']
    after['source82'][MANIFEST] = encode(manifest)
    def candidate_read(path, expected=None):
        name = Path(path).relative_to(base / 'source82').as_posix(); raw = after['source82'][name]
        if expected is not None: require(identity(raw)['sha256'] == expected, 'candidate source digest')
        return raw
    runtime, units, summary = builder.check_sources(manifest, base / 'source82' / SOURCE, candidate_read)
    declarations_path = CAPACITY / 'original/SSA_DECLARATION_UNIQUENESS.py'
    declarations = load_module('_complex_retained_declarations', declarations_path, read(declarations_path, DECLARATIONS_PIN))
    checked = declarations.scan(builder, runtime, units)
    require(checked['status'] == 'PASS_COMPLETE_DECLARATION_UNIQUENESS', 'complete SSA declaration uniqueness')
    rows = checked['aggregate'] + [row for unit in checked['units'] for row in unit['functions']]
    require(all(row['unique_names'] <= 2048 for row in rows), 'unchanged native SSA capacity')
    output.mkdir(parents=True); endpoints = {}
    for group, directory in GROUPS.items():
        endpoints[group] = {}
        for name, raw in after[group].items():
            path = output / directory / relative(name); path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(raw)
            endpoints[group][name] = {'path': str(path), **identity(raw)}
    for group, directory in GROUPS.items():
        for name, raw in before[group].items(): require(read(base / directory / relative(name)) == raw, 'parent unchanged')
    counts = {k: parsed[k] for k in ('functions', 'blocks', 'instructions')}
    index = {'schema': 'heptatorch.complex-retained-native-r50.source.v1', 'parent_index': identity(parent_raw), 'unit_count': 64, 'limits': builder.LIMITS, 'actual_source': True, 'actual_cold': None, 'actual_native': None, **counts, **endpoints}
    (output / 'STATIC_SOURCE_INDEX.json').write_bytes(encode(index))
    report = {'status': 'PASS_COMPLEX_RETAINED_SOURCE', 'changed_functions': changed, 'counts': counts, 'unit_count': len(units), 'limits': builder.LIMITS, 'source_summary': summary, 'clients_unchanged': 26, 'changed_clients': client_changes, 'maximum_ssa_names': max(row['unique_names'] for row in rows), 'compiler_executed': False, 'native_executed': False, 'parent': identity(parent_raw), 'patch_spec': identity(spec_raw), 'changed_source_files': [name for name in before['source82'] if before['source82'][name] != after['source82'][name]]}
    (output / 'ASSEMBLY.json').write_bytes(encode(report)); return report

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--base-assembly', type=Path, required=True); parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--alias', action='store_true', help='Also install the explicit single-element seed alias path')
    args = parser.parse_args(); report = assemble(args.base_assembly, args.output, args.alias)
    print(json.dumps({k: report[k] for k in ('status', 'counts', 'unit_count', 'changed_source_files')}, sort_keys=True))
if __name__ == '__main__': main()
