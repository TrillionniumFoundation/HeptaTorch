"""Reconstruct all112 original API literal inputs in the local HIA source VM.

This is a bounded source-level reproduction, not another native/API execution.
The actual report and its18 failures remain untouched.
"""
from pathlib import Path
import hashlib
import json
import math
import CHECK_COMPLEX_LOGICAL_NOT as C

HERE=Path(__file__).resolve().parent


def replay(texts,case,dtype):
    shape=case['shape'];strides=[];stride=1
    for size in reversed(shape):
        strides.insert(0,stride);stride*=max(1,size)
    if case['transpose']:
        C.need(len(shape)==2,'actual finite transpose population has rank2')
        shape=list(reversed(shape));strides=list(reversed(strides))
    C.need(shape==case['expected_shape'],'actual literal view shape relation')
    raw=bytes.fromhex(case['input_hex']);width=C.Q.WIDTH[dtype]
    C.need(len(raw)==math.prod(shape)*width,'complete original literal input length')
    recipe={'dtype':dtype,'width':width,'shape':shape,'strides':strides,'offset':0,
            'storage_elements':math.prod(shape),'physical_hex':raw.hex(),'layout':'actual-api-literal'}
    f=C.Q.MemoryFixture(recipe)
    C.Q.word(f.s,8192+672+32,int(case['requires_grad']))
    source_before=bytes(f.s[8192+672:8192+1344])
    vm=C.H.VM(texts,f.externals(),maximum_steps=12000000)
    value=vm.run(C.COMMON,[f.s,1,1,1])
    C.need(bytes(f.s[8192+672:8192+1344])==source_before,'complete source descriptor including requires-grad unchanged')
    base,_=f.input_storage
    C.need(bytes(f.s[base:base+len(raw)])==raw,'complete input storage unchanged')
    if value==0:
        return {'result':0,'error':C.Q.get(f.s,0),'output_hex':None,'calls':len(vm.calls),'source_unchanged':True},vm
    C.need(value==2 and C.Q.get(f.s,0)==0,'fresh detached Bool output')
    out=f.output
    C.need(out['dtype']==1 and out['requires_grad']==0 and out['shape']==shape,'actual original output contract')
    result=bytes(f.s[out['base']+sum(x*s for x,s in zip(coord,out['strides']))]
                 for coord in C.Q.coordinates(shape))
    C.need(result.hex()==case['expected_hex'],'complete original literal expected bits unchanged')
    if dtype in (7,8):
        C.need(list(result)==[C.truth(dtype,x) for x in C.Q.oracle_words(recipe)],'independent two-component truth')
    if not raw:
        C.need(not any(x['function']==C.FILL for x in vm.calls),'all actual empty cases skip fill')
    return {'result':value,'error':0,'output_hex':result.hex(),'calls':len(vm.calls),
            'output_strides':out['strides'],'requires_grad':0,'source_unchanged':True},vm


def main():
    raw=(HERE/'original/API_V2_REPORT.json').read_bytes()
    C.need(C.pin(raw)=={'bytes':569479,'sha256':'4bb5f964108a23fa266aae80495e30795727f2ecc76956a818af3373b50f5036'},'whole actual API report identity')
    actual=json.loads(raw)
    C.need(actual['planned_cases']==len(actual['cases'])==112 and actual['passed']==94,'unchanged actual112/94')
    failed=[x for x in actual['cases'] if x['status']=='FAIL_DEFAULT_OUTPUT_CASE']
    C.need(len(failed)==18 and {x['case']['dtype'] for x in failed}=={'complex64','complex128'},'all original18 failures retained')
    dtypes=json.loads((HERE/'prepared/ACTUAL_DTYPE_IDENTITY.json').read_bytes())['complete_enum']
    before,after,_,_=C.sources();rows=[]
    for original in actual['cases']:
        case=original['case'];dtype=dtypes[case['dtype']]
        b,bvm=replay(before,case,dtype)
        a,avm=replay(after,case,dtype)
        C.need(a['result']==2 and a['error']==0,'current bounded whole common accepts every original literal')
        if original['status']=='FAIL_DEFAULT_OUTPUT_CASE':
            C.need(b['result']==0 and b['error']==7,'before-source reproduces original complex status7')
        else:
            C.need(b==a and bvm.calls==avm.calls and bvm.loads==avm.loads and bvm.stores==avm.stores,
                   'all94 previously passing exact memory/call observations unchanged')
        rows.append({'case':case,'original_native_status':original['status'],'before_source':b,'after_source':a})
    out={'schema':'r54.logical-not-complex.original112-literal-source-replay.v1',
         'status':'PASS_SOURCE_VM112_WITH_NAMED_CUTS','actual_report':C.pin(raw),
         'original_native_pass':94,'original_native_fail':18,'current_local_literal_cases':112,
         'cases':rows,'source_dtypes':dtypes,'native_rerun':False,'Torch_execution':False,
         'full_API_qualified':False,'full_Owner_qualified':False,
         'scope':'Whole common/fill/value and49 HIA bodies; unchanged descriptor/allocator/storage/Owner cuts. The two public Python entrypoints and real native transport are not executed.'}
    C.put('COMPLETE_ORIGINAL112_LITERAL_REPLAY.json',C.enc(out))
    print(json.dumps({'status':out['status'],'literal_cases':112,'before_status7':18,'unchanged94_call_and_byte_traces':True,'native_rerun':False}))


if __name__=='__main__':main()
