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
 previous=(HERE/'basis-run-v5.py').read_bytes();d=json.loads((HERE/'view-factory-inverse.json').read_bytes());new=(HERE/'basis-run-v6.py').read_bytes()
 W.need(pin(previous)==d['before']and pin(new)==d['after'],'complete actual view factory driver pins')
 text=previous.decode()
 for e in d['edits']:W.need(text.count(e['before'])==1,'one complete view factory forward edit');text=text.replace(e['before'],e['after'],1)
 W.need(text.encode()==new,'whole view factory forward')
 for e in reversed(d['edits']):W.need(text.count(e['after'])==1,'one complete view factory reverse edit');text=text.replace(e['after'],e['before'],1)
 W.need(text.encode()==previous,'whole view factory reverse')
 previous=(HERE/'basis-run-v6.py').read_bytes();d=json.loads((HERE/'runtime-binding-inverse.json').read_bytes());new=(HERE/'basis-run-v7.py').read_bytes()
 W.need(pin(previous)==d['before']and pin(new)==d['after'],'entire current runtime binding pins')
 text=previous.decode()
 for e in d['edits']:W.need(text.count(e['before'])==1,'one whole runtime binding forward edit');text=text.replace(e['before'],e['after'],1)
 W.need(text.encode()==new,'entire current runtime binding forward')
 for e in reversed(d['edits']):W.need(text.count(e['after'])==1,'one whole runtime binding reverse edit');text=text.replace(e['after'],e['before'],1)
 W.need(text.encode()==previous,'entire current runtime binding reverse')
 previous=(HERE/'basis-run-v7.py').read_bytes();d=json.loads((HERE/'joint-runtime-inverse.json').read_bytes());new=(HERE/'basis-run-v8.py').read_bytes()
 W.need(pin(previous)==d['before']and pin(new)==d['after'],'entire original84 and new3837 binding pins')
 text=previous.decode()
 for e in d['edits']:W.need(text.count(e['before'])==1,'one full3837 binding forward edit');text=text.replace(e['before'],e['after'],1)
 W.need(text.encode()==new,'whole3837 binding forward')
 for e in reversed(d['edits']):W.need(text.count(e['after'])==1,'one full3837 binding reverse edit');text=text.replace(e['after'],e['before'],1)
 W.need(text.encode()==previous,'whole original84 binding reverse')
 old_binding=(HERE/'basis-runtime-admission-inputs-v7.json').read_bytes();new_binding=(HERE/'basis-runtime-admission-inputs-v8.json').read_bytes();q=json.loads((HERE/'joint-input-binding-inverse.json').read_bytes())
 W.need(pin(old_binding)==q['original']and pin(new_binding)==q['derived']and old_binding.decode().replace(q['before'],q['after'],1)==new_binding.decode()and new_binding.decode().replace(q['after'],q['before'],1)==old_binding.decode(),'entire runtime input binding forward/reverse')
 previous=(HERE/'basis-run-v8.py').read_bytes();new=(HERE/'basis-run3838.py').read_bytes();d=json.loads((HERE/'incoming-runtime-inverse.json').read_bytes())
 W.need(pin(previous)==d['before']and pin(new)==d['after'],'whole original84 and incoming3838 runtime pins')
 text=previous.decode()
 for e in d['edits']:W.need(text.count(e['before'])==1,'one whole incoming runtime forward edit');text=text.replace(e['before'],e['after'],1)
 W.need(text.encode()==new,'whole incoming3838 forward')
 for e in reversed(d['edits']):W.need(text.count(e['after'])==1,'one whole incoming runtime reverse edit');text=text.replace(e['after'],e['before'],1)
 W.need(text.encode()==previous,'whole original3837 observer recovered')
 old_binding=(HERE/'basis-runtime-admission-inputs-v8.json').read_bytes();new_binding=(HERE/'basis-runtime-admission-inputs3838.json').read_bytes();q=json.loads((HERE/'incoming-input-binding-inverse.json').read_bytes())
 W.need(pin(old_binding)==q['original']and pin(new_binding)==q['derived']and old_binding==q['before'].encode()and new_binding==q['after'].encode(),'whole old and new input bindings preserved')
 W.need(old_binding.decode().replace(q['before'],q['after'],1)==new_binding.decode()and new_binding.decode().replace(q['after'],q['before'],1)==old_binding.decode(),'whole input binding forward and reverse')
 module(HERE/'successor_source_check.py','public84_saved3840_consumer_source').validate(HERE)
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
 import os,re,stat
 W.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original checked isolated Python')
 os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('source-root','source-package','build-root','basis','admission-package','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--source-only',action='store_true');a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 source();inputs={}
 def identity(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
 def read(path,wanted=None):
  path=Path(path);before=path.lstat();mode=stat.S_IMODE(before.st_mode)
  W.need(stat.S_ISREG(before.st_mode)and not path.is_symlink()and before.st_nlink==1 and mode in(0o644,0o500),'whole actual regular physical source or executable')
  raw=path.read_bytes();W.need(identity(before)==identity(path.lstat())and len(raw)==before.st_size,'whole stable read')
  if wanted is not None:W.need(pin(raw)=={k:wanted[k]for k in('bytes','sha256')},'complete expected physical input pin')
  row=dict(**pin(raw),mode=mode,physical=identity(before));key=str(path.resolve())
  if key in inputs:W.need(inputs[key]==row,'same whole input bytes/mode/identity')
  inputs[key]=row;return raw
 binding=json.loads((HERE/'runtime-admission-inputs.json').read_bytes());W.need(binding.get('ready')is True,'complete actual3838 admission binding is required');aroot=a.admission_package.resolve(strict=True)
 W.need(not any(q.is_symlink()for q in aroot.rglob('*'))and{q.relative_to(aroot).as_posix()for q in aroot.rglob('*')if q.is_file()}=={r['path']for r in binding['files']},'entire frozen retained800 admission source closure')
 for row in binding['files']:
  path=aroot/row['path'];W.need(path.stat().st_mode&511==420,'original admission source0644');read(path,row)
 for inverse in binding['whole_inverses']:
  before=read(aroot/inverse['before_file']);after=read(aroot/inverse['after_file']);d=json.loads(read(aroot/inverse['derivation_file']))
  W.need(pin(before)==d['original']and pin(after)==d['derived'],'complete original admission inverse pins');text=before
  for edit in d['changes']:
   x=edit['before'].encode();y=edit['after'].encode();W.need(text.count(x)==edit['count'],'all original admission forward occurrences');text=text.replace(x,y)
  W.need(text==after,'entire admission forward')
  for edit in reversed(d['changes']):
   x=edit['before'].encode();y=edit['after'].encode();W.need(text.count(y)==edit['count'],'all original admission reverse occurrences');text=text.replace(y,x)
  W.need(text==before,'entire admission reverse')
 J=module(aroot/'admission.py','public84_complete_current_retained800_admission')
 admitted=J.admit(a.source_root.resolve(),a.build_root.resolve(),a.basis.resolve(),read,source_package=a.source_package.resolve())
 W.need(admitted['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and admitted['source']==binding['source']and admitted['native']==binding['native']and admitted['units']==31 and admitted['products_per_side']==66 and admitted['processes']==64 and admitted['original_global_patch_capacity']==32768,'complete same actual retained800 image')
 B=module(HERE/'source_binding.py','public84_complete3838_source_projection_binding')
 current,parent,historical,incoming_source_proof=B.bind(a,read,admitted,binding)
 def bodies(raw):return {m[1].decode():m[0].decode()for m in re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',raw,re.M)}
 now=bodies(current);prior=bodies(parent);old=bodies(historical);W.need(len(now)==3844 and len(prior)==3836 and set(now)-set(prior)=={'f32savedfill3836_metadata','f32savedfill3838_incoming_valid','f32savedfill3840_saved_refs','f32savedfill3840_retained_valid','publiccumprod3844_previous_tensor','publiccumprod3844_float_tensor','publiccumprod3844_float_fill','publiccumprod3844_float_lane'}and {n for n in prior if prior[n]!=now[n]}=={'to_command','f64elementaryfill3132_previous_u1524_rankn_fill_admit','u1524_rankn_i64_cumprod_tensor'},'entire current3844 and parent3836 function populations')
 selected_proof={"complete3844_source_projections":incoming_source_proof}
 for filename in('selected-source.json','dispatch-source.json','fill-source.json','actual-binary-dispatch.json','scalar-fill-source.json','view-factory-source.json'):
  selected=json.loads((HERE/filename).read_bytes());actual=old if filename=='selected-source.json'else prior
  for name,body in selected.items():W.need(actual[name]==body,'entire selected historical/current source body')
  selected_proof[filename]=dict(functions=len(selected),actual_source=pin(historical if filename=='selected-source.json'else parent),historical_parent_only=True,current3844_bound_by_all_complete_parent_inverses=True)
 plan=json.loads((HERE/'cases.json').read_bytes());W.need(len(plan['cases'])==84,'complete original84 population')
 for c in plan['cases']:
  W.need(c['opcode']==dict(clone=18,add_self=1,mul_self=3)[c['operation']],'internal binary operation kind or public clone opcode')
  W.need(len(c['values'])==math.prod(c['shape'])and c['dtype']in(0,4),'valid finite public factory')
 if a.source_only:
  report=dict(status='PASS_COMPLETE_LEAFVIEW_AD_DIAGNOSTIC_SOURCE',cases=84,complete_image_admission=admitted,complete_candidate_admission=admitted,selected_source_proof=selected_proof,inputs=inputs,native_executed=False,Torch_executed=False)
 else:
  binary=a.build_root/'native-first/heptatorch';W.need(pin(read(binary,binding['native']))==admitted['native'],'same actual fully admitted binary');rows=[]
  for c in plan['cases']:
   row=observe(binary,a.output/f"case-{c['index']:03d}",c);rows.append(row);print(json.dumps(dict(index=c['index'],name=c['name'],status=row['status'],error=row['error']),sort_keys=True),flush=True)
  report=dict(status='COMPLETE_ORDINARY_PUBLIC_AD_DIAGNOSTIC',cases=84,counts=dict(collections.Counter(r['status']for r in rows)),frames=sum(r['frames']for r in rows),snapshots=sum(r['snapshots']for r in rows),complete_image_admission=admitted,complete_candidate_admission=admitted,selected_source_proof=selected_proof,inputs=inputs,rows=rows,native_executed=True,Torch_executed=False,fixed_Torch_qualification=False,original_owner_tables_qualified=False,original35_qualified=False)
 for path,want in list(inputs.items()):read(Path(path),want)
 source();W.save(a.output/'report.json',report);print(json.dumps({k:report[k]for k in('status','cases','native_executed','Torch_executed')},sort_keys=True))
if __name__=='__main__':main()
