"""Supplemental raw-Bool clone paths; no numeric output model."""
import importlib.util,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE_PATH=HERE.parent/'inputs.py'
spec=importlib.util.spec_from_file_location('unchanged_clone_inputs',BASE_PATH)
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
ACTIONS={1:'clone'};OPCODES={1:185};digest=base.digest
def expected(r,action):
    assert action==1
    return dict(dtype='torch.bool',width=1,shape=list(r['shape']),numel=math.prod(r['shape']))
def cases():
    rows=[];words=(0,1,2,3,127,128,254,255)
    def add(name,shape,strides=None,values=words):
        r=base.operand(1,shape,strides,words=values)
        rows.append(dict(id=name,dtype=1,input=r,expected={'1':expected(r,1)}))
    for word in words:add('scalar-'+str(word),[],values=(word,))
    for count in (1,2,7,15,16,17,31,32,33,63,64,65,127,128,129,256):
        for stride in (0,1,2):add(f'vector-{count}-{stride}',[count],[stride])
        for word in words:add(f'broadcast-{count}-{word}',[count],[0],(word,))
    for number,shape in enumerate(([2,3],[3,2],[3,33],[33,3],[1,33],[33,1])):
        c=base.contiguous(shape);reverse=base.dense(shape,[1,0])
        for j,steps in enumerate((c,reverse,[2*s for s in c],[2*s for s in reverse],[1,1],[0,1],[1,0],[0,0])):
            add(f'layout-{number}-{j}',shape,steps)
    for rank in (4,8,64):
        shape=[2]+[1]*(rank-2)+[33];c=base.contiguous(shape)
        for j,steps in enumerate((c,base.dense(shape,list(reversed(range(rank)))),[2*s for s in c],[0]*rank)):
            add(f'highrank-{rank}-{j}',shape,steps)
    assert len(rows)==244 and len({r['id'] for r in rows})==244
    return rows
def coverage(rows):
    return dict(cases=len(rows),dtype_cases={'1':len(rows)},ranks=sorted({len(r['input']['shape']) for r in rows}),memory_format='torch.preserve_format',purpose='noncanonical Bool scalar/vector/tail/broadcast/overlap/permutation paths',output_bytes_oracle='actual fixed CPU Torch clone',python_clone_model_used=False,full_pytorch_rewrite_complete=False)
