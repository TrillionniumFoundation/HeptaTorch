#!/usr/bin/env python3
"""Every original CELU case in its original suite/order with exact raw64 alpha."""
import hashlib,importlib.util,json,math,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
STUDIES={
 "main":("reference_study.py","02561b6fc5a965ee7748810f8f809d9ab96a5c9c64a5a095c65bad2ee1cce82f",1360,"f3b5ea6eb27f9c8f75b0662f73eadd25d43cd02a8c09fb6b5c74928174cec96b"),
 "empty":("reference_empty.py","288fd5ca7d486b93302dbd254f19f915148cf02c004b528e65fed59a70c03d76",128,"c51786e8899607939f8d9fd1a08a1f21ca3be109500d2fbd5ced9376175fb714"),
 "reciprocal":("reference_reciprocal.py","00685f99cdd3a92d001ef839a5d7a98978949efb2d317780c5de4c44aa490ce3",112,"39f653d2d42291ec8c5fbbdb054f50359f5b57002d3692b3d78b33bea796a5db"),
 "priority":("reference_priority.py","03cbd594e733aed1f54ff747a54e5de9dfbfdb2e15a69624419983ba95a6c36a",12,"edf1ef6cc300b0d507d3755965de342cda32ae05490e38ae13c8bd967002a37e")}
_MODULES={}
def digest(value):
 return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def study(name):
 if name not in _MODULES:
  filename,pin,_,_=STUDIES[name];path=HERE/filename;raw=path.read_bytes()
  assert hashlib.sha256(raw).hexdigest()==pin
  spec=importlib.util.spec_from_file_location("celu_original_"+name,path);module=importlib.util.module_from_spec(spec)
  exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__);_MODULES[name]=module
 return _MODULES[name]
def original_specifications(name):
 rows=study(name).specifications();_,_,count,pin=STUDIES[name]
 raw=(json.dumps(rows,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 assert len(rows)==count and hashlib.sha256(raw).hexdigest()==pin
 return rows
def storage(shape,strides,offset,pattern):
 size=math.prod(shape);extent=offset+1+(sum((n-1)*s for n,s in zip(shape,strides)) if size else 0)
 assert extent>=1 and len(shape)==len(strides) and all(s>=0 for s in strides)
 return extent,b"".join(struct.pack("<I",pattern[i%len(pattern)]) for i in range(extent)).hex()
def encode(index,name,original_index,row):
 extent,raw=storage(row["shape"],row["strides"],row["offset"],row["input_words"])
 seed_extent,seed_raw=storage(row["shape"],row["seed_strides"],row["seed_offset"],row["seed_words"])
 assert type(row["alpha_word"]) is int and 0<=row["alpha_word"]<1<<64
 return dict(index=index,study=name,original_index=original_index,original=row,alpha_word=row["alpha_word"],
 family=row["kind"],shape=row["shape"],input_strides=row["strides"],input_offset=row["offset"],
 root_shape=[extent],root_hex=raw,output_shape=row["shape"],seed_strides=row["seed_strides"],
 seed_offset=row["seed_offset"],seed_extent=seed_extent,seed_root_hex=seed_raw,
 direct_leaf=True,leaf_mode="view",requires_grad=True)
def cases():
 result=[]
 for name in ("main","empty","reciprocal"):
  for index,row in enumerate(original_specifications(name)):result.append(encode(len(result),name,index,row))
 assert len(result)==1600 and [x["index"] for x in result]==list(range(1600))
 return result
def priority_cases():
 rows=[encode(i,"priority",i,row) for i,row in enumerate(original_specifications("priority"))]
 assert len(rows)==12 and sum(x["original"]["mutation"]=="saved-input" for x in rows)==4
 return rows
def summary(rows=None):
 rows=cases() if rows is None else rows
 return dict(cases=1600,full_success_cases=1224,forward_parameter_refusals=336,
 backward_parameter_refusals_after_successful_forward=40,first_backwards=1224,repeat_backwards=1224,
 actual_matrix_backward_transactions=2488,priority_cases=12,saved_version_priority_refusals=4,
 priority_backward_parameter_refusals=8,actual_all_backward_transactions=2500,
 ranks=sorted({len(r["shape"]) for r in rows}),direct_leaf_cases=len(rows),
 families={name:sum(r["family"]==name for r in rows) for name in sorted({r["family"] for r in rows})},
 studies={name:sum(r["study"]==name for r in rows) for name in ("main","empty","reciprocal")},
 frozen_original_cases=1612,parameter_encoding="exact_original_raw_u64_F64_alpha")
