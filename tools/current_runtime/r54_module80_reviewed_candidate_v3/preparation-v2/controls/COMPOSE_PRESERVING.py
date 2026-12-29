#!/usr/bin/env python3
"""Compose complete HIA functions and clients under the original 64-unit limits."""
import argparse, ast, copy, gzip, hashlib, json, lzma, re, sys, traceback, types
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PREFIX = 'source82/tools/current_runtime/source/'
RUNTIME, MANIFEST = PREFIX+'runtime.hepta', PREFIX+'manifest.json'
BUILDER = 'source82/tools/current_runtime/build.py'
BASE_SHA = '6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5'
BUILDER_SHA = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
GUARDS = 'tools/current_runtime/alpha_block_capacity_source_r47_v1/original/'
USES = 'tools/current_runtime/integrated_highcomplex_r53_v1/ssa_uses.py'
CHECKERS = [GUARDS+n for n in ('NATIVE_SSA_CAPACITY_GUARD.py', 'SSA_DECLARATION_UNIQUENESS.py',
            'SSA_CHECK.original.py', 'SSA_PROFILE.json')] + [USES]
LIMITS = dict(source_bytes=1048576, object_bytes=1048576, functions=256, blocks=2560,
              blocks_per_function=256, instructions=8192, parameters=16, results=3,
              objects=64, link_bytes=33554432, image_bytes=16777216,
              stack_path_bytes=8384512, stack_bytes=8388608, stack_reserve_bytes=4096)

def need(ok, message):
    if not ok: raise ValueError(message)

def pin(raw): return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
def encoded(value): return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
def write(path, value): path.write_bytes(encoded(value))
def record(raw): return {**pin(raw), 'text': raw.decode('utf-8')}

def body(value):
    raw = value['text'].encode('utf-8')
    need(pin(raw) == {k: value[k] for k in ('bytes', 'sha256')}, 'entire recipe body identity')
    return raw

def module(name, path, raw):
    result = types.ModuleType(name); result.__file__ = str(path)
    exec(compile(raw, str(path), 'exec'), result.__dict__)
    return result

def tree(root, files):
    names = set(); need(not root.is_symlink(), 'source root symlink')
    for path in root.rglob('*'):
        need(not path.is_symlink(), 'source member symlink')
        if path.is_file(): names.add(path.relative_to(root).as_posix())
    need(names == set(files) and len(names) == 110, 'exact source110 population')
    for name in names:
        relative = PurePosixPath(name)
        need(not relative.is_absolute() and '..' not in relative.parts, 'safe source member')
    need([sum(n.startswith(p+'/') for n in names) for p in ('source82', 'client14', 'canonical-client14')]
         == [82, 14, 14], 'complete original82 and both14 clients')

def layout(builder, files):
    parsed = builder.parse_source(files[RUNTIME]); manifest = json.loads(files[MANIFEST])
    units, owners, headers = {}, {}, {}
    for name, raw in parsed['definitions'].items():
        headers[name] = raw.split(b' entry(', 1)[0]+b' external()\n'
    for row in manifest['units']:
        raw = files[PREFIX+row['path']]; unit = builder.parse_source(raw, unit=True)
        units[row['name']] = (raw, unit)
        if row['name'] not in builder.SUPPORT:
            for name in unit['definitions']:
                need(name not in owners, 'unique physical owner: '+name); owners[name] = row['name']
        for match in re.finditer(rb'^fn [^\n]+ external\(\)\n', raw, re.M):
            name = match[0].split(b'(', 1)[0][3:].decode(); headers.setdefault(name, match[0])
        for name, definition in unit['definitions'].items():
            headers.setdefault(name, definition.split(b' entry(', 1)[0]+b' external()\n')
    need(set(owners) == set(parsed['definitions']), 'every aggregate function has one physical owner')
    need(len(units) == len(manifest['units']) == 64, 'all original64 physical units')
    return parsed, manifest, units, owners, headers

def compose(builder, before, patch):
    old, manifest, units, owners, headers = layout(builder, before)
    definitions = dict(old['definitions'])
    for name, change in patch['native_functions'].items():
        need((change['before'] is None) == (name not in definitions), 'whole function membership: '+name)
        if change['before'] is not None:
            need(definitions[name] == body(change['before']), 'whole native preimage: '+name)
        raw = body(change['after'])
        need(raw.startswith(('fn '+name+'(').encode()) and len(re.findall(rb'^fn ', raw, re.M)) == 1,
             'one complete named function')
        definitions[name] = raw
        headers.setdefault(name, raw.split(b' entry(', 1)[0]+b' external()\n')
    for name, move in patch['owner_moves'].items():
        need(owners.get(name) == move['before'], 'complete owner preimage: '+name)
        need(move['after'] in units and move['after'] not in builder.SUPPORT, 'existing editable owner unit')
        owners[name] = move['after']
    need(set(owners) == set(definitions), 'all new and old function owners')
    runtime = before[RUNTIME][:before[RUNTIME].index(b'fn ')]+b''.join(definitions.values())
    final = builder.parse_source(runtime)
    need(all(final['signatures'][n] == s for n, s in old['signatures'].items()), 'all existing native ABIs')
    need(final['definitions'] == definitions, 'aggregate definition round trip')
    after = dict(before); after[RUNTIME] = runtime; physical = []
    import_orders = patch.get('physical_import_order', {})
    need(set(import_orders) <= set(units)-set(builder.SUPPORT), 'existing editable import-order units')
    for row in manifest['units']:
        name = row['name']; raw, unit = units[name]
        if name in builder.SUPPORT: continue
        local_headers = {m[0].split(b'(', 1)[0][3:].decode(): m[0]
                         for m in re.finditer(rb'^fn [^\n]+ external\(\)\n', raw, re.M)}
        need(set(local_headers) == set(unit['imports']) and all(
             builder.signature(builder.HEADER.fullmatch(header)) == unit['imports'][function] ==
             builder.signature(builder.HEADER.fullmatch(headers[function]))
             for function, header in local_headers.items()),
             'all complete original physical external declarations preserve exact ABIs')
        names = [n for n in unit['definitions'] if owners[n] == name]
        names.extend(n for n in definitions if owners[n] == name and n not in names)
        wanted = set().union(*(final['calls'][n] for n in names))-set(names)
        imports = [n for n in unit['imports'] if n in wanted]; imports.extend(sorted(wanted-set(imports)))
        if name in import_orders:
            imports = import_orders[name]
            need(len(imports) == len(set(imports)) and set(imports) == wanted,
                 'complete exact physical import population: '+name)
        rebuilt = (raw.split(b'\n', 1)[0]+b'\nexports('+','.join(names).encode()+b')\n'+
                   b''.join(local_headers.get(n, headers[n]) for n in imports)+b''.join(definitions[n] for n in names))
        after[PREFIX+row['path']] = rebuilt; checked = builder.parse_source(rebuilt, unit=True)
        physical.append(dict(name=name, before=pin(raw), after=pin(rebuilt), declarations=len(checked['signatures']),
                             blocks=checked['blocks'], instructions=checked['instructions'], imports=imports, exports=names))
    for name, change in patch['client_files'].items():
        need(name in before and name.endswith('.py') and '/heptatorch/' in name, 'complete existing client module')
        need(before[name] == body(change['before']), 'whole client preimage: '+name)
        after[name] = body(change['after']); compile(ast.parse(after[name], filename=name), name, 'exec')
    successor = copy.deepcopy(manifest)
    need('expected_native_sha256' not in successor and
         all('expected_object_sha256' not in row for row in successor['units']), 'no inherited machine expectations')
    successor['name'] = patch.get('manifest_name', manifest['name'])
    successor['runtime'].update(sha256=pin(runtime)['sha256'],
                               **{k: final[k] for k in ('functions', 'blocks', 'instructions')})
    for row in successor['units']: row['sha256'] = pin(after[PREFIX+row['path']])['sha256']
    after[MANIFEST] = builder.json_bytes(successor)
    return after, successor, old, final, units, physical

def inverse(builder, final_files, parent_files):
    final = builder.parse_source(final_files[RUNTIME])
    old, manifest, units, _, _ = layout(builder, parent_files)
    definitions = dict(final['definitions']); inverses = {}
    for name in list(definitions):
        if name not in old['definitions']:
            inverses[name] = dict(before_inverse=pin(definitions[name]), after_inverse=None)
            del definitions[name]
        elif definitions[name] != old['definitions'][name]:
            inverses[name] = dict(before_inverse=pin(definitions[name]), after_inverse=pin(old['definitions'][name]))
            definitions[name] = old['definitions'][name]
    need(set(definitions) == set(old['definitions']), 'inverse complete function membership')
    restored = dict(final_files)
    restored[RUNTIME] = (parent_files[RUNTIME][:parent_files[RUNTIME].index(b'fn ')]+
                         b''.join(definitions[n] for n in old['definitions']))
    for row in manifest['units']:
        path = PREFIX+row['path']; raw, unit = units[row['name']]
        if row['name'] in builder.SUPPORT:
            need(final_files[path] == raw, 'unchanged complete support unit'); continue
        first = next(iter(unit['definitions'].values())); prefix = raw[:raw.index(first)]
        restored[path] = prefix+b''.join(definitions[n] for n in unit['definitions'])
    client_inverses = {}
    for name, raw in parent_files.items():
        if '/heptatorch/' in name and final_files[name] != raw:
            client_inverses[name] = dict(before_inverse=pin(final_files[name]), after_inverse=pin(raw))
            restored[name] = raw
    restored[MANIFEST] = parent_files[MANIFEST]
    need(restored == parent_files, 'complete source110 inverse reconstruction')
    return dict(all110_inverse_exact=True, native_functions=inverses, client_files=client_inverses,
                files={n: pin(v) for n, v in restored.items()})

def gzrecord(path, value):
    raw = encoded(value); packed = gzip.compress(raw, mtime=0); path.write_bytes(packed)
    need(gzip.decompress(path.read_bytes()) == raw, 'whole compressed proof readback')
    return dict(compressed=pin(packed), decoded=pin(raw))

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--recipe', type=Path, required=True)
    parser.add_argument('--recipe-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv); output = None; inputs = {}
    report = dict(schema='heptatorch.integrated-runtime.source.r54.v1', status='PREPARING',
                  actual_cold=None, actual_native=None, native_executed=False,
                  original_SOURCE_gate_executed=False, full_pytorch_rewrite_complete=False)
    def read(path):
        path = path.resolve(); raw = path.read_bytes(); identity = pin(raw)
        need(str(path) not in inputs or inputs[str(path)] == identity, 'input changed during composition')
        inputs[str(path)] = identity; return raw
    try:
        need(sys.version_info >= (3, 12) and sys.flags.isolated and sys.flags.no_site and
             sys.flags.dont_write_bytecode and not sys.flags.optimize, 'unoptimized Python >=3.12 -I -S -B')
        controller = read(Path(__file__)); base, target = args.base.resolve(), args.output.resolve()
        need(not target.exists() and base != target and base not in target.parents and
             target not in base.parents and REPO not in target.parents, 'fresh separate output')
        index_raw = read(base/'SOURCE_INDEX.json')
        need(pin(index_raw)['sha256'] == BASE_SHA, 'complete original6ca index')
        index = json.loads(index_raw)
        need(index['limits'] == LIMITS and index['unit_count'] == 64, 'all original fourteen limits')
        tree(base/'candidate', index['files'])
        before = {name: read(base/'candidate'/name) for name in index['files']}
        need({n: pin(v) for n, v in before.items()} == index['files'], 'all110 exact original bytes')
        packed = read(args.recipe)
        need(pin(packed)['sha256'] == args.recipe_sha256, 'explicit frozen complete recipe hash')
        spec_raw = lzma.decompress(packed, memlimit=128*1024*1024); spec = json.loads(spec_raw)
        need(spec['schema'] == 'heptatorch.integrated-runtime.patch.r54.v1' and spec['base_index'] == pin(index_raw)
             and spec['limits'] == LIMITS and spec['before_files'] == index['files'], 'complete recipe source contract')
        need(pin(before[BUILDER])['sha256'] == BUILDER_SHA, 'unchanged original builder')
        builder = module('r54_original_builder', base/'candidate'/BUILDER, before[BUILDER])
        need(builder.LIMITS == LIMITS, 'unchanged builder limits')
        components = {n: read(REPO/n) for n in CHECKERS}
        need(all(pin(raw) == index['components'][n] for n, raw in components.items()), 'all original complete guards')
        canonical, *_ = compose(builder, before, dict(native_functions={}, owner_moves={}, client_files={}))
        need(canonical == before, 'empty whole-function composition preserves all110 bytes')
        after, successor, old, final, old_units, physical = compose(builder, before, spec)
        need({n: pin(v) for n, v in after.items()} == spec['after_files'], 'all110 exact frozen postimages')
        need({k: final[k] for k in spec['source_counts']} == spec['source_counts'], 'complete aggregate counts')
        inverses = {'base6ca': inverse(builder, after, before)}
        for label, branch in spec['reference_branches'].items():
            branch_files, *_ = compose(builder, before, branch['patch'])
            need({n: pin(v) for n, v in branch_files.items()} == branch['files'],
                 'complete reference reconstruction: '+label)
            inverses[label] = inverse(builder, after, branch_files)
        target.mkdir(parents=True); output = target; candidate = target/'candidate'
        write(target/'REPORT.json', report)
        for name, raw in after.items():
            destination = candidate/name; destination.parent.mkdir(parents=True, exist_ok=True); destination.write_bytes(raw)
        tree(candidate, after)
        runtime, units, summary = builder.check_sources(successor, candidate/PREFIX, builder.read_file)
        need(runtime == after[RUNTIME] and len(units) == 64, 'complete independent64-unit source validation')
        guard = module('r54_ssa', REPO/CHECKERS[0], components[CHECKERS[0]])
        unique = module('r54_declarations', REPO/CHECKERS[1], components[CHECKERS[1]])
        uses = module('r54_operands', REPO/USES, components[USES])
        ssa = guard.verify(builder, runtime, units, components[CHECKERS[2]], components[CHECKERS[3]])
        declarations = unique.scan(builder, runtime, units); controls = uses.controls(); operands = uses.scan(builder, runtime, units)
        need(ssa['status'] == 'PASS_ORIGINAL_NATIVE_SSA_CAPACITY' and ssa['limit_highest_slot'] == 2047
             and ssa['maximum_highest_slot'] <= 2047, 'complete original native SSA bound')
        need(declarations['status'] == 'PASS_COMPLETE_DECLARATION_UNIQUENESS', 'all declarations unique')
        need(operands['status'] == 'PASS_COMPLETE_OPERAND_BINDING', 'all operands, CFG and call signatures')
        proofs = dict(native_ssa=gzrecord(target/'NATIVE_SSA.json.gz', ssa),
                      declarations=gzrecord(target/'DECLARATIONS.json.gz', declarations),
                      operand_binding=gzrecord(target/'OPERAND_BINDING.json.gz', operands),
                      inverses=gzrecord(target/'INVERSES.json.gz', inverses),
                      physical_units=gzrecord(target/'PHYSICAL_UNITS.json.gz', physical))
        write(target/'OPERAND_BINDING_CONTROLS.json', controls)
        need(all(pin(Path(p).read_bytes()) == v for p, v in inputs.items()), 'every complete input final read')
        need(all((candidate/n).read_bytes() == raw for n, raw in after.items()), 'all110 final output reads')
        tree(base/'candidate', before); tree(candidate, after)
        source_index = dict(schema='heptatorch.integrated-compat.source110.r53.v1',
            status='PASS_INTEGRATED_SOURCE_ONLY', extension='integrated_runtime_r54_v1',
            files={n: pin(v) for n, v in after.items()}, source=successor['runtime'], unit_count=64,
            limits=LIMITS, parent_index=pin(index_raw), composition_recipe=pin(packed),
            composition_controller=pin(controller), components={n: pin(raw) for n, raw in components.items()},
            reference_indices=spec['reference_indices'], actual_source=True, actual_cold=None, actual_native=None,
            runtime_qualified=False, original_SOURCE_gate_qualified=False, full_pytorch_rewrite_complete=False)
        write(target/'SOURCE_INDEX.json', source_index)
        report.update(status='PASS_INTEGRATED_RUNTIME_SOURCE_COMPOSITION', source=summary,
            source_index=pin((target/'SOURCE_INDEX.json').read_bytes()),
            native_functions_changed=sum(c['before'] is not None for c in spec['native_functions'].values()),
            native_functions_added=sum(c['before'] is None for c in spec['native_functions'].values()),
            owner_moves=spec['owner_moves'], changed_files=[n for n in after if after[n] != before[n]],
            complete_inverse_targets=list(inverses), all110_inputs_and_outputs_rechecked=True,
            original_fourteen_limits=LIMITS, maximum_ssa_slot=ssa['maximum_highest_slot'],
            recipe=pin(packed), recipe_decoded=pin(spec_raw), controller=pin(controller), proofs=proofs, inputs=inputs)
        write(target/'REPORT.json', report)
        print(json.dumps({k: report[k] for k in ('status', 'source_index', 'source', 'maximum_ssa_slot')}, sort_keys=True))
        return 0
    except Exception as error:
        report.update(status='FAIL_INTEGRATED_RUNTIME_SOURCE_COMPOSITION', error=repr(error))
        if output is not None:
            write(output/'REPORT.json', report); (output/'FAILURE.txt').write_text(traceback.format_exc())
        print(json.dumps({'status': report['status'], 'error': repr(error)}), file=sys.stderr)
        return 1

if __name__ == '__main__':
    raise SystemExit(main())
