#!/usr/bin/env python3
"""Freeze payload expectations using Python float semantics and raw byte slices.

This oracle never imports, parses, evaluates or reads HIA source.
"""
import hashlib,json,math,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
U64=(1<<64)-1
def bits(x): return struct.unpack('<Q',struct.pack('<d',x))[0]
DEFAULTS=[bits(.001),bits(.9),bits(.999),bits(1e-8),bits(.01),0,0,0]
OVERRIDES=[bits(math.nextafter(.001,math.inf)),bits(math.nextafter(1.,0.)),1,bits(1e-320),bits(math.pi),1,1,0]
def pack(words): return struct.pack('<'+'Q'*len(words),*words)
def make(defaults=None,overrides=None,mask=0,count=2,stored_count=None,doff=32,goff=96,floor=32,prior=0,padding=0):
    defaults=DEFAULTS if defaults is None else defaults
    overrides=[0]*8 if overrides is None else overrides
    assert doff>=32 and goff>=doff+64
    raw=bytearray(goff+80+8*count+padding)
    raw[:32]=pack([doff,goff,floor,prior]);raw[doff:doff+64]=pack(defaults)
    raw[goff:goff+80]=pack([count if stored_count is None else stored_count,mask]+overrides)
    for i in range(count):raw[goff+80+8*i:goff+88+8*i]=pack([i+1])
    return bytes(raw)
def valid_word(field,word):
    if field<5:
        value=struct.unpack('<d',pack([word]))[0]
        if field in (1,2):return 0.0<=value<1.0
        return 0.0<=value
    if field in (5,6):return word in (0,1)
    return field==7 and word==0
def oracle(raw):
    def error(code):return pack([code])+bytes(88)
    if len(raw)<32:return error(100)
    doff,goff,floor,prior=struct.unpack_from('<4Q',raw)
    if prior:return error(prior)
    def in_bounds(offset,size):
        return offset>=floor and offset<=len(raw) and size<=len(raw)-offset and offset%8==0
    if not in_bounds(doff,64):return error(100)
    defaults=struct.unpack_from('<8Q',raw,doff)
    if any(not valid_word(i,w) for i,w in enumerate(defaults)):return error(7)
    if not in_bounds(goff,80):return error(100)
    count,mask=struct.unpack_from('<2Q',raw,goff)
    if count>4096 or mask>127:return error(7)
    if not in_bounds(goff,80+8*count):return error(100)
    overrides=struct.unpack_from('<8Q',raw,goff+16)
    for i,w in enumerate(overrides):
        if mask&(1<<i):
            if not valid_word(i,w):return error(7)
        elif w!=0:return error(7)
    selected=[overrides[i] if mask&(1<<i) else defaults[i] for i in range(8)]
    return pack([0,goff+80+8*count,count,mask]+selected)
def main():
    cases=[]
    def add(name,raw):
        expected=oracle(raw)
        assert len(expected)==96
        cases.append(dict(name=name,request_hex=raw.hex(),expected_hex=expected.hex(),
          expected_error=struct.unpack_from('<Q',expected)[0]))
    for mask in range(128):
        vals=[w if mask&(1<<i) else 0 for i,w in enumerate(OVERRIDES)]
        add('all-seven-option-masks-%03d'%mask,make(overrides=vals,mask=mask,count=mask%4))
    samples=[0,1,(1<<52)-1,1<<52,bits(1e-300),bits(.5),bits(.9),bits(.999),bits(math.nextafter(1.,0.)),
      bits(1.),bits(math.nextafter(1.,math.inf)),bits(math.pi),bits(sys.float_info.max),bits(math.inf),
      1<<63,(1<<63)|1,bits(-.5),bits(-1.),bits(-math.inf),0x7ff8000000000001,0x7ff0000000000001,0xfff8000000000001]
    for field in range(5):
        for word in samples:
            defaults=list(DEFAULTS);defaults[field]=word
            add('default-%d-%016x'%(field,word),make(defaults=defaults))
            overrides=[0]*8;overrides[field]=word
            add('override-%d-%016x'%(field,word),make(overrides=overrides,mask=1<<field))
    for field in (5,6,7):
        for word in (0,1,2,U64):
            defaults=list(DEFAULTS);defaults[field]=word
            add('default-flag-%d-%016x'%(field,word),make(defaults=defaults))
            vals=[0]*8;vals[field]=word
            add('override-flag-%d-%016x'%(field,word),make(overrides=vals,mask=1<<field))
    for field in range(8):
        for word in (1,1<<63):
            vals=[0]*8;vals[field]=word
            add('unused-slot-%d-%016x'%(field,word),make(overrides=vals))
    for count in (0,1,2,4095,4096):add('parameter-count-%d'%count,make(count=count))
    for count in (4097,U64,1<<61):add('rejected-count-%d'%count,make(stored_count=count))
    for mask in (128,255,1<<63,U64):add('rejected-mask-%d'%mask,make(mask=mask))
    for prior in (1,7,9,100,U64):add('first-error-%d'%prior,make(prior=prior))
    base=make()
    for size in (0,1,7,8,15,16,23,24,31,32,63,95,96,103,175,176,183,191):add('truncated-%d'%size,base[:size])
    for field in range(3):
        for word in (0,1,7,8,24,31,33,95,97,len(base),len(base)+1,U64-7,U64):
            raw=bytearray(base);raw[field*8:field*8+8]=pack([word])
            add('header-%d-%d'%(field,word),bytes(raw))
    add('separated-payload-aligned',make(doff=64,goff=200,floor=32,padding=17))
    add('extra-padding',make(padding=37))
    add('negative-zero-inherited',make(defaults=[1<<63]*5+[1,1,0]))
    add('negative-zero-overridden',make(overrides=[1<<63]*5+[1,1,0],mask=127))
    add('all-overrides-largest-beta',make(overrides=OVERRIDES,mask=127))
    assert len({c['name'] for c in cases})==len(cases)
    report=dict(schema='heptatorch.adam-scalar64-payload-oracle.v1',oracle='CPython binary64 comparisons and struct byte copies',
      reads_hia_source=False,torch_imported=False,acceptance_is_component_only=True,cases=cases)
    raw=(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    (HERE/'workload.json').write_bytes(raw)
    print(json.dumps(dict(cases=len(cases),accepted=sum(c['expected_error']==0 for c in cases),
      rejected=sum(c['expected_error']!=0 for c in cases),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())))
if __name__=='__main__':main()
