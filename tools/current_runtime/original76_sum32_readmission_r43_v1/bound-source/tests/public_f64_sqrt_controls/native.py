"""Keep the exact unary request; verify its explicit successful result and release."""
import struct
from half_logical.native import BASE, Memory
from public_f64_sqrt_controls.cases import CASES, PER_SUCCESSOR_CENSUS

NO_EDGES = (32,40,48,56,72,80,88,176,184,248,280,288,296,312,360,384,392,400,408,
            584,592,600,608,616,624,640,648,656,664)

def counters(session):
    if session.replay:
        return (session.at, session.owner_at, session.maps_at)
    return (session.s.frames, len(session.owners), len(session.maps_reads))

def inventory(memory):
    result = {}
    for kind in range(1, 9):
        for slot in range(memory.slots):
            at = BASE + 128 + ((kind - 1) * memory.slots + slot) * 64
            row = struct.unpack_from('<8Q', memory.raw, at)
            if row[1] != 1:
                continue
            token = (row[0] << 32) | (kind << 24) | (slot + 1)
            item = dict(row=row)
            if kind == 1:
                node = memory.node(token)
                storage = memory.row(2, node[27])
                start = memory.start + storage[2]
                item.update(node=node, physical_storage=memory.raw[start:start + storage[3]])
            result[(kind, token)] = item
    return result

def successful_control(n, original_row, operation, source, suite):
    begin = counters(n.s)
    companion = n.reference['f64_sqrt_successors']
    selected = [row for row in companion['report']['rows']
        if row['spec']['source_case_index'] == original_row['index'] and row['spec']['operation'] == operation
        and row['spec']['source_suite'] == suite]
    n.check('one predeclared original unary control successor', len(selected), 1)
    row = selected[0]
    n.check('literal original F64 input preserved', row['spec']['input'], original_row['spec']['input'])
    expected = lambda value: {key: companion['blob'](item) if key in ('logical', 'storage') else item
        for key, item in value.items()}
    n.check('companion input equals original full405 or full776 input', expected(row['input']), n.expected(original_row['input']))
    status, records, before, after = n.issue(n.wire.packet([(3, operation, source)]))
    n.check('registered public F64 sqrt succeeds on unchanged original request', status, 0)
    n.check('exact single unary record', [item['opcode'] for item in records], [3])
    bm, am = Memory(before['bytes']), Memory(after['bytes'])
    old = inventory(bm)
    result = records[0]['value']
    actual, node = n.tensor(result)
    n.check('complete result equals independently observed Torch', actual, expected(row['result']))
    source_actual, source_node = n.tensor(source)
    n.check('complete original source survives successful control', source_actual, expected(row['input']))
    n.check('all84 original descriptor words remain unchanged', am.node(source), bm.node(source))
    n.check('fresh Tensor Storage Version identities',
        [result != source, node[27] != source_node[27], node[28] != source_node[28]], [True] * 3)
    n.check('no AD Saved input or view retention edges', [node[o // 8] for o in NO_EDGES], [0] * len(NO_EDGES))
    new = inventory(am)
    added = {(1, result), (2, node[27]), (3, node[28])}
    n.check('exact three fresh owner objects in all eight tables', set(new) - set(old), added)
    n.check('all preexisting owners remain live', set(old) - set(new), set())
    n.check('all preexisting complete owner rows Tensor descriptors and payloads unchanged',
        {key: new[key] for key in old}, old)
    n.check('native complete owner audit with successful result', n.one(53)['value'], 1)
    n.one(41, result)
    released = inventory(Memory(n.s.owner()['bytes']))
    n.check('explicit release restores every preexisting owner and no new live object', released, old)
    n.check('native complete owner audit after result release', n.one(53)['value'], 1)
    delta = tuple(after - before for after, before in zip(counters(n.s), begin))
    n.check('predeclared complete successful-control physical census', delta,
        tuple(PER_SUCCESSOR_CENSUS[key] for key in ('frames', 'owner_reads', 'mapping_reads')))
    return dict(name=row['spec']['name'], source_suite=suite, source_case_index=original_row['index'], operation=operation,
        original_request_preserved=True, explicit_successor=True, reference_index=row['index'],
        reference_sha256=companion['report_sha256'], frames=delta[0], owner_reads=delta[1], mapping_reads=delta[2],
        complete_old_owner_inventory_preserved=True, result_released=True, old_refusal_credited=False)
