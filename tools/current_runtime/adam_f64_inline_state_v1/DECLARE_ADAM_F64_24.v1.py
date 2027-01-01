#!/usr/bin/env python3
"""Declare normal independent F64 Adam/AdamW lifecycles and four retained F32 controls."""
import hashlib,json,math,struct
from pathlib import Path
OUT=Path(__file__).resolve().parent/"PREDECLARED_ADAM_F64_24.json"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def contiguous(shape):
 out=[];step=1
 for n in reversed(shape):out.append(step);step*=max(n,1)
 return list(reversed(out))
def make_role(shape,strides,offset,seed,code):
 count=math.prod(shape);length=offset+1+sum((n-1)*s for n,s in zip(shape,strides))if count else 0
 width,fmt=(4,"f")if code==0 else(8,"d");bits=[int.from_bytes(struct.pack("<"+fmt,seed[i%len(seed)]),"little")for i in range(length)]
 logical=[]
 for i in range(count):
  at=offset;k=i
  for n,s in reversed(list(zip(shape,strides))):at+=(k%n)*s;k//=n
  logical.append(bits[at])
 return dict(strides=list(strides),storage_offset=offset,storage_bits=bits,logical_bits=logical)
items=[
 ("Adam",[ ],"contiguous",False,False,0.0),
 ("Adam",[3],"contiguous",False,False,0.0),
 ("Adam",[2,3],"contiguous",False,False,0.03125),
 ("Adam",[1,2,3],"contiguous",False,True,0.03125),
 ("Adam",[1,1,2,3],"contiguous",False,False,0.0),
 ("AdamW",[],"contiguous",False,False,0.03125),
 ("AdamW",[3],"contiguous",False,True,0.03125),
 ("AdamW",[3,2],"transpose",False,False,0.03125),
 ("AdamW",[1,2,3],"gapped",False,False,0.03125),
 ("AdamW",[1,1,2,3],"contiguous",False,False,0.03125),
 ("Adam",[],"contiguous",True,False,0.0),
 ("Adam",[2,3],"contiguous",True,False,0.03125),
 ("Adam",[1,1,2,3],"contiguous",True,True,0.03125),
 ("AdamW",[],"contiguous",True,False,0.03125),
 ("AdamW",[3,2],"transpose",True,False,0.03125),
 ("AdamW",[1,1,2,3],"gapped",True,True,0.03125),
 ("Adam",[0],"empty",False,False,0.0),
 ("AdamW",[1,0,2,3],"empty",True,False,0.03125),
 ("Adam",[2,3],"broadcast-gradient",True,False,0.03125),
 ("AdamW",[1,1,2,3],"broadcast-gradient",False,True,0.03125),
 ("Adam",[],"contiguous",False,False,0.0),
 ("AdamW",[1,1,2,3],"contiguous",True,False,0.03125),
 ("Adam",[1,1,1,2,3],"contiguous",False,False,0.0),
 ("AdamW",[1]*62+[2,3],"contiguous",True,False,0.03125),
]
cases=[]
for i,(opt,shape,layout,ams,maximize,decay)in enumerate(items):
 code=4 if i<20 else 0;ps=contiguous(shape);gs=list(ps);po=go=0
 if layout=="transpose":ps=[1,3]
 elif layout=="gapped":ps=[20]*(len(shape)-2)+[7,2];po=1
 elif layout=="broadcast-gradient":gs=[0]*(len(shape)-1)+[1]
 cfg=dict(lr=0.01,betas=[0.9,0.99],eps=1e-8,weight_decay=decay,amsgrad=ams,maximize=maximize,foreach=False,capturable=False,differentiable=False,fused=False)
 if opt=="Adam":cfg["decoupled_weight_decay"]=False
 cases.append(dict(case=i,label=("F64"if code==4 else"F32-control")+"-"+opt+"-rank"+str(len(shape))+"-"+layout+("-amsgrad"if ams else""),dtype=code,optimizer=opt,shape=shape,layout=layout,parameter=make_role(shape,ps,po,[1.25,-2.0,0.75,3.5,-0.25,2.25],code),gradient=make_role(shape,gs,go,[0.5,-0.125,0.25,-0.375,0.0625,-0.5],code),config=cfg))
plan=dict(schema="heptatorch.adam-f64.predeclared-legal24.v1",fixed_original_limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19),stage_order=["initial","step1","step2","zero_false","zero_true","no_gradient_step","new_gradient","loaded_checkpoint","step3_after_load"],cases=cases,F64_cases=20,F32_controls=4,ordinary_valid_Tensor_API_only=True,damaged_Owner_or_malformed_wire=False,independent_of_observed_candidate_outputs=True)
raw=(json.dumps(plan,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with OUT.open("xb")as f:assert f.write(raw)==len(raw)
assert OUT.read_bytes()==raw
print(json.dumps(dict(path=str(OUT),**pin(raw),cases=24,stages=216)))
