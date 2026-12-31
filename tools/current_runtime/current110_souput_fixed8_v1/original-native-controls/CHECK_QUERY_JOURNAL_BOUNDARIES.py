"""Compare explicit query/error boundaries using one already replayed child.

Writes are restricted to that child's current, fully observed Owner extent.
Every input state is reconstructed from a complete original archived snapshot.
This is diagnostic fault injection, not a new reference or qualification.
"""
import hashlib
import json
import struct
import zlib

MASK=(1<<64)-1

def need(v,m):
    if not v:raise AssertionError(m)

def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}

def run(native,source,OWNER,NativeError,baseline,seen_bodies,events,out):
    memory=OWNER.Memory(baseline);live=OWNER.live_rows(memory,1)
    need(not OWNER.live_rows(memory,5),'fixed baseline Saved population recorded empty')
    selected={}
    for q,a in ((7,2),(7,3),(6,0)):
        found=next(((h,b) for (h,cq,ca),b in reversed(list(seen_bodies.items())) if h in live and (cq,ca)==(q,a)),None)
        need(found is not None,'original live query present '+str((q,a)));selected[(q,a)]=found
    def request(base,updates):
        b=bytearray(base)
        for offset,value in updates:struct.pack_into('<Q',b,offset,value&MASK)
        return bytes(b)
    h2,q2=selected[(7,2)];h3,q3=selected[(7,3)];_,q6=selected[(6,0)]
    sentinel=0x3b9e517f2264a089
    rows=[]
    def add(name,body,changes=()):rows.append((name,body,list(changes)))
    add('unchanged-action2',q2);add('unchanged-action3',q3)
    add('zero-handle-action2',request(q2,[(40,0)]));add('zero-handle-action3',request(q3,[(40,0)]))
    add('stale-generation-action2',request(q2,[(40,(h2+(1<<32))&MASK)]))
    add('stale-generation-action3',request(q3,[(40,(h3+(1<<32))&MASK)]))
    add('unused-first-word',request(q2,[(64,1)]));add('unused-last-word',request(q3,[(88,1)]))
    add('unsupported-action',request(q2,[(56,MASK)]))
    add('wrong-magic',b'X'+q2[1:])
    add('zero-record-count-wrong-length',request(q2,[(8,0)]))
    add('two-valid-query-records',request(q2,[(8,2)])+q3[32:96])
    add('already-error-header',q2,[(0,7)])
    add('nonzero-saved-failure-success',q2,[(4016,sentinel)])
    add('nonzero-saved-failure-stale-query',request(q2,[(40,(h2+(1<<32))&MASK)]),[(4016,sentinel)])
    add('nonzero-owner-scratch80',q2,[(80,sentinel)])
    add('nonzero-owner-temporary8192',q2,[(8192,sentinel)])
    add('invalid-active-result-buffer',q2,[(96,8192)])
    add('invalid-active-result-count',q2,[(104,1)])
    add('invalid-family',q2,[(4088,257)])
    add('original-query6-fallback',q6)
    root_handle=next(h for h in live if h not in (h2,h3))
    add('nonholder-query2',request(q2,[(40,root_handle)]),[(4016,sentinel)])
    view=None
    for i in range(1,memory.q(8)):
        page=memory.q(4096+(i>>8)*8)
        at=memory.start+(page&((1<<63)-1))+(i&255)*672
        node=struct.unpack_from('<84Q',baseline,at)
        if node[38] and node[83]:view=(i,at,node);break
    need(view is not None,'original complete view descriptor boundary is present')
    i,at,node=view
    add('view-requires-needs-synchronization',q2,[(at+32,1-(node[4]!=0))])
    add('view-requires-error-rollback',request(q2,[(40,root_handle)]),[(at+32,1-(node[4]!=0)),(4016,sentinel)])
    def replace_owner(data):
        info=source.owner()
        need(info['length']==len(data)==len(baseline) and info['live']==1 and info['pointer']>0,'fixed owned mutation extent')
        need(native._process.poll() is None,'own native process alive')
        path=f'/proc/{native.pid}/mem'
        with open(path,'r+b',buffering=0) as f:
            f.seek(info['pointer']);need(f.write(data)==len(data),'complete controlled Owner write')
        after=source.owner();need(after['bytes']==data and after['pointer']==info['pointer'],'complete mutation readback')
    packed=zlib.compress(baseline,9);d=zlib.decompressobj();need(d.decompress(packed)+d.flush()==baseline and d.eof and not d.unused_data,'whole original base snapshot')
    (out/'boundary-baseline.owner.zlib').write_bytes(packed)
    results=[]
    try:
        for name,body,changes in rows:
            before=bytearray(baseline)
            for offset,value in changes:
                need(0<=offset<=len(before)-8,'bounded fixed injected word');struct.pack_into('<Q',before,offset,value&MASK)
            before=bytes(before);replace_owner(before)
            first=len(events)
            try:native.exchange(body)
            except NativeError:pass
            need(len(events)==first+1,'one complete actual boundary exchange')
            event=events[-1];after=source.owner()
            need(after['length']==len(before) and after['live']==1,'Owner remains singular and same extent')
            if event['status']!=0:need(after['bytes']==before,'actual refusal preserves every original Owner byte')
            delta=[{'offset':j,'before':b,'after':a} for j,(b,a) in enumerate(zip(before,after['bytes'])) if b!=a]
            rebuilt=bytearray(before)
            for change in delta:rebuilt[change['offset']]=change['after']
            need(bytes(rebuilt)==after['bytes'],'complete lossless after reconstruction')
            results.append({'name':name,'request_hex':body.hex(),'changes':[[o,v] for o,v in changes],
                            'before':pin(before),'after':pin(after['bytes']),'complete_byte_delta':delta,
                            'event':event,'error_preserves_whole_owner':event['status']!=0 and after['bytes']==before})
    finally:replace_owner(baseline)
    summary={'schema':'heptatorch.original3043.query-journal.native-boundaries.v1',
             'status':'COMPLETE_NATIVE_BOUNDARY_RECORDS','baseline':pin(baseline),'packed_baseline':pin(packed),
             'boundary_count':len(results),'view_node':i,'view_descriptor_at':at,'cases':results,
             'every_original_byte_restored_before_close':source.owner()['bytes']==baseline,
             'saved_handle_failure_fixture':'the fixed replay baseline has no live Saved entries; the 4016 saved-handle failure path is covered separately by the complete source/cut proof',
             'original3043_qualification':None}
    raw=(json.dumps(summary,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();(out/'BOUNDARY_REPORT.json').write_bytes(raw)
    return summary
