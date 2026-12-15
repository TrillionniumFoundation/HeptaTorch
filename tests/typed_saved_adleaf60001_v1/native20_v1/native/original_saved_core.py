#!/usr/bin/env python3
"""Independent wire219 ownership/byte observations; no HIA arithmetic evaluator."""
import collections,hashlib,importlib.util,itertools,json,math,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
WIDTH={0:4,1:1,2:8,4:8,5:2,6:2}
DTYPE={0:'torch.float32',1:'torch.bool',2:'torch.int64',4:'torch.float64',5:'torch.float16',6:'torch.bfloat16'}
MAGIC=3546920273797403720
def need(ok,message):
 if not ok:raise AssertionError(message)
def sha(b):return hashlib.sha256(b).hexdigest()
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 sys.modules[name]=m;spec.loader.exec_module(m);return m
def framework():
 lineage=json.loads((HERE.parent/'support-lineage.json').read_bytes())
 for row in lineage['files']:
  raw=(HERE.parent/row['path']).read_bytes()
  need(len(raw)==row['bytes'] and sha(raw)==row['sha256'],'entire frozen support '+row['path'])
 native=load(HERE/'support/native.py','saved219_original_native')
 arena=load(HERE/'support/arena.py','saved219_original_arena')
 wire,observer=native.framework()
 return native,arena,wire,observer
def contiguous(shape,strides,order):
 if math.prod(shape)==0:return order==list(reversed(range(len(shape))))
 step=1
 for axis in order:
  if shape[axis]!=1:
   if strides[axis]!=step:return False
   step*=shape[axis]
 return True
def snapshot17(p):
 shape=p['shape'];strides=p['strides']
 return dict(shape=shape,strides=strides,numel=p['numel'],storage_offset=p['offset']*p['width'],
  storage_bytes=p['storage_bytes'],version=p['version'],requires_grad=0,is_leaf=True,grad_fn=None,
  physical_hex=p['physical_hex'],logical_hex=p['logical_hex'],
  contiguous=contiguous(shape,strides,list(reversed(range(len(shape))))),
  channels_last=len(shape)==4 and contiguous(shape,strides,[1,3,2,0]),
  dtype=DTYPE[p['dtype']],element_width=p['width'],is_view=False,base_is_none=True)
def expected_data(row,mutated=False):
 raw=bytearray.fromhex(row['physical_hex']);w=row['width']
 if mutated:
  word=row['mutation_word'].to_bytes(w,'little')
  for ix in itertools.product(*(range(n)for n in row['shape'])):
   at=w*(row['offset']+sum(a*b for a,b in zip(ix,row['strides'])))
   raw[at:at+w]=word
 logical=b''.join(raw[w*(row['offset']+sum(a*b for a,b in zip(ix,row['strides']))):w*(row['offset']+sum(a*b for a,b in zip(ix,row['strides'])))+w]for ix in itertools.product(*(range(n)for n in row['shape'])))
 return raw.hex(),logical.hex()
def saved_image(memory,token,row,captured_version):
 sr=memory.row(5,token);hr=memory.row(6,sr[7]);ms,raw=memory.storage(hr[2])
 rank=len(row['shape']);extent=160+16*rank
 need(hr[3:]==(1,0,0,0,0),'complete distinct private Saved hold')
 need(ms[3]==extent and ms[5:]==(1,1,0),'Saved metadata has one strong owner and implicit weak')
 need(len(raw)==extent,'entire dynamic Saved metadata')
 q=struct.unpack('<'+'Q'*(extent//8),raw)
 dr,data=memory.storage(sr[2]);vr=memory.row(3,sr[3]);width=row['width']
 head=(MAGIC,1,row['dtype'],rank,math.prod(row['shape']),len(data),row['offset']*width,
       captured_version,token,extent,sr[2],sr[3],0,0,0,0,0,0,0,0)
 need(q[:20]==head and list(q[20:20+rank])==row['shape'] and list(q[20+rank:])==row['strides'],
      'all Saved header, reserved words and full geometry')
 need(sr[4:7]==(captured_version,row['offset']*width,max(0,len(data)-row['offset']*width)),
      'Saved row binds original version, offset and full reachable storage remainder')
 return dict(token=token,row=list(sr),hold_token=sr[7],hold=list(hr),metadata_storage=hr[2],
  metadata_storage_row=list(ms),metadata_hex=raw.hex(),data_row=list(dr),data_hex=data.hex(),version_row=list(vr))
def audit(memory,arena,handles,saved,row):
 tables=arena.live_tables(memory);base=arena.inspect(memory)
 need(set(tables['1'])==set(handles.values()),'entire public Tensor population')
 physical={name:memory.tensor(token)for name,token in handles.items()}
 active={i for i in range(1,memory.q(8))if memory.node(i)[38]==1}
 need(active=={p['node']for p in physical.values()},'no hidden retained descriptors or graph nodes')
 for name,p in physical.items():
  node=memory.node(p['node']);public=memory.row(1,p['token'])
  need(node[25]==1 and node[26]==node[11]==node[50]==node[75]==0,'exact noAD public ownership')
  need(all(node[i]==0 for i in range(52,72)),'all steady state graph scratch zero')
  need(public[2:6]==(p['storage'],p['version_handle'],p['offset']*p['width'],max(0,p['storage_bytes']-p['offset']*p['width'])),
       'complete public storage/version/offset/span binding')
 need(set(tables['5'])=={value['token']for value in saved.values()},'entire live Saved population')
 images={name:saved_image(memory,value['token'],row,value['version'])for name,value in saved.items()}
 holds={r['hold_token']for r in base['descriptor_pages']}
 holds.update(p['geometry_hold']for p in physical.values()if p['geometry_hold'])
 holds.update(image['hold_token']for image in images.values())
 need(set(tables['6'])==holds,'all private holds exactly arena, geometry or Saved metadata')
 storage_refs=collections.Counter();version_refs=collections.Counter()
 for p in physical.values():
  storage_refs[p['storage']]+=1;version_refs[p['version_handle']]+=1
 for image in images.values():
  storage_refs[image['row'][2]]+=1;version_refs[image['row'][3]]+=1
 for hr in tables['6'].values():storage_refs[hr[2]]+=1
 need(set(tables['2'])==set(storage_refs),'all Storage records have a declared owner')
 need(set(tables['3'])==set(version_refs),'all Version records have a declared tensor/Saved owner')
 for token,refs in storage_refs.items():
  sr=tables['2'][token];need(sr[5:]==(refs,1,0),'exact strong/implicit-weak/unexpired Storage ownership')
 for token,refs in version_refs.items():
  vr=tables['3'][token];need(vr[3]==refs and vr[4:]==(0,0,0,0),'exact Version refs and reserved words')
 need(not tables['4'] and not tables['7'] and not tables['8'],'no untracked Weak/optimizer/other owners')
 for i in range(1,memory.q(8)):
  if i not in active:
   n=memory.node(i);need(n[25]==n[30]==n[38]==0,'all dropped descriptor ownership flags cleared')
 if not handles and not saved:arena.inspect(memory,reclaimed=True)
 return physical,dict(tables={k:{str(t):list(v)for t,v in rows.items()}for k,rows in tables.items()},
  arena=base,saved=images,all_eight_tables_matched=True)
class SavedRun:
 def __init__(self,parts,binary,directory,row,*,session=None,persist=True):
  self.native,self.arena,self.wire,self.observer=parts;self.row=row
  self.run=self.native.CapturedRun(self.wire,self.observer,binary,directory,session=session,persist=persist)
  self.handles={};self.saved={};self.nodes={};self.version=0;self.mutated=False
  self.timeline=[];self.physical=[];self.controls=[];self.data_storage=None;self.version_handle=None
 def call(self,label,commands,*,error=0,readonly=False):
  return self.run.call(commands,label=label,error=error,readonly=readonly)
 def observe(self,label,*,common=True):
  state=self.run.owner(label+'-whole-owner',True);memory=self.observer.Memory(state['bytes'])
  physical,audit_record=audit(memory,self.arena,self.handles,self.saved,self.row)
  raw,logical=expected_data(self.row,self.mutated)
  for name,p in physical.items():
   need((p['dtype'],p['rank'],p['shape'],p['strides'],p['offset'],p['storage_bytes'],p['numel'])==
        (self.row['dtype'],len(self.row['shape']),self.row['shape'],self.row['strides'],self.row['offset'],
         self.row['storage_elements']*self.row['width'],math.prod(self.row['shape'])),'all actual tensor geometry equals frozen input')
   need(p['version']==self.version and p['physical_hex']==raw and p['logical_hex']==logical,
        (label,name,'exact current shared bytes and Version'))
   if self.data_storage is None:self.data_storage,self.version_handle=p['storage'],p['version_handle']
   need((p['storage'],p['version_handle'])==(self.data_storage,self.version_handle),'all unpack aliases share original Storage and Version')
   need(p['node']==self.nodes[name],'stable actual public descriptor identity')
  for name,image in audit_record['saved'].items():
   need(image['row'][2:4]==[self.data_storage,self.version_handle],'Saved preserves original data and Version identities')
   need(image['data_hex']==raw and image['version_row'][2]==self.version,'Saved retains live shared data including mutations')
  selected={n:physical[n]for n in sorted(physical)}
  snapshots={n:snapshot17(p)for n,p in selected.items()}
  relations={a+'--'+b:dict(same_tensor=selected[a]['node']==selected[b]['node'],same_storage=selected[a]['storage']==selected[b]['storage'],left_version=selected[a]['version'],right_version=selected[b]['version'])for a,b in itertools.combinations(selected,2)}
  self.physical.append(dict(label=label,frame=self.run.session.frames,roles=physical,audit=audit_record,owner_sha256=sha(state['bytes']),owner_length=state['length']))
  if common:self.timeline.append(dict(label=label,snapshots=snapshots,relations=relations))
  return physical
 def register(self,name,token):
  m=self.observer.Memory(self.run.owner('identify-'+name,True)['bytes'])
  p=m.tensor(token);need(p['node']not in self.nodes.values(),'fresh unpack descriptor, never predicted handle')
  self.handles[name]=token;self.nodes[name]=p['node']
 def save(self,name,source,label):
  r,=self.call(label,[(219,1,1,self.handles[source],0,0,0,0)])
  need(not r['payload'] and r['value']>>24&255==5,'actual typed Saved handle')
  need(r['value']not in [v['token']for v in self.saved.values()],'new Saved identity')
  self.saved[name]=dict(token=r['value'],version=self.version)
  self.observe(label)
 def unpack(self,name,saved,label):
  r,=self.call(label,[(219,1,3,self.saved[saved]['token'],0,0,0,0)])
  need(not r['payload'],'unpack response has no fabricated payload')
  self.register(name,r['value']);self.observe(label);self.query(name)
 def check(self,saved,label):
  r,=self.call(label,[(219,1,2,self.saved[saved]['token'],0,0,0,0)],readonly=True)
  need(r['value']==1 and not r['payload'],'valid Saved check acknowledgement')
 def query(self,name):
  h=self.handles[name]
  q,raw=self.call('query-'+name,[(147,1,2,h,0,0,0,0),(147,1,3,h,0,0,0,0)],readonly=True)
  m=self.observer.Memory(self.run.owner('query-'+name+'-binding',True)['bytes'])
  p=m.tensor(h);expected=dict(snapshot17(p),offset=self.row['offset'])
  self.run.metadata(q,raw,h,expected,'query-'+name)
 def refusal(self,label,commands,error):
  self.call(label,commands,error=error);self.observe(label,common=False)
  self.controls.append(dict(label=label,error=error,whole_owner_unchanged=True))
 def drop_saved(self,name,label):
  token=self.saved[name]['token']
  r,=self.call(label,[(219,1,4,token,0,0,0,0)])
  need(r['value']==1 and not r['payload'],'complete Saved release')
  del self.saved[name];self.observe(label)
  self.refusal(label+'-stale-check',[(219,1,2,token,0,0,0,0)],9)
 def drop_tensor(self,name,label):
  token=self.handles.pop(name)
  r,=self.call(label,[(147,1,5,token,0,0,0,0)])
  need(r['value']==1 and not r['payload'],'complete Tensor release')
  self.observe(label)
 def execute(self):
  initial=self.run.owner('initial',True)
  need(initial==dict(pointer=0,length=0,bytes=b'',live=1),'fresh child Owner')
  r,=self.call('create-original',[self.run.create(self.row)])
  self.register('original',r['value']);self.observe('created')
  self.save('old','original','saved')
  self.check('old','check-saved')
  self.unpack('first','old','first-unpack')
  s=self.saved['old']['token'];h=self.handles['original']
  for op in (47,48,49,56):self.refusal('legacy-'+str(op)+'-rejects-typed-format',[(op,s,0,0,0,0,0,0)],1)
  self.refusal('typed-check-refuses-Tensor',[(219,1,2,h,0,0,0,0)],9)
  for label,cmd in [('schema',(219,2,2,s,0,0,0,0)),('action',(219,1,0,s,0,0,0,0)),
                    ('unused',(219,1,2,s,0,0,0,1))]:
   self.refusal('refuse-'+label,[cmd],7)
  self.refusal('late-create-rollback',[(219,1,1,h,0,0,0,0),(219,2,2,s,0,0,0,0)],7)
  self.refusal('late-unpack-rollback',[(219,1,3,s,0,0,0,0),(219,2,2,s,0,0,0,0)],7)
  self.refusal('late-release-rollback',[(219,1,4,s,0,0,0,0),(219,2,2,s,0,0,0,0)],7)
  self.drop_tensor('original','released-original')
  self.check('old','check-after-source-drop')
  self.unpack('second','old','second-unpack')
  h=self.handles['first']
  r,=self.call('mutate-alias',[(201,1,1,h,self.row['mutation_word'],0,0,0)])
  need(r['value']==1 and not r['payload'],'original wire201 acknowledges an in-place Version bump')
  self.version+=1;self.mutated=True;self.observe('mutated-alias')
  self.refusal('changed-Version-check',[(219,1,2,s,0,0,0,0)],6)
  self.refusal('changed-Version-unpack',[(219,1,3,s,0,0,0,0)],6)
  self.query('second')
  self.save('current','first','resaved-current-version')
  self.check('current','check-new-snapshot')
  self.unpack('third','current','third-unpack')
  self.drop_saved('old','released-mutated-saved')
  self.drop_tensor('first','released-first')
  self.drop_tensor('second','released-second')
  self.check('current','check-saved-with-one-alias')
  self.drop_saved('current','released-current-saved')
  self.query('third')
  self.drop_tensor('third','released-last')
  need(not self.handles and not self.saved,'all public tensors and Saved released')
  self.run.finish()
  return dict(schema='heptatorch.typed-saved219.native-case.v1',case_id=self.row['case_id'],
   status='PASS_NATIVE_BYTES_VERSION_AND_EIGHT_OWNER_TABLES_ONLY',recipe=self.row,
   frames=len(self.run.frames),owners=len(self.run.owners),timeline=self.timeline,physical=self.physical,
   controls=self.controls,child_exit=self.run.session.exit_code,
   rollback_bytes=self.run.rollback_bytes,readonly_bytes=self.run.readonly_bytes,
   Torch_reference_executed=False,full_SavedVariable_qualification=False)
 def failure(self):
  self.run.save()
  if self.run.persist_files:
   with (self.run.path/'failure.json').open('xb')as f:
    f.write((json.dumps(dict(case_id=self.row['case_id'],traceback=traceback.format_exc(),timeline=self.timeline,physical=self.physical),sort_keys=True,indent=2)+'\n').encode())
  return self.run.failure()
