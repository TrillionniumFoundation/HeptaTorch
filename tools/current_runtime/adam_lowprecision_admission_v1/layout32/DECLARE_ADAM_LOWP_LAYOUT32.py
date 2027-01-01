#!/usr/bin/env python3
"""Predeclare lawful low-precision Adam layouts and values before candidate observations."""
import hashlib,itertools,json,math
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 layouts=[
 ("row31",[31],[1],[1],0),
 ("row32",[32],[1],[1],0),
 ("row33",[33],[1],[1],0),
 ("transpose2x17",[2,17],[1,2],[17,1],0),
 ("gapped2x17",[2,17],[35,2],[1,2],1),
 ("singleton-permutation",[2,1,3,6],[1,0,2,6],[18,18,6,1],0),
 ("broadcast-gradient",[2,17],[17,1],[0,1],0),
 ("empty-rank4",[2,0,3,4],[12,12,4,1],[12,12,4,1],0)]
 plan=dict(schema="heptatorch.adam-lowprecision.predeclared-layout32.v1",ordinary_valid_Tensor_API_only=True,damaged_Owner_or_malformed_wire=False,independent_of_observed_candidate_outputs=True,dtype_codes=[5,6],ranks=[1,2,4],fixed_original_limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19),stage_order=["initial","step1","step2","zero_false","zero_true","no_gradient_step","new_gradient","loaded_checkpoint","step3_after_load"],cases=[])
 for opt in ("Adam","AdamW"):
  for dtype in (5,6):
   for i,(label,shape,ps,gs,po) in enumerate(layouts):
    if dtype==5:
     pp=[0x3c00,0xc000,0x3800,0xbc00,0x0400,0x0001,0x8000,0]
     gp=[0x3400,0xb800,0x3c00,0xbc00,0x0400,0x0001,0,0x8000]
     special=[0x7c00,0xfc00,0x7e01,0xfe03]
     hole=0x3555
    else:
     pp=[0x3f80,0xc000,0x3f00,0xbf80,0x0080,0x0001,0x8000,0]
     gp=[0x3e80,0xbf00,0x3f80,0xbf80,0x0080,0x0001,0,0x8000]
     special=[0x7f80,0xff80,0x7fc1,0xffc3]
     hole=0x3eab
    if i in (1,2,4,6):pp=pp+special;gp=gp+list(reversed(special))
    def spec(strides,offset,pattern):
     coords=list(itertools.product(*(range(n)for n in shape)))
     indices=[offset+sum(c*s for c,s in zip(co,strides))for co in coords]
     extent=max(indices)+1 if indices else 0
     words=[hole]*extent
     for at in sorted(set(indices)):words[at]=pattern[at%len(pattern)]
     return dict(strides=strides,storage_offset=offset,storage_bits=words,logical_bits=[words[at]for at in indices])
    cfg=dict(lr=0.03125,betas=[0.9,0.999],eps=1e-8,weight_decay=0.03 if opt=="AdamW"or i in(3,4,5,6)else 0.0,amsgrad=bool(i%2),maximize=i in(2,3,4,5),foreach=False,capturable=False,differentiable=False,fused=False)
    if opt=="Adam":cfg["decoupled_weight_decay"]=False
    plan["cases"].append(dict(case=len(plan["cases"]),label=("Half"if dtype==5 else"BFloat16")+"-"+opt+"-"+label,optimizer=opt,dtype=dtype,rank=len(shape),shape=shape,layout=label,parameter=spec(ps,po,pp),gradient=spec(gs,0,gp),config=cfg,ordinary_special_values=i in(1,2,4,6)))
 assert len(plan["cases"])==32 and sum(len(plan["stage_order"])for c in plan["cases"])==288
 assert set(c["rank"]for c in plan["cases"])=={1,2,4}
 for c in plan["cases"]:
  assert len(c["parameter"]["logical_bits"])==len(c["gradient"]["logical_bits"])==math.prod(c["shape"])
  assert len(c["shape"])<=4 and all(n>=0 for n in c["shape"])
 raw=enc(plan);out=Path(__file__).with_name("PREDECLARED_ADAM_LOWP_LAYOUT32.json")
 with out.open("xb")as f:assert f.write(raw)==len(raw)
 assert out.read_bytes()==raw
 print(json.dumps(dict(status="PASS_PURE_PREDECLARATION_ONLY",cases=32,stages=288,plan=pin(raw),Torch_executed=False,HIA_or_native_executed=False)))
if __name__=="__main__":main()
