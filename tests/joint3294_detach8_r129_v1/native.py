#!/usr/bin/env python3
"""Exercise new rank-N detach aliases with the complete unchanged Owner reader."""
import argparse,hashlib,importlib.util,json,struct,sys,traceback
from pathlib import Path
PUBLIC=('dtype','element_size','shape','strides','numel','storage_offset','storage_bytes','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def case(binary,out,spec,O):
 n=O.Observer(binary,out,O.wire,O.memory,O.life);handles=[];released=set();snap={};row=dict(name=spec['name'],spec=spec,status='FAIL',error=None,snapshots=snap,owner_snapshots={})
 def hold(h):
  need(h>0 and h not in handles,'fresh actual public handle');handles.append(h);return h
 def create(s):
  h,held=n.create(s);need(held==[h],'one exact original factory handle');hold(h);observed=n.tensor(h);O.P.literal(s,observed);return h
 def shot(name,h):
  whole=n.tensor(h);need(set(whole)==set(PUBLIC)|{'node_words','registered_geometry'},'every original public field and complete private descriptor/geometry observation');row['owner_snapshots'][name]=whole;v={k:whole[k] for k in PUBLIC};snap[name]=v;return v
 def audit(name):
  need(n.one((53,))['value']==1,'complete actual Owner audit '+name);row.setdefault('audits',[]).append(name)
 def release(h):
  if h not in released:n.release(h);released.add(h)
 def no_grad(h):
  d=O.memory.Memory(n.after['bytes']).node(h);need(d[45]==d[48]==d[49]==0,'no inherited or partial original gradient binding')
 def alias(source,detached):
  m=O.memory.Memory(n.after['bytes']);a=m.node(source);d=m.node(detached);tr=m.row(1,detached)
  need(source!=detached and a[27]==d[27] and a[28]==d[28],'distinct Tensor sharing exact Storage and Version tokens')
  need(a[13]!=d[13] and d[13]>0 and d[14]==64+16*d[0] and d[15]==tr[6] and d[16]==d[40],'independent live geometry hold with exact self/incarnation header')
  need(d[3]==d[4]==d[5]==d[6]==d[7]==d[9]==d[10]==d[11]==d[26]==d[45]==d[48]==d[49]==d[50]==0 and d[8]==tr[6],'clean detached self-based descriptor without graph/gradient/view edges')
  row.setdefault('alias_ownership',[]).append(dict(source=source,detached=detached,shared_Storage=a[27],shared_Version=a[28],source_geometry_hold=a[13],new_geometry_hold=d[13],independent_node=tr[6],new_incarnation=d[40],complete_Owner_verified=True))
 try:
  a=create(spec['a']);initial=O.life.capture(O.memory,n.after['bytes']);shot('a_initial',a);target=a
  b=create(spec['b'])
  if spec['kind']=='graph':target=hold(n.one((32,a,b))['value'])
  before=shot('source_before_detach',target);audit('before_detach')
  d=hold(n.one((19,target))['value']);after=shot('detached',d);alias(target,d)
  expected=dict(before,requires_grad=False,is_leaf=True,is_view=False,retains_grad=False)
  need(after==expected,'all14 exact detached public fields and entire physical Storage')
  need(shot('source_after_detach',target)==before,'detach preserves all source fields and Version')
  audit('live_source_and_detached_alias')
  need(n.one((202,1,1,d))['value']==d,'original requires_grad enable returns the same alias handle')
  enabled=shot('detached_enabled',d);need(enabled==dict(after,requires_grad=True),'only requires_grad changes on the new independent leaf')
  z=hold(n.one((32,d,b))['value']);shot('new_graph_output',z)
  seed=create(spec['seed']);shot('seed',seed);need(n.one((57,z,seed,0))['value']==1,'new detached leaf actually completes matmul backward')
  gd=hold(n.one((91,d))['value']);g=shot('detached_gradient',gd)
  ones=(struct.pack('<f' if spec['a']['dtype']==0 else '<d',1.0)*4).hex()
  need(g['logical_hex']==ones and g['shape']==spec['a']['shape'] and g['dtype']==spec['a']['dtype'] and not g['requires_grad'] and g['is_leaf'] and not g['is_view'],'exact new independent leaf gradient values and geometry')
  no_grad(a);row['original_leaf_gradient_unset_after_detached_backward']=True
  need(shot('source_after_detached_backward',target)==before,'independent backward preserves original Tensor and shared Version')
  if spec['kind']=='graph':
   need(n.one((57,target,seed,0))['value']==1,'original graph remains independent and usable')
   ga=hold(n.one((91,a))['value']);og=shot('original_gradient',ga);need(og['logical_hex']==ones and og['shape']==g['shape'],'original backward produces its own gradient')
   m=O.memory.Memory(n.after['bytes']);need(m.node(gd)[27]!=m.node(ga)[27],'original and detached gradients have independent Storage')
  audit('two_independent_graphs_and_gradients')
  release(z);release(target);release(a);release(b)
  need(shot('alias_after_sources_released',d)==enabled,'alias survives release of all original Tensor/graph handles')
  need(shot('held_gradient_after_sources_released',gd)==g,'held detached gradient remains unchanged')
  owner=n.after['bytes'];status,records=n.issue(O.wire.packet([(19,target)]),'stale_source_detach')
  need(status==1 and not records and n.after['bytes']==owner,'exact stale public detach status1 and complete rollback')
  row['stale_source_refusal']=dict(status=status,complete_Owner_rollback=True)
  d2=hold(n.one((19,d))['value']);second=shot('second_detached_alias',d2);alias(d,d2)
  need(second==after,'detaching a leaf with a held gradient does not inherit its gradient or requires flag')
  release(d)
  need(shot('second_alias_after_leaf_release',d2)==second,'second alias survives original leaf/private-gradient release')
  need(shot('held_gradient_after_leaf_release',gd)==g,'held gradient survives dropping its bound leaf')
  audit('surviving_alias_and_public_gradient')
  for h in handles:release(h)
  audit('all_public_handles_released');row['final_lifetime']=O.life.finish(O.memory,n.after['bytes'],initial)
  row['status']='PASS_NATIVE_DETACH_ALIAS_AND_INDEPENDENT_GRAD'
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
 need(pin(a.admission.read_bytes())==dict(bytes=7662,sha256='b2bad26f4e7fa01ccff4a988d385eb8a8406d3f9605dab6a0e4807d982a4a42e'),'entire fixed detach image admission')
 A=load(a.admission,'whole_joint3294_detach8_pair');before=A.admit(a.paired);save(a.output/'admission-before.json',before)
 ix=(a.owner_root/'source-index.json').read_bytes();need(pin(ix)==dict(bytes=3773,sha256='8607f8e365f7fae7508400256043cc6eb0cf681c16cb79d542d146a34c241a21'),'entire original25-file Owner package')
 index=json.loads(ix);need({p.relative_to(a.owner_root).as_posix() for p in a.owner_root.rglob('*') if p.is_file()}==set(index['files'])|{'source-index.json'},'complete original Owner census')
 for name,w in index['files'].items():need(pin((a.owner_root/name).read_bytes())==w,'complete unchanged original Owner input')
 O=load(a.owner_root/'owner.py','joint3294_detach8_original_owner');need(O.INVERSE['whole_original_inverse'],'whole original observer inverse')
 raw=a.cases.read_bytes();cases=json.loads(raw)['cases'];need(len(cases)==8,'all literal eight combinations');rows=[]
 for i,spec in enumerate(cases):
  row=case(a.paired/'native-first/heptatorch',a.output/('%02d'%i),spec,O);rows.append(row);print(json.dumps(dict(index=i,name=row['name'],status=row['status'],frames=row['frames'],error=row['error'])),flush=True)
 need(before==A.admit(a.paired) and a.cases.read_bytes()==raw,'whole native/cases unchanged after all children')
 for name,w in index['files'].items():need(pin((a.owner_root/name).read_bytes())==w,'whole original Owner package unchanged')
 failed=[r['name'] for r in rows if r['status']!='PASS_NATIVE_DETACH_ALIAS_AND_INDEPENDENT_GRAD']
 report=dict(schema='heptatorch.rankn-detach.native8.r128.v1',status='PASS_NATIVE_DETACH8' if not failed else 'FAIL_NATIVE_DETACH8_PRESERVED',source=A.SOURCE,native=A.NATIVE,functions=3294,cases=8,case_source=pin(raw),rows=rows,failed=failed,frames=sum(r['frames'] for r in rows),complete_Owner_endpoints=sum(r['complete_Owner_endpoints'] for r in rows),native_executed=True,Torch_executed=False,strict_Torch_qualified=False,full_pytorch_rewrite_complete=False)
 save(a.output/'report.json',report);print(json.dumps({k:report[k] for k in ('status','failed','frames','complete_Owner_endpoints')},sort_keys=True),flush=True);return int(bool(failed))
if __name__=='__main__':raise SystemExit(main())
