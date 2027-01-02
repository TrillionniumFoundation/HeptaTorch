#!/usr/bin/env python3
"""Predeclare lawful complete-bit F32 reduction cases before any new oracle execution."""
import hashlib,json,math,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
PATTERNS={
 'cancellation32':[0x4b800000,0x3f800000,0xcb800000,0xbf800000,0x3e000000,0xbe000000,0x3f000000,0xbf000000],
 'mixed32':[0x49800000,0x38800000,0xc9800000,0xb8800000,0x3f800001,0xbf800000,0x33800000,0xb3000000],
 'subnormal32':[0,0x80000000,1,0x80000001,0x007fffff,0x807fffff,0x00800000,0x80800000],
 'negativezero32':[0x80000000],
 'dyadic64':[0x3fd0000000000000,0xbfe0000000000000,0x3ff0000000000000,0x4000000000000000,0xc010000000000000,0x3fc0000000000000]}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def main():
 rows=[]
 def add(cohort,label,shape,strides,offset=0,tail=0,pattern='cancellation32',dtype=0,operation='sum',view=False):
  shape=list(shape);strides=list(strides);n=math.prod(shape);assert len(shape)==len(strides)<=4 and all(0<=x<=262144 for x in shape)and all(0<=x<1<<63 for x in strides)
  storage=offset+sum((a-1)*b for a,b in zip(shape,strides))+1+tail if n else 0;assert offset==0 or n>0
  if not view:assert shape==[n]and strides==[1]and offset==tail==0
  width=4 if dtype==0 else 8;words=PATTERNS[pattern];raw=b''.join(words[i%len(words)].to_bytes(width,'little')for i in range(storage));assert len(raw)==storage*width and len(raw)+256<1048576
  assert n<=16777216 and storage<262144
  rows.append(dict(case=len(rows),cohort=cohort,label=label,dtype=dtype,operation=operation,shape=shape,strides=strides,storage_offset=offset,base_shape=[storage],base_numel=storage,numel=n,as_strided=view,pattern=pattern,storage_hex=raw.hex(),storage_pin=pin(raw),requires_grad=True,stages=['initial','forward','backward'],implicit_backward_seed=True))
 required=[0,1,7,8,9,15,16,17,31,32,33,63,64,65,511,512,513,8191,8192,8193]
 for n in required:add('long'if n>=8191 else'short','count-'+str(n),[n],[1])
 add('short','subnormal-and-signedzero-33',[33],[1],pattern='subnormal32')
 add('short','negativezero-8',[8],[1],pattern='negativezero32')
 add('short','mixed-amplitude-65',[65],[1],pattern='mixed32')
 add('layout','dense-transpose-33',[11,3],[1,11],view=True)
 add('layout','dense-transpose-offset-64',[8,8],[1,8],2,2,view=True)
 add('layout','dense-rank3-size1-zero-stride-32',[2,1,16],[1,0,2],1,2,view=True)
 add('layout','dense-rank4-size1-zero-stride-33',[1,3,1,11],[0,11,0,1],2,2,view=True)
 add('layout','dense-rank4-permutation-64',[2,2,2,8],[2,1,4,8],3,2,pattern='mixed32',view=True)
 add('layout','scalar-offset-view',[],[],2,2,pattern='mixed32',view=True)
 add('layout','nondense-gapped-33',[33],[2],1,2,view=True)
 add('layout','nondense-broadcast-32',[4,8],[0,1],2,2,view=True)
 add('layout','old-f32-mean-33',[33],[1],pattern='mixed32',operation='mean')
 add('layout','old-f64-sum-33',[33],[1],pattern='dyadic64',dtype=4)
 add('layout','old-f64-mean-8',[8],[1],pattern='dyadic64',dtype=4,operation='mean')
 add('layout','empty-rank4',[2,0,3,1],[3,3,1,1],view=True)
 add('long','dense-transpose-offset-8192',[128,64],[1,128],3,2,pattern='mixed32',view=True)
 groups={k:[r['case']for r in rows if r['cohort']==k]for k in('short','layout','long')};assert[len(groups[k])for k in groups]==[20,12,4]and len(rows)==36
 value=dict(schema='heptatorch.D5.sum-boundary.predeclared36.v1',cases=rows,cohorts=groups,expected_stages={k:3*len(v)for k,v in groups.items()},required_count_cases=required,scope='Lawful complete Tensor/API inputs only. Reference calls real Torch sum/mean/backward; native calls original public HIA API. No Python numerical oracle.',dtype_codes={'float32':0,'float64':4},image=dict(bytes=16359424,sha256='f7c09dba7f30bfdb654ab9da2accd2fe8513bb1861d6a03f0e34d50337cf25e4'),runtime=dict(bytes=16212284,sha256='e5b9115d6d3a8bccdcbc108ba9c4932361804274a3568a2dda4ae809934f9fc2'),limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False))
 raw=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode();p=HERE/'PLAN36.json'
 with p.open('xb')as f:f.write(raw)
 assert p.read_bytes()==raw;print(json.dumps(dict(status='PASS_PREDECLARED_VALID_STORAGE_AND_FRAMES',plan=pin(raw),cohorts=groups,max_storage_bytes=max(r['storage_pin']['bytes']for r in rows))))
if __name__=='__main__':main()
