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
 old=(HERE/'basis-initial-run.py').read_bytes();actual=(HERE/'basis-run-v5.py').read_bytes();d=json.loads((HERE/'driver-inverse.json').read_bytes())
 W.need(pin(old)==d['before']and pin(actual)==d['after'],'complete diagnostic driver inverse pins')
 text=old.decode()
 for e in d['edits']:W.need(text.count(e['before'])==1,'unique forward driver edit');text=text.replace(e['before'],e['after'],1)
 W.need(text.encode()==actual,'whole diagnostic driver forward derivation')
 for e in reversed(d['edits']):W.need(text.count(e['after'])==1,'unique reverse driver edit');text=text.replace(e['after'],e['before'],1)
 W.need(text.encode()==old,'whole diagnostic driver reverse derivation')
 previous=(HERE/'basis-run-v4.py').read_bytes();d=json.loads((HERE/'scalar204-inverse.json').read_bytes());new=(HERE/'basis-run-v5.py').read_bytes()
 W.need(pin(previous)==d['before']and pin(new)==d['after'],'complete prior diagnostic and Scalar204 pins')
 text=previous.decode()
 for e in d['edits']:W.need(text.count(e['before'])==1,'one complete Scalar204 forward edit');text=text.replace(e['before'],e['after'],1)
 W.need(text.encode()==new,'whole Scalar204 forward')
 for e in reversed(d['edits']):W.need(text.count(e['after'])==1,'one complete Scalar204 reverse edit');text=text.replace(e['after'],e['before'],1)
 W.need(text.encode()==previous,'whole Scalar204 reverse')
 previous=(HERE/'basis-run-v5.py').read_bytes();d=json.loads((HERE/'view-factory-inverse.json').read_bytes());new=(HERE/'run.py').read_bytes()
 W.need(pin(previous)==d['before']and pin(new)==d['after'],'complete actual view factory driver pins')
 text=previous.decode()
 for e in d['edits']:W.need(text.count(e['before'])==1,'one complete view factory forward edit');text=text.replace(e['before'],e['after'],1)
 W.need(text.encode()==new,'whole view factory forward')
 for e in reversed(d['edits']):W.need(text.count(e['after'])==1,'one complete view factory reverse edit');text=text.replace(e['after'],e['before'],1)
 W.need(text.encode()==previous,'whole view factory reverse')
 return lock
def analytic(case,backward_cycle=None):
 x=case['values'];op=case['operation']
 if backward_cycle is None:y=x if op=='clone'else [v+v for v in x]if op=='add_self'else [v*v for v in x]
 else:
  y=[1.]*len(x)if op=='clone'else [2.]*len(x)if op=='add_self'else [2*v for v in x]
  y=[v*backward_cycle for v in y]
 return struct.pack('<'+('f'if case['dtype']==0 else'd')*len(y),*y).hex()
def genuine_leaf_view(s,description,keep):
 dtype=description['dtype'];shape=description['shape'];values=description['values']
 W.need(dtype in(0,4)and len(shape)<=4 and len(values)>0 and math.prod(shape)==len(values),'ordinary dense leaf-view factory domain')
 base=keep(O.Session.create(s,dict(dtype=dtype,shape=[len(values)],values=values,requires=False)))
 stride=1;strides=[]
 for size in reversed(shape):strides.append(stride);stride*=max(1,size)
 strides.reverse();padding=[0]*(4-len(shape))
 if dtype==0:
  shape_payload=W.Q([len(shape),*shape,*padding])
  reshaped=keep(s.one((113,base,W.Payload(shape_payload),len(shape_payload)))['value'])
 else:
  geometry=W.Q([len(shape),*shape,*padding,*strides,*padding,0])
  reshaped=keep(s.one((111,base,W.Payload(geometry),len(geometry)))['value'])
 view=keep(s.one((159,1,1,reshaped,0,0))['value'])
 enabled=s.one((90,view,int(description['requires'])));W.need(enabled['value']==view and not enabled['payload'],'real public view leaf setter')
 return view,[base,reshaped]
def ancestor_observations(s,ancestors):
 rows=[]
 for h in ancestors:
  tensor=s.tensor(h);g=s.one((91,h))
  W.need(not tensor['requires_grad']and g['value']==0 and not g['payload'],'untracked ancestor keeps no gradient')
  rows.append(dict(tensor=tensor,gradient_handle=g['value']))
 return rows
def observe(binary,folder,case):
 s=Session(binary,folder);handles=[];stage='create';record=dict(index=case['index'],case=case,observations=[],backward=[],cleanup=[],status='PENDING',error=None);t=None
 def keep(h):
  W.need(h>0,'actual public Tensor handle')
  if h not in handles:handles.append(h)
  return h
 try:
  desc=dict(dtype=case['dtype'],shape=case['shape'],values=case['values'],requires=case['requires_grad'])
  if case['is_view']:x,ancestors=genuine_leaf_view(s,desc,keep)
  else:x=keep(O.Session.create(s,desc));ancestors=[]
  stage='initial_metadata'
  initial=s.tensor(x);record['observations'].append(dict(stage=stage,tensor=initial))
  W.need(initial['is_view']==case['is_view']and initial['requires_grad']==case['requires_grad']and initial['is_leaf'],'actual intended leaf/view factory')
  record['initial_ancestors']=ancestor_observations(s,ancestors)
  stage='forward_'+case['operation'];cmd=(case['opcode'],x)if case['operation']=='clone'else(2,case['opcode'],x,x)
  row=s.one(cmd);W.need(not row['payload'],'ordinary created result');y=keep(row['value'])
  stage='forward_metadata';actual=s.tensor(y);record['observations'].append(dict(stage=stage,tensor=actual))
  W.need(actual['logical_hex']==analytic(case),'exact finite forward analytic control')
  if case['requires_grad']:
   stage='explicit_seed';seed=keep(O.Session.create(s,dict(dtype=case['dtype'],shape=case['shape'],values=[1.]*len(case['values']),requires=False)))
   if case.get('saved_mutation'):
    stage='mutate_saved_input';before=s.tensor(x);word=struct.unpack('<I'if case['dtype']==0 else'<Q',struct.pack('<f'if case['dtype']==0 else'<d',1.25))[0]
    command=(204,1,2,x,4,struct.unpack('<Q',struct.pack('<d',1.25))[0],1,0)if case['dtype']==0 else(201,1,1,x,word,1)
    changed=s.one(command);after=s.tensor(x)
    W.need(after['version']==before['version']+1,'actual public in-place version increment')
    record['saved_mutation']=dict(before=before,after=after,value=changed['value'],payload_hex=changed['payload'].hex())
    stage='backward_after_saved_mutation'
    try:
     accepted=s.one((57,y,seed,0));record['unexpected_backward_after_mutation']=dict(value=accepted['value'],payload_hex=accepted['payload'].hex())
    except Refusal as e:
     record['status']='REFUSAL_AFTER_OBSERVED_SAVED_INPUT_MUTATION';record['saved_refusal']=e.record
    else:raise ValueError('backward accepted a changed saved mul input')
    record['ancestors_after_mutation_refusal']=ancestor_observations(s,ancestors)
   for cycle,retain in(()if case.get('saved_mutation')else((1,1),(2,0))):
    stage='backward_'+str(cycle);b=s.one((57,y,seed,retain))
    record['backward'].append(dict(cycle=cycle,retain_graph=bool(retain),value=b['value'],payload_hex=b['payload'].hex()))
    stage='gradient_'+str(cycle);g=s.one((91,x));W.need(not g['payload'],'ordinary leaf gradient result');gh=keep(g['value'])
    stage='gradient_metadata_'+str(cycle);gradient=s.tensor(gh);record['observations'].append(dict(stage=stage,tensor=gradient))
    W.need(gradient['logical_hex']==analytic(case,cycle),'exact finite gradient analytic control')
    stage='leaf_after_backward_'+str(cycle);record['observations'].append(dict(stage=stage,tensor=s.tensor(x)))
    record['observations'].append(dict(stage='ancestors_after_backward_'+str(cycle),ancestors=ancestor_observations(s,ancestors)))
  stage='audit_before_release';audit=s.one((53,));record['public_audit_before_release']=dict(value=audit['value'],payload_hex=audit['payload'].hex())
  if not case.get('saved_mutation'):record['status']='OBSERVED_FORWARD_AND_BACKWARD'if case['requires_grad']else'OBSERVED_NO_GRAD_FORWARD'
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
 for n in('root','admission-package','build-basis','basis14','parent','basis-source','candidate-root','candidate-admission','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--source-only',action='store_true');a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 source();inputs={}
 def read(p,wanted=None):
  W.need(p.is_file()and not p.is_symlink(),'actual regular physical source')
  raw=p.read_bytes()
  if wanted is not None:W.need(pin(raw)==wanted,'complete expected physical input pin')
  inputs[str(p.resolve())]=pin(raw);return raw
 A=module(a.admission_package/'image_admission.py','leafview_diagnostic_complete3815_admission')
 admitted=A.admit(a.root.resolve(),a.build_basis.resolve(),a.basis14.resolve(),read,a.parent.resolve(),a.basis_source.resolve())
 V=module(a.candidate_admission/'image_admission.py','leafview_diagnostic_complete_candidate_admission')
 candidate_admitted=V.admit(a.candidate_root.resolve(),a.build_basis.resolve(),a.basis14.resolve(),read,(a.root/'source-v1/aggregate.hepta').resolve(),a.basis_source.resolve(),a.root.resolve(),a.admission_package.resolve(),a.parent.resolve())
 raw=read(a.root/'source-v1/aggregate.hepta')
 import re
 functions={m[1].decode():m[0].decode()for m in re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',raw,re.M)}
 for name in('selected-source.json','dispatch-source.json','fill-source.json','actual-binary-dispatch.json','scalar-fill-source.json','view-factory-source.json'):
  for n,b in json.loads((HERE/name).read_bytes()).items():W.need(functions[n]==b,'entire selected current source body')
 plan=json.loads((HERE/'cases.json').read_bytes());W.need(len(plan['cases'])==84,'complete declared diagnostic population')
 if a.source_only:
  for c in plan['cases']:
   W.need(c['opcode']==dict(clone=18,add_self=1,mul_self=3)[c['operation']],'internal binary operation kind or public clone opcode')
   W.need(len(c['values'])==math.prod(c['shape'])and c['dtype']in(0,4),'valid finite public factory')
  report=dict(status='PASS_COMPLETE_LEAFVIEW_AD_DIAGNOSTIC_SOURCE',cases=84,complete_image_admission=admitted,complete_candidate_admission=candidate_admitted,inputs=inputs,native_executed=False,Torch_executed=False)
 else:
  binary=a.candidate_root/'build-v1/native-first/heptatorch';rows=[]
  for c in plan['cases']:
   row=observe(binary,a.output/f"case-{c['index']:03d}",c);rows.append(row);print(json.dumps(dict(index=c['index'],name=c['name'],status=row['status'],error=row['error']),sort_keys=True),flush=True)
  report=dict(status='COMPLETE_ORDINARY_PUBLIC_AD_DIAGNOSTIC',cases=84,counts=dict(collections.Counter(r['status']for r in rows)),frames=sum(r['frames']for r in rows),snapshots=sum(r['snapshots']for r in rows),complete_image_admission=admitted,complete_candidate_admission=candidate_admitted,inputs=inputs,rows=rows,native_executed=True,Torch_executed=False,fixed_Torch_qualification=False,original_owner_tables_qualified=False,original35_qualified=False)
 for path,want in inputs.items():W.need(pin(Path(path).read_bytes())==want,'complete physical inputs unchanged')
 source();W.save(a.output/'report.json',report);print(json.dumps({k:report[k]for k in('status','cases','native_executed','Torch_executed')},sort_keys=True))
if __name__=='__main__':main()
