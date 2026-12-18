#!/usr/bin/env python3
"""Native shared-gradient and detach interactions with the unchanged complete Owner."""
import argparse,hashlib,importlib.util,json,struct,sys,traceback
from pathlib import Path
PUBLIC=('dtype','element_size','shape','strides','numel','storage_offset','storage_bytes','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex')
CASE_PIN=dict(bytes=41337,sha256='2081c434200ffd31e65381a6fe5b5f4b1d494ab6de7ec4b20314468a2a5e389c')
ADMISSION_PIN=dict(bytes=7662,sha256='b2bad26f4e7fa01ccff4a988d385eb8a8406d3f9605dab6a0e4807d982a4a42e')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def expected_snapshots(spec):
 labels={'a_initial','c_initial','G_initial','detached','alias_after_all_source_release'}
 for event in spec['release_order']:labels.add('alias_after_'+event)
 if spec['kind'].startswith('saved_'):labels.update(('alias_enabled','b_initial','seed','original_graph','saved_alias_graph','alias_before_shared_backward','alias_after_shared_backward','saved_graph_after_refusal'))
 else:labels.add('alias_after_fill')
 return labels
def case(binary,out,spec,O):
 n=O.Observer(binary,out,O.wire,O.memory,O.life);values={};handles=[];released=set()
 row=dict(name=spec['name'],spec=spec,status='FAIL',error=None,snapshots={},owner_snapshots={},
          binding_assignments=0,clear_operations=0,detach_operations=0,requires_grad_enables=0,fills=0,
          backward_results=[],release_events=[],source_release_groups=0,audits=[])
 def hold(h):
  need(h>0 and h not in handles,'fresh actual public Tensor');handles.append(h);return h
 def create(name):
  h,hs=n.create(spec[name]);need(hs==[h],'one unchanged factory public handle');values[name]=hold(h)
  O.P.literal(spec[name],n.tensor(h));return h
 def shot(label,h):
  need(label not in row['snapshots'],'one exact snapshot label')
  w=n.tensor(h);need(set(w)==set(PUBLIC)|{'node_words','registered_geometry'},'all original16 Owner observations')
  row['owner_snapshots'][label]=w;v={k:w[k] for k in PUBLIC};row['snapshots'][label]=v;return v
 def audit(label):
  need(n.one((53,))['value']==1,'complete original native Owner audit '+label);row['audits'].append(label)
 def release(h):
  if h not in released:n.release(h);released.add(h)
 def no_binding(h):
  w=O.memory.Memory(n.after['bytes']).node(h);need(w[45]==w[48]==w[49]==0,'no partial gradient binding')
 def backward(target,seed,expected,label):
  before=n.after['bytes'];status,records=n.issue(O.wire.packet([(57,target,seed,0)]),label)
  need(status==expected,'exact actual shared write or saved Version status')
  if status:need(not records and n.after['bytes']==before,'failed backward rolls back every complete Owner byte')
  else:need(len(records)==1 and records[0]['opcode']==57 and records[0]['value']==1 and not records[0]['payload'],'one complete actual backward')
  row['backward_results'].append(dict(label=label,status=status,complete_Owner_rollback=bool(status)))
 try:
  create('a');initial=O.life.capture(O.memory,n.after['bytes']);create('c');create('G')
  for name in ('a','c','G'):shot(name+'_initial',values[name])
  for target in ('a','c'):
   r=n.one((92,values[target],values['G'],0));need(r['value']==1 and not r['payload'],'exact public gradient assignment')
   row['binding_assignments']+=1
  m=O.memory.Memory(n.after['bytes']);g=m.node(values['G']);grow=m.row(1,values['G']);gnode=grow[6];ginc=g[40]
  need(g[50]==2 and g[45]==g[48]==g[49]==0,'plain gradient held by exactly two private leaf bindings')
  for target in ('a','c'):
   t=m.node(values[target]);need(t[45]>0 and t[48]==gnode and t[49]==ginc,'both leaf bindings preserve same gradient Tensor identity')
  row['shared_binding_identity']=dict(node=gnode,incarnation=ginc,private_bindings=2,Storage=g[27],Version=g[28])
  d=hold(n.one((19,values['G']))['value']);row['detach_operations']+=1
  m=O.memory.Memory(n.after['bytes']);g=m.node(values['G']);v=m.node(d);tr=m.row(1,d)
  need(values['G']!=d and g[27]==v[27] and g[28]==v[28],'distinct Tensor with exact shared Storage/Version')
  need(g[13]!=v[13] and v[13]>0 and v[14]==64+16*v[0] and v[15]==tr[6] and v[16]==v[40],'independent complete self/incarnation geometry')
  need(v[3]==v[4]==v[5]==v[6]==v[7]==v[9]==v[10]==v[11]==v[26]==v[45]==v[48]==v[49]==v[50]==0 and v[8]==tr[6],'detached alias has no inherited graph or gradient ownership')
  row['alias_ownership']=dict(source=values['G'],detached=d,Storage=v[27],Version=v[28],source_geometry=g[13],new_geometry=v[13],new_node=tr[6],new_incarnation=v[40])
  detached=shot('detached',d)
  need(detached==dict(row['snapshots']['G_initial'],requires_grad=False,is_leaf=True,is_view=False,retains_grad=False),'all actual detached public fields')
  audit('two_gradient_bindings_and_detached_geometry')
  def release_event(event):
   if event.startswith('clear_'):
    target=event[6:];need(target in values,'live explicit clear target')
    need(n.one((92,values[target],0,0))['value']==1,'successful public clear')
    need(n.one((91,values[target]))['value']==0,'public gradient is absent after clear');no_binding(values[target]);row['clear_operations']+=1
   else:
    need(event in values,'one exact public source release');release(values.pop(event))
   row['release_events'].append(event);shot('alias_after_'+event,d);audit('after_'+event)
  if spec['kind'].startswith('saved_'):
   need(n.one((202,1,1,d))['value']==d,'same alias becomes independent leaf');row['requires_grad_enables']+=1;shot('alias_enabled',d)
   create('b');create('seed');shot('b_initial',values['b']);shot('seed',values['seed'])
   values['y']=hold(n.one((32,values['a'],values['c']))['value']);shot('original_graph',values['y'])
   values['z']=hold(n.one((32,d,values['b']))['value']);shot('saved_alias_graph',values['z'])
   if spec['kind']=='saved_alias_after_public_release':release_event('G')
   before=shot('alias_before_shared_backward',d)
   backward(values['y'],values['seed'],0,'shared_gradient_write');after=shot('alias_after_shared_backward',d)
   need(after['version']==before['version']+2,'two real shared-gradient accumulation writes increment shared Version twice')
   m=O.memory.Memory(n.after['bytes'])
   for target in ('a','c'):
    w=m.node(values[target]);need(w[45]>0 and w[48]==gnode and w[49]==ginc,'backward preserves shared gradient binding identity')
   no_binding(d);no_binding(values['b']);audit('shared_backward_updated_detached_alias')
   backward(values['z'],values['seed'],6,'saved_alias_refusal');no_binding(d);no_binding(values['b'])
   need(n.tensor(d)==row['owner_snapshots']['alias_after_shared_backward'],'failed backward preserves all sixteen observed fields')
   shot('saved_graph_after_refusal',values['z']);audit('saved_Version_refusal_without_partial_gradient')
   for name in ('y','z','b','seed'):release(values.pop(name))
  for event in spec['release_order']:
   if event=='G' and 'G' not in values:continue
   release_event(event)
   if event=='G' and not spec['kind'].startswith('saved_'):
    before=n.tensor(d)['version'];word=struct.unpack('<I' if spec['dtype']==0 else '<Q',struct.pack('<f' if spec['dtype']==0 else '<d',spec['fill_value']))[0]
    r=n.one((201,1,1,d,word,1,0,0));need(r['value']==1 and not r['payload'],'actual shared alias no_grad fill')
    row['fills']+=1;filled=shot('alias_after_fill',d);need(filled['version']==before+1,'shared Version increases on fill')
    m=O.memory.Memory(n.after['bytes'])
    for name in ('a','c'):
     if name in values:
      w=m.node(values[name]);need(w[45]>0 and w[48]==gnode and w[49]==ginc,'remaining binding preserves exact gradient identity through alias mutation')
    audit('alias_fill_with_private_gradient_owner')
  need(not values,'all original sources and bindings released in declared order');shot('alias_after_all_source_release',d);audit('surviving_alias_only')
  need(set(row['snapshots'])==expected_snapshots(spec),'complete exact shared-detach snapshot population')
  need(row['release_events']==spec['release_order'],'literal public release/clear order unchanged')
  release(d);audit('all_public_handles_and_private_bindings_released')
  row['final_lifetime']=O.life.finish(O.memory,n.after['bytes'],initial);row['source_release_groups']=1
  row['status']='PASS_NATIVE_SHARED_GRAD_DETACH8_CASE'
 except BaseException:row['error']=traceback.format_exc()
 finally:
  for h in handles:
   if h not in released:
    try:release(h)
    except BaseException:row.setdefault('cleanup_errors',[]).append(traceback.format_exc());break
  try:n.finish()
  except BaseException:row['finish_error']=traceback.format_exc();row['status']='FAIL'
  row.update(frames=len(n.frames),complete_Owner_endpoints=2*len(n.frames),actual_native_pid=n.s.pid,native_exit_code=n.s.exit_code)
  if n.s.exit_code!=0:row['status']='FAIL'
  save(out/'report.json',row)
 return row
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original Owner native test')
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('admission','paired','owner-root','cases','output'):ap.add_argument('--'+name,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 need(pin(a.admission.read_bytes())==ADMISSION_PIN,'entire joint3294 cold admission')
 A=load(a.admission,'shared_detach8_joint3294_pair');before=A.admit(a.paired);save(a.output/'admission-before.json',before)
 ix=(a.owner_root/'source-index.json').read_bytes();need(pin(ix)==dict(bytes=3773,sha256='8607f8e365f7fae7508400256043cc6eb0cf681c16cb79d542d146a34c241a21'),'entire original25-file Owner package')
 index=json.loads(ix);need({p.relative_to(a.owner_root).as_posix() for p in a.owner_root.rglob('*') if p.is_file()}==set(index['files'])|{'source-index.json'},'complete original Owner census')
 for name,w in index['files'].items():need(pin((a.owner_root/name).read_bytes())==w,'complete unchanged original Owner input')
 O=load(a.owner_root/'owner.py','shared_detach8_original_owner');need(O.INVERSE['whole_original_inverse'],'whole original observer inverse')
 raw=a.cases.read_bytes();need(pin(raw)==CASE_PIN,'whole frozen literal shared-detach8 cases');plan=json.loads(raw);cases=plan['cases']
 need(len(cases)==8 and len({r['name'] for r in cases})==8,'all eight literal cross-component cases');rows=[]
 for i,spec in enumerate(cases):
  row=case(a.paired/'native-first/heptatorch',a.output/('%02d'%i),spec,O);rows.append(row);print(json.dumps(dict(index=i,name=row['name'],status=row['status'],frames=row['frames'],error=row['error'])),flush=True)
 need(before==A.admit(a.paired) and a.cases.read_bytes()==raw,'whole image/cases unchanged after all actual children')
 for name,w in index['files'].items():need(pin((a.owner_root/name).read_bytes())==w,'complete original Owner source unchanged')
 failed=[r['name'] for r in rows if r['status']!='PASS_NATIVE_SHARED_GRAD_DETACH8_CASE']
 statuses=[x['status'] for r in rows for x in r['backward_results']]
 totals={k:sum(r[k] for r in rows) for k in ('binding_assignments','detach_operations','requires_grad_enables','clear_operations','fills','source_release_groups')}
 if not failed:
  need(totals==dict(binding_assignments=16,detach_operations=8,requires_grad_enables=4,clear_operations=10,fills=4,source_release_groups=8) and statuses.count(0)==statuses.count(6)==4 and len(statuses)==8,'all exact declared operations')
  need(sum(len(r['snapshots']) for r in rows)==110,'all110 complete public snapshots')
 report=dict(schema='heptatorch.shared-gradient-detach8.actual-native.r129.v1',status='PASS_NATIVE_SHARED_GRAD_DETACH8' if not failed else 'FAIL_NATIVE_SHARED_GRAD_DETACH8_PRESERVED',
   source=A.SOURCE,native=A.NATIVE,functions=3294,cases=8,case_source=pin(raw),rows=rows,failed=failed,**totals,backward_attempts=len(statuses),successful_backward_operations=statuses.count(0),saved_version_refusals=statuses.count(6),
   snapshots=sum(len(r['snapshots']) for r in rows),frames=sum(r['frames'] for r in rows),complete_Owner_endpoints=sum(r['complete_Owner_endpoints'] for r in rows),
   native_executed=True,Torch_executed=False,strict_Torch_qualified=False,full_pytorch_rewrite_complete=False)
 save(a.output/'report.json',report);print(json.dumps({k:report[k] for k in ('status','failed','frames','complete_Owner_endpoints','snapshots')},sort_keys=True),flush=True);return int(bool(failed))
if __name__=='__main__':raise SystemExit(main())
