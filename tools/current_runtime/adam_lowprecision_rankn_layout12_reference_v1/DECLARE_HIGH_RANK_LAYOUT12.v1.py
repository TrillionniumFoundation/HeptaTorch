#!/usr/bin/env python3
"""Predeclare lawful high-rank layout cases without reading any candidate output."""
import argparse,hashlib,itertools,json,math,struct
from pathlib import Path
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19)
STAGES=['initial','step1','step2','zero_false','zero_true','no_gradient_step','new_gradient','loaded_checkpoint','step3_after_load']
def need(v,m):
 if not v:raise ValueError(m)
def bits(value,code):
 if code==5:return struct.unpack('<H',struct.pack('<e',value))[0]
 w=struct.unpack('<I',struct.pack('<f',value))[0];need(w&65535==0,'exact BF16 representable predeclared value');return w>>16
def indices(shape,strides,offset):
 return [offset+sum(i*s for i,s in zip(x,strides)) for x in itertools.product(*(range(n)for n in shape))]
def storage(shape,strides,offset,count,code,role):
 values=[1.0,-1.0,2.0,0.5,-0.5,3.0,0.25,-2.0] if role=='parameter' else [0.5,-0.25,0.125,0.75,-0.5,0.25,-0.125,1.0]
 words=[bits(values[i%len(values)],code) for i in range(count)]
 at=indices(shape,strides,offset);need(len(at)==math.prod(shape) and all(0<=i<count for i in at),'every ordinary storage address initialized')
 if role=='parameter':need(len(set(at))==len(at),'parameter is nonoverlapping')
 return dict(storage_bits=words,logical_bits=[words[i]for i in at],storage_offset=offset,strides=strides)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();need(not a.output.exists(),'new immutable plan')
 cases=[]
 for code in (5,6):
  for optimizer in ('Adam','AdamW'):
   for rank in (5,17,64):
    if rank==5 and optimizer=='AdamW':
     shape=[1]*(rank-2)+[2,0];pstrides=[1]*rank;gstrides=[1]*rank;po=go=pn=gn=0;layout='empty ordinary leaf'
    elif rank==5:
     shape=[1]*(rank-2)+[2,3];pstrides=[6]*(rank-2)+[1,2];gstrides=[6]*(rank-2)+[3,1];po=go=1;pn=gn=8;layout='dense transpose parameter and row-major gradient'
    elif rank==17 and optimizer=='Adam':
     shape=[1]*(rank-2)+[2,3];pstrides=[29+i for i in range(rank-2)]+[8,2];gstrides=[0]*(rank-2)+[0,1];po=go=1;pn=15;gn=5;layout='gapped parameter and broadcast gradient'
    elif rank==17:
     shape=[1]*(rank-2)+[2,3];pstrides=[6]*(rank-2)+[3,1];gstrides=[6]*(rank-2)+[1,2];po=go=1;pn=gn=8;layout='row-major parameter and dense transpose gradient'
    elif optimizer=='Adam':
     shape=[1]*(rank-1)+[17];pstrides=[17]*(rank-1)+[1];gstrides=[0]*(rank-1)+[2];po=1;go=0;pn=19;gn=34;layout='seventeen-element vector tail with gapped gradient'
    else:
     shape=[1]*(rank-2)+[3,17];pstrides=[51]*(rank-2)+[1,3];gstrides=[0]*(rank-2)+[0,1];po=go=1;pn=53;gn=19;layout='dense transpose parameter with broadcast gradient and vector tail'
    cfg=dict(lr=0.125,betas=[0.5,0.75],eps=0.03125,weight_decay=0.03125,amsgrad=True,foreach=False,maximize=rank!=5,capturable=False,differentiable=False,fused=False)
    if optimizer=='Adam':cfg['decoupled_weight_decay']=False
    case=dict(case=len(cases),label=('Half'if code==5 else'BFloat16')+'-'+optimizer+'-rank'+str(rank)+'-layout',dtype=code,rank=rank,shape=shape,layout=layout,optimizer=optimizer,config=cfg,parameter=storage(shape,pstrides,po,pn,code,'parameter'),gradient=storage(shape,gstrides,go,gn,code,'gradient'))
    cases.append(case)
 need(len(cases)==12 and {c['rank']for c in cases}=={5,17,64},'complete rank/dtype/optimizer product')
 plan=dict(schema='heptatorch.adam-lowprecision.predeclared-legal-rankn-layout12.v1',dtype_codes=[5,6],ranks=[5,17,64],cases=cases,stage_order=STAGES,fixed_original_limits=LIMITS,ordinary_valid_Tensor_API_only=True,damaged_Owner_or_malformed_wire=False,independent_of_observed_candidate_outputs=True,application_qualification=False,status='PREDECLARED_ONLY_NO_TORCH_OR_NATIVE_EXECUTION')
 raw=(json.dumps(plan,indent=2,sort_keys=True)+'\n').encode()
 with a.output.open('xb')as f:need(f.write(raw)==len(raw),'complete create-only plan')
 need(a.output.read_bytes()==raw,'complete written readback')
 print(json.dumps(dict(status=plan['status'],cases=12,stages=108,ranks=[5,17,64],bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),sort_keys=True))
if __name__=='__main__':main()
