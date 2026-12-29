"""Keep complete original Owner readback assertions for opcode202 AD reads."""
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import types

HERE=Path(__file__).resolve().parent
BASIS=HERE/'observer-basis'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def load(p,name):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def verify():
    raw=(HERE/'observer-basis-pins.json').read_bytes();pins=json.loads(raw)
    if {p.relative_to(BASIS).as_posix() for p in BASIS.rglob('*') if p.is_file()} != set(pins):
        raise ValueError('whole unchanged observer package census')
    for n,p in pins.items():
        if pin((BASIS/n).read_bytes())!=p:raise ValueError('whole observer dependency '+n)
    return pins
PINS=verify()
ORIGINAL=(BASIS/'probe.py').read_text()
edits=[('        if prior[0]<=4 and prior[4]:\n            return super().tensor(token)\n',''),
       ('q=self.one((147,1,2,token))["payload"]','q=self.one((202,1,2,token))["payload"]'),
       ('data=self.one((147,1,3,token))','data=self.one((202,1,3,token))')]
current=ORIGINAL;spans=[]
for before,after in edits:
    if current.count(before)!=1:raise ValueError('unique complete observer callsite')
    at=current.index(before);spans.append(dict(offset=at,before=before,after=after))
    current=current[:at]+after+current[at+len(before):]
restored=current
for e in reversed(spans):
    at=e['offset']
    if restored[at:at+len(e['after'])]!=e['after']:raise ValueError('whole observer inverse')
    restored=restored[:at]+e['before']+restored[at+len(e['after']):]
if restored!=ORIGINAL:raise ValueError('complete original observer source inverse')
INVERSE={'original':pin(ORIGINAL.encode()),'derived':pin(current.encode()),'edits':spans,'whole_original_inverse':True}
P=types.ModuleType('whole_original_owner_with_bounded_202_query');P.__file__=str(BASIS/'probe.py')
exec(compile(current,str(BASIS/'probe.py')+':opcode202-query','exec'),P.__dict__)
wire,memory,life=(P.G.module(n) for n in ('protocol','memory','lifetime'))

class Observer(P.Observer):
    def create(self,spec):
        raw=P.raw_values(spec);shape=spec['shape']
        words=[spec['dtype'],len(shape),spec.get('offset',0),len(spec['values']),*shape,
               *spec.get('strides',P.strides(shape))]
        geo=struct.pack('<'+'Q'*len(words),*words)
        token=self.one((147,1,1,wire.Payload(geo),len(geo),wire.Payload(raw),len(raw),0))['value']
        if spec['requires']:
            P.need(self.one((202,1,1,token))['value']==token,'same actual public leaf after requires-grad enable')
        return token,[token]
    def release(self,token):self.one((202,1,4,token))
