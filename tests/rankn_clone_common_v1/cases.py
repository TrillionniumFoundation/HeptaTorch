"""Fixed six-dtype clone recipes. Actual Torch supplies output bytes/strides."""
import importlib.util,itertools,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE_PATH=HERE/'inputs.py'
spec=importlib.util.spec_from_file_location('clone_raw_recipes',BASE_PATH)
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
ACTIONS={1:'clone'}
OPCODES={d:185 for d in base.DTYPES}
digest=base.digest
def expected(r,action):
    assert action==1
    return dict(dtype=base.DTYPES[r['dtype']][1],width=r['width'],shape=list(r['shape']),numel=math.prod(r['shape']))
def cases():
    rows=[dict(id=r['id'],dtype=r['input']['dtype'],input=r['input'],category='base-geometry',expected={'1':expected(r['input'],1)}) for r in base.cases()]
    def add(dtype,label,r,category):
        rows.append(dict(id=base.DTYPE_LABELS[dtype]+'-'+label,dtype=dtype,input=r,category=category,expected={'1':expected(r,1)}))
    for dtype in base.DTYPES:
        for rank in range(1,65):
            strides=[(1<<62)+i if i%3==0 else 0 if i%3==1 else 17+i for i in range(rank)]
            add(dtype,f'singleton-{rank}',base.operand(dtype,[1]*rank,strides,rank),'singleton-arbitrary-strides')
        for rank,shape in ((3,[2,3,4]),(4,[2,3,2,4])):
            for n,order in enumerate(itertools.permutations(range(rank))):
                stride=base.dense(shape,order)
                for label,steps in (('dense',stride),('gapped',[2*s for s in stride])):
                    add(dtype,f'perm-{rank}-{n}-{label}',base.operand(dtype,shape,steps,n),'permutation-'+label)
        for shape in ([2,3],[3,2],[2,1,3],[3,1,2],[2,3,4],[4,3,2]):
            rank=len(shape)
            for n,steps in enumerate(([0]*rank,[1]*rank,[2]*rank,[0]+[2]*(rank-1),[2]*(rank-1)+[0])):
                add(dtype,'tie-'+str(shape)+'-'+str(n),base.operand(dtype,shape,steps,n),'stride-order-ties')
        for rank in (1,2,3,4,5,8,16,32,63,64):
            for axis in sorted({0,rank//2,rank-1}):
                shape=base.base_shape(rank);shape[axis]=0
                steps=[0 if i%2 else (1<<62)+i for i in range(rank)]
                add(dtype,f'empty-arbitrary-{rank}-{axis}',base.operand(dtype,shape,steps,axis),'empty-arbitrary-strides')
        add_extra(dtype,add)
    assert len(rows)==len({r['id'] for r in rows})
    assert {len(r['input']['shape']) for r in rows}==set(range(65))
    return rows
def coverage(rows):
    return dict(cases=len(rows),dtype_cases={str(d):sum(r['dtype']==d for r in rows) for d in base.DTYPES},ranks=sorted({len(r['input']['shape']) for r in rows}),categories={c:sum(r['category']==c for r in rows) for c in sorted({r['category'] for r in rows})},memory_format='torch.preserve_format',output_layout_oracle='actual fixed CPU Torch clone',output_bytes_oracle='actual fixed CPU Torch clone',python_clone_model_used=False,full_pytorch_rewrite_complete=False)

def add_extra(dtype,add):
    for n,(shape,steps) in enumerate((([2,0,3],[(1<<63)-1,0,1]),([0],[(1<<63)-1]),([0,1],[0,(1<<63)-1]),([2,1,3,1],[3,0,1,(1<<63)-1]))):
        add(dtype,f'extreme-{n}',base.operand(dtype,shape,steps,n),'empty-singleton-extreme-strides')
    for rank in (0,1,4,8,64):
        shape=[] if rank==0 else [65] if rank==1 else [3]+[1]*(rank-2)+[33]
        recipe=base.operand(dtype,shape,phase=27)
        if rank:
            for key in ('shape','strides'):recipe[key][0],recipe[key][-1]=recipe[key][-1],recipe[key][0]
        add(dtype,f'control-retained-{rank}',recipe,'retained-view-reference')
    width=base.DTYPES[dtype][0]
    one={0:0x3f800000,1:1,2:1,4:0x3ff0000000000000,5:0x3c00,6:0x3f80}[dtype]
    recipe=dict(dtype=dtype,width=width,shape=[4096,1],strides=[0,0],offset=0,storage_elements=1,physical_hex=one.to_bytes(width,'little').hex())
    add(dtype,'control-recovery',recipe,'resource-recovery-reference')
    if dtype in (5,6):
        for label,stride in (('dense',1),('gapped',2)):
            recipe=base.operand(dtype,[65536],[stride],words=(0,))
            raw=bytearray.fromhex(recipe['physical_hex'])
            for word in range(65536):
                at=2*(recipe['offset']+stride*word);raw[at:at+2]=word.to_bytes(2,'little')
            recipe['physical_hex']=raw.hex()
            add(dtype,'all16-'+label,recipe,'all-65536-encodings')
    if dtype==1:
        for label,stride in (('dense',1),('gapped',2),('zero',0)):
            add(dtype,'all-byte-bool-'+label,base.operand(dtype,[256],[stride],words=tuple(range(256))),'all-256-bool-bytes')
