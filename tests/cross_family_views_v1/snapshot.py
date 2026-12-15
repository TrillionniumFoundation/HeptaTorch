#!/usr/bin/env python3
"""Actual Torch public17 snapshots; no native implementation or model is imported."""
import itertools
def snapshot(x):
    raw=bytes(x.untyped_storage());w=x.element_size();shape=list(x.shape);strides=list(x.stride());offset=x.storage_offset()
    logical=b"".join(raw[(offset+sum(i*s for i,s in zip(ix,strides)))*w:(offset+sum(i*s for i,s in zip(ix,strides)))*w+w]for ix in itertools.product(*(range(n)for n in shape)))
    import torch
    return dict(shape=shape,strides=strides,numel=x.numel(),storage_offset=offset*w,storage_bytes=len(raw),version=x._version,
        requires_grad=int(x.requires_grad),is_leaf=x.is_leaf,grad_fn=None if x.grad_fn is None else type(x.grad_fn).__name__,
        physical_hex=raw.hex(),logical_hex=logical.hex(),contiguous=x.is_contiguous(),channels_last=x.is_contiguous(memory_format=torch.channels_last),
        dtype=str(x.dtype),element_width=w,is_view=x._is_view(),base_is_none=x._base is None)
def make(torch,g):
    raw=bytearray.fromhex(g["physical_hex"]);dtype={5:torch.float16,6:torch.bfloat16}[g["dtype"]]
    root=torch.frombuffer(raw,dtype=dtype)
    value=torch.as_strided(root,g["shape"],g["strides"],g["storage_offset_elements"]).detach()
    assert bytes(value.untyped_storage())==bytes(raw)
    return value
def images(values):return {n:snapshot(v)for n,v in values.items()}
def relations(values):
    return {a+"--"+b:dict(same_tensor=values[a]is values[b],same_storage=values[a].untyped_storage()._cdata==values[b].untyped_storage()._cdata,
                        left_version=values[a]._version,right_version=values[b]._version)for a,b in itertools.combinations(values,2)}

