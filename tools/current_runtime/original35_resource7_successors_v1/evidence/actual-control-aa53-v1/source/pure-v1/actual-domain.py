"""Independently read original physical owners for the conditional source domain."""
from pathlib import Path
import gzip
import hashlib
import json
import lzma
import struct
import sys
import types

SOURCE = '8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
IMAGE = 'b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'

def need(ok, message):
    if not ok:
        raise ValueError('original resource7 actual domain: ' + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def confined(root, name):
    path = Path(name)
    need(not path.is_absolute() and '..' not in path.parts, 'confined original evidence filename')
    return root / path

def inverse(row, folder, inputs):
    old = inputs.bind(Path(row['original_path']), row['original_sha256'])
    new = inputs.bind(confined(folder, row['derived_path']), row['derived_sha256'])
    restored = new
    for edit in reversed(row['edits']):
        before, after = bytes.fromhex(edit['before_hex']), bytes.fromhex(edit['after_hex'])
        need(restored.count(after) == edit['count'], 'unique complete original inverse anchor')
        restored = restored.replace(after, before, edit['count'])
    need(restored == old and row['whole_byte_inverse_exact'] is True, 'entire original source inverse')
    return new

def qualify(report, directory, inputs, source_proof):
    need(report['status'] == 'PASS_CURRENT_RESOURCE7' and report['cases'] == 7, 'original seven must pass first')
    results, unique_owners = [], {}
    total_snapshots = live_descriptors = total_owner_bytes = 0
    for suite in report['suites']:
        name, folder = suite['suite'], directory / suite['suite']
        proof = json.loads(inputs.bind(folder / 'adaptation/source-bindings.json'))
        need(proof['resource7_extended_source_proof'] == source_proof, 'complete source proof independently reproduced')
        state_module = None
        for row in proof['edits']:
            raw = inverse(row, folder / 'adaptation', inputs)
            if row['derived_path'] == 'owner_state.py':
                state_module = types.ModuleType('resource7_pure_original_state_' + name)
                state_module.__file__ = str(folder / 'adaptation/owner_state.py')
                sys.modules[state_module.__name__] = state_module
                exec(compile(raw, state_module.__file__, 'exec', dont_inherit=True, optimize=0), state_module.__dict__)
        need(state_module is not None, 'entire original raw State decoder retained')
        actual = json.loads(inputs.bind(folder / 'actual/report.json', suite['report_sha256']))
        for population in (proof['inputs'], actual['inputs']):
            for path, row in population.items():
                raw = inputs.bind(Path(path), row['sha256'])
                need(len(raw) == row['bytes'] and Path(path).stat().st_mode & 511 == row['mode'], 'entire unchanged original worker input')
        for case in actual['cases']:
            need(case['status'] == 'PASS' and case['RLIMIT_AS_bytes'] == 134217728, 'original case and original 128 MiB limit')
            case_root = folder / 'actual' / case['name']
            count, owner_bytes, descriptors, domains = 0, 0, 0, set()
            backward_matched = False
            r3_matched = False
            for observation in case['snapshots']:
                compressed = inputs.bind(confined(case_root, observation['snapshot_file']))
                snapshot_raw = gzip.decompress(compressed)
                need(sha(snapshot_raw) == observation['snapshot_sha256'], 'complete exact original snapshot')
                snapshot = json.loads(snapshot_raw)
                owner = observation['owner']
                owner_archive = inputs.bind(confined(case_root, owner['path']), owner['archive_sha256'])
                raw = lzma.decompress(owner_archive)
                need(len(raw) == owner['bytes'] and sha(raw) == owner['sha256'] == snapshot['full_sha256'], 'entire actual native owner bytes')
                need(snapshot['source_sha256'] == SOURCE and snapshot['native_sha256'] == IMAGE,
                     'same original native and source identities')
                state = state_module.State(raw)
                state.partition()
                need(snapshot['header']['next'] == state.next and snapshot['length'] == len(raw), 'entire actual descriptor denominator')
                need(set(snapshot['nodes']) == {str(node) for node in range(1, state.next)}, 'all original 84Q descriptors')
                facts = []
                for node in range(1, state.next):
                    words = state.node(node)
                    need(len(words) == 84 and snapshot['nodes'][str(node)] == list(words), 'all 84 words match native raw owner')
                    if words[38]:
                        need(words[0] <= 4 and words[72] in (0, 1, 2, 3) and words[25] in (0, 1, 2),
                             'original complete rank, dtype and public/private flag domain')
                        need(words[5] in (0, 3, 44), 'all actual live operations exclude new softmin and expanded marker cases')
                        facts.append(dict(node=node, op=words[5], dtype=words[72], epoch=words[21], numel=words[1]))
                        domains.add((words[0], words[72], words[25], words[5]))
                        descriptors += 1
                for kind in range(1, 9):
                    rows = [list(struct.unpack_from('<8Q', raw, state_module.BASE + 128 + ((kind - 1) * state.slots + slot) * 64))
                            for slot in range(state.slots)]
                    need(snapshot['tables'][str(kind)] == rows, 'all eight complete native tables')
                need(all(row[4] in (0, 1, 2, 3) for row in state.table(6).values()), 'original active Hold tags exclude rank-N geometry tag4')
                if name == 'backward':
                    setup = case['allocation_setup']
                    if (all(0 < setup[key] < state.next for key in ('leaf_node', 'output_node', 'scalar_node'))
                            and list(state.node(setup['leaf_node'])) == setup['raw_leaf_words']
                            and list(state.node(setup['output_node'])) == setup['raw_output_words']
                            and list(state.node(setup['scalar_node'])) == setup['raw_saved_scalar_words']):
                        x, y, scalar = setup['raw_leaf_words'], setup['raw_output_words'], setup['raw_saved_scalar_words']
                        need(x[5] == 0 and y[5] == 3 and x[72] == y[72] == 0 and scalar[72] == 3,
                             'actual allocation graph is the original scalar multiply')
                        need(y[6] == setup['leaf_node'] and y[7] == setup['scalar_node'] and y[9:11] == [1, 0],
                             'one original enabled leaf and disabled Saved scalar edge')
                        backward_matched = True
                if case['name'] == 'preserve_capacity_oom_recovery' and observation['label'] == 'bounded preserve-OOM setup':
                    bound = case['current_allocation_path_proof']
                    nodes = set(bound['actual_reachable_nodes'])
                    expected = [dict(row, reachable=row['node'] in nodes) for row in facts]
                    need(bound['actual_live_descriptors'] == expected, 'all original source-domain facts match actual native owner')
                    need(all(row['dtype'] == 0 and row['op'] in (0, 44) for row in facts), 'actual full R3 allocation domain')
                    for node in nodes:
                        words = state.node(node)
                        pairs = [[words[6], words[9]], [words[7], words[10]]] if words[5] else [[0, 0], [0, 0]]
                        need(snapshot['edges'][str(node)] == pairs, 'actual enabled graph edges are the unchanged complete original fields')
                        need(all(parent in nodes for parent, enabled in pairs if parent and enabled), 'all enabled parents remain within the original E-node budget')
                    setup = case['oom_setup']
                    need(setup['reachable_nodes'] == sorted(nodes) and len(nodes) <= 4,
                         'unchanged original bounded reachable population')
                    need(sorted(value for value in setup['candidate_preserve_capacities'].values() if value > 16) == [524300],
                         'one original large preserve target and unchanged small-capacity envelope')
                    r3_matched = True
                count += 1
                owner_bytes += len(raw)
                unique_owners.setdefault(owner['sha256'], dict(bytes=len(raw), sha256=owner['sha256']))
            need(count == len(case['snapshots']) == case['committed_84Q_snapshots'], 'every original committed snapshot independently read')
            if name == 'backward':
                need(backward_matched and case['target_allocation_qualified'] is True, 'original target allocation facts match a full native owner')
            if case['name'] == 'preserve_capacity_oom_recovery':
                need(r3_matched, 'actual R3 allocation source facts physically observed')
            results.append(dict(suite=name, case=case['name'], snapshots=count, raw_owner_bytes=owner_bytes,
                live_descriptor_reads=descriptors, actual_rank_dtype_flag_operation_tuples=[list(row) for row in sorted(domains)],
                original_RLIMIT_AS_bytes=case['RLIMIT_AS_bytes'], status='PASS_COMPLETE_ACTUAL_ORIGINAL_SOURCE_DOMAIN'))
            total_snapshots += count
            total_owner_bytes += owner_bytes
            live_descriptors += descriptors
    need(len(results) == 7, 'all original seven source domains')
    return dict(schema='heptatorch.original-resource7.actual-owner-source-domain.v1',
        status='PASS_ALL7_COMPLETE_ACTUAL_84Q_OWNERS_AND_CONDITIONAL_SOURCE_DOMAINS',
        cases=7, snapshots=total_snapshots, raw_owner_bytes=total_owner_bytes,
        live_descriptor_reads=live_descriptors, unique_owners=len(unique_owners),
        unique_owner_bytes=sum(row['bytes'] for row in unique_owners.values()), results=results,
        original_numeric_or_resource_assertions_modified=False, physical_replay=True,
        native_or_Torch_executed_during_reader=False, full_pytorch_rewrite_complete=False)
