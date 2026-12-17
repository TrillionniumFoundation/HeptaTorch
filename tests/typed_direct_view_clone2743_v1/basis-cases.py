"""Fixed normal typed retained-clone matrix; all numeric expectations come from real Torch."""
import hashlib
import json
from pathlib import Path
import struct

ORIGINAL=Path('/data/heptatorch-26f138-typed-clone4-reference-v1/source/tests/typed_clone_lifecycle_v1/cases.py')
ORIGINAL_SHA='6326e7dc15c6d5eaa808f82f97bb1307507f2e44d10ca214434511944c11675a'
def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()
def cases():
    original=ORIGINAL.read_bytes()
    if hashlib.sha256(original).hexdigest()!=ORIGINAL_SHA:
        raise ValueError('whole original typed literal input source')
    rows=[]
    for dtype in (5,6):
        words=([0,0x8000,0x3c00,0xbc00,0x3800,0xb800,0x4000,0xc000] if dtype==5
               else [0,0x8000,0x3f80,0xbf80,0x3f00,0xbf00,0x4000,0xc000])
        alternate=([0xc000,0x3c00,0x8000,0x3800,0xbc00,0x4000,0xb800,0] if dtype==5
                   else [0xc000,0x3f80,0x8000,0x3f00,0xbf80,0x4000,0xbf00,0])
        for rank in (5,64):
            for tail in ([2,3],[3,2]):
                shape=[1]*(rank-2)+tail
                strides=[6]*(rank-2)+[tail[1],1]
                literal=dict(dtype=dtype,shape=shape,strides=strides,offset=1,storage_elements=8,
                    physical_hex=struct.pack('<8H',*words).hex())
                seed2=dict(literal,physical_hex=struct.pack('<8H',*alternate).hex())
                for depth in (1,2,3):
                    for clear_middle in (False,True):
                        rows.append(dict(id='typed-retain-d%d-r%d-s%dx%d-c%d-m%d'%(dtype,rank,*tail,depth,clear_middle),
                            family=60025,dtype=dtype,rank=rank,leaf=literal,seeds=[dict(literal),seed2],
                            clone_depth=depth,retain_indices=list(range(depth)),backward_seed_indices=[0,1,0,1],
                            clear_after=[1,3] if clear_middle else [3],native_clone_mode=0,
                            clone_memory_format='preserve',retain_graph=True,create_graph=False,
                            release_order='held-gradients-then-reverse-clones-then-leaf-seeds'))
    if len(rows)!=48 or len({r['id'] for r in rows})!=48 or ORIGINAL.read_bytes()!=original:
        raise ValueError('whole fixed normal retained48 population')
    return rows
def coverage(rows):
    return dict(cases=len(rows),clone_depths=[1,2,3],view_constructions=0,
        clone_constructions=sum(r['clone_depth'] for r in rows),backward_calls=4*len(rows),
        retention_calls=2*sum(r['clone_depth'] for r in rows),
        gradient_clears=sum((r['clone_depth']+1)*len(r['clear_after']) for r in rows),
        dtypes=[5,6],ranks=[5,64],shape_tails=[[2,3],[3,2]],expected_tensor_arithmetic_computed=False)
