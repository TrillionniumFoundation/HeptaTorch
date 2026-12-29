#!/usr/bin/env python3
"""Freeze the disjoint complete span, Module-gradient, and named-SGD source edits."""
import argparse, copy, json, lzma, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import compose as C

SPAN_SHA = 'b90a975271b05373d757b68f96f6265fa00693584d2e4adf0728fd9f2f1b5e9f'
MODULE_SPEC_SHA = '6ea4f0735eb66638085bed08795e37c998b70c48913a5e651cd3eb614b25c8ad'
PARTITION_SHA = 'd8651141a4facd3d57d6ea93ee800922916640184f4952f68ef231d2d0ecc030'
MODULE_CLIENT_SHA = '0febbe46e5a7174a50e7d0d30a8581b10222bdd0bfa5df847f2727e2abb18f51'
SGD_SPEC_SHA = '52d49a2cf9d178694ab419f1cd9a70aaa5ecf2e557eafb2caf7e50d1d29e0618'
SGD_INDEX_SHA = '5fd93123a50f0efb2c9aa6201c0fb1195960661552059e9f82d8bdfee79c6dee'
MODULE_CLIENT_INDEX_SHA = '04c730b5194ab5a11d59f9a1b1fa34387e131ff19d6d673501ec850eca263bef'

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ('base', 'span', 'module', 'output'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args(); inputs = {}
    C.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
           'unoptimized isolated Python -I -S -B')
    def read(path, sha=None):
        path = path.resolve(); raw = path.read_bytes(); identity = C.pin(raw)
        C.need(str(path) not in inputs or inputs[str(path)] == identity, 'input changed during preparation')
        C.need(sha is None or identity['sha256'] == sha, 'frozen whole input: '+str(path))
        inputs[str(path)] = identity; return raw
    read(Path(__file__)); read(HERE/'compose.py')
    base_raw = read(args.base/'SOURCE_INDEX.json', C.BASE_SHA); base_index = json.loads(base_raw)
    span_raw = read(args.span/'SOURCE_INDEX.json', SPAN_SHA); span_index = json.loads(span_raw)
    C.need(base_index['limits'] == span_index['limits'] == C.LIMITS, 'original fourteen limits in both sources')
    def source(root, index):
        C.tree(root/'candidate', index['files'])
        result = {name: read(root/'candidate'/name) for name in index['files']}
        C.need({n: C.pin(v) for n, v in result.items()} == index['files'], 'all110 whole input bytes')
        return result
    before = source(args.base, base_index); span = source(args.span, span_index)
    C.need(C.pin(before[C.BUILDER])['sha256'] == C.BUILDER_SHA, 'original complete builder')
    builder = C.module('prepare_original_builder', args.base/'candidate'/C.BUILDER, before[C.BUILDER])
    old, manifest, _, old_owners, _ = C.layout(builder, before)
    new, span_manifest, span_units, span_owners, _ = C.layout(builder, span)
    C.need(set(old['definitions']) <= set(new['definitions']), 'no removed original functions')
    span_functions = {n: dict(before=None if n not in old['definitions'] else C.record(old['definitions'][n]),
                             after=C.record(raw)) for n, raw in new['definitions'].items()
                      if n not in old['definitions'] or old['definitions'][n] != raw}
    C.need(set(span_functions) == {'normalization_cast_dense_header_r46_v1', 'rankndetach3227_previous_detach',
                                  'floating_leaf_alias_valid_r54_v1', 'floating_leaf_span_bytes_r54_v1'},
           'exact two span function replacements and two helpers')
    span_moves = {n: dict(before=old_owners.get(n), after=owner) for n, owner in span_owners.items()
                  if old_owners.get(n) != owner}
    span_patch = dict(native_functions=span_functions, owner_moves=span_moves, client_files={},
                      manifest_name=span_manifest['name'], physical_import_order={
                          name: list(unit['imports']) for name, (_, unit) in span_units.items()
                          if name not in builder.SUPPORT})
    rebuilt_span, *_ = C.compose(builder, before, span_patch)
    C.need(rebuilt_span == span, 'whole110 span composition exactly reconstructs frozen b90')
    module_spec_raw = read(args.module/'NATIVE_PATCH_SPEC_V2.json', MODULE_SPEC_SHA)
    module_spec = json.loads(module_spec_raw)
    partition_raw = read(args.module/'NATIVE_PARTITION_V3.json', PARTITION_SHA); partition = json.loads(partition_raw)
    C.need(module_spec['base_runtime'] == C.pin(before[C.RUNTIME]), 'exact complete Module native base')
    C.need(partition['whole_function_spec_sha256'] == MODULE_SPEC_SHA and
           partition['new_physical_unit_count'] == partition['original_physical_unit_count'] == 64,
           'frozen64-unit Module partition')
    module_functions = {}
    for name, changes in module_spec['functions'].items():
        values = {}
        for phase in ('before', 'after'):
            row = changes[phase]
            if row is None: values[phase] = None; continue
            raw = read(args.module/row['path'], row['sha256'])
            C.need(len(raw) == row['bytes'], 'whole Module function length')
            values[phase] = C.record(raw)
        module_functions[name] = values
    C.need(set(module_functions) == {'command_argument', 'zero_grad', 'f64zero3143_zero_grad',
                                     'module_gradient_zero_class_r54_v1'}, 'exact frozen Module function population')
    C.need(not set(module_functions) & set(span_functions), 'disjoint native whole-function changes')
    module_dir = C.REPO/'tools/current_runtime/integrated_module_gradient_r54_v1'
    client_spec_raw = read(module_dir/'PYTHON_PATCH_SPEC.json', MODULE_CLIENT_SHA)
    client_spec = json.loads(client_spec_raw)
    client_before = read(module_dir/'functions/Module.zero_grad.before.py', client_spec['before']['sha256'])
    client_after = read(module_dir/'functions/Module.zero_grad.after.py', client_spec['after']['sha256'])
    module_clients = {}
    for name, pins in client_spec['files'].items():
        C.need(C.pin(before[name]) == pins['before'] and before[name].count(client_before) == 1, 'whole Module client preimage')
        raw = before[name].replace(client_before, client_after)
        C.need(C.pin(raw) == pins['after'] and raw.replace(client_after, client_before) == before[name], 'Module client inverse')
        module_clients[name] = dict(before=C.record(before[name]), after=C.record(raw))
    module_client_patch = dict(native_functions={}, owner_moves={}, client_files=module_clients)
    module_client_files, *_ = C.compose(builder, before, module_client_patch)
    module_client_index = dict(schema='heptatorch.integrated-compat.source110.r53.v1',
        status='PASS_INTEGRATED_SOURCE_ONLY', actual_source=True, unit_count=64, limits=base_index['limits'],
        files={n: C.pin(v) for n, v in sorted(module_client_files.items())}, parent_index=client_spec['parent_index'],
        extension='integrated_module_gradient_r54_v1:client-control', native_implementation_unchanged=True,
        native_build_reused=client_spec['parent_native_sha256'], new_cold_build_performed=False,
        actual_native=None, full_module_contract_qualified=False, full_pytorch_rewrite_complete=False)
    C.need(C.pin(C.encoded(module_client_index))['sha256'] == MODULE_CLIENT_INDEX_SHA,
           'exact original04c730 Module client index reconstructed')
    sgd_dir = C.REPO/'tools/current_runtime/integrated_sgd_names_r54_v1'
    sgd_raw = read(sgd_dir/'PATCH_SPEC.json', SGD_SPEC_SHA); sgd_spec = json.loads(sgd_raw)
    C.need(sgd_spec['base_index'] == C.pin(base_raw), 'frozen SGD complete base index')
    sgd_clients = {}
    for name, rows in sgd_spec['files'].items():
        values = {}
        for phase in ('before', 'after'):
            row = rows[phase]; raw = read(sgd_dir/row['path'], row['sha256'])
            C.need(len(raw) == row['bytes'], 'whole SGD module length'); values[phase] = C.record(raw)
        C.need(C.body(values['before']) == before[name], 'whole SGD source preimage')
        sgd_clients[name] = values
    primary = C.body(sgd_clients['client14/heptatorch/optim.py']['after'])
    helper = read(sgd_dir/'functions/_check_group_names.added.py', sgd_spec['new_helper']['sha256'])
    C.need(C.pin(helper) == sgd_spec['new_helper'] and primary.count(helper+b'\n') == 1, 'complete named-group helper')
    restored = primary.replace(helper+b'\n', b'', 1)
    for item in reversed(sgd_spec['complete_primary_methods']):
        values = {}
        for phase in ('before', 'after'):
            row = item[phase]; raw = read(sgd_dir/row['path'], row['sha256'])
            C.need(len(raw) == row['bytes'], 'whole SGD method length'); values[phase] = raw
        C.need(restored.count(values['after']) == 1, 'unique whole SGD method inverse')
        restored = restored.replace(values['after'], values['before'], 1)
    C.need(restored == before['client14/heptatorch/optim.py'], 'only four whole SGD methods and one helper')
    marker = b'class Adam:\n'; old_canonical = before['canonical-client14/heptatorch/optim.py']
    canonical = C.body(sgd_clients['canonical-client14/heptatorch/optim.py']['after'])
    C.need(canonical == primary[:primary.index(marker)]+old_canonical[old_canonical.index(marker):],
           'complete canonical SGD promotion and unchanged Adam')
    sgd_patch = dict(native_functions={}, owner_moves={}, client_files=sgd_clients)
    sgd_files, *_ = C.compose(builder, before, sgd_patch)
    sgd_index = dict(base_index)
    sgd_index.update(parent_index=C.pin(base_raw), files={n: C.pin(v) for n, v in sgd_files.items()},
        extension=dict(schema=sgd_spec['schema'], specification=C.pin(sgd_raw),
                       changed_clients=sorted(sgd_spec['files']), HIA_source_unchanged=True),
        actual_cold=None, actual_native=None, runtime_qualified=False)
    C.need(C.pin(C.encoded(sgd_index))['sha256'] == SGD_INDEX_SHA, 'exact original5fd931 SGD index reconstructed')
    C.need(not set(module_clients) & set(sgd_clients), 'disjoint whole client files')
    module_patch = dict(native_functions=module_functions, owner_moves=partition['relocations'],
                        client_files=module_clients, manifest_name='integrated_module_gradient_r54_v1')
    module_files, _, _, module_parsed, _, _ = C.compose(builder, before, module_patch)
    C.need({k: module_parsed[k] for k in ('functions', 'blocks', 'instructions')} ==
           dict(functions=4464, blocks=44248, instructions=211728), 'recovered Module whole-function counts')
    C.need(not set(span_moves) & set(partition['relocations']), 'disjoint physical owner changes')
    combined = dict(native_functions={**span_functions, **module_functions},
                    owner_moves={**span_moves, **partition['relocations']},
                    client_files={**module_clients, **sgd_clients}, manifest_name='integrated_runtime_r54_v1',
                    physical_import_order={name: order for name, order in span_patch['physical_import_order'].items()
                                           if name in ('scan3920v1_19', 'f64_normalization_low_r46_v1')})
    after, _, _, final, _, _ = C.compose(builder, before, combined)
    expected_changed = {C.RUNTIME, C.MANIFEST, C.PREFIX+'units/f64_normalization_low_r46_v1.hepta',
                        C.PREFIX+'units/scan3920v1_19.hepta', C.PREFIX+'units/scan3920v1_22.hepta',
                        C.PREFIX+'units/resize_inplace_storage_v1.hepta'} | set(combined['client_files'])
    C.need({n for n in after if after[n] != before[n]} == expected_changed, 'exact eleven whole source/client changes')
    counts = {k: final[k] for k in ('functions', 'blocks', 'instructions')}
    C.need(counts == dict(functions=4466, blocks=44268, instructions=211833), 'exact disjoint aggregate increment')
    spec = dict(schema='heptatorch.integrated-runtime.patch.r54.v1', base_index=C.pin(base_raw),
        limits=C.LIMITS, before_files=base_index['files'], after_files={n: C.pin(v) for n, v in after.items()},
        source_counts=counts, **combined,
        reference_indices=dict(span_b90=C.pin(span_raw), module_client_04c730=C.pin(C.encoded(module_client_index)),
                               sgd_5fd931=C.pin(C.encoded(sgd_index)), module_function_recipe=C.pin(module_spec_raw),
                               module_partition=C.pin(partition_raw)),
        reference_branches=dict(span_b90=dict(patch=span_patch, files=span_index['files']),
            module_client_04c730=dict(patch=module_client_patch, files=module_client_index['files']),
            sgd_5fd931=dict(patch=sgd_patch, files=sgd_index['files']),
            module_native_recipe=dict(patch=module_patch, files={n: C.pin(v) for n, v in module_files.items()})),
        scope=dict(actual_source=False, actual_cold=False, actual_native=False,
                   module_d02_original_index_recovered=False, full_pytorch_rewrite_complete=False))
    raw = C.encoded(spec); packed = lzma.compress(raw, preset=6)
    C.need(lzma.decompress(packed) == raw, 'whole recipe compression readback')
    C.need(all(C.pin(Path(p).read_bytes()) == v for p, v in inputs.items()), 'all complete preparation inputs final read')
    output = args.output.resolve(); output.mkdir(parents=True, exist_ok=False)
    (output/'PATCH_SPEC.json.xz').write_bytes(packed)
    (output/'BASE_INDEX.json').write_bytes(base_raw); (output/'SPAN_INDEX.json').write_bytes(span_raw)
    (output/'MODULE_CLIENT_INDEX.json').write_bytes(C.encoded(module_client_index))
    (output/'SGD_INDEX.json').write_bytes(C.encoded(sgd_index))
    report = dict(schema='heptatorch.integrated-runtime.prepare.r54.v1', status='PASS_COMPLETE_RECIPE_PREPARATION_ONLY',
        recipe=C.pin(packed), recipe_decoded=C.pin(raw), source_counts=counts, changed_files=sorted(expected_changed),
        references=spec['reference_indices'], original_limits=C.LIMITS, inputs=inputs,
        original_module_d02_index_recovered=False, native_executed=False, full_pytorch_rewrite_complete=False)
    C.write(output/'PREPARED.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'recipe', 'source_counts')}, sort_keys=True))

if __name__ == '__main__':
    main()
