#!/usr/bin/env python3
"""Finite integer geometry projection of the frozen TensorIterator sources.

This is a source audit, not a Torch trace or a floating-point numerical oracle.
The actual reference and native observations remain in the separate workers.
"""
import collections,hashlib,json,math,os,resource,signal,time
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
ROOT=Path(__file__).resolve().parent
F=B/'precision/f32-broadcast-sum-order-v1/upstream'
HEADER=Path('/tmp/heptatorch-fixed-torch215-repeat-sum-local-v3/site/torch/include/ATen/TensorIteratorInternal.h')
PINS={
 'TensorIterator.cpp':(64558,'a71a7ec9ba0532bf1380aa8ebc92975e4acb31414cd4b8eeeba650afe9e4490c'),
 'TensorIteratorReduce.cpp':(6098,'5619f1002090dbea04fc0f7355b814d8dbfcce02e342d4cd06ea441ce15a8fbe'),
 'SumKernel.cpp':(23903,'d9e19a2a6646fc6dac5ea041b8badaf6bd5b8492899899dfff09db650edd5e0d'),
 'LICENSE':(3464,'bd018feef8825e88181c84eb7e3aa4eafb8f08a20d9fd6ef948569610c4a3e43'),
}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def offsets(shape,strides,base):
 for linear in range(math.prod(shape)):
  left=linear;at=base
  for d in reversed(range(len(shape))):left,index=divmod(left,shape[d]);at+=index*strides[d]
  assert left==0
  yield at
def geometry(spec):
 shape=list(spec['shape']);strides=[4*x for x in spec['strides']];rank=len(shape);permutation=list(reversed(range(rank)));sort_events=[]
 # Reduction output strides are all zero. Their comparator is ambiguous, so
 # the only non-ambiguous comparisons are the following single-input ones.
 def compare(a,b):
  if strides[a]==0 or strides[b]==0:return 0
  if strides[a]<strides[b]:return -1
  if strides[a]>strides[b]:return 1
  return 1 if shape[a]>shape[b]else 0
 for i in range(1,rank):
  dim1=i
  for dim0 in range(i-1,-1,-1):
   c=compare(permutation[dim0],permutation[dim1]);sort_events.append(dict(dim0=dim0,dim1=dim1,before=list(permutation),comparison=c))
   if c>0:permutation[dim0],permutation[dim1]=permutation[dim1],permutation[dim0];dim1=dim0
   elif c<0:break
 raw_shape=[shape[i]for i in permutation];raw_strides=[strides[i]for i in permutation]
 co_shape=[];co_stride=[];co_groups=[];co_events=[]
 for axis,(size,stride)in enumerate(zip(raw_shape,raw_strides)):
  merge=bool(co_shape)and(co_shape[-1]==1 or size==1 or co_shape[-1]*co_stride[-1]==stride)
  co_events.append(dict(axis=axis,size=size,stride_bytes=stride,merge=merge))
  if merge:
   if co_shape[-1]==1:co_stride[-1]=stride
   co_shape[-1]*=size;co_groups[-1].append(permutation[axis])
  else:co_shape.append(size);co_stride.append(stride);co_groups.append([permutation[axis]])
 assert math.prod(shape)==math.prod(co_shape)
 original=collections.Counter(offsets(shape,strides,4*spec['storage_offset']));tiles=[];visits=[]
 if spec['numel']:
  outer=co_shape[2:];counter=[0]*len(outer)
  for outer_linear in range(math.prod(outer)):
   left=outer_linear
   for k,size in enumerate(outer):left,counter[k]=divmod(left,size)
   assert left==0
   base=4*spec['storage_offset']+sum(v*s for v,s in zip(counter,co_stride[2:]));n0=co_shape[0];n1=co_shape[1]if len(co_shape)>1 else 1;s0=co_stride[0];s1=co_stride[1]if len(co_stride)>1 else 0
   branch='vectorized_inner_sum'if s0==4 and n0>=8 else'vectorized_outer_sum'if s1==4 and n1>=8 else'scalar_inner_sum'if s0<s1 else'scalar_outer_sum'
   tile_addresses=[base+i*s0+j*s1 for j in range(n1)for i in range(n0)]
   assert all(0<=x and x%4==0 and x+4<=spec['base_numel']*4 for x in tile_addresses)
   visits.extend(tile_addresses);tiles.append(dict(outer_counter=list(counter),base_byte_offset=base,size0=n0,size1=n1,input_stride0_bytes=s0,input_stride1_bytes=s1,output_strides=[0,0],static_kernel_branch=branch,descriptor_address_multiset=sorted(collections.Counter(tile_addresses).items())))
 assert len(visits)==spec['numel']and collections.Counter(visits)==original
 return dict(case=spec['case'],shape=shape,input_strides_bytes=strides,permutation=permutation,sort_events=sort_events,raw_iterator_shape=raw_shape,raw_iterator_strides_bytes=raw_strides,coalesced_shape=co_shape,coalesced_input_strides_bytes=co_stride,coalesced_original_axes=co_groups,coalescing_events=co_events,tiles=tiles,whole_logical_address_multiset_equal=True,numeric_values_computed=False)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.signal(signal.SIGALRM,lambda *unused:(_ for _ in()).throw(TimeoutError('original15 source audit bound')));signal.setitimer(signal.ITIMER_REAL,15);start=time.monotonic();cpu=time.process_time()
 raw_inputs={};sources={}
 for n,w in PINS.items():
  p=F/n;b=p.read_bytes();assert(len(b),hashlib.sha256(b).hexdigest())==w;raw_inputs[p]=b;sources[n]=dict(path=str(p),content=pin(b))
 hb=HEADER.read_bytes();assert(len(hb),hashlib.sha256(hb).hexdigest())==(2176,'37e7fc8366d89d4c0a045cff33881a3ca0beeeeed23868f3f1669aed04f73fc5');raw_inputs[HEADER]=hb;sources['TensorIteratorInternal.h']=dict(path=str(HEADER),content=pin(hb));put(ROOT/'TensorIteratorInternal.h',hb)
 planpath=ROOT/'prepared-v1/PLAN24.json';pb=planpath.read_bytes();assert pin(pb)['git_blob_sha']=='219ed85fd1833be4e3f1cd6e31398ec09b546067';raw_inputs[planpath]=pb;plan=json.loads(pb);rows=[geometry(x)for x in plan['cases']]
 assert all(p.read_bytes()==b for p,b in raw_inputs.items());used=time.process_time()-cpu;wall=time.monotonic()-start;assert used<=10 and wall<=15
 report=dict(schema='heptatorch.repeat-dimension-sum.frozen-source-geometry-projection.v1',status='PASS_FINITE_INTEGER_GEOMETRY_PROJECTION_ONLY',scope='Manual direct integer projection of the cited full source. No claim of a runtime TensorIterator trace, whole semantic proof, or floating-point numerical oracle.',source_commit='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',sources=sources,plan=pin(pb),cases=rows,Torch_executed=False,native_executed=False,source_VM_executed=False,assumptions=dict(all_element_reduction=True,output_zero_strides=True,single_F32_input=True,AVX2_vector_width=8,reference_threads=1),CPU_seconds=used,wall_seconds=wall,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456));put(ROOT/'TENSORITERATOR_GEOMETRY_REPORT.json',enc(report));print(json.dumps({'status':report['status'],'cases':len(rows),'CPU_seconds':used,'wall_seconds':wall,'coalesced':[{'case':r['case'],'shape':r['coalesced_shape'],'strides':r['coalesced_input_strides_bytes'],'branches':sorted(set(t['static_kernel_branch']for t in r['tiles']))}for r in rows]},sort_keys=True),flush=True);signal.setitimer(signal.ITIMER_REAL,0)
if __name__=='__main__':main()
