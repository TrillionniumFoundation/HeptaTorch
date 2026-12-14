#!/usr/bin/env python3
"""The independent fixed48 overlap-VJP inputs, decoded without float conversion."""
from pathlib import Path
import hashlib, json, math

SHA256='bc40ec075c52d5a7ee4cbdefa22bca1a6caf5d14439f4f9069e383ae9a79857a'
BYTES=63722
KINDS=('equal_repeat_per_write_ties','unequal_repeat_axis_permutation',
 'conservative_no_duplicate_negzero','conservative_no_duplicate_permutation',
 'nonoverlap_copy_raw_specials','seed_self_overlap','seed_zero_stride',
 'subnormal_cancellation','overlap_nonfinite','late_overflow',
 'view_zero_stride_presum_excluded','rank64_singleton_padded_repeat')
WIDTH={0:4,4:8,5:2,6:2}
I64MAX=2**63-1

def need(value,message):
    if not value:raise ValueError(message)

def encode(value):
    return (json.dumps(value,sort_keys=True,separators=(',',':'),
                       ensure_ascii=True,allow_nan=False)+'\n').encode()

def geometry(value,physical=True):
    keys={'shape','strides','storage_offset_elements'}
    if physical:keys|={'dtype','storage_elements','physical_hex'}
    need(type(value) is dict and set(value)==keys,'complete geometry keys')
    shape=value['shape'];strides=value['strides'];offset=value['storage_offset_elements']
    need(type(shape) is list and type(strides) is list and
         5<=len(shape)<=64 and len(shape)==len(strides),'rank5..64 complete geometry')
    need(all(type(x) is int and 1<=x<=262144 for x in shape) and
         all(type(x) is int and 0<=x<=I64MAX for x in strides) and
         type(offset) is int and 0<=offset<=I64MAX,'exact nonnegative geometry integers')
    need(math.prod(shape)<=262144,'bounded fixed logical count')
    extent=sum((n-1)*s for n,s in zip(shape,strides))
    need(extent<=I64MAX-offset,'fixed geometry arithmetic without overflow')
    if physical:
        dtype=value['dtype'];amount=value['storage_elements']
        need(type(dtype) is int and dtype in WIDTH and type(amount) is int and
             offset+extent<amount<=262150,'complete bounded physical storage')
        raw=bytes.fromhex(value['physical_hex'])
        need(raw.hex()==value['physical_hex'] and len(raw)==amount*WIDTH[dtype],
             'complete original storage bytes')
    return extent

def validate(rows):
    need(type(rows) is list and len(rows)==48,'exact fixed48 input count')
    fields={'index','operation','kind','base','view','seed','seed_alias',
        'implementation_domain','implementation_rejection_reason',
        'planned_native_status','reference_expected_status','reference_operation',
        'export_operation','forward_reference_credit','release_order',
        'late_valid_then_malformed_control'}
    for index,row in enumerate(rows):
        need(type(row) is dict and set(row)==fields and type(row['index']) is int and
             row['index']==index,'complete original indexed recipe')
        kind=KINDS[index%12];dtype=(0,4,5,6)[index//12]
        need(row['kind']==kind and row['base']['dtype']==row['seed']['dtype']==dtype,
             'four complete dtype blocks with original kind order')
        geometry(row['base']);geometry(row['seed']);extent=geometry(row['view'],False)
        need(row['seed']['shape']==row['view']['shape'] and row['seed_alias'] is False,
             'independent seed of exactly the view shape')
        base=row['base'];view=row['view']
        strides=[];step=1
        for n in reversed(base['shape']):
            strides.append(step);step*=n
        need(base['strides']==list(reversed(strides)),'contiguous base only')
        delta=view['storage_offset_elements']-base['storage_offset_elements']
        need(delta>=0 and delta+extent<math.prod(base['shape']),
             'view extent lies within base logical addresses')
        refusal=kind in ('overlap_nonfinite','late_overflow','view_zero_stride_presum_excluded')
        need(type(row['planned_native_status']) is int and row['planned_native_status']==(2 if refusal else 0)
             and row['implementation_domain']==('unsupported' if refusal else 'supported')
             and (type(row['implementation_rejection_reason']) is str if refusal else
                  row['implementation_rejection_reason'] is None),
             'native domain labels stay separate from observed Torch status')
        need(row['reference_expected_status'] is None and row['forward_reference_credit'] is False
             and row['operation']=='overlap_view_seeded_vjp','no fabricated reference result')
        need(row['reference_operation']=='torch.autograd.grad(view, base, seed, retain_graph=True, create_graph=False)[0]'
             and row['export_operation']=='raw_grad.detach().clone(memory_format=torch.contiguous_format)',
             'independent backward and explicit gradient export')
        need(row['release_order']==('view_then_base' if index%2==0 else 'base_then_view')
             and row['late_valid_then_malformed_control'] is (not refusal),
             'fixed release order and late rollback controls')
    need(sum(row['planned_native_status']==0 for row in rows)==36,'36 planned numerical entries')
    need(sum(row['planned_native_status']==2 for row in rows)==12,'12 planned implementation refusals')
    return rows

def rows():
    raw=Path(__file__).with_name('recipes48.jsonl').read_bytes()
    need(len(raw)==BYTES and hashlib.sha256(raw).hexdigest()==SHA256,'complete frozen fixed48 bytes')
    records=[json.loads(line) for line in raw.splitlines()]
    need(b''.join(encode(row) for row in records)==raw,'lossless canonical inputs, including signed-max singleton strides')
    return validate(records)
