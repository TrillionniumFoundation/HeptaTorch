#!/usr/bin/env python3
"""Use the existing tensor wire's owned Generator operations and full state."""
import base64,hashlib,struct
def raw_state(expected):
 raw=base64.b64decode(expected['base64'],validate=True)
 assert len(raw)==expected['bytes']==5056 and hashlib.sha256(raw).hexdigest()==expected['sha256'];return raw
def check(state,native,handle,expected,label):
 need=state['project'].need;raw=raw_state(expected);record=native.run([(63,handle)])[0]
 need(record['value']==5056 and record['payload']==raw,'entire 5056-byte Generator state: '+label)
 need(native.run([(62,handle)])[0]['value']==struct.unpack_from('<Q',raw)[0],'Generator initial seed: '+label)
 counts=state.setdefault('rng_checks',dict(states=0,bytes=0,initial_seeds=0));counts['states']+=1;counts['bytes']+=5056;counts['initial_seeds']+=1
 return dict(bytes=5056,sha256=hashlib.sha256(record['payload']).hexdigest(),base64=base64.b64encode(record['payload']).decode())
def restore(state,native,handle,expected,label):
 raw=raw_state(expected);payload=state['ctx']['wire'].Payload(raw,alignment=8)
 record=native.run([(64,handle,payload,5056)])[0]
 state['project'].need(record['value']==1 and record['payload']==b'','complete state import succeeded')
 return check(state,native,handle,expected,label)
def create(state,native,expected,label):
 raw=raw_state(expected);seed=struct.unpack_from('<Q',raw)[0];record=native.run([(60,seed)])[0]
 handle=record['value'];state['project'].need(handle>0 and record['payload']==b'','one real owned Generator')
 restore(state,native,handle,expected,label);return handle
def seed(state,native,handle,seed,expected,label):
 state['project'].need(type(seed)is int and 0<=seed<(1<<64),'exact unsigned Generator seed')
 record=native.run([(61,handle,seed)])[0]
 state['project'].need(record['value']==1 and record['payload']==b'','actual Generator manual_seed succeeded')
 return check(state,native,handle,expected,label)
def release(state,native,handle):
 before=native.owner();record=native.run([(66,handle)])[0]
 state['project'].need(record['value']==1 and record['payload']==b''and native.owner()!=before,'actual Generator release')
 after=native.owner();native.error([(63,handle)],1);state['project'].need(native.owner()==after,'stale Generator rejection preserves complete Owner')
