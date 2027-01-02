#!/usr/bin/env python3
"""Lawful scalar HIA component execution against actual CPython expressions.
No Torch, native process, tensor, Owner, or wire request is executed here.
"""
import argparse,hashlib,json,os,re,resource,signal,struct,sys,time,traceback,types,zlib
from pathlib import Path
sys.dont_write_bytecode=True
SOURCE=Path('/tmp/heptatorch-owner-constant-source-v1/result/package/source82/tools/current_runtime/source/runtime.hepta')
SOURCE_PIN=(16215360,'f60f7cb65731902928c67e3ea23386857cad090de84a314301b568971e149bb3')
VM=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-admission-v1/prepared-source-v7-v1/frozen/ORIGINAL_SOURCE_VM.py')
VM_PIN=(7092,'35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c')
MASK=(1<<64)-1
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
def scalar(x):
 if type(x)is float:return dict(type='float',hex=struct.pack('<d',x).hex())
 if type(x)is bool:return dict(type='bool',value=x)
 assert type(x)is int;return dict(type='int',decimal=str(x))
def word(x):return struct.unpack('<Q',struct.pack('<d',x))[0]if type(x)is float else int(x)&MASK
def kind(x):return 0 if type(x)is float else 2 if type(x)is bool else 1
def fl(x):return struct.unpack('<d',struct.pack('<Q',x))[0]
def oracle(mode,epoch,iters,initial,start,end,current,base):
 if mode==2:
  if epoch==0:return current*start
  if epoch!=iters:return current
  return current*(1.0/start)
 if mode==3:return base*(start+(epoch>=iters)*(1-start))
 if mode==1:return base*(start+(end-start)*min(iters,epoch)/iters)
 if epoch==0:return current*start
 if initial or epoch>iters:return current
 return current*(1.0+(end-start)/(iters*start+(epoch-1)*(end-start)))
def original_linear_plan():
 cases=[]
 for epoch in (0,1,2,3,5,6,-1,-7):
  for mode in (0,1):cases.append((mode,epoch,5,False,1.0/3,1.0,0.37,0.125))
 for epoch in (0,1,2,3,-1):
  for mode in (0,1):cases.append((mode,epoch,3,False,1,0,3,7))
 cases.extend([(0,0,5,True,True,False,True,True),(0,4,5,True,0.25,1.0,2,3),(0,-1,0,True,0.25,1.0,True,False),(0,0,0,False,0.5,1.0,2,2),(0,1,0,False,0.5,1.0,2,2),(1,0,0,False,0.5,1.0,2,2),(1,0,0,False,1,0,2,2),(0,-1,0,False,1,0,2,2),(0,1,-2,False,0.3,0.0,0.5,0.5),(1,-3,-2,False,0.3,0.0,0.5,0.5),(0,1,3.5,False,0.25,0.75,0.5,0.5),(1,3,3.5,False,0.25,0.75,0.5,0.5),(0,2,3.5,False,1,0,0.5,0.5),(1,-3,3.5,False,1,0,0.5,0.5),(1,4,True,False,True,False,1,1),(1,0,False,False,True,False,1,1)])
 for iters,epoch in [((1<<63)-1,-(1<<63)),((1<<63)-1,(1<<53)+1),((1<<53)+1,(1<<53)),(-(1<<63),-(1<<63)),((1<<63)-1,(1<<63)-1)]:
  for mode in (0,1):cases.append((mode,epoch,iters,False,1,0,0.37,0.125))
 for mode,epoch,iters,start,end in [(0,-(1<<63),float(1<<63),1,0),(1,-(1<<63),float(1<<63),1,0),(0,-(1<<63)+1,-float(1<<63),1,0),(1,(1<<63)-1,float(1<<63),1,0),(0,1,5,fl(0xfff8000000000123),1.0),(1,3,5,0.5,fl(0x7ff8000000000456)),(0,1,float('nan'),0.5,1.0),(1,3,float('nan'),0.5,1.0),(0,1,float('inf'),0.5,1.0),(1,3,float('inf'),0.5,1.0),(0,1,5,1.0,0.0),(1,5,5,1.0,0.0),(0,-1,5,0.25,1.0),(0,1,1,0.5,1.0)]:cases.append((mode,epoch,iters,False,start,end,0.37,0.125))
 compares=[(e,t)for e in (-(1<<63),-(1<<63)+1,-1,0,1,(1<<53)+1,(1<<63)-1)for t in (-float(1<<63),-0.0,float(1<<53),float(1<<63))]
 compares.extend([(0,float('nan')),(0,float('inf')),(0,-float('inf')),(0,False),(1,True),(-1,-1),(2,1.5),(-2,-1.5)])
 ratios=[(n,d,neg)for n,d in [(0,1),(1,3),(1,(1<<64)),((1<<63),3),((1<<63)-1,(1<<53)+1),((1<<53)+1,(1<<63)-1),((1<<64)-1,(1<<64)-3),(1,(1<<64)-1),(7,8),(3,7)]for neg in (False,True)]
 return cases,compares,ratios
def plan():
 cases,compares,ratios=original_linear_plan()
 assert len(cases)+len(compares)+len(ratios)==122
 for factor in (0.5,1.0/3,0,False,True,fl(0xfff8000000000123),-0.0):
  for epoch in (-1,0,1,5,6):
   for mode in (2,3):cases.append((mode,epoch,5,False,factor,1,0.37,0.125))
 for rate in (True,7,(1<<63)-1,-(1<<63)):
  for factor in (0,1,False,True):
   for mode,epoch in ((2,0),(3,1)):cases.append((mode,epoch,5,False,factor,1,rate,rate))
 for iters in (0,0.0,-1,2.5,float('nan'),float('inf'),-float('inf'),True,False):
  for mode in (2,3):cases.append((mode,1,iters,False,0.5,1,0.37,0.125))
 for epoch,iters in (((1<<53)+1,float(1<<53)),((1<<63)-1,float(1<<63)),(-(1<<63),-float(1<<63)),((1<<53)+1,(1<<53)+1)):
  for mode in (2,3):cases.append((mode,epoch,iters,False,0.3,1,0.37,0.125))
 for factor in (0.0,-0.0,0,False):cases.append((2,5,5,False,factor,1,2,3))
 return cases,compares,ratios
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',required=True);a=ap.parse_args();out=Path(a.output);out.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30));signal.alarm(120);os.nice(max(0,19-os.nice(0)))
 start,cpu=time.monotonic(),time.process_time();report=dict(schema='heptatorch.constantlr.linear-plus-scalar-components.v1',status='FAIL',source_VM_executed=False,Torch_executed=False,native_executed=False,Owner_or_wire_or_tensor_fixtures=False,hard_cgroup_qualification=False,reference='Actual CPython scalar operations, not an executed Torch/LRScheduler oracle',limits=dict(CPU=90,wall=120,outer=150,AS=2<<30,VM_steps_per_case=20000000),cases=[])
 try:
  raw=SOURCE.read_bytes();vraw=VM.read_bytes();assert(len(raw),hashlib.sha256(raw).hexdigest())==SOURCE_PIN;assert(len(vraw),hashlib.sha256(vraw).hexdigest())==VM_PIN
  defs={m.group(1):m.group(0)for m in re.finditer(r'^fn (\w+)\([^\n]*\n.*?^end\n',raw.decode(),re.M|re.S)};assert len(defs)==4668
  names=set();pending=['linearlr_value_v1','linearlr_compare_v1','linearlr_integer_ratio_v1'];call=re.compile(r'"function":"(\w+)"')
  while pending:
   n=pending.pop()
   if n in names:continue
   assert n in defs,n;names.add(n);pending.extend(call.findall(defs[n]))
  texts={n:defs[n]for n in sorted(names)};write(out/'COMPLETE_HIA_CLOSURE.json',enc(texts));m=types.ModuleType('unchanged_original_source_VM');m.__file__=str(VM);exec(compile(vraw,str(VM),'exec'),m.__dict__);cache={n:m.parse(b)for n,b in texts.items()}
  cases,compares,ratios=plan();jobs=[('value',v)for v in cases]+[('compare',v)for v in compares]+[('ratio',v)for v in ratios];planned=[dict(category=c,args=[scalar(x)for x in v])for c,v in jobs];write(out/'PREDECLARED_CASES.json',enc(planned));report.update(source=pin(raw),original_VM=pin(vraw),closure_functions=len(texts),planned_values=len(cases),planned_compares=len(compares),planned_ratios=len(ratios),source_VM_executed=True)
  for i,(category,spec)in enumerate(jobs):
   row=dict(case=i,category=category,status='FAIL',spec=planned[i]);buf=bytearray(4096);v=m.VM(texts);v.parsed=cache
   try:
    if category=='value':
     mode,epoch,iters,initial,start_factor,end_factor,current,base=spec
     try:expected=scalar(oracle(*spec));expected_error=0;row['expected']=expected
     except ZeroDivisionError as e:expected_error=7 if str(e)=='float division by zero'else 8;row['expected_error']=dict(type=type(e).__name__,message=str(e))
     result=v.run('linearlr_value_v1',[buf,128,mode,epoch&MASK,word(iters),kind(iters),int(initial),word(start_factor),kind(start_factor),word(end_factor),kind(end_factor),word(current),kind(current),word(base),kind(base)])
     error,tag=struct.unpack_from('<QQ',buf,128);row.update(actual_error=error,actual_kind=tag,actual_word=str(result))
     if not error:
      assert tag in(0,1,2);actual=fl(result)if tag==0 else bool(result)if tag==2 else result-(1<<64)if result>>63 else result;row['actual']=scalar(actual)
     row['status']='PASS'if error==expected_error and(error!=0 or row['actual']==expected)else'FAIL_SCALAR_DIFFERENCE'
    elif category=='compare':
     e,t=spec;expected=1 if e<t else 2 if e>t else 0 if e==t else 3;result=v.run('linearlr_compare_v1',[e&MASK,word(t),kind(t)]);row.update(expected=expected,actual=result,status='PASS'if result==expected else'FAIL_COMPARE_DIFFERENCE')
    else:
     n,d,neg=spec;expected=n/d
     if neg:expected=-expected
     result=v.run('linearlr_integer_ratio_v1',[n,d&MASK,int(d==(1<<64)),(1<<63)if neg else 0]);row.update(expected=scalar(expected),actual=scalar(fl(result)),status='PASS'if scalar(expected)==scalar(fl(result))else'FAIL_RATIO_DIFFERENCE')
   except BaseException as e:row['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,'hia_stack',None))
   trace=dict(steps=v.steps,calls=dict(v.calls),blocks=[[list(k),n]for k,n in sorted(v.blocks.items())],returns=v.returns,stores=v.stores,work_initial_hex=bytes(4096).hex(),work_final_hex=bytes(buf).hex());tr=enc(trace);packed=zlib.compress(tr,6);write(out/('case-%03d.TRACE.json.zlib'%i),packed);row.update(trace=dict(encoded=pin(packed),decoded=pin(tr)),steps=v.steps);report['cases'].append(row);write(out/('case-%03d.json'%i),enc(row));print(json.dumps(dict(case=i,category=category,status=row['status'],steps=v.steps)),flush=True)
   del v,trace,tr,packed
  assert SOURCE.read_bytes()==raw and VM.read_bytes()==vraw;report.update(whole_source_and_VM_after_equal=True,completed_cases=len(report['cases']),passed_cases=sum(x['status']=='PASS'for x in report['cases']));report['status']='PASS_COMPLETE_CONSTANT_AND_LINEAR_SCALAR_COMPONENTS'if report['completed_cases']==report['passed_cases']==len(jobs)else'FAIL_COMPLETE_CONSTANT_AND_LINEAR_SCALAR_DIFFERENCES'
 except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 if report['status'].startswith('PASS')and(report['CPU_seconds']>90 or report['wall_seconds']>120):report['status']='FAIL_OBSERVED_RESOURCE_BOUND'
 write(out/'REPORT.json',enc(report));print(json.dumps({k:report.get(k)for k in ('status','completed_cases','passed_cases','CPU_seconds','wall_seconds','failure')}),flush=True);return 0 if report['status'].startswith('PASS')else 1
if __name__=='__main__':raise SystemExit(main())
