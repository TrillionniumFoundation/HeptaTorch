"""Finite saved-packet fixtures for the pure reader; no backend is started."""
import copy
import importlib.util
import json
from pathlib import Path
import struct

def run(source):
    spec=importlib.util.spec_from_file_location('adam_default_saved_reader_source_fixture',Path(source)/'compare.py')
    C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
    plan=json.loads((Path(source)/'cases.json').read_bytes());censuses=[C.plan_census(case) for case in plan['cases']]
    checks=[]
    def passed(name):checks.append(dict(name=name,status='PASS'))
    def reject(name,call):
        try:call()
        except ValueError:passed(name);return
        raise AssertionError('saved fixture unexpectedly accepted '+name)
    def ordinary(command,value=1,payload=b''):
        words=C.command_words(command);body=b'HTORCH03'+C.wire_words([1,96,0])+C.wire_words(words)
        return dict(commands=[words],responses=[(value,payload)],body=body)
    def literal(description,token=17):
        item=C.literal_description(description);raw=bytes.fromhex(item['raw_hex']);shape=item['shape']
        words=C.command_words((97,item['dtype'],96));cfg=[len(shape),item['requires'],*shape,*([0]*(4-len(shape))),160,len(raw)]
        body=b'HTORCH03'+C.wire_words([1,160+len(raw),0])+C.wire_words(words)+C.wire_words(cfg)+raw
        return item,dict(commands=[words],responses=[(token,b'')],body=body)
    for dtype,shape,values in ((0,[2],[1.0,-0.0]),(4,[],[-2.25]),(0,[0],[])):
        item,frame=literal(dict(dtype=dtype,shape=shape,values=values,requires=False))
        assert C.literal_factory_frame(frame,item)==17;passed('literal '+str(dtype)+' '+str(shape))
    item,frame=literal(dict(dtype=4,shape=[2],values=[0.5,-0.0],requires=True))
    for index in range(8):
        changed=copy.deepcopy(frame);raw=bytearray(changed['body']);at=96+8*index;raw[at]^=1;changed['body']=bytes(raw)
        reject('literal config word '+str(index),lambda changed=changed:C.literal_factory_frame(changed,item))
    changed=copy.deepcopy(frame);raw=bytearray(changed['body']);raw[-1]^=1;changed['body']=bytes(raw)
    reject('literal raw signed-zero bytes',lambda:C.literal_factory_frame(changed,item))
    options=plan['cases'][0]['defaults'];groups=[dict(params=[0],overrides={}),dict(params=[1],overrides=dict(lr=0.0625,maximize=True))]
    params=[17,23];payload=[2]
    for group in groups:payload.extend(C.group_payload(group,params))
    words=C.command_words((71,1,96,160));body=b'HTORCH03'+C.wire_words([1,160+8*len(payload),0])+C.wire_words(words)+C.wire_words(C.scalar_option_words(options))+C.wire_words(payload)
    creation=dict(commands=[words],responses=[(71,C.wire_words([2,2,2,0]))],body=body)
    assert C.optimizer_create_frame(creation,options,groups,params,1)==71;passed('complete two-group Adam creation')
    for at in (96,136,152,168,176,len(body)-8):
        changed=copy.deepcopy(creation);raw=bytearray(changed['body']);raw[at]^=1;changed['body']=bytes(raw)
        reject('creation complete payload byte '+str(at),lambda changed=changed:C.optimizer_create_frame(changed,options,groups,params,1))
    record=(2,C.wire_words([0,2,*C.scalar_option_words(options),5,17,6,23]))
    assert C.group_inventory_response(record,0,options,params)[0]==0;passed('complete group options and both members')
    for index in (1,2,9,10,11,13):
        words=list(struct.unpack('<14Q',record[1]));words[index]=0 if index==10 else words[index]^1
        reject('group word '+str(index),lambda words=words:C.group_inventory_response((2,C.wire_words(words)),0,options,params))
    for mask in (0,14,30):
        slots=4 if mask==30 else 3
        words=[7,mask]
        for field in range(1,slots+1):words.extend([7+field if mask else 0,0])
        state=(int(bool(mask)),C.wire_words(words))
        actual=C.state_inventory_response(state,mask)
        assert actual[1]==mask and len(actual)==10;passed('complete state mask '+str(mask)+' width '+str(len(state[1])))
        changed=list(words);changed[0]=0
        reject('missing state entry incarnation '+str(mask),lambda changed=changed,mask=mask:C.state_inventory_response((int(bool(mask)),C.wire_words(changed)),mask))
        changed=list(words);changed[1]^=1
        reject('mismatched state mask '+str(mask),lambda changed=changed,mask=mask:C.state_inventory_response((int(bool(mask)),C.wire_words(changed)),mask))
        for field in range(1,slots+1):
            changed=list(words);changed[2*field]=0 if mask else 1
            reject('state generation '+str(mask)+' '+str(field),lambda changed=changed,mask=mask:C.state_inventory_response((int(bool(mask)),C.wire_words(changed)),mask))
            if not mask:
                changed=list(words);changed[2*field+1]=1
                reject('absent publication '+str(field),lambda changed=changed:C.state_inventory_response((0,C.wire_words(changed)),0))
        changed_payload=state[1]+bytes(16) if len(state[1])==64 else state[1][:-16]
        reject('wrong actual state inventory width '+str(mask),lambda changed_payload=changed_payload,mask=mask:C.state_inventory_response((int(bool(mask)),changed_payload),mask))
    adamw=copy.deepcopy(creation)
    adamw['commands']=[C.command_words((71,2,96,160))]
    raw=bytearray(adamw['body']);raw[40:48]=struct.pack('<Q',2);adamw['body']=bytes(raw)
    assert C.optimizer_create_frame(adamw,options,groups,params,2)==71;passed('complete actual AdamW creation')
    reject('unsupported algorithm',lambda:C.optimizer_create_frame(creation,options,groups,params,5))
    reader=C.SavedAdamDefaultReader([ordinary((60081,),0)],{},plan['cases'][0]);assert reader.default_dtype(0)==0
    passed('actual public dtype getter')
    reject('dtype getter differs from declared',lambda:C.SavedAdamDefaultReader([ordinary((60081,),4)],{},plan['cases'][0]).default_dtype(0))
    reader=C.SavedAdamDefaultReader([ordinary((60080,4),1)],{},plan['cases'][0]);reader.set_default(4);passed('actual public dtype setter')
    reject('dtype setter response failed',lambda:C.SavedAdamDefaultReader([ordinary((60080,4),0)],{},plan['cases'][0]).set_default(4))
    def gradient(value):
        reader=C.SavedAdamDefaultReader([ordinary((91,17),value)],{},plan['cases'][0]);reader.parameters=[17];reader.gradients=[23]
        return reader.gradient(0)
    assert gradient(23)==23;passed('actual retained gradient identity');reject('changed gradient identity',lambda:gradient(24))
    request=b'HTOWNR01'+struct.pack('<Q',len(frame['body']))+frame['body']
    reply=b'HTORSP03'+C.wire_words([3,1,0])+C.wire_words([97,0,17,0])
    response=b'HTOWNS01'+struct.pack('<Q',len(reply))+reply
    ledger=[dict(frame=1,pid=12345,opcodes=[97],request=C.pin(request),response=C.pin(response))]
    decoded=C.decode_saved_frames(request,response,ledger,12345)
    assert C.literal_factory_frame(decoded[0],item)==17;passed('whole saved request response and ledger')
    reject('trailing request bytes',lambda:C.decode_saved_frames(request+b'X',response,ledger,12345))
    reject('trailing response bytes',lambda:C.decode_saved_frames(request,response+b'X',ledger,12345))
    reject('truncated response',lambda:C.decode_saved_frames(request,response[:-1],ledger,12345))
    reject('ledger PID differs',lambda:C.decode_saved_frames(request,response,ledger,12346))
    assert C.AUDIT==dict(process_attempts=0,Torch_import_attempts=0)
    return dict(status='PASS_PURE_SAVED_PACKET_FIXTURES_AND_PLAN_CENSUS',checks=checks,checks_count=len(checks),
        cases=len(censuses),cycles=sum(len(case['cycles']) for case in plan['cases']),snapshots=sum(c['snapshots'] for c in censuses),
        planned_frames=sum(c['frames'] for c in censuses),native_executed=False,Torch_executed=False,process_memory_accessed=False,
        numerical_qualification_granted=False,audit=C.AUDIT)
