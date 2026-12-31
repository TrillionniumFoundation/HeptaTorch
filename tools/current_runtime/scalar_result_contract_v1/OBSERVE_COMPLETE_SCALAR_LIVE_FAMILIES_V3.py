#!/usr/bin/env python3
"""Run every original Scalar/default row inside both full original live-family fixtures."""
import argparse,ast,hashlib,importlib.util,io,json,os,signal,struct,sys,time,traceback,types,zipfile
from pathlib import Path
NATIVE={'bytes':16769024,'sha256':'f16eca064f79e3a2cbb06361e2b08e77d5ab755cda1f448bcf1d6f31fed085ea'}
ORIGINAL_INDEX={'bytes':2285,'sha256':'af0020952028e89c1c0a0940cc5570c53dcf054a3fce0779c35d72328d48032b'}
OWNER_INDEX={'bytes':3773,'sha256':'8607f8e365f7fae7508400256043cc6eb0cf681c16cb79d542d146a34c241a21'}
ORIGINAL_NATIVE={'bytes':16222,'sha256':'4ac1d9cf4f0f42a60a45cd6c16c2b9d8e458a2c83a96b8169f0ccd5360e12979'}
OVERLAY={'bytes':16409,'sha256':'200f2eee0bc02b685033ae348dd21332149be40f4082967c7b58e2a24577bd54'}
SCALAR_BASIS={'bytes':12482,'sha256':'544a1f85803ece01dc940fd8074b93c36557dfc99643e579119f9a35cda67d2b'}
POPULATION={'bytes':4613,'sha256':'f9414f008ac4699c9e88e451c16e58140d8b5395c82a59e799ecf8c5eac54eee'}
REFERENCE={'bytes':298778,'sha256':'e285474943c16cc5b2bbceb9f6cc56e9910276b4396237299cb858bdaf1a5182'}
CASES={'bytes':2530473,'sha256':'161cb5635cbe3bd4678b8ea49e63edbbca40b58d07205853f47b4f061eb87eea'}
EDITS=[
("def run_family(binary,out,spec,repo,plan,T,F,B,wire,physical):","def run_family(binary,out,spec,repo,plan,T,F,B,wire,physical,scalar_hooks=None):"),
("    need(before_mode==(0 if label=='unselected-enable-leaf' else self.family),'actual declared insertion state')\n","    need(before_mode==(0 if label=='unselected-enable-leaf' else self.family),'actual declared insertion state')\n    if scalar_hooks is not None:scalar_hooks.before(self,label)\n"),
("   return records\n row=dict(name='dtype%d-rank%d-family%d'%tuple(spec),status='FAIL',error=None);current=None","   if selected and readonly and scalar_hooks is not None:scalar_hooks.after(self,label,commands,records)\n   return records\n row=dict(name='dtype%d-rank%d-family%d'%tuple(spec),status='FAIL',error=None);current=None")]
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def dump(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with path.open('wb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==raw,'whole written report inverse')
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module);return module
def alarm(signum,frame):raise TimeoutError('actual1500-second complete live-family observer child deadline')
class Hooks:
 def __init__(self,S,T,cases,family,deadline):
  self.S,self.T,self.cases,self.family,self.deadline=S,T,cases,family,deadline;self.current=None;self.population=None;self.labels=[];self.preludes=[];self.mixed=[];self.foreign=[];self.framing=[];self.new_unknown_boundaries=[]
 def exchange(self,commands,label):
  need(time.monotonic()<self.deadline,'actual1500 child deadline');c=self.current;before=c.session.owner();raw=c.session.exchange(c.wire.packet(commands));after=c.session.owner();status,records=self.S.parse(raw)
  need(self.T.mode(before)==self.T.mode(after),'Scalar/default preserves committed family')
  row={'label':label,'frame':len(c.session.trace),'commands':[list(x)for x in commands],'status':status,'header_record_count':struct.unpack_from('<Q',raw,16)[0],'records':self.S.records_json(records),'before_default':self.S.dtype(before),'after_default':self.S.dtype(after),'committed_family':self.T.mode(after)}
  return before,after,status,records,row
 def before(self,current,label):
  self.current=current;self.labels.append(label);entry=current.session.owner();initial=self.S.dtype(entry)
  before,after,status,records,row=self.exchange([(61104,1,0,0,0,0,0,0),(61102,1,4,1,0,4,0,0)],'prelude-'+label)
  need(status==0 and records==[{'opcode':61104,'error':0,'value':initial,'payload':b''},{'opcode':61102,'error':0,'value':11,'payload':b''}],'whole prelude getter and Bool result');self.S.pure(before,after,status);self.preludes.append(row)
  before,after,status,records,row=self.exchange([(61105,1,6,6,0,0,0,0)],'new-unknown-opcode-61105-'+label)
  need(status==4 and records==[]and row['header_record_count']==0 and before==after,'first opcode outside expanded Scalar range retains entire unknown-command refusal')
  self.new_unknown_boundaries.append(row)
  if label=='first-gradient-data':
   need(self.population is None and initial==6 and self.T.mode(entry)==self.family,'complete original population starts once inside real selected family')
   carrier=types.SimpleNamespace(wire=current.wire,population_state={});self.population=carrier.population_state
   self.population=self.S.complete_population(current.session,carrier,self.cases,self.deadline)
  after=current.session.owner();need(entry['bytes']==after['bytes']and entry['length']==after['length']and entry['live']==after['live']and self.T.mode(after)==self.T.mode(entry),'whole insertion restores original fixture Owner bytes and state')
 def after(self,current,label,commands,records):
  self.current=current;S,T=self.S,self.T;need(label in('first-gradient-data','modern-view-read')and len(commands)==len(records)==2,'whole original two-public-read fixture')
  original_call=current.calls[-1];need(original_call['label']==label,'actual unchanged original public read call')
  anchors=[t['frame']for t in current.session.trace if t['request']['sha256']==original_call['request_sha256']and t['response']['sha256']==original_call['response_sha256']]
  need(len(anchors)==1,'one exact complete original public-read frame before all inserted mixtures')
  anchor_frame=anchors[0];initial=S.dtype(current.session.owner())
  combined=[(61104,1,0,0,0,0,0,0),(61102,1,4,1,0,4,0,0),commands[0],(61103,1,7,0,0,0,0,0),(61102,1,0,0,0,1,0,0),commands[1],(61103,1,initial,0,0,0,0,0),(61104,1,0,0,0,0,0,0)]
  before,after,status,mixed,row=self.exchange(combined,label+'-scalar-same-frame-success')
  need(status==0 and len(mixed)==8 and [r['opcode']for r in mixed]==[c[0]for c in combined],'entire live read/default/Scalar frame')
  need([{k:mixed[i][k]for k in('opcode','value','payload')}for i in(2,5)]==records and all(mixed[i]['error']==0 for i in(2,5)),'entire original read payloads and values')
  need([mixed[i]['value']for i in(0,1,3,4,6,7)]==[initial,11,7,7,initial,initial],'complete transient default results within frame');S.pure(before,after,status)
  self.mixed.append({'kind':'same-frame-success','anchor_frame':anchor_frame,'original_read_records':[{**r,'payload':r['payload'].hex()}for r in records],**row})
  for target in range(48):
   combined=[(61103,1,target,0,0,0,0,0),commands[0],(61102,1,8,0,0,4,0,0),commands[1]]
   before,after,status,mixed,row=self.exchange(combined,label+'-scalar-read-prefix-rollback-default%d'%target)
   need(status==7 and len(mixed)==3 and row['header_record_count']==2 and [r['opcode']for r in mixed]==[c[0]for c in combined[:3]]and before==after,'whole live read/default prefix rollback and unexecuted second read')
   need(mixed[0]=={'opcode':61103,'error':0,'value':target,'payload':b''}and {k:mixed[1][k]for k in('opcode','value','payload')}==records[0]and mixed[1]['error']==0 and mixed[2]=={'opcode':61102,'error':7,'value':(target<<16)|264,'payload':b''},'entire read prefix and contextual error')
   self.mixed.append({'kind':'read-prefix-rollback','target':target,'anchor_frame':anchor_frame,'original_read_record':{**records[0],'payload':records[0]['payload'].hex()},'unexecuted_commands':1,**row})
   if label=='first-gradient-data':
    combined=[(current.family,1,3,current.tokens['base'],0,0,0,0),(61103,1,target,0,0,0,0,0),(61102,1,8,0,0,4,0,0),(current.family,1,2,current.tokens['base'],0,0,0,0)]
    before,after,status,mixed,row=self.exchange(combined,'gradient-clear-default-prefix-rollback-%d'%target)
    need(status==7 and len(mixed)==3 and row['header_record_count']==2 and before==after,'actual live gradient clear and default mutation completely roll back')
    need(mixed==[{'opcode':current.family,'error':0,'value':1,'payload':b''},{'opcode':61103,'error':0,'value':target,'payload':b''},{'opcode':61102,'error':7,'value':(target<<16)|264,'payload':b''}],'complete gradient-clear acknowledgment/default/error records')
    self.mixed.append({'kind':'gradient-clear-default-prefix-rollback','target':target,'unexecuted_commands':1,**row})
  foreign=220 if current.family==217 else 217
  for new_command in[(61102,1,4,1,0,4,0,0),(61103,1,7,0,0,0,0,0),(61104,1,0,0,0,0,0,0)]:
   for reverse in(False,True):
    foreign_command=(foreign,1,2,current.tokens['base'],0,0,0,0);combined=[foreign_command,new_command]if reverse else[new_command,foreign_command]
    before,after,status,rows,row=self.exchange(combined,label+'-foreign-%d-order%d'%(new_command[0],int(reverse)))
    need(status==7 and rows==[]and row['header_record_count']==0 and before==after and T.mode(after)==current.family,'whole original preflight refuses foreign family before every Scalar/default command')
    self.foreign.append({'new_opcode':new_command[0],'foreign_family':foreign,'reverse':reverse,**row})
  for opcode in(61102,61103,61104):
   command=[opcode,1,4,1,0,4,0,0]if opcode==61102 else[opcode,1,0,0,0,0,0,0]
   for mutation in('magic_first_byte','declared_size_plus8','frame_padding_one','count_two_for_one'):
    packet=bytearray(current.wire.packet([command]))
    if mutation=='magic_first_byte':packet[0]^=1
    elif mutation=='declared_size_plus8':struct.pack_into('<Q',packet,16,len(packet)+8)
    elif mutation=='frame_padding_one':struct.pack_into('<Q',packet,24,1)
    else:struct.pack_into('<Q',packet,8,2)
    before=current.session.owner();raw=current.session.exchange(bytes(packet));after=current.session.owner();status,rows=S.parse(raw)
    need(status==100 and not rows and before==after,'complete original framing refusal and every Owner byte/mapping')
    self.framing.append({'label':label+'-scalar-frame-%d-%s'%(opcode,mutation),'frame':len(current.session.trace),'opcode':opcode,'unmutated_command':command,'mutation':mutation,'status':status,'records':[],'committed_family':T.mode(after),'before_default':S.dtype(before),'after_default':S.dtype(after)})
  need(S.dtype(current.session.owner())==initial,'entire mixed suite restores original default')
 def report(self):
  return {'schema':'heptatorch.scalar-result.complete-live-family-insertion.v1','family':self.family,'insertion_labels':self.labels,'original_complete_population':self.population,'preludes':self.preludes,'mixed_frames':self.mixed,'foreign_preflight':self.foreign,'frame_boundaries':self.framing,'new_unknown_boundaries':self.new_unknown_boundaries,'host_expected_Scalar_matrix_computed':False,'native_executed':True,'Torch_executed':False,'runtime_qualified':False}
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated assertion-enabled live-family observer')
 p=argparse.ArgumentParser(allow_abbrev=False)
 for key in('original-observer','owner-root','scalar-basis','population','family-overlay','reference-archive','binary','output'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--require-aggregate-memory-max',action='store_true');a=p.parse_args();need(not a.output.exists(),'fresh full live-family output');a.output.mkdir(parents=True);out=a.output
 if os.getpriority(os.PRIO_PROCESS,0)<19:os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
 started=time.monotonic();deadline=started+1500;signal.signal(signal.SIGALRM,alarm);signal.alarm(1500);watched={};families=[];error=None;limits_begin=None
 def bind(path,w=None):
  before=path.lstat();need(path.is_file()and not path.is_symlink()and before.st_nlink==1,'ordinary whole bound input');raw=path.read_bytes();after=path.lstat()
  fields=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')
  need(tuple(getattr(before,k)for k in fields)==tuple(getattr(after,k)for k in fields),'whole physical input identity stable');identity=pin(raw)
  if w is not None:need(identity==w,'entire fixed input '+str(path))
  key=str(path.resolve());need(key not in watched or watched[key]==identity,'one repeated full input identity');watched[key]=identity;return raw
 try:
  index=json.loads(bind(a.original_observer/'source-index.json',ORIGINAL_INDEX))
  need({p.relative_to(a.original_observer).as_posix()for p in a.original_observer.rglob('*')if p.is_file()}==set(index['files'])|{'source-index.json'},'all and only original full observer closure')
  for name,w in index['files'].items():bind(a.original_observer/name,w)
  owner_index=json.loads(bind(a.owner_root/'source-index.json',OWNER_INDEX))
  need({p.relative_to(a.owner_root).as_posix()for p in a.owner_root.rglob('*')if p.is_file()}==set(owner_index['files'])|{'source-index.json'},'all and only original25 Owner source closure')
  for name,w in owner_index['files'].items():bind(a.owner_root/name,w)
  original=bind(a.original_observer/'native.py',ORIGINAL_NATIVE).decode();overlay=bind(a.family_overlay,OVERLAY).decode();back=overlay
  for before,after in reversed(EDITS):need(back.count(after)==1,'one whole overlay inverse site');back=back.replace(after,before)
  need(back==original,'entire original native.py recovered by exact three edits')
  scalar=bind(a.scalar_basis,SCALAR_BASIS).decode();population=bind(a.population,POPULATION).decode();S=load(a.scalar_basis,'_fixed_complete_original_Scalar_capture');limits_begin=S.limits()
  need(limits_begin['nice']==19,'original nice19 retained')
  if a.require_aggregate_memory_max:need(limits_begin.get('memory.max')=='4294967296','actual aggregate MemoryMax4GiB; no address-space substitution')
  hs=scalar.index(' def exchange(commands,label):\n');he=scalar.index(' try:\n  Session=',hs);bs=scalar.index("  for q in cases['rows']:\n",he);be=scalar.index(' except BaseException:failure=',bs)
  helpers=scalar[hs:he];body=scalar[bs:be];moved='\n'.join(line[1:]if line.startswith(' ')else line for line in body.split('\n'))
  prefix="def complete_population(session,O,cases,DEADLINE):\n observed=[];settings=[];refusals=[];rollback=[];transitions=[];d=6\n O.population_state.update({'matrix':observed,'settings':settings,'default_transitions':transitions,'default_mutation_rollbacks':rollback,'protocol_refusals':refusals})\n"
  suffix=" return {'matrix':observed,'settings':settings,'default_transitions':transitions,'default_mutation_rollbacks':rollback,'protocol_refusals':refusals,'whole_protocol_definitions':protocol,'frames_observed_at_finish':len(session.trace)}\n"
  need(population==prefix+helpers+moved+suffix,'complete original7398/2304/2304/3696 population and helpers unchanged except one indentation level')
  tree=ast.parse(population);need(len(tree.body)==1 and isinstance(tree.body[0],ast.FunctionDef)and tree.body[0].name=='complete_population','only the exact whole extracted function is defined')
  before_names=set(S.__dict__);exec(compile(population,str(a.population),'exec'),S.__dict__)
  need(set(S.__dict__)-before_names=={'complete_population'},'no hidden module execution or name replacement')
  archive=bind(a.reference_archive,REFERENCE)
  with zipfile.ZipFile(io.BytesIO(archive))as z:
   need(len(z.infolist())==97 and len({i.filename for i in z.infolist()})==97,'full original97 reference archive')
   for info in z.infolist():need(len(z.read(info))==info.file_size,'every original member CRC and EOF')
   case_raw=z.read('attempt-v3/EXPLICIT_CPP_CASES.json')
  need(pin(case_raw)==CASES,'whole7398 original request bytes');cases=json.loads(case_raw)
  need(cases['type_class_rows']==3888 and cases['payload_boundary_rows']==3510 and len(cases['rows'])==7398 and [r['id']for r in cases['rows']]==list(range(7398)),'entire7398 request population and order')
  bind(a.binary,NATIVE);N=load(a.family_overlay,'_original_complete_family_with_explicit_hooks');T=load(a.original_observer/'observe.py','_original_complete_capture_with_explicit_parser');T.parse=S.parse
  plan=json.loads(bind(a.original_observer/'cases.json',index['files']['cases.json']))
  need(plan['family_controls']['selected']==[[5,5,217],[5,5,220]]and plan['family_controls']['insert_before_labels']==['unselected-enable-leaf','first-gradient-data','modern-view-read'],'unchanged original selected fixtures and insertion locations')
  original_plan=json.loads(json.dumps(plan));boundary=plan['protocol_boundaries'][-1]
  need(boundary=={'id':'unknown_opcode_61102','words':['61102','1','6','6','0','0','0','0'],'declared_protocol':{'status':4,'records':0}},'exact original formerly unregistered61102 boundary')
  boundary['declared_protocol']={'status':0,'error':0,'value':6,'payload_bytes':0}
  need(len(plan['protocol_boundaries'])==39 and plan['protocol_boundaries'][:-1]==original_plan['protocol_boundaries'][:-1],'all38 original malformed controls unchanged; exact old61102 command retained as new registered success')
  dump(out/'EXPLICIT_CURRENT_SCALAR_BOUNDARY_PROFILE.json',{'original_full_plan':original_plan,'current_full_plan':plan,'exact_original_command_retained':boundary['words'],'old_R53_registry_and_plan_files_unchanged':True,'new_registration_range':[61102,61104],'new_unknown_refusal_command':[61105,1,6,6,0,0,0,0],'historical_boundary_identifier_retained':True,'all_original_25_per_family_Owner_refusals_unchanged':True})
  repo=a.original_observer/'family-basis/repository';B=load(repo/'tests/typed_backward_branching_v1/run.py','_unchanged_complete_branching');F=load(repo/'tests/unified_autograd_isolation_v1/run.py','_unchanged_complete_isolation');F.B=B;wire,physical,dependencies=B.dependencies(repo)
  for w in dependencies.values():bind(Path(w['path']),{k:w[k]for k in('bytes','sha256')})
  dump(out/'START_LIMITS.json',limits_begin)
  dump(out/'COMPLETE_SOURCE_RELATIONS.json',{'original_native_utf8':original,'overlay_utf8':overlay,'edits':EDITS,'whole_original_inverse':True,'original_population_utf8':body,'original_helpers_utf8':helpers,'complete_extracted_population_utf8':population,'complete_population_forward_inverse':True,'original_main_not_executed':True,'capture_parser_explicitly_bound_to_original_complete_Scalar_parser':SCALAR_BASIS})
  for spec in plan['family_controls']['selected']:
   hooks=Hooks(S,T,cases,spec[2],deadline);name='dtype%d-rank%d-family%d'%tuple(spec)
   actual=N.run_family(a.binary,out/name,spec,repo,plan,T,F,B,wire,physical,scalar_hooks=hooks)
   insertion=hooks.report();dump(out/name/'SCALAR_INSERTIONS.json',insertion)
   pop=hooks.population or{};counts={k:len(pop.get(k,[]))for k in('matrix','default_transitions','default_mutation_rollbacks','protocol_refusals')}
   families.append({'name':name,'original_full_family_result':actual,'Scalar_insertion':{'path':name+'/SCALAR_INSERTIONS.json','pin':pin((out/name/'SCALAR_INSERTIONS.json').read_bytes())},'counts':counts,'mixed':len(hooks.mixed),'foreign':len(hooks.foreign),'framing':len(hooks.framing),'actual_native_pid':actual.get('actual_native_pid'),'native_exit_code':actual.get('native_exit_code'),'frames':actual.get('frames'),'complete_Owner_endpoints':actual.get('complete_Owner_endpoints')})
   need(actual['status']=='PASS_ORIGINAL_FAMILY_ISOLATION_WITH_PURE_TYPE_INTERLEAVING','whole actual original fixture including new insertions')
   need(hooks.labels==plan['family_controls']['insert_before_labels']and counts=={'matrix':7398,'default_transitions':2304,'default_mutation_rollbacks':2304,'protocol_refusals':3696}and len(hooks.preludes)==3 and len(hooks.mixed)==146 and len(hooks.foreign)==12 and len(hooks.framing)==24 and len(hooks.new_unknown_boundaries)==3,'all new complete Scalar/default/Owner live populations')
   print(json.dumps({'family':spec[2],'status':actual['status'],'frames':actual['frames'],'Scalar_matrix':counts['matrix'],'original_refusals':actual['original']['exact_owner_refusals']}),flush=True)
  need(len(families)==2 and sum(r['original_full_family_result']['original']['exact_owner_refusals']for r in families)==50,'both original full live fixtures with all50 refusals')
 except BaseException:error=traceback.format_exc()
 finally:
  signal.alarm(0)
  try:
   for path,w in list(watched.items()):bind(Path(path),w)
  except BaseException:error=(error or '')+'\ninput recheck: '+traceback.format_exc()
  result={'schema':'heptatorch.scalar-result.complete-native-live-family-observer.v1','status':'PASS_COMPLETE_NATIVE_SCALAR_BOTH_ORIGINAL_LIVE_FAMILIES'if error is None else'FAIL_COMPLETE_NATIVE_SCALAR_LIVE_FAMILIES','error':error,'families':families,'native':NATIVE,'source_overlay':OVERLAY,'current_profile_old61102_boundary_now_registered_success':True,'new_unknown61105_refusals_per_family':3,'R53_original_profile_unchanged':True,'complete_population':POPULATION,'original_observer_index':ORIGINAL_INDEX,'original_Owner_index':OWNER_INDEX,'original_scalar_capture_basis':SCALAR_BASIS,'original_reference':REFERENCE,'original_cases':CASES,'actual_inner_deadline_seconds':1500,'resource_start':limits_begin,'resource_end':S.limits()if'S'in locals()else None,'aggregate4GiB_required':a.require_aggregate_memory_max,'address_space_limit_substitution_used':False,'diagnostic_only':not a.require_aggregate_memory_max,'native_executed':any(r['actual_native_pid']is not None for r in families),'Torch_executed':False,'runtime_qualified':False,'production_registry_changed':False,'elapsed_seconds':time.monotonic()-started}
  dump(out/'INPUTS.json',watched);dump(out/'REPORT.json',result);print(json.dumps({'status':result['status'],'families':len(families),'frames':sum(r['frames']or 0 for r in families),'error':error}),flush=True)
 return int(error is not None)
if __name__=='__main__':raise SystemExit(main())
