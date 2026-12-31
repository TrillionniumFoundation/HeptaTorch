#!/usr/bin/env python3
"""Observe the complete native type domain and retain every raw frame/Owner."""
import argparse,hashlib,importlib.util,json,re,struct,sys,traceback
from pathlib import Path
PLAN=dict(bytes=220359,sha256='a20178ae418de8633b9d22f68a53eaf65ef12340d07511f519b2fcd4a19df2de')
OBSERVE=dict(bytes=8744,sha256='75a307e62f5ab81e80d937cf7db54d87ea5f206648261baf03c5bd4f48c8271d')
OWNER_INDEX=dict(bytes=3773,sha256='8607f8e365f7fae7508400256043cc6eb0cf681c16cb79d542d146a34c241a21')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def run_matrix(binary,out,wire,plan,T):
 out.mkdir();Session=T.traced_session(wire);s=Session(binary,directory=out/'raw')
 row=dict(name='all48x48x2',status='FAIL',error=None,observations=[],protocol_boundaries=[],frame_boundaries=[],mixed_frames=[])
 try:
  # Initialization is an unchanged empty entry frame, separate from all pure calls.
  raw=s.exchange(wire.packet([]));status,records=T.parse(raw)
  need(status==0 and not records and T.mode(s.owner())==0,'original empty frame initializes neutral state')
  row['initialization_frame']=1
  for i,spec in enumerate(plan['matrix']):
   op,left,right=spec;r=T.semantic(s,wire,spec,('can_cast' if op==61100 else 'promote_types')+'-%02d-%02d'%(left,right))
   row['observations'].append(dict(operation='can_cast' if op==61100 else 'promote_types',left=left,right=right,**r))
   if (i+1)%384==0:print(json.dumps(dict(scope=row['name'],completed=i+1,frames=len(s.trace))),flush=True)
  for spec in plan['protocol_boundaries']:row['protocol_boundaries'].append(T.pure(s,wire,spec['words'],spec['id'],spec['declared_protocol']))
  for spec in plan['frame_boundaries']:row['frame_boundaries'].append(T.malformed(s,wire,spec))
  for i,specs in enumerate((plan['interleaved_semantics'],list(reversed(plan['interleaved_semantics'])),[plan['interleaved_semantics'][0]]*3)):
   row['mixed_frames'].append(T.mixed_pure(s,wire,specs,'pure-batch-%d'%i))
  need(len(row['observations'])==4608 and {(r['operation'],r['left'],r['right']) for r in row['observations']}=={(op,a,b) for op in ('can_cast','promote_types') for a in range(48) for b in range(48)},'all and only full native domain')
  need(all(r['family']==0 for r in row['observations']+row['protocol_boundaries']+row['frame_boundaries']+row['mixed_frames']),'every pure observation remains neutral')
  row['status']='PASS_COMPLETE_NATIVE_TYPE_OBSERVATIONS_ONLY'
 except BaseException:row['error']=traceback.format_exc()
 finally:
  try:s.finish()
  except BaseException:row['finish_error']=traceback.format_exc();row['status']='FAIL'
  row.update(actual_native_pid=s.pid,native_exit_code=s.exit_code,frames=len(s.trace),complete_Owner_endpoints=2*len(s.trace))
  if s.exit_code!=0:row['status']='FAIL'
  save(out/'report.json',row)
 return row
def run_family(binary,out,spec,repo,plan,T,F,B,wire,physical,scalar_hooks=None):
 Base=type('CompleteOriginalIsolation',(F.Isolation,B.Case),{})
 Traced=T.traced_session(wire);OriginalSession=wire.Session;wire.Session=Traced
 class Interleaved(Base):
  def __init__(self,*args,**kwargs):
   self.pure_observations=[];self.pure_protocol=[];self.pure_frames=[];self.pure_mixed=[];self.pure_foreign=[];self.insertion_labels=[]
   super().__init__(*args,**kwargs)
  def call(self,commands,label,error=0,readonly=False):
   selected=label in plan['family_controls']['insert_before_labels']
   if selected:
    self.insertion_labels.append(label);before_mode=T.mode(self.session.owner())
    need(before_mode==(0 if label=='unselected-enable-leaf' else self.family),'actual declared insertion state')
    if scalar_hooks is not None:scalar_hooks.before(self,label)
    for i,sem in enumerate(plan['interleaved_semantics']):
     r=T.semantic(self.session,self.wire,sem,label+'-pure-%02d'%i);self.pure_observations.append(r)
    if label=='first-gradient-data':
     for boundary in plan['protocol_boundaries']:self.pure_protocol.append(T.pure(self.session,self.wire,boundary['words'],label+'-'+boundary['id'],boundary['declared_protocol']))
     for boundary in plan['frame_boundaries']:self.pure_frames.append(T.malformed(self.session,self.wire,boundary))
     foreign=220 if self.family==217 else 217
     for reverse in (False,True):
      pure=(61100,1,6,6,0,0,0,0);foreign_command=(foreign,1,2,self.tokens['base'],0,0,0,0)
      packet_commands=[foreign_command,pure] if reverse else [pure,foreign_command]
      before=self.session.owner();raw=self.session.exchange(self.wire.packet(packet_commands));after=self.session.owner();status,records=T.parse(raw)
      need(status==7 and not records and before==after and T.mode(after)==self.family,'entire original family preflight wins before every interleaved command')
      self.pure_foreign.append(dict(label='pure-foreign-order-'+str(int(reverse)),status=status,frame=len(self.session.trace),complete_Owner_rollback=True,family=self.family))
   records=super().call(commands,label,error=error,readonly=readonly)
   if selected and readonly:
    need(not error and len(commands)==2 and len(records)==2,'original complete two-read fixture')
    before=self.session.owner();combined=[(61100,1,6,6,0,0,0,0),commands[0],(61101,1,6,7,0,0,0,0),commands[1],(61101,1,6,7,0,0,0,0)]
    raw=self.session.exchange(self.wire.packet(combined));after=self.session.owner();status,mixed=T.parse(raw)
    need(status==0 and len(mixed)==5 and [r['opcode'] for r in mixed]==[c[0] for c in combined] and before['length']==after['length'] and before['bytes']==after['bytes'] and before['live']==after['live'],'pure and live Tensor reads interleave without Owner byte changes')
    need([{k:mixed[i][k] for k in ('opcode','value','payload')} for i in (1,3)]==records and all(mixed[i]['error']==0 for i in (1,3)),'whole unchanged original public query/read payloads retained')
    self.pure_mixed.append(dict(label=label+'-same-frame-success',status=status,frame=len(self.session.trace),type_inputs=[[61100,6,6],[61101,6,7],[61101,6,7]],type_records=[T.simple(mixed[i]) for i in (0,2,4)],original_read_records=[T.simple(mixed[i]) for i in (1,3)],family=self.family,complete_Owner_bytes_unchanged=True))
    # Preserve the full successful prefix and the final diagnostic; later reads do not run.
    before=self.session.owner();combined=[(61100,1,6,6,0,0,0,0),commands[0],(61101,1,47,6,0,0,0,0),commands[1]]
    raw=self.session.exchange(self.wire.packet(combined));after=self.session.owner();status,mixed=T.parse(raw)
    need(status==7 and len(mixed)==3 and struct.unpack_from('<Q',raw,16)[0]==2 and [r['opcode'] for r in mixed]==[c[0] for c in combined[:3]] and before==after,'exact successful-prefix/error-record/aborted-tail Owner rollback')
    need({k:mixed[1][k] for k in ('opcode','value','payload')}==records[0] and mixed[1]['error']==0 and mixed[2]['error']==7 and mixed[2]['value']==257,'old full query payload and declared Undefined diagnostic retained')
    self.pure_mixed.append(dict(label=label+'-same-frame-refusal',status=status,header_record_count=2,frame=len(self.session.trace),type_inputs=[[61100,6,6],[61101,47,6]],type_records=[T.simple(mixed[i]) for i in (0,2)],original_read_records=[T.simple(mixed[1])],unexecuted_commands=1,family=self.family,complete_Owner_rollback=True))
    if label=='first-gradient-data':
     before=self.session.owner();combined=[(self.family,1,3,self.tokens['base'],0,0,0,0),(61101,1,47,6,0,0,0,0),(self.family,1,2,self.tokens['base'],0,0,0,0)]
     raw=self.session.exchange(self.wire.packet(combined));after=self.session.owner();status,mixed=T.parse(raw)
     need(status==7 and len(mixed)==2 and struct.unpack_from('<Q',raw,16)[0]==1 and [r['opcode'] for r in mixed]==[c[0] for c in combined[:2]] and before==after,'real gradient-clear prefix fully rolls back on pure type semantic failure')
     need(mixed[0]['error']==0 and mixed[0]['value']==1 and not mixed[0]['payload'] and mixed[1]['error']==7 and mixed[1]['value']==257,'successful mutation acknowledgment and complete Undefined diagnostic retained')
     self.pure_mixed.append(dict(label='gradient-clear-prefix-rollback',status=status,header_record_count=1,frame=len(self.session.trace),type_inputs=[[61101,47,6]],type_records=[T.simple(mixed[1])],mutation_record=T.simple(mixed[0]),unexecuted_commands=1,family=self.family,complete_Owner_rollback=True))
   if selected and readonly and scalar_hooks is not None:scalar_hooks.after(self,label,commands,records)
   return records
 row=dict(name='dtype%d-rank%d-family%d'%tuple(spec),status='FAIL',error=None);current=None
 try:
  current=Interleaved(*spec,wire,physical,binary,out)
  original=current.execute()
  need(original['status']=='PASS_NATIVE_AUTOGRAD_SESSION_ISOLATION_CASE' and original['exact_owner_refusals']==25 and original['committed_backwards']==2 and original['complete_reclamations']==2 and original['modern_view_positive_controls']==1,'complete original isolation fixture remains successful')
  need(current.insertion_labels==plan['family_controls']['insert_before_labels'] and len(current.pure_observations)==36 and len(current.pure_protocol)==39 and len(current.pure_frames)==4 and len(current.pure_foreign)==2 and len(current.pure_mixed)==5,'all literal interleaving controls')
  row.update(status='PASS_ORIGINAL_FAMILY_ISOLATION_WITH_PURE_TYPE_INTERLEAVING',original=original,pure_observations=current.pure_observations,protocol_boundaries=current.pure_protocol,frame_boundaries=current.pure_frames,foreign_preflight=current.pure_foreign,mixed_frames=current.pure_mixed,insertion_labels=current.insertion_labels)
 except BaseException:
  row['error']=traceback.format_exc()
  if current is not None:
   try:current.abort()
   except BaseException:row['abort_error']=traceback.format_exc()
 finally:
  wire.Session=OriginalSession
  if current is not None:row.update(actual_native_pid=current.session.pid,native_exit_code=current.session.exit_code,frames=len(current.session.trace),complete_Owner_endpoints=2*len(current.session.trace))
  save(out/'type-interleaving-report.json',row)
 return row
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete native observer')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--config',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=json.loads(a.config.read_bytes());out=a.output;out.mkdir(parents=True,exist_ok=False);here=Path(__file__).resolve().parent
 need(pin((here/'observe.py').read_bytes())==OBSERVE,'complete new parser/Owner capture source');T=load(here/'observe.py','complete_pure_type_observation');ledger={}
 def bind(path,w=None):
  raw=T.read(path);v=pin(raw)
  if w is not None:need(v=={k:w[k] for k in ('bytes','sha256')},'whole bound source '+str(path))
  key=str(Path(path).resolve())
  if key in ledger:need(ledger[key]==v,'whole repeated input unchanged')
  ledger[key]=v;return raw
 own_index=json.loads(bind(here/'source-index.json',q['source_index']))
 need({x.relative_to(here).as_posix() for x in here.rglob('*') if x.is_file()}==set(own_index['files'])|{'source-index.json'},'all and only complete native observer package')
 for name,w in own_index['files'].items():bind(here/name,w)
 owner=Path(q['owner_root']);owner_index=json.loads(bind(owner/'source-index.json',OWNER_INDEX))
 need({x.relative_to(owner).as_posix() for x in owner.rglob('*') if x.is_file()}==set(owner_index['files'])|{'source-index.json'},'complete original25 Owner census')
 for name,w in owner_index['files'].items():bind(owner/name,w)
 O=load(owner/'owner.py','pure_type_unchanged_original25_Owner');need(O.INVERSE['whole_original_inverse'],'complete original observer inverse')
 plan=json.loads(bind(here/'cases.json',PLAN));need(plan['matrix']==[[op,a,b] for op in (61100,61101) for a in range(48) for b in range(48)] and len(plan['protocol_boundaries'])==39 and len(plan['frame_boundaries'])==4 and plan['host_expected_type_results_computed'] is False and plan['oracle_results_embedded'] is False,'complete literal matrix and protocol plan')
 admission=Path(q['admission']);bind(admission,q['admission_pin']);A=load(admission,'pure_type_exact_two_cold_admission');before=A.admit(Path(q['paired']))
 need(before['source']==q['source'] and before['native']==q['native'],'exact new source and image')
 source=bind(Path(q['paired'])/'composed/aggregate.hepta',q['source'])
 functions={m[1]:m[0] for m in re.finditer(r'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',source.decode(),re.M)}
 need(len(functions)==q['functions'],'entire exact new source function census')
 contracts=json.loads(bind(here/'basis-entry-contracts.json'))
 for name,body in contracts.items():
  if name!='command':need(functions[name]==body,'whole old entry/frame/family/transport contract '+name)
 binary=Path(q['paired'])/'native-first/heptatorch';bind(binary,q['native']);result=dict(schema='heptatorch.native-puretype48x48-and-live-families.r130.v2',status='FAIL',source=q['source'],native=q['native'],functions=q['functions'],case_source=PLAN,native_executed=True,Torch_executed=False,strict_Torch_qualified=False,host_expected_type_results_computed=False,full_pytorch_rewrite_complete=False,error=None)
 try:
  matrix=run_matrix(binary,out/'matrix',O.wire,plan,T);result['matrix']=matrix
  repo=here/'family-basis/repository';sys.path.insert(0,str(repo/'tests/typed_backward_branching_v1'))
  B=load(repo/'tests/typed_backward_branching_v1/run.py','pure_type_original_branching');F=load(repo/'tests/unified_autograd_isolation_v1/run.py','pure_type_original_isolation');F.B=B
  family_wire,physical,dependencies=B.dependencies(repo)
  for w in dependencies.values():bind(w['path'],w)
  families=[]
  for spec in plan['family_controls']['selected']:
   name='dtype%d-rank%d-family%d'%tuple(spec);r=run_family(binary,out/name,spec,repo,plan,T,F,B,family_wire,physical);families.append(r);print(json.dumps(dict(scope=name,status=r['status'],frames=r.get('frames'),error=r['error'])),flush=True)
  result['families']=families
  need(matrix['status']=='PASS_COMPLETE_NATIVE_TYPE_OBSERVATIONS_ONLY' and all(r['status']=='PASS_ORIGINAL_FAMILY_ISOLATION_WITH_PURE_TYPE_INTERLEAVING' for r in families),'all actual native scopes complete')
  # This compares repeated observations only; the independent oracle joins later.
  lookup={(r['records'][0]['opcode'],r['left'],r['right']):r['records'][0] for r in matrix['observations']}
  repeated=0
  for group in [matrix]+families:
   for r in group.get('pure_observations',[]):
    w=r['words'];need(r['records']==[lookup[w[0],w[2],w[3]]],'family-neutral same-image repeat consistency');repeated+=1
   for r in group['mixed_frames']:
    inputs=r.get('type_inputs',r.get('inputs'));records=r.get('type_records',r.get('records'))
    need(records==[lookup[tuple(s)] for s in inputs],'same-image mixed-record consistency');repeated+=len(inputs)
  result.update(status='PASS_COMPLETE_NATIVE_TYPE_OBSERVATIONS_AND_ORIGINAL_LIVE_FAMILY_CONTROLS',matrix_observations=4608,family_controls=2,original_family_refusals=50,original_committed_backwards=4,original_complete_reclamations=4,repeated_semantics=repeated,protocol_boundaries=39*3,frame_boundaries=4*3,foreign_interleaved_refusals=4,frames=matrix['frames']+sum(r['frames'] for r in families),complete_Owner_endpoints=matrix['complete_Owner_endpoints']+sum(r['complete_Owner_endpoints'] for r in families))
 except BaseException:result['error']=traceback.format_exc()
 need(A.admit(Path(q['paired']))==before,'whole exact cold package unchanged after all children')
 for path,w in list(ledger.items()):need(pin(bind(path,w))==w,'every full input unchanged after actual observations')
 save(out/'inputs.json',ledger);result['inputs']=pin((out/'inputs.json').read_bytes());result['complete_bound_inputs']=len(ledger);save(out/'report.json',result)
 print(json.dumps({k:result.get(k) for k in ('status','matrix_observations','family_controls','frames','complete_Owner_endpoints','error')},sort_keys=True),flush=True)
 return int(result['status']!='PASS_COMPLETE_NATIVE_TYPE_OBSERVATIONS_AND_ORIGINAL_LIVE_FAMILY_CONTROLS')
if __name__=='__main__':raise SystemExit(main())
