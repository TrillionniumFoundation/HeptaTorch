"""Reject physical corruption of the source-derived pre-backward graph without executing native code."""
import base64,hashlib,importlib.util,json,struct,zlib
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(root,name):
    sp=importlib.util.spec_from_file_location('ce_graph_controls_'+name,root/(name+'.py'))
    m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def verify(root):
    root=Path(root);fixture=json.loads((root/'pre-backward-owner-fixture-v4.json').read_bytes())
    need(fixture['recorded_before_any_backward'] is True and fixture['actual_successful_after_free_result_consumed'] is False,'pre-backward evidence only')
    compressed=base64.b64decode(fixture['gzip_base64'],validate=True);need(pin(compressed)==fixture['gzip'],'whole original physical Owner transport')
    dec=zlib.decompressobj(31);raw=dec.decompress(compressed)+dec.flush()
    need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(raw)==fixture['owner'],'complete physical Owner CRC EOF and whole SHA')
    plan=json.loads((root/'cases.json').read_bytes());spec=next(c for c in plan['cases'] if c['name']==fixture['original_case'])
    expected=plan['fixtures'][spec['fixture']];memory=module(root,'memory');checker=module(root,'protocol_contract')
    result=checker.predict(raw,fixture['public_root'],expected,memory)
    need(result['expected_partial']==[10,3,0,3] and result['expected_ordinary_status']==10 and result['predicted_before_any_backward'] is True and result['native_error_result_consumed'] is False,'complete original source-derived prediction unchanged')
    old=module(root,'basis-protocol-contract-v3')
    try:old.predict(raw,fixture['public_root'],expected,memory)
    except ValueError:old_rejected=True
    else:raise ValueError('original erroneous public-token assumption did not reproduce')
    M=memory.Memory(raw)
    def at(index,offset):return M.start+(M.q(4096+(index>>8)*8)&((1<<63)-1))+(index&255)*672+offset
    internal=result['graph'][1]['index'];multiply=result['graph'][3];saved_token=multiply['words'][36]
    saved_slot=(saved_token&0xffffff)-1
    saved_live=memory.BASE+128+((5-1)*M.slots+saved_slot)*64+8
    tests=[('internal_graph_dead',at(internal,304),0),('internal_incoming_lost',at(internal,208),0),
        ('internal_public_flag_forged',at(internal,200),1),('internal_owned_row_forged',at(internal,240),1),
        ('internal_incarnation_lost',at(internal,320),0),('internal_freed_before_backward',at(internal,328),1),
        ('root_edge_disabled',at(result['graph'][0]['index'],72),0),('saved_row_dead',saved_live,0),
        ('private_hold_forged',at(internal,312),1),('graph_queue_forged',at(internal,432),1),
        ('stale_token_generation_erased',at(internal,192),multiply['words'][24]&0xffffffff),
        ('descriptor_page_hold_missing',6144,0)]
    controls=[]
    for name,offset,value in tests:
        changed=bytearray(raw);need(struct.unpack_from('<Q',changed,offset)[0]!=value,'real physical source-defined mutation')
        struct.pack_into('<Q',changed,offset,value)
        try:checker.predict(bytes(changed),fixture['public_root'],expected,memory)
        except (ValueError,AssertionError):controls.append(dict(name=name,offset=offset,value=value,complete_physical_mutation_rejected=True))
        else:raise ValueError('corrupted complete graph Owner admitted: '+name)
    need(pin(raw)==fixture['owner'],'whole original physical pre-backward evidence unchanged')
    return dict(status='PASS_COMPLETE_PRE_BACKWARD_GRAPH_AND_TWELVE_PHYSICAL_CORRUPTIONS',
        owner=fixture['owner'],source=fixture['source'],old_public_assumption_rejected=old_rejected,
        expected_partial=result['expected_partial'],complete_prediction=result,negative_controls=controls,
        native_executed=False,Torch_executed=False,observed_after_free_values_consumed=False)
