#!/usr/bin/env python3
"""Freeze literal finite CE/backward/owned-optimizer trajectories without Torch."""
import itertools,json,math,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
def literal(shape,values,dtype=0,requires=0):
    assert math.prod(shape)==len(values)
    raw=struct.pack("<"+("f" if dtype==0 else "q")*len(values),*values)
    return dict(shape=shape,dtype=dtype,requires=requires,raw_hex=raw.hex())
def generate():
    rows=[]
    for algorithm,amsgrad,reduction in itertools.product(("Adam","AdamW"),(False,True),(0,1,2)):
        name=algorithm.lower()+("-amsgrad" if amsgrad else "-ordinary")+"-"+{0:"none",1:"mean",2:"sum"}[reduction]
        cycles=[]
        for index,action in enumerate(("none","ce","zero_grad","none","ce","zero_grad","none","ce")):
            cycle=dict(index=index,action=action)
            if action=="ce":
                cycle["backward_opcode"]=58 if index==4 else 57
                cycle["seed"]=literal([2],{1:[.75,-.25],4:[-.5,.875],7:[1.25,.375]}[index]) if reduction==0 else literal([],[{1:1.25,4:-.5,7:.75}[index]])
            cycles.append(cycle)
        rows.append(dict(name=name,algorithm=algorithm,reduction=reduction,ignore_index=-100,scalar_mode="wire_f32",
            parameter=literal([2,3],[.2,-.4,.7,1.2,-.2,.05],requires=1),target=literal([2],[2,0],dtype=2),
            options=dict(lr=.003,betas=[.9,.999],eps=1e-8,weight_decay=.03,amsgrad=amsgrad,maximize=False),cycles=cycles,
            expected_updates=5,expected_snapshot_count=94 if amsgrad else 80))
    return dict(schema="heptatorch.ce-owned-optimizer.literal-matrix.v1",cases=rows,expected_case_count=12,expected_cycle_count=96,
        expected_forward_count=36,expected_backward_count=36,expected_update_count=60,expected_none_skip_count=36,expected_defined_zero_update_count=24,
        expected_snapshot_count=1044,original_tensor_fields=list(FIELDS),
        tolerance=dict(absolute=1e-6,relative=1e-5,signed_zero_exact=True,nan_equal=False),
        scope="CPU F32 contiguous learnable [2,3] logits, I64 [2] class targets, finite CE none/mean/sum, ordinary Adam/AdamW and AMSGrad; original fixed AVX2 single-thread reference.",
        fixed_torch_executed=False,native_executed=False,numerically_qualified=False,full_pytorch_rewrite_complete=False)
def main():
    raw=json.dumps(generate(),sort_keys=True,indent=2,allow_nan=False)+"\n"
    for root in (HERE,HERE/"reference",HERE/"native"):
        root.mkdir(exist_ok=True);(root/"cases.json").write_text(raw)
if __name__=="__main__":main()
