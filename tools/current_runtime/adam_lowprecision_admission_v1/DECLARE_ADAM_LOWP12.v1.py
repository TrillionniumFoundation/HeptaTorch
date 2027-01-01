#!/usr/bin/env python3
"""Predeclare lawful Half/BFloat16 Adam/AdamW input and lifecycle observations."""
import hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent/"PREDECLARED_ADAM_LOWP12.json"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
cases=[]
for opt in ("Adam","AdamW"):
 for dtype in (5,6):
  for rank in (0,4,5):
   parameter,gradient=(0x3c00,0x3800)if dtype==5 else(0x3f80,0x3f00)
   shape=[1]*rank;strides=[1]*rank
   cfg=dict(lr=0.125,betas=[0.5,0.75],eps=0.03125,weight_decay=0.03125 if rank==5 or opt=="AdamW"else 0.0,amsgrad=rank==4,maximize=rank==5,foreach=False,capturable=False,differentiable=False,fused=False)
   if opt=="Adam":cfg["decoupled_weight_decay"]=False
   def role(word):return dict(strides=strides,storage_offset=0,storage_bits=[word],logical_bits=[word])
   cases.append(dict(case=len(cases),label=("Half"if dtype==5 else"BFloat16")+"-"+opt+"-rank"+str(rank),optimizer=opt,dtype=dtype,rank=rank,shape=shape,layout="one-element-contiguous",parameter=role(parameter),gradient=role(gradient),config=cfg))
plan=dict(schema="heptatorch.adam-lowprecision.predeclared-legal12.v1",fixed_original_limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19),stage_order=["initial","step1","step2","zero_false","zero_true","no_gradient_step","new_gradient","loaded_checkpoint","step3_after_load"],cases=cases,dtype_codes=[5,6],ranks=[0,4,5],ordinary_valid_Tensor_API_only=True,damaged_Owner_or_malformed_wire=False,independent_of_observed_candidate_outputs=True)
b=(json.dumps(plan,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with OUT.open("xb")as f:assert f.write(b)==len(b)
assert OUT.read_bytes()==b
print(json.dumps(dict(path=str(OUT),**pin(b),cases=12,stages=108)))
