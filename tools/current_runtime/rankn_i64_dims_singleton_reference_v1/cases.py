#!/usr/bin/env python3
"""Independent new inputs only; expected results come exclusively from fixed Torch."""
import hashlib,json,struct
OPERATIONS=("sum","amin","amax")
def rows():
 g=dict(index=0,dtype=2,dtype_name="torch.int64",width=8,rank=2,shape=[3,1],strides=[0,0],offset=1,storage_elements=4,numel=3,layout="zero_stride",pattern="nonzero17",shape_case="unselected_three_selected_singleton",physical_hex=struct.pack("<4q",-(1<<63),17,-9,(1<<63)-1).hex())
 return [dict(index=i,geometry=dict(g),operation=name,dim=dict(kind="tuple",axes=[1],category="selected_singleton"),keepdim=False)for i,name in enumerate(OPERATIONS)]
def digest(values):return hashlib.sha256(json.dumps(values,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def census(values):return dict(cases=len(values),operations={name:sum(x["operation"]==name for x in values)for name in OPERATIONS},ranks=[2],shape=[3,1],strides=[0,0],axis=1,keepdim_false=3,independent_supplement=True,original135318_unchanged=True,original_selected96_unchanged=True,no_native_outputs_used_to_construct_inputs=True)
