"""Fixed ordinary gather inputs and independent coordinate expectations.

Every recipe uses finite valid geometry, canonical Bool, finite floating values,
and in-range I64 indices. This module performs no native or Torch execution.
"""
import hashlib
import itertools
import json
import math

WIDTHS = {0:4, 1:1, 2:8, 4:8, 5:2, 6:2}
NAMES = {0:'float32', 1:'bool', 2:'int64', 4:'float64', 5:'float16', 6:'bfloat16'}
WORDS = {
    0:[0,0x80000000,0x3f800000,0xbf800000,0x40000000,0xc0400000,0x3f000000,0x40800000],
    1:[0,1,1,0,1,0,0,1],
    2:[0,1,(1<<64)-1,1<<63,(1<<63)-1,5,(1<<64)-7,11],
    4:[0,0x8000000000000000,0x3ff0000000000000,0xbff0000000000000,
       0x4000000000000000,0xc008000000000000,0x3fe0000000000000,0x4010000000000000],
    5:[0,0x8000,0x3c00,0xbc00,0x4000,0xc200,0x3800,0x4400],
    6:[0,0x8000,0x3f80,0xbf80,0x4000,0xc040,0x3f00,0x4080],
}

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def strides(shape):
    result=[0]*len(shape)
    step=1
    for axis in range(len(shape)-1,-1,-1):
        result[axis]=step
        step*=max(shape[axis],1)
    return result

def tensor(dtype,shape,layout,*,extent=None):
    shape=list(shape)
    steps=strides(shape)
    offset=1
    if layout=='gapped':
        steps=[2*step for step in steps]
        offset=2
    elif layout=='permuted' and len(shape)>=2:
        order=list(range(len(shape)))
        order[0],order[1]=order[1],order[0]
        step=1
        for axis in reversed(order):
            steps[axis]=step
            step*=max(shape[axis],1)
    elif layout=='broadcast' and shape:
        steps[-1]=0
    elif layout=='expanded' and shape:
        steps=[1]+[0]*(len(shape)-1)
    count=math.prod(shape)
    elements=offset+2+sum((size-1)*step for size,step in zip(shape,steps)) if count else offset+2
    assert elements>=offset+1
    if extent is None:
        words=[WORDS[dtype][i%len(WORDS[dtype])] for i in range(elements)]
    else:
        assert dtype==2 and (extent>0 or count==0)
        words=[((i*3+1)%extent) if extent else 0 for i in range(elements)]
    raw=b''.join(word.to_bytes(WIDTHS[dtype],'little') for word in words)
    return dict(dtype=dtype,dtype_name=NAMES[dtype],width=WIDTHS[dtype],shape=shape,
                strides=steps,offset=offset,storage_elements=elements,physical_hex=raw.hex(),layout=layout)

def population():
    rows=[]
    layouts=[('dense','dense'),('gapped','permuted'),('permuted','gapped'),('broadcast','broadcast')]
    for rank in range(65):
        shape=[] if rank==0 else [5] if rank==1 else [2,3]+[1]*(rank-2)
        axes=[0] if rank<=1 else sorted({0,1,rank-1})
        for dtype in WIDTHS:
            for variant,(source_layout,index_layout) in enumerate(layouts):
                source=tensor(dtype,shape,source_layout)
                for axis in axes:
                    index_shape=list(shape)
                    if rank:
                        index_shape[axis]+=1
                        if variant&1:
                            for other in range(rank):
                                if other!=axis and index_shape[other]>1:
                                    index_shape[other]-=1
                    extent=shape[axis] if rank else 1
                    indices=tensor(2,index_shape,index_layout,extent=extent)
                    dimension=axis if variant%2==0 else axis-max(rank,1)
                    rows.append(dict(id=f'd{dtype}-r{rank:02d}-l{variant}-a{axis:02d}',
                                     source=source,indices=indices,dim=dimension))
    for rank in (1,2,4,5,8,32,63,64):
        base_shape=[5] if rank==1 else [2,3]+[1]*(rank-2)
        empty_shape=list(base_shape)
        empty_shape[0]=0
        for dtype in WIDTHS:
            for source_empty in (False,True):
                source_shape=empty_shape if source_empty else base_shape
                rows.append(dict(id=f'empty-d{dtype}-r{rank:02d}-s{int(source_empty)}',
                                 source=tensor(dtype,source_shape,'gapped'),
                                 indices=tensor(2,empty_shape,'dense',extent=source_shape[0]),dim=0))
    for dtype in WIDTHS:
        rows.append(dict(id=f'scalar-vector-d{dtype}',source=tensor(dtype,[],'dense'),
                         indices=tensor(2,[4],'gapped',extent=1),dim=-1))
        rows.append(dict(id=f'vector-scalar-d{dtype}',source=tensor(dtype,[5],'gapped'),
                         indices=tensor(2,[],'dense',extent=5),dim=0))
        for rank in (1,2,4,5,8,63,64):
            shape=[5] if rank==1 else [2,3]+[1]*(rank-2)
            index_shape=list(shape)
            index_shape[0]+=1
            rows.append(dict(id=f'expanded-d{dtype}-r{rank:02d}',source=tensor(dtype,shape,'dense'),
                             indices=tensor(2,index_shape,'expanded',extent=shape[0]),dim=0))
    assert len(rows)==4710 and len({row['id'] for row in rows})==len(rows)
    return rows

def word(row,point):
    offset=row['offset']+sum(position*step for position,step in zip(point,row['strides']))
    assert 0<=offset<row['storage_elements']
    raw=bytes.fromhex(row['physical_hex'])
    return raw[offset*row['width']:(offset+1)*row['width']]

def literal(row):
    source,indices=row['source'],row['indices']
    source_rank,index_rank=len(source['shape']),len(indices['shape'])
    effective=max(source_rank,1)
    axis=row['dim']%effective
    count=math.prod(indices['shape'])
    assert -effective<=row['dim']<effective
    if count:
        assert effective==max(index_rank,1)
        for dimension in range(effective):
            if dimension!=axis:
                assert indices['shape'][dimension]<=source['shape'][dimension]
    raw=bytearray()
    for point in itertools.product(*(range(size) for size in indices['shape'])):
        selected=int.from_bytes(word(indices,point),'little',signed=True)
        extent=source['shape'][axis] if source_rank else 1
        assert 0<=selected<extent
        source_point=() if source_rank==0 else (selected,) if source_rank==1 else tuple(
            selected if dimension==axis else position for dimension,position in enumerate(point))
        raw.extend(word(source,source_point))
    assert len(raw)==count*source['width']
    return dict(dtype=source['dtype'],dtype_name=source['dtype_name'],width=source['width'],
                shape=list(indices['shape']),strides=strides(indices['shape']),offset=0,
                storage_elements=count,storage_bytes=len(raw),numel=count,
                physical_hex=raw.hex(),logical_hex=raw.hex(),is_view=False)
