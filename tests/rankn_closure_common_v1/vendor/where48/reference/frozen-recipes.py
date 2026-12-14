#!/usr/bin/env python3
"""Deterministic inactive where162 small-wheel recipes; no torch import or execution."""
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
 def add(label,condition,left,right,domain="bounded_candidate"):
  index=len(result)
  result.append(dict(index=index,label=label,operation="where.self",domain=domain,condition=condition,self=left,other=right,observations_only=True))
 for dtype in(0,1,2,4,5,6):
  add("dtype%d/all-C"%dtype,recipe(1,[2,3],condition=True),recipe(dtype,[2,3],salt=1),recipe(dtype,[2,3],salt=3))
  add("dtype%d/all-transposed-dense"%dtype,recipe(1,[2,3],[1,2],condition=True),recipe(dtype,[2,3],[1,2],salt=1),recipe(dtype,[2,3],[1,2],salt=3))
  add("dtype%d/scalar-condition-layout-priority"%dtype,recipe(1,[],condition=True,truth=1),recipe(dtype,[2,3],[1,2],salt=1),recipe(dtype,[2,3],salt=3))
  add("dtype%d/true-three-way-broadcast"%dtype,recipe(1,[2,1,3],condition=True),recipe(dtype,[1,4,1],salt=1),recipe(dtype,[2,4,3],[16,4,1],2,salt=3))
 add("rawBool65/canonical-condition",recipe(1,[65],condition=True),recipe(1,[65],raw_bool=True),recipe(1,[65],raw_bool=True,salt=3))
 add("rawBool65/noncanonical-condition",recipe(1,[65],condition=True,raw_bool=True),recipe(1,[65],raw_bool=True),recipe(1,[65],raw_bool=True,salt=3))
 add("rawBool65/all-false",recipe(1,[65],condition=True,truth=0),recipe(1,[65],raw_bool=True),recipe(1,[65],raw_bool=True,salt=2))
 add("rawBool65/all-true",recipe(1,[65],condition=True,truth=1),recipe(1,[65],raw_bool=True),recipe(1,[65],raw_bool=True,salt=2))
 add("rawBool2x65/transpose-and-outer-gap",recipe(1,[2,65],condition=True,raw_bool=True),recipe(1,[2,65],[1,2],raw_bool=True),recipe(1,[2,65],[70,1],3,raw_bool=True,salt=2))
 add("rawBool2x65/outer-gap-and-zero-stride",recipe(1,[2,65],[70,1],2,condition=True,raw_bool=True),recipe(1,[2,65],[0,1],raw_bool=True),recipe(1,[2,65],raw_bool=True,salt=2))
 alias_cond=recipe(1,[65],condition=True,raw_bool=True)
 add("rawBool65/condition-self-same-Tensor",alias_cond,dict(identity_of="condition"),recipe(1,[65],raw_bool=True,salt=2))
 add("rawBool65/all-three-same-Tensor",recipe(1,[65],condition=True,raw_bool=True),dict(identity_of="condition"),dict(identity_of="condition"))
 for rank in(5,8,16,32,64):
  shape=[1]*(rank-1)+[3]
  add("rank%d/broadcast-scalar"%rank,recipe(1,shape,[0]*(rank-1)+[1],condition=True),recipe(2,shape,salt=1),recipe(2,[],salt=3))
 add("empty/rank1-all-same",recipe(1,[0],condition=True),recipe(4,[0]),recipe(4,[0]))
 add("empty/middle-zero-scalar-other",recipe(1,[2,0,3],condition=True),recipe(5,[2,0,3]),recipe(5,[]))
 add("empty/leading-zero-permutation",recipe(1,[0,2,3],[1,1,2],condition=True),recipe(6,[0,2,3],[6,1,2]),recipe(6,[]))
 huge=[262144,262144,262144,262144,0]
 add("empty/huge-canonical-stride-boundary",recipe(1,huge,[0]*5,condition=True),recipe(2,huge,[0]*5),recipe(2,[]),"upstream_empty_stride_characterization")
 add("scalar/F32-bit-pattern",recipe(1,[],condition=True,truth=0),recipe(0,[],salt=1),recipe(0,[],salt=6))
 add("scalar/I64",recipe(1,[],condition=True,truth=1),recipe(2,[],salt=4),recipe(2,[],salt=3))
 add("scalar/rawBool",recipe(1,[],condition=True,truth=255),recipe(1,[],raw_bool=True,salt=4),recipe(1,[],raw_bool=True,salt=2))
 add("incompatible/condition-self",recipe(1,[2],condition=True),recipe(2,[3]),recipe(2,[3]),"upstream_operator_error_characterization")
 add("incompatible/other-last-dimension",recipe(1,[2,3],condition=True),recipe(2,[2,3]),recipe(2,[2,4]),"upstream_operator_error_characterization")
 add("promotion/F32-F64-outside-native",recipe(1,[2,3],condition=True),recipe(0,[2,3]),recipe(4,[2,3]),"outside_same_dtype_native_contract")
 add("promotion/I64-F32-outside-native",recipe(1,[2,3],condition=True),recipe(2,[2,3]),recipe(0,[2,3]),"outside_same_dtype_native_contract")
 need(len(result)==48 and[index["index"]for index in result]==list(range(48)),"full48 recipe order")
 need(len({r["label"]for r in result})==48,"unique labels")
 return result
def canonical_rows():
 return(json.dumps(rows(),sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False)+"\n").encode()
def census():
 values=rows();raw=canonical_rows()
 return dict(schema="heptatorch.where162.small48.inactive-recipes.v1",cases=len(values),rows_bytes=len(raw),rows_sha256=hashlib.sha256(raw).hexdigest(),domains={d:sum(r["domain"]==d for r in values)for d in sorted({r["domain"]for r in values})},oracle_executed=False,expectations_frozen=False)
if __name__=="__main__":
 print(json.dumps(census(),sort_keys=True))
