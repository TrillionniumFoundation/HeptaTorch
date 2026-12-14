#!/usr/bin/env python3
"""Forty-eight floating backward recipes; first24 unchanged; no Torch execution."""
import copy,hashlib,itertools,json,math,struct
DTYPES={0:'torch.float32',4:'torch.float64',5:'torch.float16',6:'torch.bfloat16'}
WIDTHS={0:4,4:8,5:2,6:2}
FORMATS={0:'<I',4:'<Q',5:'<H',6:'<H'}
WORDS={5:[0x0000,0x8000,0x3c00,0xbc00,0x0001,0x03ff,0x0400,0x7bff,0x7c00,0xfc00,0x7e55,0x3555],6:[0x0000,0x8000,0x3f80,0xbf80,0x0001,0x007f,0x0080,0x7f7f,0x7f80,0xff80,0x7fc5,0x3eab]}
WORDS[0]=[0,0x80000000,0x3f800000,0xbf800000,1,0x007fffff,0x00800000,0x7f7fffff,0x7f800000,0xff800000,0x7fc12345,0x3eaaaaab]
WORDS[4]=[0,0x8000000000000000,0x3ff0000000000000,0xbff0000000000000,1,0x000fffffffffffff,0x0010000000000000,0x7fefffffffffffff,0x7ff0000000000000,0xfff0000000000000,0x7ff8123456789abc,0x3fd5555555555555]

def c_strides(shape):
 step=1;out=[]
 for x in reversed(shape):out.append(step);step*=max(x,1)
 return out[::-1]
def span(shape,strides):
 if not math.prod(shape):return 0
 return 1+sum((x-1)*y for x,y in zip(shape,strides))
def desc(dtype,shape,strides=None,offset=0,storage=None,rotation=0):
 strides=c_strides(shape)if strides is None else strides
 needed=offset+span(shape,strides)
 storage=needed+2 if storage is None else storage
 assert 0<=needed<=storage and len(shape)==len(strides)
 raw=b''.join(struct.pack(FORMATS[dtype],WORDS[dtype][(i+rotation)%len(WORDS[dtype])])for i in range(storage))
 return dict(dtype=dtype,shape=list(shape),strides=list(strides),storage_offset_elements=offset,storage_elements=storage,physical_hex=raw.hex())
def make(dtype,kind):
 base=desc(dtype,[2,1,2,1,2],offset=3)
 view=dict(shape=[2,1,2,1,2],strides=[4,4,2,2,1],storage_offset_elements=3)
 seed=desc(dtype,view['shape'],offset=1,rotation=3)
 domain='supported';reason=None
 if kind=='identity':
  base=desc(dtype,[2,1,2,1,3],offset=3);view=dict(shape=base['shape'],strides=base['strides'],storage_offset_elements=3);seed=desc(dtype,view['shape'],offset=1,rotation=4)
 elif kind=='permutation':
  base=desc(dtype,[2,1,3,1,2],offset=2);view=dict(shape=[2,1,3,1,2],strides=[1,999,2,777,6],storage_offset_elements=2);seed=desc(dtype,view['shape'],[1,111,4,99,2],offset=2,rotation=5)
 elif kind=='slice_holes':
  base=desc(dtype,[2,1,3,1,4],offset=2);view=dict(shape=[2,1,3,1,2],strides=[12,500,4,700,2],storage_offset_elements=3);seed=desc(dtype,view['shape'],offset=0,rotation=6)
 elif kind=='rank6_seed_overlap':
  base=desc(dtype,[2,1,2,1,4],offset=1);view=dict(shape=[1,2,1,2,1,2],strides=[900,8,700,4,600,2],storage_offset_elements=1);seed=desc(dtype,view['shape'],[0,0,0,2,0,1],offset=2,rotation=7)
 elif kind=='rank64_permutation':
  shape=[1]*60+[2,1,1,2];base=desc(dtype,shape,offset=1);view=dict(shape=shape,strides=[(1<<63)-1]*60+[1,333,777,2],storage_offset_elements=1);seed=desc(dtype,shape,[555]*60+[3,999,111,1],offset=2,rotation=8)
 elif kind=='rank64_singleton':
  base=desc(dtype,[1]*64,[(1<<63)-1]*64,offset=4);view=dict(shape=[1]*5,strides=[(1<<63)-1]*5,storage_offset_elements=4);seed=desc(dtype,[1]*5,[(1<<63)-1]*5,offset=2,rotation=9)
 elif kind=='view_stride0':
  view['strides']=[0,4,2,2,1];reason='view overlap requires accumulation'
 elif kind=='view_equal_strides':
  view['strides']=[1,7,1,7,1];reason='view overlap requires accumulation'
 elif kind=='base_noncontiguous':
  base=desc(dtype,[2,1,2,1,2],[1,9,4,9,2],offset=3);view['strides']=base['strides'];reason='base is not C contiguous'
 elif kind=='empty_view':
  view=dict(shape=[0,1,2,1,2],strides=[4,4,2,2,1],storage_offset_elements=3);seed=desc(dtype,view['shape'],offset=0,rotation=3);reason='empty view is outside first VJP domain'
 elif kind=='seed_alias':
  seed=copy.deepcopy(base);reason='seed shares base Storage and Version'
 elif kind=='seed_shape_mismatch':
  seed=desc(dtype,[1,2,2,1,2],offset=1,rotation=3);reason='seed logical shape differs from view'
 else:raise ValueError(kind)
 if reason:domain='unsupported'
 assert 5<=len(base['shape'])<=64 and 5<=len(view['shape'])<=64
 return dict(operation='typed_view_seeded_vjp',kind=kind,base=base,view=view,seed=seed,seed_alias=(kind=='seed_alias'),implementation_domain=domain,implementation_rejection_reason=reason,reference_operation='torch.autograd.grad(view, base, seed, retain_graph=True, create_graph=False)[0]',export_operation='raw_grad.detach().clone(memory_format=torch.contiguous_format)',forward_reference_credit=False)
def rows():
 kinds=['identity','permutation','slice_holes','rank6_seed_overlap','rank64_permutation','rank64_singleton','view_stride0','view_equal_strides','base_noncontiguous','empty_view','seed_alias','seed_shape_mismatch']
 result=[]
 for dtype in (5,6,0,4):
  for kind in kinds:
   row=make(dtype,kind);row['index']=len(result);row['release_order']='view_then_base'if row['index']%2==0 else'base_then_view';result.append(row)
 assert len(result)==48
 return result
def coordinates(shape):return itertools.product(*(range(x)for x in shape))
def mapping(row):
 """Independent integer address enumeration, not a floating-point autograd oracle."""
 b,v,z=row['base'],row['view'],row['seed'];base_addresses=[b['storage_offset_elements']+sum(i*s for i,s in zip(c,b['strides']))for c in coordinates(b['shape'])];positions={a:i for i,a in enumerate(base_addresses)}
 assert len(positions)==len(base_addresses)
 addresses=[v['storage_offset_elements']+sum(i*s for i,s in zip(c,v['strides']))for c in coordinates(v['shape'])]
 seedraw=bytes.fromhex(z['physical_hex']);seedcoords=list(coordinates(z['shape']));seedaddresses=[z['storage_offset_elements']+sum(i*s for i,s in zip(c,z['strides']))for c in seedcoords]
 if row['implementation_domain']!='supported':return dict(base_addresses=base_addresses,view_addresses=addresses,seed_addresses=seedaddresses,numerical_expected=None)
 assert len(addresses)==len(set(addresses)) and all(a in positions for a in addresses) and len(seedaddresses)==len(addresses)
 width=WIDTHS[b['dtype']];result=bytearray(width*len(base_addresses));selected=[]
 for a,sa in zip(addresses,seedaddresses):
  i=positions[a];result[width*i:width*(i+1)]=seedraw[width*sa:width*(sa+1)];selected.append(i)
 return dict(base_addresses=base_addresses,view_addresses=addresses,seed_addresses=seedaddresses,selected_base_logical_indices=selected,zero_base_logical_indices=[i for i in range(len(base_addresses))if i not in selected],numerical_expected=result.hex())
if __name__=='__main__':
 for row in rows():print(json.dumps(row,sort_keys=True,separators=(',',':'),allow_nan=False))
