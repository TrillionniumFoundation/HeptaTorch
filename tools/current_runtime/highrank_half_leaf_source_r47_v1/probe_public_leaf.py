#!/usr/bin/env python3
"""Exercise native rank-N half leaf flag transitions and in-place fill."""
import argparse,hashlib,json,struct,sys,traceback
from pathlib import Path
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in('client','native','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--native-sha256',required=True);p.add_argument('--skip-flag-transitions',action='store_true');a=p.parse_args()
 client,native,out=(x.absolute()for x in(a.client,a.native,a.output));digest=hashlib.sha256(native.read_bytes()).hexdigest()
 if digest!=a.native_sha256 or out.exists():raise ValueError('native identity or fresh output')
 inputs={str(p.relative_to(client)):hashlib.sha256(p.read_bytes()).hexdigest()for p in client.rglob('*.py')}
 out.mkdir(parents=True);sys.path.insert(0,str(client));import heptatorch as L
 report=dict(schema='heptatorch.highrank-half-leaf.public-probe.v1',native_sha256=digest,client=str(client),client_inputs=inputs,cases=[],original196_qualification=False,flag_transitions_tested=not a.skip_flag_transitions)
 for dtype,initial,filled in(('float16',0x3c00,0x4200),('bfloat16',0x3f80,0x4040)):
  for rank in(5,6,64):
   for empty in(False,True):
    shape=(1,)*(rank-1)+(0 if empty else 2,);raw=b''if empty else struct.pack('<2H',initial,initial)
    row=dict(dtype=dtype,rank=rank,empty=empty,shape=list(shape),stage='construct');held=[];s=None
    try:
     s=L.TensorSession(str(native),expected_sha256=digest,trace_directory=out/(dtype+'-r'+str(rank)+('-empty'if empty else '-dense')),timeout=30)
     x=s.from_bytes(raw,shape,dtype=getattr(L,dtype),requires_grad=True);held.append(x)
     m=x.metadata();assert tuple(m.shape)==shape and m.requires_grad and m.is_leaf and x.to_bytes()==raw
     row['constructor']=True
     if not a.skip_flag_transitions:
      row['stage']='disable_requires_grad';assert x.requires_grad_(False)is x
      assert not x.requires_grad and x.is_leaf and x.to_bytes()==raw
      row['disabled']=True;row['stage']='enable_requires_grad';assert x.requires_grad_(True)is x
      assert x.requires_grad and x.is_leaf and x.to_bytes()==raw;row['enabled']=True
     row['stage']='reject_tracked_fill';version=x.metadata().version
     try:x.fill_(2.0)
     except RuntimeError as error:row['tracked_fill_error']=dict(type=type(error).__name__,message=str(error))
     else:raise AssertionError('tracked leaf fill must reject outside no_grad')
     assert x.to_bytes()==raw and x.metadata().version==version
     row['stage']='no_grad_fill'
     with L.no_grad():assert x.fill_(3.0)is x
     expected=b''if empty else struct.pack('<2H',filled,filled)
     assert x.to_bytes()==expected and x.metadata().version==version+1 and x.requires_grad and x.is_leaf
     row['fill']=dict(raw_hex=x.to_bytes().hex(),version_delta=x.metadata().version-version)
     row['stage']='no_grad_cast'
     with L.no_grad():y=x.to(dtype=L.float32,copy=True)
     held.append(y);expected_y=b''if empty else struct.pack('<2f',3.0,3.0)
     assert y.to_bytes()==expected_y and not y.requires_grad and y.is_leaf
     row.update(status='PASS',stage='complete')
    except Exception as error:row.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error)),traceback=traceback.format_exc())
    finally:
     errors=[]
     for x in reversed(held):
      try:
       if not x._released:x.release()
      except Exception as error:errors.append(type(error).__name__+': '+str(error))
     if s is not None:
      try:s.audit()
      except Exception as error:errors.append(type(error).__name__+': '+str(error))
      try:s.close()
      except Exception as error:errors.append(type(error).__name__+': '+str(error))
     row['cleanup_errors']=errors
     if errors:row['status']='FAIL'
    report['cases'].append(row)
 report['counts']=dict(cases=len(report['cases']),passed=sum(r['status']=='PASS'for r in report['cases']))
 report['unchanged_inputs']=hashlib.sha256(native.read_bytes()).hexdigest()==digest and all(hashlib.sha256((client/n).read_bytes()).hexdigest()==v for n,v in inputs.items())
 passed='PASS_NATIVE_LEAF_FILL'if a.skip_flag_transitions else 'PASS_NATIVE_LEAF_TRANSITIONS_AND_FILL'
 report['status']=passed if report['counts']['passed']==12 and report['unchanged_inputs']else 'FAIL_NATIVE_LEAF_TRANSITION_OR_FILL'
 (out/'REPORT.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(dict(status=report['status'],counts=report['counts'],report=str(out/'REPORT.json')),sort_keys=True))
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
