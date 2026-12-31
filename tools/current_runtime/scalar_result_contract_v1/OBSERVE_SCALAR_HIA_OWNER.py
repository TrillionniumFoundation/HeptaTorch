#!/usr/bin/env python3
"""Actual Scalar records plus all complete original Owner byte endpoints.

No expected Scalar result types are computed. Local diagnostics never replace
the independent formal aggregate-memory, machine64, and source-owned gates.
"""
import argparse,hashlib,importlib.util,json,os,struct,sys,time,traceback
from pathlib import Path
OWNER_INDEX={'bytes':3773,'sha256':'8607f8e365f7fae7508400256043cc6eb0cf681c16cb79d542d146a34c241a21'}
CAPTURE={'bytes':8744,'sha256':'75a307e62f5ab81e80d937cf7db54d87ea5f206648261baf03c5bd4f48c8271d'}
NATIVE={'bytes':16769024,'sha256':'f16eca064f79e3a2cbb06361e2b08e77d5ab755cda1f448bcf1d6f31fed085ea'}
CASE_PIN={'bytes':2530473,'sha256':'161cb5635cbe3bd4678b8ea49e63edbbca40b58d07205853f47b4f061eb87eea'}
NEW_OPS=(61102,61103,61104)
MASK=(1<<64)-1
DEADLINE=time.monotonic()+1500
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def dump(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n')
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def parse(raw):
 need(len(raw)>=32,'whole response header');magic,version,count,status=struct.unpack_from('<8s3Q',raw)
 need(magic==b'HTORSP03' and version==3,'original response magic/version')
 if status and len(raw)==32:need(count==0,'complete original frame refusal');return status,[]
 need(status in (0,7),'success or diagnosed type failure');rows=[];at=32
 for i in range(count+(1 if status else 0)):
  need(at+32<=len(raw),'whole record');op,error,value,size=struct.unpack_from('<4Q',raw,at);at+=32
  need(at+size<=len(raw),'whole payload');payload=raw[at:at+size];at+=size;last=bool(status and i==count)
  need(error==(7 if last else 0),'exact successful prefix and terminal diagnostic')
  if last:need(op in (61100,61101,*NEW_OPS),'declared terminal diagnostic opcode')
  if op in NEW_OPS:
   need(size==0,'Scalar/default no tensor payload')
   if error:need(value>>16<48 and 256<=(value&65535)<=265,'whole default context and diagnostic domain')
   else:need(value<48,'complete native ScalarType domain')
  if op in (61100,61101):
   need(size==0,'unchanged old type no payload')
   if error:need(value==0 or 257<=value<=263,'original pure-type error')
   else:need(value in (0,1) if op==61100 else value<=46,'original pure-type success')
  rows.append({'opcode':op,'error':error,'value':value,'payload':payload})
 need(at==len(raw),'complete response EOF');return status,rows
def word(dtype):return 0 if dtype==6 else 4 if dtype==7 else 1397882880+dtype
def dtype(owner):
 need(owner['length']>=4096 and len(owner['bytes'])==owner['length'],'complete materialized Owner');v=struct.unpack_from('<Q',owner['bytes'],4072)[0];d=6 if v==0 else 7 if v==4 else v-1397882880
 need(0<=d<48 and v==word(d),'canonical default state');return d
def pure(before,after,status):
 need(before['length']==after['length'] and before['live']==after['live']==1 and before['bytes']==after['bytes'],'every pure Owner byte and extent unchanged')
 if status:need(before==after,'whole refusal also retains original Owner mapping')
def mutation(before,after,d):
 b=bytearray(before['bytes']);struct.pack_into('<Q',b,4072,word(d));need(before['length']==after['length'] and before['live']==after['live']==1 and bytes(b)==after['bytes'],'only complete default word changes')
def records_json(rows):return [{**r,'payload':r['payload'].hex()} for r in rows]
def limits():
 r={'nice':os.getpriority(os.PRIO_PROCESS,0),'proc_cgroup':Path('/proc/self/cgroup').read_text()}
 for line in r['proc_cgroup'].splitlines():
  if line.startswith('0::'):
   p=Path('/sys/fs/cgroup')/line[3:].lstrip('/')
   for k in ('memory.max','memory.current','memory.peak','memory.events'):
    try:r[k]=(p/k).read_text().strip()
    except OSError as e:r[k]={'unavailable':type(e).__name__}
 return r
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated assertion-enabled observer')
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in ('owner-root','capture-basis','cases','binary','output'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--require-aggregate-memory-max',action='store_true');a=p.parse_args()
 if os.getpriority(os.PRIO_PROCESS,0)<19:os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
 start_limits=limits()
 if a.require_aggregate_memory_max:need(start_limits.get('memory.max')=='4294967296','actual aggregate4GiB required')
 need(not a.output.exists(),'fresh observer output');a.output.mkdir(parents=True);out=a.output;watched={}
 def bind(p,w=None):
  s=p.lstat();need(p.is_file() and not p.is_symlink() and s.st_nlink==1,'ordinary complete input');b=p.read_bytes();z=p.lstat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),'complete input stable');v=pin(b)
  if w is not None:need(v==w,'whole exact input '+str(p))
  key=str(p.resolve());need(key not in watched or watched[key]==v,'one whole identity');watched[key]=v;return b
 index=json.loads(bind(a.owner_root/'source-index.json',OWNER_INDEX));need({p.relative_to(a.owner_root).as_posix() for p in a.owner_root.rglob('*') if p.is_file()}==set(index['files'])|{'source-index.json'},'all and only original25 Owner files')
 for name,w in index['files'].items():bind(a.owner_root/name,w)
 O=load(a.owner_root/'owner.py','scalar_complete_original_owner25');need(O.INVERSE['whole_original_inverse'] is True,'whole original Owner derivation')
 bind(a.capture_basis,CAPTURE);T=load(a.capture_basis,'scalar_complete_original_capture');T.parse=parse
 bind(a.binary,NATIVE);case_raw=bind(a.cases,CASE_PIN);cases=json.loads(case_raw);need(cases['type_class_rows']==3888 and cases['payload_boundary_rows']==3510 and len(cases['rows'])==7398,'complete7398 frozen requests');need([x['id'] for x in cases['rows']]==list(range(7398)),'exact complete request order')
 dump(out/'INPUT_CASE_IDENTITY.json',CASE_PIN);dump(out/'OBSERVED_START_LIMITS.json',start_limits)
 session=None;observed=[];settings=[];refusals=[];rollback=[];transitions=[];failure=None;started=time.monotonic()
 def exchange(commands,label):
  need(time.monotonic()<DEADLINE,'original1500 inner deadline');before=session.owner();raw=session.exchange(O.wire.packet(commands));after=session.owner();status,records=parse(raw)
  row={'label':label,'frame':len(session.trace),'commands':[list(x) for x in commands],'status':status,'header_record_count':struct.unpack_from('<Q',raw,16)[0],'records':records_json(records),'before_default':dtype(before),'after_default':dtype(after)}
  return before,after,status,records,row
 def setting(d,label):
  before,after,status,records,row=exchange([(61103,1,d,0,0,0,0,0),(61104,1,0,0,0,0,0,0)],label)
  need(status==0 and records==[{'opcode':op,'error':0,'value':d,'payload':b''} for op in (61103,61104)],'whole actual setter/getter results');mutation(before,after,d);settings.append(row);return row
 try:
  Session=T.traced_session(O.wire);session=Session(a.binary,directory=out/'raw');raw=session.exchange(O.wire.packet([]));status,records=parse(raw);need(status==0 and not records and T.mode(session.owner())==0 and dtype(session.owner())==6,'original neutral initialization and Float default');d=6
  for q in cases['rows']:
   if q['default']!=d:setting(q['default'],'matrix-default-%d'%q['id']);d=q['default']
   x=q['a'];y=q['b'];command=(61102,1,x['tag'],x['low'],x['high'],y['tag'],y['low'],y['high'])
   before,after,status,records,row=exchange([command],'matrix-%d'%q['id']);pure(before,after,status);need(status in (0,7) and len(records)==1 and records[0]['opcode']==61102 and records[0]['error']==status,'one whole actual result or diagnostic');need(not status or records[0]['value']>>16==d,'actual full error default context');observed.append({'id':q['id'],'family':q['family'],**row})
   if len(observed)%1000==0:print(json.dumps({'phase':'actual-native-matrix','rows':len(observed),'frames':len(session.trace)}),flush=True)
  for previous in range(48):
   for target in range(48):
    setting(previous,'transition-before-%d-%d'%(previous,target));row=setting(target,'transition-%d-%d'%(previous,target));transitions.append({'previous':previous,'target':target,**row});setting(previous,'rollback-before-%d-%d'%(previous,target))
    commands=[(61103,1,target,0,0,0,0,0),(61102,1,4,1,0,4,0,0),(61102,1,8,0,0,4,0,0),(61104,1,0,0,0,0,0,0)];before,after,status,records,row=exchange(commands,'default-rollback-%d-%d'%(previous,target))
    need(status==7 and len(records)==3 and row['header_record_count']==2 and [r['opcode'] for r in records]==[61103,61102,61102] and [r['error'] for r in records]==[0,0,7] and [r['value'] for r in records]==[target,11,(target<<16)|264],'whole successful prefix/contextual diagnostic/unexecuted getter tail');need(before==after and dtype(after)==previous,'every byte and original mapping of default mutation rolled back');rollback.append({'previous':previous,'attempted':target,**row})
  protocol=[]
  for op in NEW_OPS:
   for ver in (0,2,MASK):protocol.append(('version-%d-%d'%(op,ver),[op,ver,4,1,0,4,0,0] if op==61102 else [op,ver,0,0,0,0,0,0],265))
  for d in (48,49,255,256,(1<<32)-1,1<<63,MASK):protocol.append(('invalid-default-%d'%d,[61103,1,d,0,0,0,0,0],263))
  for op in (61103,61104):
   for at in range(3,8):
    for v in (1,MASK):
     w=[op,1,0,0,0,0,0,0];w[at]=v;protocol.append(('padding-%d-%d-%d'%(op,at,v),w,265))
  for v in (1,47,MASK):protocol.append(('getter-argument-%d'%v,[61104,1,v,0,0,0,0,0],265))
  for side in (0,1):
   for tag in (8,48,MASK):
    w=[61102,1,4,1,0,4,0,0];w[2+side*3]=tag;protocol.append(('invalid-kind-%d-%d'%(side,tag),w,264))
   for tag in (0,1,2,4,5,6,7):
    for padding in (1,MASK):
     w=[61102,1,4,1,0,4,0,0];w[2+side*3]=tag;w[4+side*3]=padding;protocol.append(('scalar-padding-%d-%d-%d'%(side,tag,padding),w,264))
   for v in (2,MASK):
    w=[61102,1,4,1,0,4,0,0];w[3+side*3]=v;protocol.append(('bool-domain-%d-%d'%(side,v),w,264))
  for d in range(48):
   setting(d,'protocol-default-%d'%d)
   for name,w,code in protocol:
    before,after,status,records,row=exchange([w],name+'-default%d'%d);need(status==7 and records==[{'opcode':w[0],'error':7,'value':(d<<16)|code,'payload':b''}],'complete exact malformed command diagnostic');need(before==after,'whole malformed-command Owner mapping and bytes');refusals.append(row)
  setting(6,'final-default-restoration');need(len(observed)==7398 and len(transitions)==len(rollback)==2304 and len(refusals)==48*len(protocol),'all complete planned populations')
 except BaseException:failure=traceback.format_exc()
 finally:
  if session is not None:
   try:session.finish()
   except BaseException:failure=(failure or '')+'\nfinish: '+traceback.format_exc()
  for path,w in list(watched.items()):need(pin(bind(Path(path),w))==w,'every complete original input unchanged')
  report={'schema':'heptatorch.scalar-result.actual-HIA-whole-Owner-observation.v1','status':'PASS_COMPLETE_NATIVE_SCALAR_OWNER_OBSERVATION_ONLY' if failure is None else 'FAIL_ACTUAL_NATIVE_SCALAR_OWNER_OBSERVATION','failure':failure,'elapsed_seconds':time.monotonic()-started,'native':NATIVE,'cases':CASE_PIN,'original_owner_index':OWNER_INDEX,'original_capture':CAPTURE,'parser_overlay_explicit':True,'matrix':observed,'settings':settings,'default_transitions':transitions,'default_mutation_rollbacks':rollback,'protocol_refusals':refusals,'actual_native_pid':session.pid if session else None,'native_exit_code':session.exit_code if session else None,'frames':len(session.trace) if session else 0,'complete_Owner_endpoints':2*len(session.trace) if session else 0,'resource_start':start_limits,'resource_end':limits(),'aggregate4GiB_required':a.require_aggregate_memory_max,'diagnostic_only':not a.require_aggregate_memory_max,'address_limit_substitution_used':False,'native_executed':session is not None,'Torch_executed':False,'oracle_expected_values_computed':False,'runtime_qualified':False,'production_registry_changed':False}
  dump(out/'INPUTS.json',watched);dump(out/'REPORT.json',report);print(json.dumps({'status':report['status'],'matrix':len(observed),'transitions':len(transitions),'rollbacks':len(rollback),'protocol_refusals':len(refusals),'frames':report['frames'],'failure':failure}),flush=True)
 return int(failure is not None)
if __name__=='__main__':raise SystemExit(main())
