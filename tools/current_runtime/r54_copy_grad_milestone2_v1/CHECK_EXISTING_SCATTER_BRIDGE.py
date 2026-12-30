"""Inspect unchanged production scatter functions on a pinned derived Owner.
No native process or external callee is used; retained state is never fabricated.
"""
import json, resource, signal, struct, sys
from CHECK_LOW_F32_PATH import HERE, functions, run, enc, pin
from SOURCE_VM import VM

resource.setrlimit(resource.RLIMIT_CPU,(55,55))
resource.setrlimit(resource.RLIMIT_AS,(1536<<20,1536<<20))
signal.alarm(60)
raw,fs=functions()
name=sys.argv[1]
assert name in ('stridedretain60025_contribution','rank_transition_scatter_body_cast_r46_v1')
parent=HERE/'public-frame-v1-050-r5-d0'
meta=json.loads((parent/'04.meta.json').read_bytes())
assert meta['exception'] is None and meta['response_status']==0
state=bytearray((parent/'04.owner.raw').read_bytes())
assert pin(state)==meta['owner_after']
out=HERE/('existing-scatter-'+name+'-v1');out.mkdir(exist_ok=False)
(out/'INPUTS.json').write_bytes(enc({'runtime':pin(raw),'source_derived_owner':pin(state),'original_record':pin((parent/'04.meta.json').read_bytes()),'function':name,'arguments':['owner',2,4],'native_executed':False,'external_cuts':[]}))
value=run(out,fs,state,'complete',name,[state,2,4])
if value and not struct.unpack_from('<Q',state)[0]:
    vm=VM(fs);p=vm.run('dptr',[state,value]);dtype=vm.run('getw',[state,p+576]);rank=vm.run('getw',[state,p]);count=vm.run('getw',[state,p+8]);width=vm.run('dtype_width',[dtype]);values=[]
    for i in range(count):
        address=vm.run('u1524_rankn_fill_address',[state,value,i]);values.append(vm.run('typed_load',[state,address,width]))
    fields={str(o):vm.run('getw',[state,p+o])for o in (0,8,16,32,40,192,200,208,240,256,304,320,360,384,392,400,576,600)}
    (out/'OUTPUT_VALUES.json').write_bytes(enc({'node':value,'fields':fields,'raw_values':values,'return_owner':pin(state)}))
    print(json.dumps({'node':value,'rank':rank,'dtype':dtype,'values':values}),flush=True)
