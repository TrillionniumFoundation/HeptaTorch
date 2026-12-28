#!/usr/bin/env python3
"""Native forward and retained-gradient checks for exact complex cast pairs."""
import argparse,hashlib,json,math,struct,sys,traceback
from pathlib import Path
def pin(path):
 raw=path.read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def packed(dtype,values):
 code='f'if dtype=='complex64'else'd';lanes=[lane for value in values for lane in(value.real,value.imag)]
 return struct.pack('<'+str(len(lanes))+code,*lanes)
def main():
 if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):raise ValueError('use python3 -I -S -B')
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--client',type=Path,required=True);parser.add_argument('--native',type=Path,required=True)
 parser.add_argument('--native-sha256',required=True);parser.add_argument('--output',type=Path,required=True)
 args=parser.parse_args();client,native,out=(p.absolute()for p in(args.client,args.native,args.output))
 if out.exists():raise ValueError('fresh output required')
 binary_pin=pin(native)
 if binary_pin['sha256']!=args.native_sha256:raise ValueError('native identity mismatch')
 client_pins={str(p.relative_to(client)):pin(p)for p in sorted(client.rglob('*.py'))}
 if len(client_pins)!=14:raise ValueError('complete14 client required')
 out.mkdir(parents=True);sys.path.insert(0,str(client))
 import heptatorch as L
 report=dict(schema='r49.complex-source-cast.native.v1',native=str(native),native_identity=binary_pin,
  client=str(client),client_files=client_pins,reference='exact analytic identity adjoint for representable complex casts',
  numerical_fallback=False,original318_qualification=False,original196_qualification=False,cases=[])
 for source in ('complex64','complex128'):
  for target in ('complex64','complex128'):
   for shape in ((),(2,),(2,2),(1,2,1,2)):
    for chain in (False,True):
     count=math.prod(shape);values=[complex(i+1,-i-2)for i in range(count)]
     seed_values=[complex(2*i+1,-3*i-2)for i in range(count)]
     case=dict(source=source,target=target,shape=list(shape),chain=chain,checks=[],forward_checks=[])
     held=[];session=None
     name=source+'-'+target+'-r'+str(len(shape))+('-chain'if chain else'-direct')
     try:
      session=L.TensorSession(str(native),expected_sha256=args.native_sha256,trace_directory=out/name,timeout=30)
      x=session.from_bytes(packed(source,values),shape,dtype=getattr(L,source),requires_grad=True);held.append(x)
      assert x.to_bytes()==packed(source,values);case['forward_checks'].append(dict(role='source',dtype=source))
      middle=x.to(dtype=getattr(L,target),copy=True);held.append(middle)
      assert middle.to_bytes()==packed(target,values);case['forward_checks'].append(dict(role='middle',dtype=target))
      middle.retain_grad()
      assert middle.retains_grad and not middle.is_leaf and middle.requires_grad
      if chain:
       y=middle.to(dtype=getattr(L,source),copy=True);held.append(y)
       assert y.to_bytes()==packed(source,values);case['forward_checks'].append(dict(role='output',dtype=source))
       y.retain_grad();final_dtype=source
       assert y.retains_grad and not y.is_leaf and y.requires_grad
      else:y=middle;final_dtype=target
      seed=session.from_bytes(packed(final_dtype,seed_values),shape,dtype=getattr(L,final_dtype));held.append(seed)
      for repetition in (1,2):
       y.backward(seed,retain_graph=repetition==1);expected=[value*repetition for value in seed_values]
       population=[('leaf',x,source),('retained-middle',middle,target)]+([('retained-output',y,source)]if chain else[])
       for role,tensor,dtype in population:
        gradient=tensor.grad
        assert gradient is not None,(role,'missing gradient');held.append(gradient)
        raw=gradient.to_bytes();metadata=gradient.metadata()
        assert tuple(metadata.shape)==shape and metadata.dtype is getattr(L,dtype),(role,'gradient shape/dtype')
        assert raw==packed(dtype,expected),(role,'gradient values',raw.hex(),packed(dtype,expected).hex())
        case['checks'].append(dict(repetition=repetition,role=role,dtype=dtype,raw_hex=raw.hex()))
      case['status']='PASS'
     except Exception as error:
      case.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error)),traceback=traceback.format_exc())
     finally:
      cleanup=[]
      for tensor in reversed(held):
       try:
        if not tensor._released:tensor.release()
       except Exception as error:cleanup.append(type(error).__name__+': '+str(error))
      if session is not None:
       try:case['owner_audit']=session.audit()
       except Exception as error:cleanup.append(type(error).__name__+': '+str(error))
       try:session.close()
       except Exception as error:cleanup.append(type(error).__name__+': '+str(error))
      case['cleanup_errors']=cleanup
      if cleanup:case['status']='FAIL'
     report['cases'].append(case)
 report['counts']=dict(cases=len(report['cases']),passed=sum(c['status']=='PASS'for c in report['cases']),gradient_checks=sum(len(c['checks'])for c in report['cases']),forward_checks=sum(len(c['forward_checks'])for c in report['cases']))
 report['native_unchanged_after']=pin(native)==binary_pin
 report['client_unchanged_after']=all(pin(client/name)==value for name,value in client_pins.items())
 report['status']='PASS_NATIVE_COMPLEX_CAST_RETAINED_GRADIENTS'if report['counts']['passed']==report['counts']['cases']else'FAIL_NATIVE_COMPLEX_CAST_RETAINED_GRADIENTS'
 if not(report['native_unchanged_after']and report['client_unchanged_after']):report['status']='FAIL_INPUT_CHANGED'
 (out/'REPORT.json').write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n')
 print(json.dumps(dict(status=report['status'],counts=report['counts'],report=str(out/'REPORT.json')),sort_keys=True))
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
