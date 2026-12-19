#!/usr/bin/env python3
"""Ordinary public leaf-view AD diagnosis; no Torch or private-state observer."""
from pathlib import Path
import argparse,collections,hashlib,importlib.util,json,math,struct,sys
HERE=Path(__file__).resolve().parent
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
W=module(HERE/'public_wire.py','leafview_diagnostic_original_full14_wire')
O=module(HERE/'basis-plain-wire.py','leafview_diagnostic_original_plain_wire')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def decode_response(raw):
 W.need(len(raw)>=32,'complete diagnostic public header')
 magic,version,count,status=struct.unpack_from('<8s3Q',raw);W.need(magic==b'HTORSP03'and version==3,'original public response version')
 at=32;rows=[]
 for _ in range(count):
  W.need(at+32<=len(raw),'complete diagnostic public record')
  opcode,error,value,size=struct.unpack_from('<4Q',raw,at);at+=32
  W.need(at+size<=len(raw),'complete diagnostic public payload');payload=raw[at:at+size];at+=size
  rows.append(dict(opcode=opcode,error=error,value=value,payload_hex=payload.hex()))
 W.need(at==len(raw),'all ordinary response bytes decoded');return dict(status=status,rows=rows)
class Refusal(Exception):
 def __init__(self,record):self.record=record;super().__init__(json.dumps(record,sort_keys=True))
class Session(W.Session):
 def issue(self,body,opcodes):
  before=len(self.rows);rq=self.requests.tell();rp=self.responses.tell()
  try:return super().issue(body,opcodes)
  except ValueError:
   self.requests.flush();self.responses.flush()
   request=(self.out/'requests.frames.bin').read_bytes()[rq:];response=(self.out/'responses.frames.bin').read_bytes()[rp:]
   if len(request)>=16 and len(response)>=16:
    magic,length=struct.unpack_from('<8sQ',response)
    if magic==b'HTOWNS01'and length==len(response)-16:
     decoded=decode_response(response[16:])
     if decoded['status']or any(r['error']for r in decoded['rows']):
      W.need(len(self.rows)==before,'one complete refused diagnostic record')
      record=dict(frame=before+1,pid=self.p.pid,opcodes=opcodes,request=pin(request),response=pin(response),decoded_refusal=decoded)
      self.rows.append(record);raise Refusal(record)
   raise
def source():
 lock=json.loads((HERE/'source-lock.json').read_bytes());W.need(not any(p.is_symlink()for p in HERE.rglob('*')),'no source symlinks')
 W.need({p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'},'closed diagnostic source')
 for row in lock['files']:
  p=HERE/row['path'];W.need(pin(p.read_bytes())=={k:row[k]for k in('bytes','sha256')}and p.stat().st_mode&511==420,'whole diagnostic source and mode')
 return lock
def analytic(case,backward_cycle=None):
 x=case['values'];op=case['operation']
 if backward_cycle is None:y=x if op=='clone'else [v+v for v in x]if op=='add_self'else [v*v for v in x]
 else:
  y=[1.]*len(x)if op=='clone'else [2.]*len(x)if op=='add_self'else [2*v for v in x]
  y=[v*backward_cycle for v in y]
 return struct.pack('<'+('f'if case['dtype']==0 else'd')*len(y),*y).hex()
def observe(binary,folder,case):
 s=Session(binary,folder);handles=[];stage='create';record=dict(index=case['index'],case=case,observations=[],backward=[],cleanup=[],status='PENDING',error=None);t=None
 def keep(h):
  W.need(h>0,'actual public Tensor handle')
  if h not in handles:handles.append(h)
  return h
 try:
  desc=dict(dtype=case['dtype'],shape=case['shape'],values=case['values'],requires=case['requires_grad'])
  x=keep(s.create(desc)if case['is_view']else O.Session.create(s,desc));stage='initial_metadata'
  initial=s.tensor(x);record['observations'].append(dict(stage=stage,tensor=initial))
  W.need(initial['is_view']==case['is_view']and initial['requires_grad']==case['requires_grad']and initial['is_leaf'],'actual intended leaf/view factory')
  stage='forward_'+case['operation'];cmd=(case['opcode'],x)if case['operation']=='clone'else(case['opcode'],x,x)
  row=s.one(cmd);W.need(not row['payload'],'ordinary created result');y=keep(row['value'])
  stage='forward_metadata';actual=s.tensor(y);record['observations'].append(dict(stage=stage,tensor=actual))
  W.need(actual['logical_hex']==analytic(case),'exact finite forward analytic control')
  if case['requires_grad']:
   stage='explicit_seed';seed=keep(O.Session.create(s,dict(dtype=case['dtype'],shape=case['shape'],values=[1.]*len(case['values']),requires=False)))
   for cycle,retain in((1,1),(2,0)):
    stage='backward_'+str(cycle);b=s.one((57,y,seed,retain))
    record['backward'].append(dict(cycle=cycle,retain_graph=bool(retain),value=b['value'],payload_hex=b['payload'].hex()))
    stage='gradient_'+str(cycle);g=s.one((91,x));W.need(not g['payload'],'ordinary leaf gradient result');gh=keep(g['value'])
    stage='gradient_metadata_'+str(cycle);gradient=s.tensor(gh);record['observations'].append(dict(stage=stage,tensor=gradient))
    W.need(gradient['logical_hex']==analytic(case,cycle),'exact finite gradient analytic control')
    stage='leaf_after_backward_'+str(cycle);record['observations'].append(dict(stage=stage,tensor=s.tensor(x)))
  stage='audit_before_release';audit=s.one((53,));record['public_audit_before_release']=dict(value=audit['value'],payload_hex=audit['payload'].hex())
  record['status']='OBSERVED_FORWARD_AND_BACKWARD'if case['requires_grad']else'OBSERVED_NO_GRAD_FORWARD'
 except Refusal as e:
  record['status']='NATIVE_PUBLIC_REFUSAL';record['error']=dict(stage=stage,kind='Refusal',record=e.record)
 except Exception as e:
  record['status']='DIAGNOSTIC_ASSERTION_FAILED';record['error']=dict(stage=stage,kind=type(e).__name__,message=str(e))
 finally:
  for h in reversed(handles):
   try:
    r=s.one((41,h));record['cleanup'].append(dict(handle=h,status='RELEASED',value=r['value']))
   except Refusal as e:record['cleanup'].append(dict(handle=h,status='NATIVE_PUBLIC_REFUSAL',record=e.record))
   except Exception as e:record['cleanup'].append(dict(handle=h,status='ERROR',kind=type(e).__name__,message=str(e)))
  try:
   r=s.one((53,));record['public_audit_after_release']=dict(value=r['value'],payload_hex=r['payload'].hex())
  except Exception as e:record['cleanup_audit_error']=dict(kind=type(e).__name__,message=str(e))
  try:t=s.finish()
  except Exception as e:record['terminal_error']=dict(kind=type(e).__name__,message=str(e))
 record['transport']=t;record['frames']=len(s.rows);record['snapshots']=s.snapshots;W.save(folder/'result.json',record);return record
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('root','admission-package','build-basis','basis14','parent','basis-source','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--source-only',action='store_true');a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 source();inputs={}
 def read(p):
  raw=p.read_bytes();inputs[str(p.resolve())]=pin(raw);return raw
 A=module(a.admission_package/'image_admission.py','leafview_diagnostic_complete3815_admission')
 admitted=A.admit(a.root.resolve(),a.build_basis.resolve(),a.basis14.resolve(),read,a.parent.resolve(),a.basis_source.resolve())
 raw=read(a.root/'source-v1/aggregate.hepta')
 import re
 functions={m[1].decode():m[0].decode()for m in re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',raw,re.M)}
 for name in('selected-source.json','dispatch-source.json'):
  for n,b in json.loads((HERE/name).read_bytes()).items():W.need(functions[n]==b,'entire selected current source body')
 plan=json.loads((HERE/'cases.json').read_bytes());W.need(len(plan['cases'])==72,'complete declared diagnostic population')
 if a.source_only:
  for c in plan['cases']:
   W.need(c['opcode']==dict(clone=18,add_self=1,mul_self=3)[c['operation']],'original public ABI')
   W.need(len(c['values'])==math.prod(c['shape'])and c['dtype']in(0,4),'valid finite public factory')
  report=dict(status='PASS_COMPLETE_LEAFVIEW_AD_DIAGNOSTIC_SOURCE',cases=72,complete_image_admission=admitted,inputs=inputs,native_executed=False,Torch_executed=False)
 else:
  binary=a.root/'build-v1/native-first/heptatorch';rows=[]
  for c in plan['cases']:
   row=observe(binary,a.output/f"case-{c['index']:03d}",c);rows.append(row);print(json.dumps(dict(index=c['index'],name=c['name'],status=row['status'],error=row['error']),sort_keys=True),flush=True)
  report=dict(status='COMPLETE_ORDINARY_PUBLIC_AD_DIAGNOSTIC',cases=72,counts=dict(collections.Counter(r['status']for r in rows)),frames=sum(r['frames']for r in rows),snapshots=sum(r['snapshots']for r in rows),complete_image_admission=admitted,inputs=inputs,rows=rows,native_executed=True,Torch_executed=False,fixed_Torch_qualification=False,original_owner_tables_qualified=False,original35_qualified=False)
 for path,want in inputs.items():W.need(pin(Path(path).read_bytes())==want,'complete physical inputs unchanged')
 source();W.save(a.output/'report.json',report);print(json.dumps({k:report[k]for k in('status','cases','native_executed','Torch_executed')},sort_keys=True))
if __name__=='__main__':main()
