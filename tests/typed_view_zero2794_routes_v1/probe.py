#!/usr/bin/env python3
"""Actual pinned Torch reduction-routing probes; no native qualification."""
import argparse,gzip,hashlib,importlib.util,json,math,os,struct,sys,time
from pathlib import Path

HERE=Path(__file__).resolve().parent
TAILS=(1,2,3,4,7,8,15,16,17,31,32,33,63,64)
EXTENTS=(17,33,65,257)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')
def add(a,b):
    value=a+b
    try:return struct.unpack('<f',struct.pack('<f',value))[0]
    except OverflowError:return math.copysign(float('inf'),value)
def from_word(word,dtype):
    return struct.unpack('<e',struct.pack('<H',word))[0] if dtype==5 else struct.unpack('<f',struct.pack('<I',word<<16))[0]
def to_word(value,dtype):
    if dtype==5:
        try:return struct.unpack('<H',struct.pack('<e',value))[0]
        except OverflowError:return 0xfc00 if value<0 else 0x7c00
    bits=struct.unpack('<I',struct.pack('<f',value))[0]
    return ((bits+0x7fff+((bits>>16)&1))>>16)&0xffff
def multi(size,width,load):
    power=max(4,(size-1).bit_length()//4) if size else 4
    step=1<<power;mask=step-1
    acc=[[0.0]*width for _ in range(4)]
    i=0
    while i+step<=size:
        for unused in range(step):
            for k in range(width):acc[0][k]=add(acc[0][k],load(i,k))
            i+=1
        for level in range(1,4):
            for k in range(width):
                acc[level][k]=add(acc[level][k],acc[level-1][k])
                acc[level-1][k]=0.0
            if i&(mask<<(level*power)):break
    while i<size:
        for k in range(width):acc[0][k]=add(acc[0][k],load(i,k))
        i+=1
    for level in range(1,4):
        for k in range(width):acc[0][k]=add(acc[0][k],acc[level][k])
    return acc[0]
def row4(values):
    n=len(values);chunks=n//4
    sums=multi(chunks,4,lambda i,k:values[4*i+k])
    for i in range(chunks*4,n):sums[0]=add(sums[0],values[i])
    for k in range(1,4):sums[0]=add(sums[0],sums[k])
    return sums[0]
def inner(values):
    n=len(values);vectors=n//16;chunks=vectors//4
    def load(i,k):
        group,lane=divmod(k,8);offset=(i*4+group)*16
        return add(values[offset+lane],values[offset+8+lane])
    sums=multi(chunks,32,load)
    for i in range(chunks*4,vectors):
        for lane in range(8):
            value=add(values[i*16+lane],values[i*16+8+lane])
            sums[lane]=add(sums[lane],value)
    for group in range(1,4):
        for lane in range(8):sums[lane]=add(sums[lane],sums[group*8+lane])
    final=0.0
    for value in values[vectors*16:]:final=add(final,value)
    for lane in range(8):final=add(final,sums[lane])
    return final
def seeds(dtype,extent,pattern,group):
    large=0x7bff if dtype==5 else 0x4b80
    small=(0x0400 if dtype==5 else 0x3f80)+group
    if pattern==0:return [large,small,large|0x8000]+[small]*(extent-3)
    if pattern==1:
        result=[small]*extent
        result[max(0,extent//2-1)]=large
        result[min(extent-1,extent//2+1)]=large|0x8000
        return result
    result=[small if i%2==0 else small|0x8000 for i in range(extent)]
    result[0]=large;result[min(15,extent-2)]=large|0x8000
    result[-1]=small
    return result

def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    allowed=sorted(os.sched_getaffinity(0));os.sched_setaffinity(0,{allowed[0]})
    import torch
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    identity_path=HERE/'reference_identity.py'
    spec=importlib.util.spec_from_file_location('zeroaxis_route_pinned_loaded_members',identity_path);identity=importlib.util.module_from_spec(spec);spec.loader.exec_module(identity)
    wheel=dict(members={name:dict(bytes=size,sha256=sha) for name,(size,sha) in identity.MEMBERS.items()})
    before=identity.loaded_members(torch,wheel);source_before={str(path):pin(path.read_bytes()) for path in (Path(__file__),identity_path,HERE/'SumKernel.cpp')}
    def raw(t):return bytes(t.detach().contiguous().reshape(-1).view(torch.uint8).tolist())
    models={}
    for dtype in (5,6):
        for extent in EXTENTS:
            for pattern in range(3):
                for group in range(3):
                    words=seeds(dtype,extent,pattern,group);values=[from_word(word,dtype) for word in words]
                    serial=0.0
                    for value in values:serial=add(serial,value)
                    models[dtype,extent,pattern,group]={name:to_word(add(0.0,value),dtype) for name,value in {
                        'sequential':serial,'row_sum4':row4(values),'direct_cascade':multi(extent,1,lambda i,k:values[i])[0],
                        'vectorized_inner':inner(values)}.items()}
    (args.output/'inputs').mkdir()
    results=[];route_mismatches=[];backward_mismatches=[];start=time.monotonic()
    for dtype in (5,6):
      actual_dtype={5:torch.float16,6:torch.bfloat16}[dtype]
      for prefix in (1,3):
       for tail in TAILS:
        for extent in EXTENTS:
         for pattern in range(3):
          key=f'd{dtype}-p{prefix}-e{extent}-tail{tail}-pattern{pattern}'
          words=[seeds(dtype,extent,pattern,(outer*tail+column)%3)[index]
                 for outer in range(prefix) for index in range(extent) for column in range(tail)]
          data=struct.pack('<'+'H'*len(words),*words)
          tensor=torch.tensor(words,dtype=torch.uint16).view(actual_dtype).reshape(prefix,extent,tail)
          assert raw(tensor)==data and tensor.is_contiguous()
          actual=tensor.sum(dim=1)
          expected_models={name:[] for name in ('sequential','row_sum4','direct_cascade','vectorized_inner')}
          predicted=[]
          direct_columns=(tail//32)*32 if tail>=16 else (tail//4)*4
          routing=[]
          for outer in range(prefix):
           for column in range(tail):
            values=models[dtype,extent,pattern,(outer*tail+column)%3]
            for name in expected_models:expected_models[name].append(values[name])
            route='vectorized_inner' if tail==1 else 'direct_cascade' if column<direct_columns else 'row_sum4'
            predicted.append(values[route]);routing.append(route)
          model_raw={name:struct.pack('<'+'H'*len(value),*value) for name,value in expected_models.items()}
          expected=struct.pack('<'+'H'*len(predicted),*predicted);actual_raw=raw(actual)
          leaf=torch.zeros((1,1,prefix*tail+1),dtype=actual_dtype,requires_grad=True)
          view=torch.as_strided(leaf,(prefix,extent,tail),(tail,0,1),1)
          clone=view.clone(memory_format=torch.preserve_format)
          clone.backward(tensor)
          gradient=raw(leaf.grad)
          backward_matches=gradient==b'\0\0'+actual_raw
          assert raw(tensor)==data
          path=args.output/'inputs'/(key+'.bin.gz')
          with gzip.open(path,'wb',compresslevel=6) as stream:stream.write(data)
          with gzip.open(path,'rb') as stream:assert stream.read()==data
          row=dict(id=key,dtype=dtype,prefix=prefix,extent=extent,tail=tail,pattern=pattern,
             shape=list(tensor.shape),strides=list(tensor.stride()),input=pin(data),input_file=str(path),
             direct_cascade_columns_per_prefix=direct_columns,route_per_output=routing,
             actual_sum_hex=actual_raw.hex(),actual_backward_hex=gradient.hex(),predicted_route_hex=expected.hex(),
             model_hex={name:value.hex() for name,value in model_raw.items()},
             route_matches_all_bytes=actual_raw==expected,view_backward_matches_actual_sum=backward_matches)
          if actual_raw!=expected:route_mismatches.append(key)
          if not backward_matches:backward_mismatches.append(key)
          results.append(row)
    after=identity.loaded_members(torch,wheel);assert after==before
    assert {str(path):pin(Path(path).read_bytes()) for path in source_before}==source_before
    report=dict(schema='heptatorch.pinned-torch.zero-axis-route-probe.v1',
       status='PASS_ACTUAL_TORCH_MATCHES_EXPLICIT_ROUTE_MODEL' if not route_mismatches and not backward_mismatches else 'FAIL_EXPLICIT_ROUTE_MODEL',
       cases=len(results),planned_cases=672,actual_Torch_executed=True,native_executed=False,
       torch_version=str(torch.__version__),torch_git=torch.version.git_version,cpu_capability=torch.backends.cpu.get_cpu_capability(),
       threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),
       affinity=sorted(os.sched_getaffinity(0)),loaded_members_before=before,loaded_members_after=after,
       sources=source_before,route_mismatches=route_mismatches,view_backward_mismatches=backward_mismatches,
       input_bytes=sum(r['input']['bytes'] for r in results),results=results,elapsed_seconds=time.monotonic()-start,
       inferred_route_confirmed_by_full_output_bits_only=True,internal_TensorIterator_instrumented=False,
       complete_fixed_private_environment_verified=False,full_pytorch_rewrite_complete=False)
    assert report['cases']==672
    save(args.output/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','cases','input_bytes','elapsed_seconds','route_mismatches','view_backward_mismatches')}),flush=True)
    if route_mismatches or backward_mismatches:sys.exit(1)
if __name__=='__main__':main()
