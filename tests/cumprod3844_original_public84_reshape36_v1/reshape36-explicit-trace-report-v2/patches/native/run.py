#!/usr/bin/env python3
"""Observe ordinary F64 reshape through only public stdin/stdout protocols."""
from pathlib import Path
import argparse,ast,collections,hashlib,importlib.util,json,math,stat,struct,sys
HERE=Path(__file__).resolve().parent
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
W=module(HERE/'public_wire.py','reshape113_public_wire')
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
 W.need({p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'},'entire closed public36 source')
 for r in lock['files']:
  p=HERE/r['path'];s=p.lstat();W.need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(p.read_bytes())=={k:r[k]for k in('bytes','sha256')},'whole regular0644 source '+r['path'])
 before=(HERE/'basis-public_wire.py').read_bytes();after=(HERE/'public_wire.py').read_bytes();d=json.loads((HERE/'wire-inverse.json').read_bytes());W.need(pin(before)==d['original']and pin(after)==d['derived'],'whole wire source pins');x=before.decode()
 for e in d['changes']:W.need(x.count(e['before'])==e['count'],'one full wire forward edit');x=x.replace(e['before'],e['after'])
 W.need(x.encode()==after,'entire wire forward')
 for e in reversed(d['changes']):W.need(x.count(e['after'])==e['count'],'one full wire reverse edit');x=x.replace(e['after'],e['before'])
 W.need(x.encode()==before and len(d['changes'])==1,'whole original transport retained; only declared raw-copy value domain extends')
 old=(HERE/'basis-observer-run.py').read_bytes();actual=(HERE/'run.py').read_bytes()
 for name in('decode_response','Refusal','Session'):
  nodes=[next(n for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name)for b in(old,actual)]
  W.need(ast.get_source_segment(old.decode(),nodes[0])==ast.get_source_segment(actual.decode(),nodes[1])and ast.dump(nodes[0],include_attributes=False)==ast.dump(nodes[1],include_attributes=False),'complete original public transport '+name)
 plan=json.loads((HERE/'cases.json').read_bytes());pos=json.loads((HERE/'reference-cases.json').read_bytes())['cases'];W.need(len(plan['cases'])==36 and plan['cases'][:24]==pos,'new24 real reference cases and12 exact refusal cases')
 W.need([c['index']for c in plan['cases']]==list(range(36))and [c['expected_status']for c in plan['cases'][24:]]==[7,7,7,1,2,2,2,7,7,2,100,7],'unchanged declared refusal identities and exact error codes')
 module(HERE/'successor_source_check.py','reshape36_saved3840_consumer_source').validate(HERE)
 return lock
def create_raw(s,dtype,shape,raw,requires=False):
 W.need(dtype in(4,5,6)and len(shape)<=4 and len(raw)==math.prod(shape)*(8 if dtype==4 else 2),'complete bounded typed literal')
 cfg=W.Q([len(shape),int(requires),*shape,*([0]*(4-len(shape))),160,len(raw)])
 body=b'HTORCH03'+W.Q([1,160+len(raw),0])+W.Q([97,dtype,96,0,0,0,0,0])+cfg+raw
 r=s.issue(body,[97])[0];W.need(r['value']>0 and not r['payload'],'actual public typed literal');return r['value']
def reshape_command(token,target,*,declared_size=40,reserved=0,payload=None):
 data=W.Q([len(target),*(dimension+(1<<64) if -(1<<63)<=dimension<0 else dimension for dimension in target),*([0]*(4-len(target)))])if payload is None else payload
 return (113,token,W.Payload(data),declared_size,reserved,0,0,0)
def observe(binary,folder,case):
 s=Session(binary,folder);handles=[];state={};cached={};stage='factory';t=None
 record=dict(index=case['index'],case=case,observations=[],cleanup=[],status='PENDING',error=None)
 def keep(h):
  W.need(h>0,'actual public Tensor handle')
  if h not in handles:handles.append(h)
  return h
 def drop(h):
  W.need(h in handles,'one real public handle release');r=s.one((41,h));W.need(r['value']==1 and not r['payload'],'public release');handles.remove(h);record['cleanup'].append(dict(handle=h,status='RELEASED',value=r['value']))
 def capture(label,names):
  for name in names:
   value=s.tensor(state[name]);W.need(value['dtype']==4 and not value['requires_grad']and value['is_leaf'],'declared ordinary untracked F64 tensors')
   cached[name]=value;record['observations'].append(dict(stage=label,role=name,tensor=value))
 try:
  if case.get('negative'):
   dtype=case.get('dtype',4);raw=struct.pack('<d',1.25)if dtype==4 else(bytes.fromhex('003d')if dtype==5 else bytes.fromhex('a03f'))
   empty=case['operation']=='empty_ambiguous';base=keep(create_raw(s,dtype,[0]if empty else[1],b''if empty else raw,case.get('requires_grad',False)))
   before=s.tensor(base)if dtype==4 else None
   if before is not None:record['before_refusal']=before
   if case['operation']=='stale':drop(base)
   target=case.get('target',[1]);command=reshape_command(base,target)
   if case['operation']=='empty_ambiguous':
    command=reshape_command(base,[0,-1])
   elif case['operation']=='reserved':command=reshape_command(base,[1],reserved=1)
   elif case['operation']=='declared_size':command=reshape_command(base,[1],declared_size=32)
   elif case['operation']=='rank5':command=(113,base,W.Payload(W.Q([5,1,1,1,1])),40,0,0,0,0)
   elif case['operation']=='incomplete':command=reshape_command(base,[1],payload=W.Q([1,1,0,0]))
   stage='expected_refusal'
   try:
    if case['operation']=='legacy_query2':
     body=b'HTORCH03'+W.Q([1,96,0])+W.Q([96,base,2,0,0,0,0,0]);accepted=s.issue(body,[96])
    else:accepted=s.run([command])
    record['unexpected_acceptance']=[dict(opcode=r['opcode'],value=r['value'],payload_hex=r['payload'].hex())for r in accepted]
    raise ValueError('declared ordinary invalid command accepted')
   except Refusal as e:
    record['refusal']=e.record;W.need(e.record['decoded_refusal']==dict(status=case['expected_status'],rows=[]),'exact preserved public refusal code and response')
   if dtype==4 and base in handles:
    after=s.tensor(base);W.need(after==before,'rejected command leaves all14 fields and Storage unchanged');record['before_refusal']=before;record['after_refusal']=after
   record['status']='PASS_EXACT_PUBLIC_REFUSAL'
  else:
   raw=b''.join(struct.pack('<Q',int(x,16))for x in case['storage_words']);base=keep(create_raw(s,4,case['base_shape'],raw));state=dict(base=base,input=base)
   for i,op in enumerate(case['operations']):
    old=state['input']
    if op['kind']=='transpose':r=s.one((159,1,1,old,*op['axes']))
    else:
     n=len(op['shape']);padding=[0]*(4-n);data=W.Q([n,*op['shape'],*padding,*op['strides'],*padding,op['offset']]);r=s.one((111,old,W.Payload(data),len(data)))
    W.need(not r['payload'],'ordinary created view');new=keep(r['value']);W.need(new!=old,'distinct public view object')
    if i:state['ancestor']=old
    state['input']=new
   names=['base','input']+(['ancestor']if'ancestor'in state else[])
   stage='before_reshape';capture(stage,names)
   r=s.one(reshape_command(state['input'],case['target']));W.need(not r['payload'],'ordinary created reshape result');state['result']=keep(r['value']);W.need(state['result']not in[state[n]for n in names],'distinct public reshape object')
   stage='after_reshape';capture(stage,names+['result'])
   if case['release_base_before_observation']:
    drop(state.pop('base'));stage='after_base_release';capture(stage,['input','result'])
   if case['mutate']:
    for name,value in [('input',1.25),('result',-2.0)]:
     stage='fill_'+name;version=cached[name]['version'];word=struct.unpack('<Q',struct.pack('<d',value))[0];changed=s.one((201,1,1,state[name],word,1));W.need(not changed['payload'],'ordinary F64 inplace result');capture(stage,['base','input','result']);W.need(cached[name]['version']==version+1,'public F64 mutation increments Version once')
   for h in reversed(handles[:]):
    if h!=state['result']:drop(h)
   state={'result':state['result']};stage='after_all_source_release';capture(stage,['result']);W.need(s.snapshots==case['expected_snapshot_count'],'all declared complete14 snapshots');record['status']='PASS_COMPLETE_PUBLIC_RESHAPE_OBSERVATION'
  stage='audit_before_final_release';r=s.one((53,));record['public_audit_before_release']=dict(value=r['value'],payload_hex=r['payload'].hex());W.need(record['public_audit_before_release']==dict(value=1,payload_hex=''),'complete public audit before final release')
 except Refusal as e:record['status']='NATIVE_PUBLIC_REFUSAL';record['error']=dict(stage=stage,kind='Refusal',record=e.record)
 except Exception as e:record['status']='DIAGNOSTIC_ASSERTION_FAILED';record['error']=dict(stage=stage,kind=type(e).__name__,message=str(e))
 finally:
  for h in reversed(handles[:]):
   try:drop(h)
   except Exception as e:record['cleanup'].append(dict(handle=h,status='ERROR',kind=type(e).__name__,message=str(e)))
  try:
   r=s.one((53,));record['public_audit_after_release']=dict(value=r['value'],payload_hex=r['payload'].hex());W.need(record['public_audit_after_release']==dict(value=1,payload_hex=''),'complete public audit after release')
  except Exception as e:record['cleanup_audit_error']=dict(kind=type(e).__name__,message=str(e))
  try:t=s.finish()
  except Exception as e:record['terminal_error']=dict(kind=type(e).__name__,message=str(e))
 record['transport']=t;record['frames']=len(s.rows);record['snapshots']=s.snapshots;W.save(folder/'result.json',record);return record
def main():
 import os
 W.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated checked native controller');os.umask(0o022)
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('source-root','source-package','build-root','basis','admission-package','binding','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--binding-sha256',required=True);p.add_argument('--source-only',action='store_true');a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);source();binding_raw=a.binding.read_bytes();W.need(pin(binding_raw)['sha256']==a.binding_sha256,'entire frozen actual binding');binding=json.loads(binding_raw);W.need(binding.get('ready')is True,'entire actual3838 J binding required before native');inputs={}
 def identity(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
 def read(path,want=None):
  path=Path(path);s=path.lstat();mode=stat.S_IMODE(s.st_mode);W.need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and mode in(0o644,0o500),'ordinary whole source or executable');b=path.read_bytes();W.need(identity(s)==identity(path.lstat())and len(b)==s.st_size,'stable physical whole input')
  if want is not None:W.need(pin(b)=={k:want[k]for k in('bytes','sha256')},'complete expected input')
  row=dict(**pin(b),mode=mode,physical=identity(s));key=str(path.resolve())
  if key in inputs:W.need(inputs[key]==row,'same physical bytes/mode/identity')
  inputs[key]=row;return b
 read(a.binding,pin(binding_raw));root=a.admission_package.resolve(strict=True);W.need(not any(q.is_symlink()for q in root.rglob('*'))and{q.relative_to(root).as_posix()for q in root.rglob('*')if q.is_file()}=={r['path']for r in binding['files']},'entire frozen current J source closure')
 for r in binding['files']:W.need((root/r['path']).stat().st_mode&511==420,'J source0644');read(root/r['path'],r)
 J=module(root/'admission.py','reshape113_entire_actual3838_admission');admitted=J.admit(a.source_root.resolve(),a.build_root.resolve(),a.basis.resolve(),read,source_package=a.source_package.resolve())
 Q=module(HERE/'parent_reproduction.py','reshape36_explicit_trace_report_contract');C=module(HERE/'trace_controls.py','reshape36_trace_contract_controls');trace_controls=C.run(Q)
 trace_root=a.output.parent/(a.output.name+'-admission-reproduction');trace_root.mkdir(parents=True,exist_ok=False)
 before_api=Q.encode(admitted);before_boundary=Q.encode(dict(admitted,audit=dict(process_attempts=0,Torch_import_attempts=0)))
 for name,raw in [('admission-before-api.json',before_api),('admission-before-boundary.json',before_boundary)]:
  with(trace_root/name).open('xb')as f:f.write(raw)
  (trace_root/name).chmod(0o644)
 W.save(trace_root/'admission-boundary-scope.json',dict(schema='heptatorch.explicit-api-report-comparison.v1',before_api=pin(before_api),before_with_boundary_audit=pin(before_boundary),audit_origin='Explicit zero process/Torch execution facts at the read-only J API boundary; this is not a recovered standalone original.',original_standalone_report=False,native_observation_excluded_from_audit=True))
 W.need(admitted['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and admitted['source']==binding['source']and admitted['native']==binding['native']and admitted['units']==31 and admitted['products_per_side']==66 and admitted['processes']==64 and admitted['original_global_patch_capacity']==32768,'all actual source and paired original native gates')
 B=module(HERE/'source_binding.py','reshape113_full_source_projection');current,parent,historical,proof=B.bind(a,read,admitted,binding)
 cases=json.loads((HERE/'cases.json').read_bytes())['cases'];rows=[]
 if not a.source_only:
  binary=a.build_root/'native-first/heptatorch';read(binary,binding['native'])
  for case in cases:
   row=observe(binary,a.output/('case-%03d'%case['index']),case);rows.append(row);print(json.dumps(dict(index=case['index'],name=case['name'],status=row['status'],error=row['error']),sort_keys=True),flush=True)
 after=J.admit(a.source_root.resolve(),a.build_root.resolve(),a.basis.resolve(),read,source_package=a.source_package.resolve())
 after_api=Q.encode(after)
 with(trace_root/'admission-after-api.json').open('xb')as f:f.write(after_api)
 (trace_root/'admission-after-api.json').chmod(0o644)
 reproduction=Q.compare_parent(after,before_boundary);W.need(reproduction['all_other_fields_identical']and reproduction['whole_original_inverse']and reproduction['whole_reexecuted_forward'],'explicit elapsed-only complete physical admission inverse')
 W.save(trace_root/'admission-reproduction.json',dict(**reproduction,before_api=pin(before_api),after_api=pin(after_api),trace_controls=trace_controls,zero_audit_origin='Explicit read-only API boundary, not a standalone original report'))
 for path,want in list(inputs.items()):read(Path(path),want)
 source();report=dict(status='PASS_COMPLETE_SOURCE_AND_PAIRED_ADMISSION'if a.source_only else'COMPLETE_ORDINARY_PUBLIC_RESHAPE_OBSERVATION',cases=36,counts=dict(collections.Counter(r['status']for r in rows)),rows=rows,frames=sum(r['frames']for r in rows),snapshots=sum(r['snapshots']for r in rows),complete_image_admission=admitted,complete_after_admission=after,complete_admission_reproduction=reproduction,admission_trace_controls=trace_controls,source_projections=proof,inputs=inputs,native_executed=not a.source_only,Torch_executed=False,numerically_qualified=False,tracked_F64_reshape_qualified=False,original35_qualified=False)
 W.save(a.output/'report.json',report);print(json.dumps({k:report[k]for k in('status','cases','counts','frames','snapshots')},sort_keys=True))
if __name__=='__main__':main()
