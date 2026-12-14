#!/usr/bin/env python3
"""Deterministic where conversion-layout twelve input recipes; no torch import or execution."""
import hashlib,json,math
WIDTH={0:4,1:1,2:8,4:8,5:2,6:2}
WORDS={
 0:[0,0x80000000,0x3f800000,0xbf800000,0x7f800000,0xff800000,0x7fc01234,0x7fa54321],
 1:[0,1,2,7,128,255],
 2:[0,1,0xffffffffffffffff,0x7fffffffffffffff,0x8000000000000000,0x123456789abcdef0],
 4:[0,0x8000000000000000,0x3ff0000000000000,0xbff0000000000000,0x7ff0000000000000,0xfff0000000000000,0x7ff8000012345678,0x7ff0000087654321],
 5:[0,0x8000,0x3c00,0xbc00,0x7c00,0xfc00,0x7e35,0x7d25],
 6:[0,0x8000,0x3f80,0xbf80,0x7f80,0xff80,0x7fc5,0x7f95]}
def need(ok,message):
 if not ok:raise ValueError(message)
def cstrides(shape):
 out=[];step=1
 for size in reversed(shape):
  out.append(step);step*=max(1,size)
 return list(reversed(out))
def recipe(dtype,shape,strides=None,offset=0,*,raw_bool=False,condition=False,truth=None,salt=0):
 shape=list(shape);strides=cstrides(shape)if strides is None else list(strides)
 need(dtype in WIDTH and len(shape)==len(strides)<=64,"recipe dtype/rank")
 need(all(type(n)is int and 0<=n<=262144 for n in shape),"recipe sizes")
 need(all(type(n)is int and 0<=n<2**63 for n in strides)and type(offset)is int and 0<=offset<2**63,"recipe stride/offset")
 count=math.prod(shape);need(count<=16777216,"recipe numel")
 physical=max(1,offset+1 if count==0 else offset+sum((n-1)*s for n,s in zip(shape,strides))+1)
 need(physical<=65536,"bounded diagnostic backing")
 if condition:
  need(dtype==1,"Bool condition")
  words=([truth]if truth is not None else([0,2,255,128,7,1]if raw_bool else[0,1,1,0,1,0]))
 elif dtype==1 and not raw_bool:words=[0,1,1,0]
 else:words=WORDS[dtype]
 raw=b"".join(words[(i+salt)%len(words)].to_bytes(WIDTH[dtype],"little")for i in range(physical))
 return dict(dtype=dtype,shape=shape,strides=strides,storage_offset_elements=offset,requires_grad=False,backing_hex=raw.hex(),backing_bytes=len(raw),backing_sha256=hashlib.sha256(raw).hexdigest(),construction="frombuffer bytearray -> as_strided -> detach; no clone/cast before observation")
def rows():
 result=[]
 def add(label,condition,left,right):
  index=len(result)
  result.append(dict(index=index,label=label,operation="where.self",domain="new_conversion_layout_observation_only",condition=condition,self=left,other=right,observations_only=True))
 for source,target in((0,4),(2,0)):
  label="convert%d-to%d/"%(source,target)
  add(label+"gapped-C-offset",recipe(1,[2,3],condition=True),recipe(source,[2,3],[8,2],1,salt=1),recipe(target,[2,3],salt=3))
  add(label+"gapped-transposed-offset",recipe(1,[2,3],[1,2],condition=True),recipe(source,[2,3],[2,7],1,salt=1),recipe(target,[2,3],[1,2],salt=3))
  add(label+"converted-other-gapped-C",recipe(1,[2,3],[1,2],condition=True),recipe(target,[2,3],salt=3),recipe(source,[2,3],[8,2],1,salt=1))
  add(label+"zero-stride-three-way-broadcast",recipe(1,[2,1,3],condition=True),recipe(source,[2,3],[0,1],salt=1),recipe(target,[1,2,1],salt=3))
  add(label+"positive-overlap-equal-strides",recipe(1,[2,3],[1,2],condition=True),recipe(source,[2,3],[1,1],1,salt=1),recipe(target,[2,3],[1,2],salt=3))
  add(label+"empty-offset-noncanonical-strides",recipe(1,[2,0,3],condition=True),recipe(source,[2,0,3],[9,3,1],2,salt=1),recipe(target,[1,0,1],salt=3))
 need(len(result)==12 and[r["index"]for r in result]==list(range(12)),"exact twelve input order")
 need(len({r["label"]for r in result})==12,"unique labels")
 return result
def canonical_rows():
 return(json.dumps(rows(),sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False)+"\n").encode()
def census():
 values=rows();raw=canonical_rows()
 return dict(schema="heptatorch.where1512.conversion-layout12.inactive-recipes.v1",cases=len(values),rows_bytes=len(raw),rows_sha256=hashlib.sha256(raw).hexdigest(),domains={d:sum(r["domain"]==d for r in values)for d in sorted({r["domain"]for r in values})},oracle_executed=False,expectations_frozen=False)
if __name__=="__main__":
 print(json.dumps(census(),sort_keys=True))
