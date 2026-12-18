"""Frozen weighted normal API inputs; no kernel result or oracle output is computed."""
import json,math,struct
def floats(values):return b''.join(struct.pack('<f',v) for v in values).hex()
def integers(values):return b''.join(struct.pack('<q',v) for v in values).hex()
def f32(shape,values,requires=0):
    assert len(values)==math.prod(shape)
    return dict(shape=shape,dtype=0,requires=requires,raw_hex=floats(values))
def add_fixture(name,shape,targets,weights,*,ignore=-100,input_values=None,weight_source=None):
    n=1 if len(shape)==1 else shape[0];c=shape[-1]
    assert len(targets)==n and len(weights)==c
    if input_values is None:
        input_values=[((i*17)%43-29)/13 for i in range(math.prod(shape))]
    target_shape=[] if len(shape)==1 else [n]
    fixtures[name]=dict(input=f32(shape,input_values,1),target=dict(shape=target_shape,dtype=2,requires=0,raw_hex=integers(targets)),
                        weight=weight_source or f32([c],weights),ignore_index=ignore)

fixtures={}
add_fixture('unbatched_positive',[3],[1],[0.5,2.0,3.0],input_values=[-0.75,-1.25,-2.0])
add_fixture('unbatched_ignored',[3],[-100],[0.5,2.0,3.0])
add_fixture('batched_positive',[3,3],[0,2,1],[0.5,2.0,3.0])
add_fixture('signed_weights',[5,4],[0,1,2,3,0],[0.25,-0.5,2.0,1.0])
add_fixture('some_zero_weights',[4,3],[0,1,2,0],[0.0,2.0,0.5])
add_fixture('all_zero_weights',[3,3],[0,1,2],[0.0,0.0,0.0])
add_fixture('cancelled_total_weight',[2,2],[0,1],[-1.0,1.0],input_values=[-0.25,-2.0,-1.0,-0.75])
add_fixture('partly_ignored',[4,3],[-100,1,-100,2],[0.25,1.5,2.25])
add_fixture('all_ignored',[4,3],[-100]*4,[0.25,1.5,2.25])
add_fixture('empty_batch',[0,3],[],[0.25,1.5,2.25])
add_fixture('cascade17',[17,3],[i%3 for i in range(17)],[0.1,0.3,1.7])
add_fixture('cascade257',[257,2],[i%2 for i in range(257)],[0.1,1.7])
strided=dict(shape=[3],dtype=0,requires=0,strides=[2],offset=1,storage_count=7,
             raw_hex=floats([97.0,0.5,98.0,2.0,99.0,3.0,100.0]))
add_fixture('weight_stride2_offset1',[3,3],[2,0,1],[0.5,2.0,3.0],weight_source=strided)
broadcast=dict(shape=[3],dtype=0,requires=0,strides=[0],offset=1,storage_count=3,
               raw_hex=floats([97.0,1.5,98.0]))
add_fixture('weight_stride0_offset1',[3,3],[2,0,1],[1.5,1.5,1.5],weight_source=broadcast)
special=dict(shape=[4],dtype=0,requires=0,raw_hex=struct.pack('<4I',0xffc12345,0x7f800000,0xff800000,0).hex())
add_fixture('nonfinite_weights',[4,4],[0,1,2,3],[1.0]*4,weight_source=special)
signed=dict(shape=[3],dtype=0,requires=0,raw_hex=struct.pack('<3I',0x80000000,0x3f800000,0xbf800000).hex())
add_fixture('signed_zero_seed',[3,3],[0,1,2],[0.0,1.0,-1.0],weight_source=signed)

old={'original_tensor_fields': ['dtype', 'element_size', 'shape', 'strides', 'numel', 'storage_bytes', 'storage_offset', 'version', 'requires_grad', 'is_leaf', 'is_view', 'retains_grad', 'logical_hex', 'storage_hex']}
cases=[]
for i,(name,fixture) in enumerate(fixtures.items()):
    grad_mode=('none','prezero','clear_after_first')[i%3]
    for kernel in ('nll','ce'):
        for reduction in (0,1,2):
            shape=fixture['input']['shape']
            seed_shape=[shape[0]] if len(shape)==2 and reduction==0 else []
            count=math.prod(seed_shape)
            if name=='signed_zero_seed':
                raw=b''.join(struct.pack('<I',0x80000000 if j%2==0 else 0) for j in range(count)).hex()
            else:
                raw=floats([0.75 if j%2==0 else -0.5 for j in range(count)])
            cases.append(dict(name=f'{kernel}_{name}_{reduction}',fixture=name,kernel=kernel,reduction=reduction,
                              entry='weighted_version2',grad_mode=grad_mode,cycles=2,lifecycle='normal',
                              expect_forward_error=False,expect_backward_error=False,
                              seed=dict(shape=seed_shape,dtype=0,requires=0,raw_hex=raw)))
assert len(cases)==96 and sum(c['cycles'] for c in cases)==192
snapshots=sum(16+(c['grad_mode']=='prezero')+3*('strides' in fixtures[c['fixture']]['weight']) for c in cases)
assert snapshots==1602
plan=dict(schema='heptatorch.class-index-weighted.normal-reference-cases.v1',fixtures=fixtures,cases=cases,
          expected_case_count=96,expected_cycle_count=192,expected_snapshot_count=1602,
          original_tensor_fields=old['original_tensor_fields'],original203_recollected=False,
          scope='Normal public weighted forward/input-VJP and gradient accumulation only; no new error-lifecycle or internal-memory test.',
          raw_word_policy='All original fourteen-field comparisons; no changed tolerance, NaN or signed-zero normalization.',
          expected_outputs_computed=False)
print(json.dumps(plan,sort_keys=True,indent=2,allow_nan=False))
