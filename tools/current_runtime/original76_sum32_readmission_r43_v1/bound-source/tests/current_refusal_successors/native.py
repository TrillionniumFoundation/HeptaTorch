"""Keep the exact unary request; verify its explicit successful result and release."""
import struct
from half_logical.native import BASE, Memory
from current_refusal_successors.cases import CASES, PER_SUCCESSOR_CENSUS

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

def successful_unary(n, original_row, operation, source, suite):
    begin = counters(n.s)
    companion = n.reference['current_refusal_successors']
    selected = [row for row in companion['report']['rows']
        if row['spec']['kind']=='unary' and row['spec']['source_case_index'] == original_row['index'] and row['spec']['operation'] == operation
        and row['spec']['source_suite'] == suite]
    n.check('one predeclared original unary control successor', len(selected), 1)
    row = selected[0]
    n.check('literal original F64 input preserved', row['spec']['input'], original_row['spec']['input'])
    expected = lambda value: {key: companion['blob'](item) if key in ('logical', 'storage') else item
        for key, item in value.items()}
    n.check('companion input equals original literal full-suite input', expected(row['input']), n.expected(original_row['input']))
    status, records, before, after = n.issue(n.wire.packet([(3, operation, source)]))
    n.check('registered public F64 unary succeeds on unchanged original request', status, 0)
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
        tuple(PER_SUCCESSOR_CENSUS['unary'][key] for key in ('frames', 'owner_reads', 'mapping_reads')))
    return dict(kind='unary',name=row['spec']['name'], source_suite=suite, source_case_index=original_row['index'], operation=operation,
        original_request_preserved=True, explicit_successor=True, reference_index=row['index'],
        reference_sha256=companion['report_sha256'], elements=actual['numel'], frames=delta[0], owner_reads=delta[1], mapping_reads=delta[2],
        complete_old_owner_inventory_preserved=True, result_released=True, old_refusal_credited=False)

def successful_factory(n, original_row, source, request, suite):
    begin=counters(n.s)
    companion=n.reference["current_refusal_successors"]
    selected=[row for row in companion["report"]["rows"]if row["spec"]["kind"]=="factory"
        and row["spec"]["source_suite"]==suite and row["spec"]["source_case_index"]==original_row["index"]]
    n.check("one literal original requires-factory successor",len(selected),1)
    row=selected[0];spec=row["spec"];original_spec=original_row["spec"]["input"]
    n.check("complete original factory literal is unchanged",spec["input"],original_spec)
    expected=lambda value:{key:companion["blob"](item)if key in("logical","storage")else item for key,item in value.items()}
    n.check("complete actual Torch source agrees with original suite reference",expected(row["input"]),n.expected(original_row["input"]))
    width={4:8,5:2,6:2}[spec["native_dtype"]]
    literal=b"".join(word.to_bytes(width,"little")for word in spec["input"]["words"])
    exact=b"HTORCH03"+struct.pack("<3Q",1,160+len(literal),0)
    exact+=struct.pack("<8Q",97,spec["native_dtype"],96,0,0,0,0,0)
    exact+=struct.pack("<8Q",1,1,2,0,0,0,160,len(literal))+literal
    n.check("entire original factory packet and requires flag unchanged",request,exact)
    status,records,before,after=n.issue(request)
    n.check("current literal requires factory accepted",status,0)
    n.check("one exact public factory response",[r["opcode"]for r in records],[97])
    bm,am=Memory(before["bytes"]),Memory(after["bytes"]);old=inventory(bm)
    result=records[0]["value"];actual,node=n.tensor(result)
    n.check("complete literal factory agrees with independent actual Torch",actual,expected(row["result"]))
    source_actual,source_node=n.tensor(source)
    n.check("complete original input survives independent factory",source_actual,expected(row["input"]))
    n.check("all84 original source words unchanged",am.node(source),bm.node(source))
    n.check("fresh independent Tensor Storage Version identities",
        [result!=source,node[27]!=source_node[27],node[28]!=source_node[28]],[True]*3)
    n.check("exact public requires-grad leaf metadata",
        [node[4],actual["requires_grad"],actual["is_leaf"],actual["history_present"],actual["is_view"]],
        [1,True,True,False,False])
    absent=[offset for offset in NO_EDGES if offset!=32]
    n.check("no history Saved gradient or retained-view edges",[node[offset//8]for offset in absent],[0]*len(absent))
    new=inventory(am);added={(1,result),(2,node[27]),(3,node[28])}
    n.check("exact three fresh objects in all8 owner tables",set(new)-set(old),added)
    n.check("all old owners remain live",set(old)-set(new),set())
    n.check("all old complete rows descriptors and payloads unchanged",{key:new[key]for key in old},old)
    n.check("native complete owner audit with factory root",n.one(53)["value"],1)
    n.check("fresh requires leaf has public gradient None",n.one(91,result)["value"],0)
    n.one(41,result)
    released=inventory(Memory(n.s.owner()["bytes"]))
    n.check("release restores every old owner with no new live object",released,old)
    n.check("native complete owner audit after root release",n.one(53)["value"],1)
    delta=tuple(after-before for after,before in zip(counters(n.s),begin))
    n.check("complete explicit factory physical census",delta,
        tuple(PER_SUCCESSOR_CENSUS["factory"][key]for key in("frames","owner_reads","mapping_reads")))
    return dict(kind="factory",name=spec["name"],source_suite=suite,source_case_index=original_row["index"],
        operation=None,original_request_preserved=True,explicit_successor=True,reference_index=row["index"],
        reference_sha256=companion["report_sha256"],elements=actual["numel"],
        frames=delta[0],owner_reads=delta[1],mapping_reads=delta[2],complete_old_owner_inventory_preserved=True,
        result_released=True,old_refusal_credited=False)

def qualify_successors(companion,successes,suite):
    expected=[(row["kind"],row["source_case_index"],row["operation"])for row in CASES if row["source_suite"]==suite]
    actual=[(row["kind"],row["source_case_index"],row["operation"])for row in successes]
    if actual!=expected:raise ValueError("every explicitly declared original unary/factory position exactly once")
    for row in successes:
        if not (row["source_suite"]==suite and row["reference_sha256"]==companion["report_sha256"]
                and row["original_request_preserved"] is True and row["explicit_successor"] is True
                and row["result_released"] is True and row["complete_old_owner_inventory_preserved"] is True
                and row["old_refusal_credited"] is False and row["elements"]==2
                and (row["frames"],row["owner_reads"],row["mapping_reads"])==
                    tuple(PER_SUCCESSOR_CENSUS[row["kind"]][key]for key in("frames","owner_reads","mapping_reads"))):
            raise ValueError("complete explicit new-success ownership/reference/lifetime obligation")
    return dict(source_suite=suite,explicit_successors=len(successes),
        unary_successors=sum(row["kind"]=="unary"for row in successes),
        factory_successors=sum(row["kind"]=="factory"for row in successes),
        reference_sha256=companion["report_sha256"],positions=[list(item)for item in actual],
        original_requests_preserved=True,complete_owner_lifetime_replayed=True,
        old_refusals_credited=False,physical_replay=True)
