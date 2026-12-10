#!/usr/bin/env python3
"""All original RReLU inputs and explicit bounded native rejection cases."""
import hashlib,importlib.util,json,math,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL_CASES_SHA='0951cc242faf390423f3f8d00e98b3dcb8774d27b088fd2191017cff990a52aa'
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def load_local(name):
 p=HERE/(name+'.py');spec=importlib.util.spec_from_file_location('rrelu_qualification_'+name,p)
 module=importlib.util.module_from_spec(spec);exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),module.__dict__);return module
def original_specifications():
 rows=load_local('reference_cases').specifications()
 assert len(rows)==1826 and hashlib.sha256((json.dumps(rows,sort_keys=True,indent=2)+'\n').encode()).hexdigest()==ORIGINAL_CASES_SHA
 return rows
def storage(shape,strides,offset,pattern):
 extent=offset+1+(sum((n-1)*s for n,s in zip(shape,strides))if math.prod(shape)else 0)
 assert extent>=1 and len(shape)==len(strides)and all(s>=0 for s in strides)
 return extent,b''.join(struct.pack('<I',pattern[i%len(pattern)])for i in range(extent)).hex()
def encode(index,original_index,row):
 extent,raw=storage(row['shape'],row['strides'],row['offset'],row['input_words'])
 seed_extent,seed_raw=storage(row['shape'],row['seed_strides'],row['seed_offset'],row['seed_words'])
 return dict(index=index,original_index=original_index,original=row,family=row['kind'],training=row['training'],wire_training=int(row['training']),lower_word=row['lower_word'],upper_word=row['upper_word'],shape=row['shape'],input_strides=row['strides'],input_offset=row['offset'],root_shape=[extent],root_hex=raw,output_shape=row['shape'],seed_strides=row['seed_strides'],seed_offset=row['seed_offset'],seed_extent=seed_extent,seed_root_hex=seed_raw,direct_leaf=True,leaf_mode='view',requires_grad=True)
def classify(row):
 lower,upper=[struct.unpack('<d',struct.pack('<Q',row[k]))[0]for k in('lower_word','upper_word')]
 if not math.isfinite(lower)or not math.isfinite(upper)or lower>upper:return 'refusal'
 if row['training']and max(abs(lower),abs(upper))>3.4028234663852886e38:return 'refusal'
 if not row['training']:
  mean=(lower+upper)*.5
  if math.isfinite(mean)and abs(mean)>3.4028234663852886e38:return 'refusal'
 return 'success'
def cases():
 rows=[encode(0,i,r)for i,r in enumerate(original_specifications())if classify(r)=='success']
 for i,r in enumerate(rows):r['index']=i
 assert len(rows)==1754;return rows
def rejection_cases():
 rows=[]
 for i,row in enumerate(original_specifications()):
  if classify(row)=='refusal':
   item=encode(len(rows),i,row);item.update(dtype=0,expected_status=1,reference_parity_claimed=True);rows.append(item)
 assert len(rows)==72
 lo,hi=map(lambda x:struct.unpack('<Q',struct.pack('<d',x))[0],(.125,1/3))
 for training in(False,True):
  for dtype,width in((1,1),(2,8),(3,8),(4,8),(5,2),(6,2)):
   for shape in([[]]if dtype==3 else[[2],[0]]):
    rows.append(dict(index=len(rows),family='explicit-non-F32-boundary',dtype=dtype,shape=shape,root_hex=bytes(width*math.prod(shape)).hex(),training=training,wire_training=int(training),lower_word=lo,upper_word=hi,expected_status=7,reference_parity_claimed=False))
 for mode in(2,0x8000000000000000,0xffffffffffffffff):
  for shape in([2],[0]):
   rows.append(dict(index=len(rows),family='explicit-mode-boundary',dtype=0,shape=shape,root_shape=shape,root_hex=bytes(4*math.prod(shape)).hex(),input_strides=[1],input_offset=0,training=False,wire_training=mode,lower_word=lo,upper_word=hi,expected_status=1,reference_parity_claimed=False))
 assert len(rows)==100;return rows
def summary():
 rows=cases();return dict(cases=1754,original_reference_cases=1826,original_refusals=72,explicit_dtype_refusals=22,explicit_mode_refusals=6,rejection_cases=100,first_backwards=1754,repeat_backwards=1754,actual_seeded_backward_transactions=3508,ranks=sorted({len(r['shape'])for r in rows}),training_modes=[False,True],families={n:sum(r['family']==n for r in rows)for n in sorted({r['family']for r in rows})})
