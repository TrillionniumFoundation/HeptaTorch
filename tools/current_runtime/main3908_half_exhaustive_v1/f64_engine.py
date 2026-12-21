"""Execute the frozen AD597 literal graph and compare only actual Torch bytes."""
import struct

import common as binding

def words(value):
    return struct.pack('<%dQ' % len(value), *value)

def metadata(value):
    return {key: item for key, item in value.items() if key not in ('logical', 'storage')}

def execute(n, row, compare):
    spec = row['spec']
    generator, rng = n.begin()
    x = n.create(4, spec['shape'], words(spec['logical_words']), True)
    original, source_node = n.tensor(x)
    n.check('whole actual leaf metadata and literal logical/physical bytes', original, n.expected(row['input']))
    nodes, node_records, comparisons = [x], [source_node], []
    def observe(token, expected, phase, node_index, step=None):
        actual, node = n.tensor(token)
        expected = n.expected(expected)
        n.check('every actual Torch tensor metadata field: ' + phase, metadata(actual), metadata(expected))
        n.check('entire native dense independent storage: ' + phase, actual['storage'], actual['logical'])
        n.check('entire actual dense independent storage: ' + phase, expected['storage'], expected['logical'])
        result = compare.compare_bytes(actual['logical'], expected['logical'])
        comparisons.append(dict(phase=phase, node_index=node_index, step=step,
            operation=spec['operations'][node_index-1] if node_index else None, numerical=result))
        return actual, node
    for index, operation in enumerate(spec['operations'], 1):
        y = n.one(3, operation, nodes[-1])['value']
        n.one(93, y)
        n.check('actual retained nonleaf flag', n.one(94, y)['value'], 1)
        value, node = observe(y, row['forwards'][index-1], 'forward', index)
        n.check('fresh forward Tensor/Storage/Version',
            [y not in nodes, all(node[27] != prior[27] for prior in node_records),
             all(node[28] != prior[28] for prior in node_records)], [True, True, True])
        nodes.append(y); node_records.append(node)
    seeds = []
    for index, seed_words in enumerate(spec['gradient_seeds']):
        seed = n.create(4, spec['shape'], words(seed_words), False)
        n.check('whole independent seed observation', n.tensor(seed)[0], n.expected(row['steps'][index]['seed']))
        seeds.append(seed)
    previous = [None] * len(nodes)
    held, known, held_records, step_observations = [], set(), {}, []
    for index, (seed, retain) in enumerate(zip(seeds, spec['retain_graph'])):
        old_nonleaf = [(token, n.tensor(token)[0]) for node_index, token in held if node_index > 0]
        n.one(57, nodes[-1], seed, int(retain))
        step = row['steps'][index]
        current = []
        for node_index, node_handle in enumerate(nodes):
            token = n.one(91, node_handle)['value']
            n.check('actual native gradient binding exists', token != 0, True)
            actual, gradnode = observe(token, step['gradients'][node_index], 'gradient', node_index, index)
            same = token == previous[node_index] if previous[node_index] is not None else None
            n.check('actual previous gradient Tensor identity semantics', same,
                    step['same_previous_gradient_tensor'][node_index])
            if token not in known:
                n.check('new gradient owns fresh Storage/Version relative to graph',
                    [all(gradnode[27] != prior[27] for prior in node_records),
                     all(gradnode[28] != prior[28] for prior in node_records)], [True, True])
                if node_index > 0:
                    n.check('retained gradient accumulation creates distinct live Storage/Version',
                        [all(gradnode[27] != prior[27] for prior in held_records.values()),
                         all(gradnode[28] != prior[28] for prior in held_records.values())], [True, True])
                known.add(token); held.append((node_index, token)); held_records[token] = gradnode
            previous[node_index] = token
            current.append(dict(node_index=node_index, token=token, same_previous_gradient_tensor=same,
                metadata=metadata(actual), descriptor=list(gradnode)))
        preserved = []
        for token, before in old_nonleaf:
            after = n.tensor(token)[0]
            n.check('entire previously published nonleaf gradient unchanged after new accumulation', after, before)
            preserved.append(after == before)
        n.check('complete observed old nonleaf gradient preservation census', preserved,
                step['previous_nonleaf_gradients_unchanged'])
        n.check('complete source leaf unchanged after backward', n.tensor(x)[0], original)
        step_observations.append(current)
    status, records, _, _ = n.issue(n.wire.packet([(57, nodes[-1], seeds[-1], 0)]))
    n.check('freed Saved graph reports native refusal', status, 5)
    n.check('failed native backward has no partial responses', records, [])
    # Only the observed error class and held gradients are qualified here.
    # This does not claim PyTorch makes a failed backward transaction atomic.
    n.check('actual reference observed freed-graph RuntimeError', row['freed_backward_error']['type'], 'RuntimeError')
    for token in nodes:
        n.one(92, token, 0)
        n.check('explicit gradient clear removes the current binding', n.one(91, token)['value'], 0)
    n.check('all distinct actual held gradient objects', [i for i, _ in held],
            [item['node_index'] for item in row['held_after_clear']])
    held_after_clear = {}
    for (node_index, token), expected in zip(held, row['held_after_clear']):
        actual, _ = observe(token, expected['tensor'], 'held-after-clear', node_index)
        held_after_clear[token] = actual
    n.check('entire source preserved before graph release', n.tensor(x)[0], original)
    for token in reversed(nodes):
        n.one(41, token)
    n.check('whole actual held gradient order after graph drop', [i for i, _ in held],
            [item['node_index'] for item in row['held_after_drop']])
    for (node_index, token), expected in zip(held, row['held_after_drop']):
        actual, _ = observe(token, expected['tensor'], 'held-after-drop', node_index)
        n.check('complete held gradient survives dropping every graph Tensor', actual, held_after_clear[token])
    for _, token in held:
        n.one(41, token)
    for token in seeds:
        n.one(41, token)
    n.end(generator, rng)
    return dict(index=row['index'], operations=spec['operations'], shape=spec['shape'],
        accepted=all(item['numerical']['accepted'] for item in comparisons), comparisons=comparisons,
        steps=step_observations, backward_calls=3, retained_gradient_observations=3*len(spec['operations']),
        leaf_gradient_observations=3, forward_calls=len(spec['operations']), held_gradient_objects=len(held),
        freed_backward_status=status, failed_PyTorch_backward_atomicity_qualified=False,
        complete_lifecycle_and_generator=True, complete_old_nonleaf_gradients_preserved=True,
        host_expected_values_computed=False)

def summarize(results):
    phases = {}
    for saved in results:
        for item in saved.get('result', {}).get('comparisons', []):
            name, numerical = item['phase'], item['numerical']
            row = phases.setdefault(name, dict(observations=0, elements=0, mismatch_elements=0,
                ulp_histogram={}, bitwise_histogram={'equal': 0, 'different': 0}, reason_histogram={},
                NaN_sign_differences=0, NaN_payload_differences=0, NaN_quiet_bit_differences=0))
            row['observations'] += 1; row['elements'] += numerical['elements']
            row['mismatch_elements'] += len(numerical['mismatches'])
            for label in ('ulp_histogram', 'bitwise_histogram', 'reason_histogram'):
                for key, count in numerical[label].items():
                    row[label][key] = row[label].get(key, 0) + count
            for label in ('NaN_sign_differences', 'NaN_payload_differences', 'NaN_quiet_bit_differences'):
                row[label] += numerical[label]
    return phases
