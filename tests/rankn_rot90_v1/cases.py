"""Frozen inputs for native rot90; this module does not execute Torch or HIA."""
import hashlib
import itertools
import json
import math

DTYPES = {0:("float32",4),1:("bool",1),2:("int64",8),4:("float64",8),5:("float16",2),6:("bfloat16",2)}
WORDS = {
 0:(0,0x80000000,0x3f800000,0xbf800000,0x7f800000,0x7fc01234,0x7f800001),
 1:(0,1,2,255,128,3),
 2:(0,1,(1<<63)-1,1<<63,(1<<64)-1,17),
 4:(0,1<<63,0x3ff0000000000000,0x7ff0000000000000,0x7ff8000000001234,0x7ff0000000000001),
 5:(0,0x8000,0x3c00,0x7c00,0x7e35,0x7c01),
 6:(0,0x8000,0x3f80,0x7f80,0x7fc5,0x7f81)}
MIN, MAX = -(1<<63), (1<<63)-1
CASE_COUNT = 6688
POPULATION_SHA256 = "8eccec6ba901c544f8356edc85686a70f181708e53032159dd814e3fded01830"

def canonical(value):
 return json.dumps(value,sort_keys=True,separators=(",",":"))

def digest(value):
 return hashlib.sha256(canonical(value).encode()).hexdigest()

def contiguous(shape):
 strides, step = [0]*len(shape), 1
 for axis in reversed(range(len(shape))):
  strides[axis] = step
  step *= max(shape[axis],1)
 return strides

def source(dtype, shape, strides=None, offset=1, words=None, phase=0):
 shape = list(shape)
 strides = contiguous(shape) if strides is None else list(strides)
 span = 1 + sum((n-1)*s for n,s in zip(shape,strides)) if math.prod(shape) else 0
 storage = offset + span + 2
 pattern = WORDS[dtype] if words is None else words
 width = DTYPES[dtype][1]
 raw = b"".join(pattern[(i+phase)%len(pattern)].to_bytes(width,"little") for i in range(storage))
 return dict(dtype=dtype,shape=shape,strides=strides,offset=offset,storage_elements=storage,physical_hex=raw.hex())

def base_shape(rank):
 return [] if not rank else [3] if rank == 1 else [2]+[1]*(rank-2)+[3]

def layouts():
 return [
  ("dense",[3,5],[5,1],2),
  ("transpose",[5,3],[1,5],1),
  ("gapped",[3,4],[11,2],2),
  ("overlap",[3,4],[1,1],1),
  ("broadcast-first",[3,4],[0,1],1),
  ("broadcast-last",[3,4],[1,0],2),
  ("zero-strides",[3,4],[0,0],1),
  ("singletons",[1,1],[MAX,0],2),
  ("singleton-middle",[2,1,3],[3,MAX,1],0),
  ("singleton-permutation",[2,1,3],[1,99,2],1),
  ("empty-first",[0,3],[17,5],1),
  ("empty-last",[3,0],[MAX,1],1),
  ("empty-middle",[2,0,3],[12,MAX,1],1),
  ("permutation3",[2,3,4],[1,8,2],0),
  ("channels-last",[2,3,2,2],[12,1,6,3],1),
  ("channels-singletons",[1,3,1,2],[0,1,29,3],1),
  ("channels-gapped",[2,3,2,2],[26,1,12,6],1),
  ("channels-overlap",[2,3,2,2],[9,1,6,3],1),
  ("channels-last3d",[2,2,2,2,2],[16,1,8,4,2],1),
  ("rank8-gapped",[2,1,2,1,1,1,1,3],[33,0,5,97,2,0,3,1],1),
  ("empty-rank64",[1]*31+[0]+[1]*32,[MAX]*64,1),
  ("singleton-rank64",[1]*64,[0,MAX]*32,1)]

def pairs(rank):
 if rank <= 5:
  values = list(itertools.combinations(range(rank),2)) + [(1,0),(0,-1),(-1,-rank)]
 else:
  values = [(0,rank//2),(rank//2,rank-1),(rank-1,0),(0,-1),(-1,-rank)]
 return list(dict.fromkeys(values))

def cases():
 rows=[]
 def add(label, value, k, dims):
  rows.append(dict(id=label,input=value,k=k,dims=list(dims),retained_view=bool(len(rows)%2)))
 for dtype in DTYPES:
  for rank in range(65):
   for k in (0,1,2,3):
    add(f"d{dtype}:rank{rank}:k{k}",source(dtype,base_shape(rank),phase=rank),k,[0,-1])
  for rank in (2,5,64):
   for k in (MIN,MIN+1,MIN+2,MAX,MAX-1,MAX-2,-9,9,(1<<32)+3,-(1<<32)-3):
    add(f"d{dtype}:extreme-rank{rank}:k{k}",source(dtype,base_shape(rank),phase=rank),k,[0,-1])
  for label,shape,strides,offset in layouts():
   for number,dims in enumerate(pairs(len(shape))):
    for k in (0,1,2,3):
     add(f"d{dtype}:{label}:p{number}:k{k}",source(dtype,shape,strides,offset),k,dims)
  for rank in (0,1,2,5,64):
   invalid = [(),(0,),(0,1,2),(0,0),(0,-rank),(rank,0),(-rank-1,0),(MIN,MAX)]
   for number,dims in enumerate(dict.fromkeys(invalid)):
    for k in (0,1,MIN):
     add(f"d{dtype}:invalid-rank{rank}:p{number}:k{k}",source(dtype,base_shape(rank)),k,dims)
  for label,shape in (("dimension",[0,262145]),("prefix",[0]+[262144]*4)):
   for k in (0,1,2,3):
    add(f"d{dtype}:profile-{label}:k{k}",source(dtype,shape,[0]*len(shape)),k,[0,-1])
   add(f"d{dtype}:profile-{label}:invalid-dimension",source(dtype,shape,[0]*len(shape)),MIN,[0,len(shape)])
 for byte in range(256):
  for k in (0,1,2,3):
   add(f"raw-bool-byte{byte}:k{k}",source(1,[2,3],[3,1],words=(byte,)),k,[0,1])
 for extent in (0,1,2,31,32,33,63,64,65):
  for label,shape,strides in (("dense",[3,extent],[max(extent,1),1]),
                              ("transpose",[extent,3],[1,max(extent,1)]),
                              ("broadcast",[3,extent],[0,1])):
   for k in (0,1,2,3):
    add(f"raw-bool-{label}-{extent}:k{k}",source(1,shape,strides),k,[0,1])
 if len({r["id"] for r in rows}) != len(rows):
  raise ValueError("unique frozen input identities")
 if CASE_COUNT and (len(rows)!=CASE_COUNT or digest(rows)!=POPULATION_SHA256):
  raise ValueError("entire frozen rot90 population changed")
 return rows

def logical(row):
 if not math.prod(row["shape"]):
  return b""
 raw, width = bytes.fromhex(row["physical_hex"]), DTYPES[row["dtype"]][1]
 return b"".join(raw[(row["offset"]+sum(i*s for i,s in zip(coord,row["strides"])))*width:
                    (row["offset"]+sum(i*s for i,s in zip(coord,row["strides"])))*width+width]
                 for coord in itertools.product(*(range(n) for n in row["shape"])))

def coverage(rows):
 return dict(cases=len(rows),dtype_ids=sorted({r["input"]["dtype"] for r in rows}),
  input_ranks=sorted({len(r["input"]["shape"]) for r in rows}),
  k_residues=sorted({r["k"]%4 for r in rows}),
  minimum_signed_k_cases=sum(r["k"]==MIN for r in rows),
  maximum_signed_k_cases=sum(r["k"]==MAX for r in rows),
  empty_cases=sum(not math.prod(r["input"]["shape"]) for r in rows),
  retained_input_view_cases=sum(r["retained_view"] for r in rows),
  all_256_bool_bytes=True,middle_axes_included=True,raw_ieee_and_integer_bits=True,
  literal_argument_outcome_separate_from_native_domain=True)
