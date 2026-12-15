#!/usr/bin/env python3
"""Freeze only finite input bytes and geometry; no Torch output expectations."""
import hashlib,json,struct,sys
from pathlib import Path
DTYPES={0:('float32',4),1:('bool',1),2:('int64',8),4:('float64',8),5:('float16',2),6:('bfloat16',2)}
GEOMETRIES=[
 ('scalar',[],[],2,5),
 ('rank1-overlap',[4],[0],2,7),
 ('rank4-holes',[2,1,2,1],[1,13,3,7],1,10),
 ('rank5-holes',[2,1,2,1,2],[9,0,3,0,1],2,20),
 ('rank64-singletons',[1]*61+[2,1,2],[0]*61+[3,17,1],1,8),
 ('empty-offset',[2,0,2,1,2],[20,17,4,9,1],23,7)]
def word(dtype,x):
 if dtype==0:return struct.pack('<f',float(x))
 if dtype==1:return bytes([x&1])
 if dtype==2:return struct.pack('<q',x)
 if dtype==4:return struct.pack('<d',float(x))
 if dtype==5:return struct.pack('<e',float(x))
 if dtype==6:return struct.pack('<f',float(x))[2:]
 raise AssertionError(dtype)
def build():
 rows=[]
 for dtype,(name,width)in DTYPES.items():
  for label,shape,strides,offset,storage in GEOMETRIES:
   raw=b''.join(word(dtype,(i%7)-3)for i in range(storage))
   rows.append(dict(case_id='dtype'+str(dtype)+'-'+label,dtype=dtype,dtype_name=name,width=width,
    shape=shape,strides=strides,offset=offset,storage_elements=storage,physical_hex=raw.hex(),
    mutation_word=int.from_bytes(word(dtype,2 if dtype!=1 else 1),'little'),
    mutation_value=2 if dtype!=1 else 1,
    operations='save-unpack-drop-source-unpack-mutate-check-refuse-resave-release',
    supported_scope='CPU noAD detached Saved snapshot; rank0..64 six public dtypes'))
 return dict(schema='heptatorch.typed-saved219.fixed36-inputs.v1',cases=rows,
  case_count=36,expected_Torch_outputs=None,full_autograd_SavedVariable_qualification=False)
if __name__=='__main__':
 assert len(sys.argv)==2
 raw=(json.dumps(build(),sort_keys=True,indent=2)+'\n').encode()
 with Path(sys.argv[1]).open('xb')as f:f.write(raw)
 print(json.dumps(dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),cases=36)))

