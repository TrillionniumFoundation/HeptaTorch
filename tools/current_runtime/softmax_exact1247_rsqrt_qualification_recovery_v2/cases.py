#!/usr/bin/env python3
"""Frozen Rsqrt F32 word/layout, exponent sweep and Saved-result study; no candidate implementation."""
import hashlib,itertools,json,math,struct

def digest(value):
 return hashlib.sha256((json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()).hexdigest()
def cstrides(shape):
 out=[0]*len(shape);step=1
 for axis in reversed(range(len(shape))):out[axis]=step;step*=max(shape[axis],1)
 return out
def order_strides(shape,order):
 out=[0]*len(shape);step=1
 for axis in order:out[axis]=step;step*=max(shape[axis],1)
 return out
def layouts(shape):
 rank=len(shape);c=cstrides(shape);items=[('C',c),('F',order_strides(shape,range(rank))),
  ('gaps',[2*x for x in c]),('zero',[0]*rank),('overlap',[1]*rank),
  ('mixed-zero',[x if i%2 else 0 for i,x in enumerate(c)]),
  ('singleton17',[17 if n==1 else x for n,x in zip(shape,c)]),
  ('singleton0',[0 if n==1 else x for n,x in zip(shape,c)])]
 if rank==4:items.append(('channels-last',order_strides(shape,(1,3,2,0))))
 if rank>1:items.append(('rotated',order_strides(shape,tuple(range(1,rank))+(0,))))
 seen=set();result=[]
 for name,strides in items:
  key=tuple(strides)
  if key not in seen:result.append((name,strides));seen.add(key)
 return result
def f32bits(value):return int.from_bytes(struct.pack('<f',value),'little')
def word_pool():
 base=[0,0x80000000,1,2,0x007fffff,0x00800000,0x00800001,0x80000001,0x807fffff,0x80800000,
  0x3f000000,0xbf000000,0x3f800000,0xbf800000,0x40000000,0xc0000000,0x7f7fffff,0xff7fffff,
  0x7f800000,0xff800000,0x7fc00000,0xffc00000,0x7fc12345,0xffc54321,0x7f800001,0xff800001,0x7fa12345,0xffa54321]
 for value in (2.0**-24,2.0**-23,2.0**-12,-2.0**-24,-2.0**-23,-2.0**-12,
               -16.635532333438687426013570,88.72283172607421875,-20.0,-100.0,10.0,50.0):
  center=f32bits(value);base.extend((center-2,center-1,center,center+1,center+2))
 state=0x5a172c93
 for _ in range(96):
  state^=(state<<13)&0xffffffff;state^=state>>17;state^=(state<<5)&0xffffffff;state&=0xffffffff;base.append(state)
 return list(dict.fromkeys(base))
SEEDS=[0,0x80000000,0x3f800000,0xbf800000,0x3f000000,0xbf000000,1,0x80000001,0x7f800000,0xff800000,
       0x7fc13579,0xffc24680,0x7f800003,0xff800005]
def tensor_spec(shape,strides,words,phase,offset):
 count=math.prod(shape);size=0 if not count else offset+1+sum((n-1)*st for n,st in zip(shape,strides))
 # Nonempty prefix/suffix are fully fixed, even for zero-stride and overlapping views.
 size=max(size,offset+1)
 physical=[words[(phase+17*i)%len(words)] for i in range(size)]
 return dict(shape=list(shape),strides=list(strides),offset=offset,physical_words=physical)
def cases():
 out=[];pool=word_pool()
 def add(family,shape,xstr,gstr,xwords,gwords,phase=0,requires_grad=True):
  index=len(out);out.append(dict(index=index,family=family,requires_grad=requires_grad,
   input=tensor_spec(shape,xstr,xwords,phase,index%3),seed=tensor_spec(shape,gstr,gwords,phase+3,(index+1)%3)))
 # Every individual arithmetic input crosses every special seed as a scalar, with both raw words preserved.
 for word in pool:
  for seed in SEEDS:add('scalar-raw-cross',(),[],[],[word],[seed])
 shapes=[(n,) for n in list(range(34))+[47,48,49,63,64,65,127]]
 shapes += [(0,3),(3,0),(1,1),(1,3),(3,1),(2,3),(3,2),(2,8),(2,17),(3,16),(8,8),(1,32),(4,1)]
 shapes += [(1,2,3),(2,1,3),(2,3,1),(2,3,4),(1,1,1),(0,2,3),(2,0,3),(2,3,0),(2,3,17)]
 shapes += [(2,3,4,5),(1,3,1,4),(2,1,3,4),(2,3,1,1),(1,1,1,1),(0,3,2,2),(2,0,2,2),(2,3,0,2),(2,3,2,0),(1,3,2,17)]
 patterns=[(pool,SEEDS),
  ([0x7fc12345,0xffc54321,0x7f800001,0xff800001],[0xffc24680,0x7fc13579,0xff800005,0x7f800003]),
  ([0x7f800000,0xff800000,0x42b17217,0x42b17218,0xbf800000,0xc2000000],[0,0x80000000,0x7f800000,0xff800000]),
  ([0,0x80000000,0x33800000,0xb3800000,0xc1800000,0xc1880000],[0,0x80000000,0x3f800000,0xbf800000])]
 for shape in shapes:
  choices=layouts(shape)
  for xi,(xl,xs) in enumerate(choices):
   chosen=[choices[0],choices[(xi+1)%len(choices)],choices[-1]]
   seen=set()
   for gl,gs in chosen:
    if tuple(gs) in seen:continue
    seen.add(tuple(gs))
    for pi,(xwords,gwords) in enumerate(patterns):
     add('rank-layout-'+xl+'-'+gl+'-'+str(pi),shape,xs,gs,xwords,gwords,xi+pi)
  add('no-grad',shape,cstrides(shape),cstrides(shape),pool,SEEDS,7,False)
 # Every SIMD boundary also uses both-NaN operands with distinct payloads and all contiguous/stride2/zero combinations.
 for n in (1,7,8,9,15,16,17,31,32,33,63,64,65):
  for xs,gs in itertools.product(([1],[2],[0]),repeat=2):
   add('nan-priority-simd-boundary',(n,),xs,gs,patterns[1][0],patterns[1][1])

 # Exercise every binary32 finite exponent/sign at six mantissa boundaries.
 for sign in (0,0x80000000):
  for exponent in range(255):
   for mantissa in (0,1,0x3fffff,0x400000,0x7ffffe,0x7fffff):
    word=sign|(exponent<<23)|mantissa
    for seed in (0x3f800000,SEEDS[(exponent+mantissa)%len(SEEDS)]):
     add('all-exponent-mantissa-boundaries',(),[],[],[word],[seed])
 # Exact square and reciprocal transition neighbours, each in both sign domains.
 for exponent in range(-63,64):
  value=2.0**(2*exponent);center=f32bits(value)
  for delta in (-1,0,1):
   word=(center+delta)&0xffffffff
   for sign in (0,0x80000000):
    add('sqrt-power-two-neighbours',(),[],[],[word|sign],[0x3f800000])
 return out
def lifecycle_cases():
 result=[]
 for shape in ((),(0,),(8,),(9,),(2,3),(2,1,3),(1,3,1,4)):
  for role in ('input-mutation','output-mutation','input-and-output-mutation','seed-mutation','default-second','retained-repeat'):
   result.append(dict(index=len(result),role=role,shape=list(shape),input_words=[0x3f000000,0x3f800000,0x40000000,0x40800000,0x00800000,0x7f7fffff],
                      seed_words=[0x3f800000,0xbf800000,0,0x80000000]))
 return result
def summary(rows):
 return dict(cases=len(rows),backward_cases=sum(r['requires_grad'] for r in rows),
  forward_words=sum(math.prod(r['input']['shape']) for r in rows),
  direct_gradient_words=sum(math.prod(r['input']['shape']) for r in rows if r['requires_grad']),
  ranks=sorted(set(len(r['input']['shape']) for r in rows)),
  max_numel=max(math.prod(r['input']['shape']) for r in rows),word_inputs=len(word_pool()),
  exact_NaN_payload_and_signed_zero_comparison=True)
if __name__=='__main__':
 rows=cases();print(json.dumps(dict(summary=summary(rows),cases_sha256=digest(rows),lifecycle_cases=len(lifecycle_cases())),sort_keys=True))
