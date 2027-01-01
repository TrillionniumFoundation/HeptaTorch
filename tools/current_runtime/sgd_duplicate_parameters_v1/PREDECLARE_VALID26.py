#!/usr/bin/env python3
"""Predeclare legal same-group SGD occurrence tests before either implementation runs."""
import hashlib,json,math,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def bits(value,code):
 if code==0:return struct.unpack("<I",struct.pack("<f",value))[0]
 if code==4:return struct.unpack("<Q",struct.pack("<d",value))[0]
 if code==5:return struct.unpack("<H",struct.pack("<e",value))[0]
 if code==6:return struct.unpack("<I",struct.pack("<f",value))[0]>>16
 raise AssertionError(code)
def tensor(name,dtype,rank,layout="dense",gradient_defined=True):
 shape=[]if rank==0 else[1]*(rank-1)+[2]
 if layout=="empty":shape=[1]*(rank-1)+[0]
 count=math.prod(shape);strides=[]if rank==0 else[2]*(rank-1)+[1];offset=0
 if layout=="gapped"and rank: strides=[4]*(rank-1)+[2];offset=1
 extent=0 if not count else offset+sum((size-1)*stride for size,stride in zip(shape,strides))+1
 def role(values):
  storage=[bits(13.0,dtype)]*extent
  logical=[bits(values[i%len(values)],dtype)for i in range(count)]
  for i,word in enumerate(logical):storage[offset+(i*strides[-1]if rank else 0)]=word
  return dict(storage_bits=storage,logical_bits=logical,strides=strides,storage_offset=offset)
 gradient_strides=[]if rank==0 else[2]*(rank-1)+[1]
 grad=dict(storage_bits=[bits(x,dtype)for x in([0.25,-0.5][:count]if rank else[0.25])],logical_bits=[bits(x,dtype)for x in([0.25,-0.5][:count]if rank else[0.25])],strides=gradient_strides,storage_offset=0)
 if not count:grad["storage_bits"]=grad["logical_bits"]=[]
 return dict(name=name,dtype=dtype,shape=shape,parameter=role([1.25,-0.75]),gradient=grad,gradient_defined=gradient_defined)
def config(kind):
 d=dict(lr=0.125,momentum=0.0,dampening=0.0,weight_decay=0.0,nesterov=False,maximize=False,foreach=False,differentiable=False,fused=False)
 if kind==1:d["momentum"]=0.875
 if kind==2:d.update(momentum=0.75,dampening=0.25,weight_decay=0.125,maximize=True)
 if kind==3:d.update(momentum=0.75,weight_decay=0.125,nesterov=True)
 if kind==4:d.update(momentum=0.875,weight_decay=0.25)
 return d
stages=["initial","step1","step2","loaded_checkpoint","step3_after_load","zero_false","zero_true","no_gradient_step","new_gradient","step4"]
cases=[]
for code in(0,4,5,6):
 for k,rank in enumerate((0,4,5,17,64)):
  cases.append(dict(case=len(cases),label="dtype%d-rank%d-duplicate-%d"%(code,rank,k),parameters=[tensor("p",code,rank,"gapped"if k==4 else"dense")],groups=[dict(occurrences=["p","p"],named=False,config=config(k))],add_group=None,stage_order=stages))
cases.append(dict(case=len(cases),label="interleaved-p-q-p",parameters=[tensor("p",0,5),tensor("q",0,5)],groups=[dict(occurrences=["p","q","p"],named=False,config=config(2))],add_group=None,stage_order=stages))
cases.append(dict(case=len(cases),label="mixed-F32-BF16-p-q-p-q",parameters=[tensor("p",0,5),tensor("q",6,5)],groups=[dict(occurrences=["p","q","p","q"],named=False,config=config(3))],add_group=None,stage_order=stages))
cases.append(dict(case=len(cases),label="named-add-group-F64-Half",parameters=[tensor("p",4,17),tensor("q",5,4)],groups=[dict(occurrences=["p","p"],named=True,config=config(1))],add_group=dict(occurrences=["q","q"],named=True,config=config(4)),stage_order=["initial","after_add_group"]+stages[1:]))
cases.append(dict(case=len(cases),label="unique-control-F32-F64",parameters=[tensor("p",0,5),tensor("q",4,0)],groups=[dict(occurrences=["p","q"],named=False,config=config(1))],add_group=None,stage_order=stages))
cases.append(dict(case=len(cases),label="empty-BF16-rank5-duplicate",parameters=[tensor("p",6,5,"empty")],groups=[dict(occurrences=["p","p"],named=False,config=config(3))],add_group=None,stage_order=stages))
cases.append(dict(case=len(cases),label="initial-grad-None-F32-rank4-duplicate",parameters=[tensor("p",0,4,gradient_defined=False)],groups=[dict(occurrences=["p","p"],named=False,config=config(1))],add_group=None,stage_order=stages))
plan=dict(schema="heptatorch.sgd-duplicate.valid-public26-plan.v1",status="PREDECLARED_BEFORE_TORCH_AND_NATIVE",upstream_commit="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457",Torch_version="2.15.0+cpu",Torch_wheel_commit="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",cases=cases,total_cases=len(cases),total_stages=sum(len(c["stage_order"])for c in cases),damaged_Owner_or_malformed_wire_tests=False,arithmetic="Only the implementation's public SGD API; Python records metadata and exact bytes.",limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19))
raw=(json.dumps(plan,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();p=ROOT/"PREDECLARED_VALID26.json"
with p.open("xb")as f:assert f.write(raw)==len(raw)
assert p.read_bytes()==raw
print(json.dumps(dict(cases=26,stages=plan["total_stages"],plan=pin(raw))))

