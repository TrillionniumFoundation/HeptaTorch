#!/usr/bin/env python3
"""Exercise rank-N detach layouts and shared saved-state boundaries using the unchanged complete Owner."""
import argparse,hashlib,importlib.util,json,struct,sys,traceback
from pathlib import Path
PUBLIC=('dtype','element_size','shape','strides','numel','storage_offset','storage_bytes','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex')
CASE_PIN=dict(bytes=58094,sha256='da0d3f27bd55ab6b9ebd5e2fd702747bda827a42f73a86b0e4a8c793ca039dc7')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def case(binary,out,spec,O):
 n=O.Observer(binary,out,O.wire,O.memory,O.life);handles=[];released=set();row=dict(name=spec['name'],spec=spec,status='FAIL',error=None,snapshots={},owner_snapshots={},alias_ownership=[],backward_results=[],fills=[],detach_operations=0,requires_grad_enables=0)
 def hold(h):
  need(h>0 and h not in handles,'fresh actual public handle');handles.append(h);return h
 def create(s):
  h,hs=n.create(s);need(hs==[h],'complete one factory handle');hold(h);O.P.literal(s,n.tensor(h));return h
 def shot(label,h):
  w=n.tensor(h);need(set(w)==set(PUBLIC)|{'node_words','registered_geometry'},'all original16 Owner fields');row['owner_snapshots'][label]=w;v={k:w[k] for k in PUBLIC};row['snapshots'][label]=v;return v
 def audit(label):
  need(n.one((53,))['value']==1,'full native Owner audit '+label);row.setdefault('audits',[]).append(label)
 def release(h):
  if h not in released:n.release(h);released.add(h)
 def no_binding(h):
  d=O.memory.Memory(n.after['bytes']).node(h);need(d[45]==d[48]==d[49]==0,'no inherited or partial gradient binding')
 def detach(h):
  d=hold(n.one((19,h))['value']);m=O.memory.Memory(n.after['bytes']);a=m.node(h);v=m.node(d);tr=m.row(1,d)
  need(h!=d and a[27]==v[27] and a[28]==v[28],'independent Tensor sharing exact Storage and Version')
  need(a[13]!=v[13] and v[13]>0 and v[14]==64+16*v[0] and v[15]==tr[6] and v[16]==v[40],'independent exact self/incarnation geometry')
  need(v[3]==v[4]==v[5]==v[6]==v[7]==v[9]==v[10]==v[11]==v[26]==v[45]==v[48]==v[49]==v[50]==0 and v[8]==tr[6],'clean self-based detached descriptor without graph/view/gradient parents')
  row['alias_ownership'].append(dict(source=h,detached=d,Storage=v[27],Version=v[28],source_geometry=a[13],new_geometry=v[13],new_node=tr[6],new_incarnation=v[40]));row['detach_operations']+=1;return d
 def enable(h):
  need(n.one((202,1,1,h))['value']==h,'same detached alias becomes independent leaf');row['requires_grad_enables']+=1
 def fill(h,value):
  word=struct.unpack('<I' if spec['a']['dtype']==0 else '<Q',struct.pack('<f' if spec['a']['dtype']==0 else '<d',value))[0]
  r=n.one((201,1,1,h,word,1,0,0));need(r['value']==1 and not r['payload'],'complete typed no_grad fill');row['fills'].append(dict(token=h,value=value,status=0))
 def backward(y,seed,expected,label):
  before=n.after['bytes'];status,records=n.issue(O.wire.packet([(57,y,seed,0)]),label);need(status==expected,'exact saved/freed/success status '+label)
  if status:need(not records and n.after['bytes']==before,'failed backward complete Owner rollback')
  else:need(len(records)==1 and records[0]['opcode']==57 and records[0]['value']==1 and not records[0]['payload'],'one actual complete backward')
  row['backward_results'].append(dict(label=label,status=status,complete_Owner_rollback=bool(status)))
 try:
  a=create(spec['a']);initial=O.life.capture(O.memory,n.after['bytes']);before=shot('a_initial',a)
  if spec['kind']=='layout':
   d=detach(a);dv=shot('detached',d);need(dv==dict(before,requires_grad=False,is_leaf=True,is_view=False,retains_grad=False),'all actual detach geometry bytes flags')
   fill(d,spec['fill_values'][0]);av=shot('a_after_first_fill',a);dv=shot('d_after_first_fill',d);need(av['version']==dv['version']==before['version']+1 and av['storage_hex']==dv['storage_hex'],'shared Version/data after first alias fill')
   enable(d);enabled=shot('d_enabled',d);need(enabled==dict(dv,requires_grad=True),'only requires flag changes')
   d2=detach(d);shot('second_detached',d2);audit('three_aliases_with_independent_geometry')
   fill(a,spec['fill_values'][1]);av=shot('a_after_second_fill',a);dv=shot('d_after_second_fill',d);d2v=shot('d2_after_second_fill',d2)
   need(av['version']==dv['version']==d2v['version']==before['version']+2 and av['storage_hex']==dv['storage_hex']==d2v['storage_hex'],'shared Version and complete physical Storage across both directions including zero numel')
   release(a);release(d);need(shot('second_alias_after_source_release',d2)==d2v,'offset/NOD/gapped/zero-stride/empty geometry survives both sources')
  else:
   b=create(spec['b']);shot('b_initial',b);seed=create(spec['seed']);shot('seed',seed);ga=None;gd=None;z=None
   if spec['kind']=='saved_plain_source':
    d=detach(a);y=hold(n.one((32,d,b))['value']);target=a
   else:
    y=hold(n.one((32,a,b))['value']);target=a if spec['kind']=='saved_required_alias' else y
   shot('output_before',y)
   if spec['kind']=='freed_output':
    backward(y,seed,0,'first_freeing_backward');ga=hold(n.one((91,a))['value']);ga_before=shot('original_gradient_before_detach',ga)
   if spec['kind']!='saved_plain_source':d=detach(target)
   shot('detached',d);audit('saved_or_freed_graph_with_detached_alias')
   fill(a if spec['kind']=='saved_plain_source' else d,spec['fill_values'][0]);shot('source_after_fill',target);alias_before=shot('alias_after_fill',d)
   backward(y,seed,spec['expected_backward_status'],'after_shared_alias_mutation');shot('output_after_backward',y)
   if spec['kind'].startswith('saved_'):
    no_binding(a);no_binding(b);no_binding(d)
   elif spec['kind']=='output_alias_mutation':
    ga=hold(n.one((91,a))['value']);ga_before=shot('gradient_a',ga);no_binding(b);no_binding(d)
   else:
    need(shot('original_gradient_after_refused_backward',ga)==ga_before,'held original gradient unchanged after freed graph refusal')
    enable(d);shot('alias_enabled',d);z=hold(n.one((32,d,b))['value']);shot('new_graph',z);backward(z,seed,0,'new_detached_leaf_backward');gd=hold(n.one((91,d))['value']);gd_before=shot('new_gradient_d',gd)
    need(shot('original_gradient_after_new_backward',ga)==ga_before,'new detached graph cannot accumulate into old leaf')
    m=O.memory.Memory(n.after['bytes']);need(m.node(ga)[27]!=m.node(gd)[27],'old/new gradients have independent Storage')
   audit('after_all_saved_state_boundaries')
   surviving=shot('alias_before_source_release',d)
   for h in (y,a,b,seed,z):
    if h is not None:release(h)
   need(shot('alias_after_source_release',d)==surviving,'detached alias survives released original graph and sources')
   if ga is not None:need(shot('held_original_gradient_after_release',ga)==ga_before,'held original gradient survives all source releases')
   if gd is not None:need(shot('held_new_gradient_after_release',gd)==gd_before,'held new gradient survives old graph release')
  audit('surviving_detached_alias')
  for h in handles:release(h)
  audit('all_public_handles_released');row['final_lifetime']=O.life.finish(O.memory,n.after['bytes'],initial);row['status']='PASS_NATIVE_DETACH_BOUNDARY40_CASE'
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
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual isolated unchanged assertions')
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('admission','paired','owner-root','cases','output'):ap.add_argument('--'+name,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 need(pin(a.admission.read_bytes())==dict(bytes=7662,sha256='b2bad26f4e7fa01ccff4a988d385eb8a8406d3f9605dab6a0e4807d982a4a42e'),'whole exact3232 cold admission')
 A=load(a.admission,'boundary40_3294_complete_pair');before=A.admit(a.paired);save(a.output/'admission-before.json',before)
 ix=(a.owner_root/'source-index.json').read_bytes();need(pin(ix)==dict(bytes=3773,sha256='8607f8e365f7fae7508400256043cc6eb0cf681c16cb79d542d146a34c241a21'),'complete original25-file Owner package')
 index=json.loads(ix);need({p.relative_to(a.owner_root).as_posix() for p in a.owner_root.rglob('*') if p.is_file()}==set(index['files'])|{'source-index.json'},'complete original Owner census')
 for name,w in index['files'].items():need(pin((a.owner_root/name).read_bytes())==w,'entire unchanged original Owner source')
 O=load(a.owner_root/'owner.py','boundary40_original_owner');need(O.INVERSE['whole_original_inverse'],'entire original observer inverse')
 raw=a.cases.read_bytes();need(pin(raw)==CASE_PIN,'whole frozen literal40');plan=json.loads(raw);need(plan['population']==dict(cases=40,layout=24,saved_plain_source=4,saved_required_alias=4,output_alias_mutation=4,freed_output=4,ranks=[5,64],dtypes=[0,4]),'complete declared layout and saved-state population')
 rows=[]
 for i,spec in enumerate(plan['cases']):
  row=case(a.paired/'native-first/heptatorch',a.output/('%02d'%i),spec,O);rows.append(row);print(json.dumps(dict(index=i,name=row['name'],status=row['status'],frames=row['frames'],error=row['error'])),flush=True)
 need(len(rows)==40 and before==A.admit(a.paired) and a.cases.read_bytes()==raw,'all forty exact same image and source')
 for name,w in index['files'].items():need(pin((a.owner_root/name).read_bytes())==w,'all original Owner source unchanged')
 failed=[r['name'] for r in rows if r['status']!='PASS_NATIVE_DETACH_BOUNDARY40_CASE'];statuses=[x['status'] for r in rows for x in r['backward_results']]
 report=dict(schema='heptatorch.rankn-detach.boundary40.actual-native.r128.v1',status='PASS_NATIVE_DETACH_BOUNDARY40' if not failed else 'FAIL_NATIVE_DETACH_BOUNDARY40_PRESERVED',source=A.SOURCE,native=A.NATIVE,functions=3294,cases=40,case_source=pin(raw),rows=rows,failed=failed,frames=sum(r['frames'] for r in rows),complete_Owner_endpoints=sum(r['complete_Owner_endpoints'] for r in rows),snapshots=sum(len(r['snapshots']) for r in rows),detach_operations=sum(r['detach_operations'] for r in rows),requires_grad_enables=sum(r['requires_grad_enables'] for r in rows),fills=sum(len(r['fills']) for r in rows),backward_attempts=len(statuses),successful_backward_operations=statuses.count(0),saved_version_refusals=statuses.count(6),freed_graph_refusals=statuses.count(7),native_executed=True,Torch_executed=False,strict_Torch_qualified=False,full_pytorch_rewrite_complete=False)
 if not failed:need([report[k] for k in ('detach_operations','requires_grad_enables','fills','backward_attempts','successful_backward_operations','saved_version_refusals','freed_graph_refusals')]==[64,28,64,24,12,8,4],'entire declared actual success and refusal population')
 save(a.output/'report.json',report);print(json.dumps({k:report[k] for k in ('status','failed','frames','complete_Owner_endpoints','snapshots')},sort_keys=True),flush=True);return int(bool(failed))
if __name__=='__main__':raise SystemExit(main())
