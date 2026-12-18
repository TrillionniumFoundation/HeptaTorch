#!/usr/bin/env python3
"""Rebuild complete3604, then extend its existing typed metadata query to rank N."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=11610531, sha256='44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15')
COMPONENT = dict(bytes=11631346, sha256='6008bd176cd43fba37325c0307fe43ec8e7fbe2a07879d2a6c7b351c7658e940')


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path); before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
         'complete single-link ordinary source: ' + str(path))
    raw = path.read_bytes(); after = path.lstat()
    need(type(raw) is bytes and len(raw) == before.st_size and
         all(getattr(before, k) == getattr(after, k) for k in
             ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')),
         'whole stable source: ' + str(path))
    return raw


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec); spec.loader.exec_module(value)
    return value


def source_inputs():
    raw = read(HERE / 'source-lock.json'); lock = json.loads(raw)
    basis_manifest = read(HERE / 'basis-cumsum/native-source-manifest.json')
    basis = json.loads(basis_manifest)
    expected = {'compose.py', 'graft.py', 'basis-functions.json', 'entry-contract.json',
                'basis-cumsum/native-source-manifest.json'}
    expected |= {'basis-cumsum/' + n for n in basis['files']}
    need(set(lock['files']) == expected and basis['source'] == COMPONENT and basis['production_parent'] == PARENT,
         'whole fixed metadata producer and complete original29 source population')
    inputs = {'source-lock.json': raw}
    for name in sorted(expected):
        data = read(HERE / name)
        need(pin(data) == lock['files'][name], 'frozen whole source: ' + name)
        if name.startswith('basis-cumsum/') and name != 'basis-cumsum/native-source-manifest.json':
            need(pin(data) == basis['files'][name[len('basis-cumsum/'):]], 'unchanged whole original source')
        inputs[name] = data
    return inputs


def source_route(old, current):
    # These are the complete actual callers, found from the whole current image.
    roots = {'scalar_previous_typed_command', 'view_previous_typed_command'}
    selected = set(roots)
    while True:
        extended = selected | {name for name, body in old.items()
            if any(c in selected for c in re.findall(r'"function":"([^"]+)"', body))}
        if extended == selected:
            break
        selected = extended
    need(selected == {'entry', 'ua2019_entry', 'typed_command', *roots}, 'complete actual metadata caller census')
    need(all(current[n] == old[n] for n in selected - roots), 'entire outer routing unchanged')
    need(old['typed_command'].count('call(v85,v86,v87,v88,v89,v90,v91) {"function":"scalar_previous_typed_command"}') == 1,
         'actual unchanged typed route')
    need(old['scalar_previous_typed_command'].count('v8:u64 = const() {"value":96}') == 1 and
         old['scalar_previous_typed_command'].count('v9:bool = compare.eq(v7,v8)') == 1,
         'view-refresh extension is reached only by existing opcode96')
    need(old['view_previous_typed_command'].count('v514:u64 = const() {"value":96}') == 1 and
         old['view_previous_typed_command'].count('v549:bool = compare.eq(v525,v548)') == 1 and
         old['view_previous_typed_command'].count('v704:bool = compare.eq(v575,v703)') == 1,
         'existing metadata mode0 and dropout-mask mode1 retained')
    # The whole metadata response block is byte-for-byte unchanged, including
    # actual dtype/width/incarnation and actual operation-kind leaf computation.
    pattern = r'(?ms)^block b36\(.*?(?=^block b38\()'
    before = re.findall(pattern, old['view_previous_typed_command'])
    after = re.findall(pattern, current['view_previous_typed_command'])
    need(len(before) == len(after) == 1 and before == after, 'entire four-word metadata response unchanged')
    return dict(whole_current_callers={n: pin(old[n].encode()) for n in sorted(selected)},
                response_block=pin(before[0].encode()), existing_opcode=96, existing_mode=0,
                new_opcode_allocated=False, new_mode_allocated=False,
                unchanged_outer_routing=True, unchanged_response_ABI=True,
                original_mode1_and_all_other_opcodes_retained=True)


def compose(parent):
    inputs = source_inputs(); parent_raw = read(parent)
    need(pin(parent_raw) == PARENT, 'complete physical3595 parent')
    original = module(HERE / 'basis-cumsum/compose.py', 'metadata_original_cumsum')
    component, inherited = original.compose(parent)
    need(pin(component) == COMPONENT and inherited['functions'] == 3604 and
         inherited['whole_parent_byte_inverse'] and inherited['all_inputs_unchanged'],
         'entire original cumsum producer and all its source gates executed')
    G = module(HERE / 'graft.py', 'metadata_whole_graft')
    candidate, proof, (old, current) = G.apply(component, json.loads(inputs['basis-functions.json']))
    C = original.module('basis-call-checker.py')
    S = original.module('basis-source-checker.py')
    A = original.module('basis-ssa-slot-checker.py')
    B = original.module('basis-dense-builder.py')
    calls = C.check_calls(old, current)
    dense = B.parse_source(candidate)
    need(dense['functions'] == 3607 and {n: b.decode() for n, b in dense['definitions'].items()} == current,
         'whole strict original parser consumes every successor byte')
    highest = 0
    for name, body in current.items():
        S.check_function(name, body.encode()); highest = max(highest, A.highest_slot(body.encode()))
    need(highest <= 2047, 'unchanged original native SSA ceiling')
    route = source_route(old, current)
    contract = json.loads(inputs['entry-contract.json'])
    need(contract['opcode'] == 96 and contract['mode'] == 0 and contract['words'] ==
         ['dtype', 'element_size', 'incarnation', 'is_leaf'] and contract['new_opcodes'] == [] and
         contract['new_modes'] == [] and contract['leaf_source'] == 'descriptor40 == 0',
         'unchanged existing metadata ABI and direct actual leaf source')
    controls = []
    def rejects(name, callback):
        try:
            callback()
        except ValueError as error:
            controls.append(dict(name=name, status='REJECTED', error=str(error)))
        else:
            raise ValueError('corrupted complete source accepted: ' + name)
    rejects('duplicate_metadata_helper', lambda: B.parse_source(candidate + current['publicmetadata3604_lookup'].encode()))
    missing = dict(current); del missing['publicmetadata3604_node']
    rejects('missing_full_rankn_metadata_lookup', lambda: C.check_calls(old, missing))
    wrong = dict(current)
    wrong['view_previous_typed_command'] = wrong['view_previous_typed_command'].replace(
        'call(v416,v422,v421,v423)', 'call(v416,v422,v421)', 1)
    need(wrong != current, 'actual metadata ABI corruption')
    rejects('wrong_metadata_lookup_call_arity', lambda: C.check_calls(old, wrong))
    corrupted_basis = json.loads(inputs['basis-functions.json'])
    corrupted_basis['functions']['public_node']['body'] += '\n'
    rejects('changed_complete_old_public_node', lambda: G.apply(component, corrupted_basis))
    rejects('changed_whole_component_parent', lambda: G.apply(component + b'\n', json.loads(inputs['basis-functions.json'])))
    for name, raw in inputs.items():
        need(read(HERE / name) == raw, 'complete frozen input unchanged: ' + name)
    need(read(parent) == parent_raw, 'complete3595 parent unchanged')
    inherited_names = inherited['added_functions']
    report = dict(schema='heptatorch.public-rankn-typed-metadata3607.source.v1',
        status='PASS_COMPLETE_TYPED_METADATA_SOURCE_ONLY', parent=PARENT, component_parent=COMPONENT,
        source=pin(candidate), functions=3607, whole_parent_byte_inverse=True,
        unchanged_math_helpers=16, unchanged_parent_functions=3592,
        added_functions=sorted(set(inherited_names) | G.NEW),
        changed_functions=sorted(G.TARGETS | {'u1524_rankn_i64_cumsum_tensor'}),
        complete_old_routes_retained=True, inherited_complete_cumsum_source=inherited,
        metadata=proof, routing=route, complete_call_ABI_and_DAG=calls,
        original_SSA_ceiling=2047, highest_SSA_slot=highest, original_max_block_arguments=16,
        dense_envelope={k: dense[k] for k in ('functions', 'blocks', 'instructions')},
        negative_controls=controls, inputs={n: pin(b) for n, b in sorted(inputs.items())},
        all_inputs_unchanged=True, direct_actual_is_leaf=True, derived_leaf_fields=False,
        native_compilation_executed=False, numerical_tests_executed=False,
        numerical_qualification_transferred=False, full_PyTorch_rewrite_complete=False)
    return candidate, report


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'invoke checked Python -I -S -B')
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--parent', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(); candidate, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'aggregate.hepta').write_bytes(candidate)
    raw = (json.dumps(report, sort_keys=True, indent=2) + '\n').encode()
    (args.output / 'source-admission.json').write_bytes(raw)
    need(read(args.output / 'aggregate.hepta') == candidate and read(args.output / 'source-admission.json') == raw,
         'complete newly generated source and report readback')
    print(json.dumps({k: report[k] for k in ('status', 'source', 'functions', 'whole_parent_byte_inverse')}), flush=True)


if __name__ == '__main__':
    main()
