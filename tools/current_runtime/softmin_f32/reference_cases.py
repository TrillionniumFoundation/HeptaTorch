#!/usr/bin/env python3
"""Premesurement F32 softmin cases with explicit raw words, layouts and dim."""
import hashlib,json,math,struct
WIRE=65563
RESERVED_GRAPH=84
FINITE=[0xc1000000,0xbf800000,0x80000000,0,0x3dcccccd,0x3f000000,0x3f800000,0x40800000]
SPECIAL=[0xff800000,0xff7fffff,0xc47a0000,0x80800000,0x80000001,0x80000000,0,1,0x00800000,0x3f800000,0x7f7fffff,0x7f800000,0x7fc00123,0xffc00456,0x7f800001,0xff800001]
SEEDS=[0x3f800000,0xbf000000,0x40000000,0x80000000,0,0x3dcccccd,0x00800000,1]
SEED_SPECIAL=[0,0x80000000,0x3f800000,0xbf800000,0x7f800000,0xff800000,0x7fc00123,0xffc00456]
def contiguous(shape):
 out=[];step=1
 for n in reversed(shape):out.insert(0,step);step*=max(1,n)
 return out
def geometries():
 rows=[dict(name="scalar",shape=[],strides=[],offset=0)]
 for n in (0,1,2,7,8,9,15,16,17,31,32,33,64):
  rows.append(dict(name="vector-%d"%n,shape=[n],strides=[1],offset=1))
 rows += [dict(name=n,shape=s,strides=t,offset=o)for n,s,t,o in (
  ("matrix-c",[2,3],[3,1],1),("matrix-f",[2,3],[1,2],2),
  ("matrix-padded",[2,3],[10,2],3),("matrix-broadcast",[2,3],[0,1],1),
  ("wide-last",[2,33],[33,1],1),("wide-first",[33,2],[2,1],1),
  ("singleton-c",[2,1,3],[3,100,1],1),("singleton-f",[2,1,3],[1,100,2],1),
  ("singleton-gap",[2,1,3],[9,100,2],1),("rank3-c",[2,3,4],[12,4,1],1),
  ("rank3-f",[2,3,4],[1,2,6],1),("empty-inner",[2,0,3],[99,5,2],3),
  ("empty-first",[0,3],[3,1],2),("empty-last",[2,0],[1,2],1),
  ("rank4-c",[2,3,2,2],[12,4,2,1],2),("channels-last",[2,3,2,2],[12,1,6,3],1),
  ("rank4-f",[2,3,2,2],[1,2,6,12],3),("rank4-broadcast",[2,3,2,2],[0,1,0,3],2),
  ("rank4-padded",[2,3,2,2],[50,1,9,3],1),("rank4-empty",[2,3,0,2],[12,1,6,3],1))]
 return rows
def dimensions(shape):
 rank=len(shape)
 return [0,-1]if rank==0 else list(range(rank))+list(range(-rank,0))
def specifications():
 rows=[]
 def append(**r):r["index"]=len(rows);rows.append(r)
 for geometry in geometries():
  shape=geometry["shape"];strides=geometry["strides"]
  layouts=[("C",contiguous(shape)),("input",list(strides)),("broadcast",[0]*len(shape))]
  for dim in dimensions(shape):
   for label,words,seed in (("finite",FINITE,SEEDS),("special",SPECIAL,SEED_SPECIAL),("uniform",[0x3f000000],SEEDS)):
    for seed_label,seed_strides in layouts:
     append(kind="matrix",geometry=geometry["name"],shape=shape,strides=strides,offset=geometry["offset"],
      dimension=dim,dimension_u64=dim&((1<<64)-1),pattern=label,input_words=words,requires_grad=True,
      seed_layout=seed_label,seed_strides=seed_strides,seed_offset=1,seed_words=seed,expected_forward="success")
   append(kind="without-autograd",geometry=geometry["name"],shape=shape,strides=strides,offset=geometry["offset"],
    dimension=dim,dimension_u64=dim&((1<<64)-1),pattern="finite",input_words=FINITE,requires_grad=False,
    seed_layout="C",seed_strides=contiguous(shape),seed_offset=1,seed_words=SEEDS,expected_forward="success")
  rank=len(shape)
  for dim in sorted(set(([1,-2]if rank==0 else[rank,-rank-1])+[-(1<<63),(1<<63)-1])):
   append(kind="dimension-refusal",geometry=geometry["name"],shape=shape,strides=strides,offset=geometry["offset"],
    dimension=dim,dimension_u64=dim&((1<<64)-1),pattern="finite",input_words=FINITE,requires_grad=True,
    seed_layout="C",seed_strides=contiguous(shape),seed_offset=1,seed_words=SEEDS,expected_forward="refusal")
 return rows
ROLES=("input-version","output-version","saved-result-version","retained-repeat","freed-graph",
 "release-input","release-output-saved","no-grad","same-view-reforward","metadata-after-input-mutation",
 "gradfn-after-input-mutation")
def lifecycle_specifications():
 chosen=[g for g in geometries()if g["name"]in("vector-7","matrix-f","singleton-f","matrix-broadcast","empty-inner")]
 rows=[]
 for g in chosen:
  for dim in (len(g["shape"])-1,-1):
   for role in ROLES:
    rows.append(dict(index=len(rows),kind=role,geometry=g["name"],shape=g["shape"],strides=g["strides"],offset=g["offset"],
     dimension=dim,dimension_u64=dim&((1<<64)-1),input_words=FINITE,seed_words=SEEDS,seed_strides=contiguous(g["shape"]),seed_offset=1))
 return rows
def digest(rows):return hashlib.sha256((json.dumps(rows,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()).hexdigest()
def summary():
 rows=specifications();life=lifecycle_specifications()
 successful=sum(r["expected_forward"]=="success"for r in rows)
 backwards=sum(r["requires_grad"]and r["expected_forward"]=="success"for r in rows)
 return dict(cases=len(rows),successful_forwards=successful,forward_dimension_refusals=len(rows)-successful,
  direct_backwards=backwards,first_leaf_backwards=backwards,repeat_leaf_backwards=backwards,
  no_autograd_cases=successful-backwards,lifecycle_cases=len(life),lifecycle_roles=list(ROLES),
  actual_composition_graph=[20,6],reserved_graph_id=84,reserved_graph_used=False,wire=65563,
  implicit_dim_none_supported=False,dtype_override_supported=False,inplace_supported=False,
  native_executed=False)
