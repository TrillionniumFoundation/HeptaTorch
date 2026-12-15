#!/usr/bin/env python3
"""Real F32 leaf Saved lifetimes. All arithmetic remains in the new HIA ELF."""
import collections,importlib.util,itertools,json,math,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('saved60001_frozen_core',HERE/'original_saved_core.py')
base=importlib.util.module_from_spec(spec);sys.modules[spec.name]=base;spec.loader.exec_module(base)
need=base.need;sha=base.sha;framework=base.framework
MAGIC=0x3130303644415448
def node_state(m,index):
 n=m.node(index);tr=m.row(1,n[24]);rank,count,dtype=n[0],n[1],n[72]
 need(tr[6]==index and n[30]==n[38]==1,'live real descriptor and Tensor row')
 need(rank<=4 and dtype==0 and n[3]==n[5]==n[51]==n[83]==0 and n[4]in(0,1),'F32 leaf, no view/history, current requires_grad')
 shape=list(n[12:12+rank]);strides=list(n[16:16+rank]);need(math.prod(shape)==count and n[29]%4==0,'complete rank/count/offset')
 sr,data=m.storage(n[27]);vr=m.row(3,n[28]);logical=bytearray();offset=n[29]//4
 for ix in itertools.product(*(range(z)for z in shape)):
  at=4*(offset+sum(a*b for a,b in zip(ix,strides)));need(0<=at<=len(data)-4,'entire logical address in Storage');logical.extend(data[at:at+4])
 return dict(token=n[24],node=index,incarnation=n[40],dtype=dtype,rank=rank,shape=shape,strides=strides,numel=count,offset=offset,width=4,
  logical_hex=logical.hex(),physical_hex=data.hex(),storage=n[27],version_handle=n[28],version=vr[2],storage_bytes=len(data),
  storage_references=sr[5],geometry_hold=0,geometry_bytes=0,requires_grad=bool(n[4]),is_view=False,
  gradient_present=n[45],gradient_node=n[48],gradient_uid=n[49],gradient_owners=n[50],saved_private=n[39],all_private=n[26])
def snapshot17(p):
 r=base.snapshot17(p);r['requires_grad']=int(p['requires_grad']);return r
def saved_image(m,value,row,node,uid):
 token=value['token'];sr=m.row(5,token);hr=m.row(6,sr[7]);ms,raw=m.storage(hr[2]);n=m.node(node)
 need(hr[3:]==(1,0,0,0,0)and ms[3]==192 and ms[5:]==(1,1,0)and len(raw)==192,'complete one-owned Saved192 metadata')
 q=struct.unpack('<24Q',raw);expected=(MAGIC,1,1,token,node,uid,value['version'],n[27],n[28],192,0,len(row['shape']))+(0,)*12
 need(q==expected,'all24 Saved metadata words and original node/UID')
 dr,data=m.storage(sr[2]);vr=m.row(3,sr[3]);need(sr[2:7]==(n[27],n[28],value['version'],n[29],max(0,len(data)-n[29])),'borrowed exact data/version/span')
 return dict(token=token,row=list(sr),hold_token=sr[7],hold=list(hr),metadata_storage=hr[2],metadata_storage_row=list(ms),metadata_hex=raw.hex(),data_row=list(dr),data_hex=data.hex(),version_row=list(vr))
def audit(m,arena,handles,saved,row,origin,uid):
 tables=arena.live_tables(m);pages=arena.inspect(m)
 public={name:node_state(m,m.row(1,h)[6])for name,h in handles.items()}
 need(all(p['token']==handles[name]and m.node(p['node'])[25]!=0 for name,p in public.items()),'every public acquisition is live')
 expected={p['node']for p in public.values()}
 if saved:expected.add(origin)
 frontier=list(expected)
 while frontier:
  i=frontier.pop();n=m.node(i)
  if n[45]:
   need(n[45]==1 and n[48]>0 and m.node(n[48])[40]==n[49],'actual gradient binding node+incarnation')
   if n[48]not in expected:expected.add(n[48]);frontier.append(n[48])
  else:need(n[48]==n[49]==0,'absent gradient has no hidden binding')
 active={i for i in range(1,m.q(8))if m.node(i)[38]==1}
 need(active==expected,'all live nodes exactly public, Saved-retained leaf and real owned gradient')
 nodes={i:node_state(m,i)for i in active};owners=collections.Counter(p['gradient_node']for p in nodes.values()if p['gradient_present'])
 need(set(tables['1'])=={p['token']for p in nodes.values()},'all Tensor rows including private gradient and Saved-only leaf')
 for i,p in nodes.items():
  n=m.node(i);roles=sum(v['node']==i for v in public.values());pub=roles if i==origin else min(roles,1);priv=len(saved)if i==origin else 0;grad=owners[i]
  # Saved unpack explicitly acquires the original. Legacy gradient_get_public only publishes once.
  need(n[25]==(pub if pub<2 else(1<<32)|pub),'exact public acquisitions')
  need(n[26]==priv+grad and n[39]==priv and n[50]==grad,'exact208 total,312 Saved,400 gradient ownership')
  need(n[11]==n[42]==n[46]==n[47]==n[75]==n[77]==0,'no hidden edges, audits, child or view hold')
  need(all(n[j]==0 for j in range(52,72)),'all graph scratch reset after each command')
  tr=m.row(1,p['token']);need(tr[2:6]==(p['storage'],p['version_handle'],p['offset']*4,max(0,p['storage_bytes']-p['offset']*4)),'Tensor row exact storage/version/span')
  if i==origin:need(p['incarnation']==uid,'original AD identity never replaced')
 need(set(tables['5'])=={v['token']for v in saved.values()},'complete Saved rows')
 images={name:saved_image(m,v,row,origin,uid)for name,v in saved.items()}
 holds={p['hold_token']for p in pages['descriptor_pages']}|{im['hold_token']for im in images.values()}
 need(set(tables['6'])==holds and not m.geometry_holds(),'all Hold rows are arena or declared Saved; no high rank geometry')
 sr=collections.Counter();vr=collections.Counter()
 for p in nodes.values():sr[p['storage']]+=1;vr[p['version_handle']]+=1
 for h in tables['6'].values():sr[h[2]]+=1
 need(set(tables['2'])==set(sr)and set(tables['3'])==set(vr),'whole Storage/Version population')
 for t,count in sr.items():need(tables['2'][t][5:]==(count,1,0),'exact strong/implicit weak/storage state')
 for t,count in vr.items():need(tables['3'][t][3:]==(count,0,0,0,0),'exact Version references and reserved fields')
 need(not tables['4']and not tables['7']and not tables['8'],'all8 tables, no weak/optimizer/other owner')
 for i in range(1,m.q(8)):
  if i not in active:
   n=m.node(i);need(n[25]==n[26]==n[30]==n[38]==n[39]==n[50]==0,'reclaimed descriptors have no public/private/gradient refs')
 if not active:arena.inspect(m,reclaimed=True)
 return public,dict(tables={k:{str(t):list(v)for t,v in rows.items()}for k,rows in tables.items()},arena=pages,saved=images,retained_nodes=nodes,all_eight_tables_matched=True)
class ADLeafRun(base.SavedRun):
 def __init__(self,*args,release_order='tensor-last',**kw):
  super().__init__(*args,**kw);self.original_node=None;self.uid=None;self.release_order=release_order;self.grad_factor=0;self.grad_expect={};self.requires=False;self.saved_events=[]
 def register(self,name,token,*,original=False):
  m=self.observer.Memory(self.run.owner('identify-'+name,True)['bytes']);p=node_state(m,m.row(1,token)[6])
  need(p['token']==token and m.node(p['node'])[25]!=0,'real acquired public handle')
  if original:
   if self.original_node is None:self.original_node,self.uid=p['node'],p['incarnation']
   need((p['node'],p['incarnation'])==(self.original_node,self.uid),'raw original identity and AD leaf UID')
  self.handles[name]=token;self.nodes[name]=p['node']
 def observe(self,label,*,common=True):
  state=self.run.owner(label+'-whole-owner',True);m=self.observer.Memory(state['bytes'])
  public,details=audit(m,self.arena,self.handles,self.saved,self.row,self.original_node,self.uid)
  raw,logical=base.expected_data(self.row,self.mutated)
  for i,p in details['retained_nodes'].items():
   if i==self.original_node:
    need(p['shape']==self.row['shape']and p['strides']==self.row['strides']and p['offset']==self.row['offset'],'complete original geometry')
    need(p['physical_hex']==raw and p['logical_hex']==logical and p['version']==self.version and p['requires_grad']==self.requires,'original complete bytes/Version/current AD state')
    if self.data_storage is None:self.data_storage,self.version_handle=p['storage'],p['version_handle']
    need((p['storage'],p['version_handle'])==(self.data_storage,self.version_handle),'same original Storage/Version identity')
    need(bool(p['gradient_present'])==bool(self.grad_factor),'actual current leaf grad binding presence')
    if p['gradient_present']:self.grad_expect[p['gradient_node']]=self.grad_factor
   if i in self.grad_expect:
    seed=bytes.fromhex(self.row['seed']['physical_hex']);values=struct.unpack('<'+'f'*(len(seed)//4),seed)
    want=b''.join(struct.pack('<f',x*self.grad_expect[i])for x in values).hex()
    need(p['logical_hex']==want and p['shape']==self.row['shape']and not p['requires_grad'],'real HIA gradient math and shape')
  for im in details['saved'].values():need(im['data_hex']==raw and im['version_row'][2]==self.version,'Saved-only current storage and version')
  selected={n:public[n]for n in sorted(public)};snapshots={n:snapshot17(p)for n,p in selected.items()}
  relations={a+'--'+b:dict(same_tensor=selected[a]['node']==selected[b]['node'],same_storage=selected[a]['storage']==selected[b]['storage'],left_version=selected[a]['version'],right_version=selected[b]['version'])for a,b in itertools.combinations(selected,2)}
  self.physical.append(dict(label=label,frame=self.run.session.frames,roles=public,audit=details,owner_sha256=sha(state['bytes']),owner_length=state['length']))
  if common:self.timeline.append(dict(label=label,snapshots=snapshots,relations=relations))
  return public
 def query(self,name):
  # Independent complete Owner state is the observation; inherited noAD metadata parser is deliberately unused.
  self.observe('query-'+name,common=False)
 def saved_event(self,label,action,token,public=None):
  self.saved_events.append(dict(label=label,action=action,saved=token,public=public,original_node=self.original_node,original_uid=self.uid,version=self.version))
 def save(self,name,source,label):
  r,=self.call(label,[(60001,1,1,self.handles[source],0,0,0,0)]);need(not r['payload']and r['value']>>24&255==5,'new typed Saved row')
  self.saved[name]=dict(token=r['value'],version=self.version);self.saved_event(label,'save',r['value']);self.observe(label)
 def check(self,name,label):
  r,=self.call(label,[(60001,1,2,self.saved[name]['token'],0,0,0,0)],readonly=True);need(r['value']==1 and not r['payload'],'real Version check')
  self.saved_event(label,'check',self.saved[name]['token'])
 def unpack(self,name,saved,label):
  m=self.observer.Memory(self.run.owner(label+'-before-publication',True)['bytes']);old=m.node(self.original_node)[24]
  had=any(i==self.original_node for n,i in self.nodes.items()if n in self.handles)
  r,=self.call(label,[(60001,1,3,self.saved[saved]['token'],0,0,0,0)]);need(not r['payload'],'raw original unpack')
  need((r['value']==old)==had,'same public identity or new public token for same private original')
  self.register(name,r['value'],original=True);self.saved_event(label,'unpack',self.saved[saved]['token'],r['value']);self.observe(label)
 def drop_saved(self,name,label):
  token=self.saved[name]['token'];r,=self.call(label,[(60001,1,4,token,0,0,0,0)]);need(r['value']==1 and not r['payload'],'release original private ownership')
  del self.saved[name];self.saved_event(label,'release',token);self.observe(label);self.refusal(label+'-stale',[(60001,1,2,token,0,0,0,0)],9)
 def backward(self,source,label):
  r,=self.call(label,[(57,self.handles[source],self.handles['seed'],0,0,0,0,0)]);need(r['value']==1 and not r['payload'],'original real backward acknowledgement')
  self.grad_factor+=1;self.observe(label)
 def get_grad(self,name,source,label):
  r,=self.call(label,[(91,self.handles[source],0,0,0,0,0,0)]);need(not r['payload']and r['value']!=0,'real grad public handle')
  self.register(name,r['value']);self.observe(label)
 def drop_tensor(self,name,label):
  token=self.handles[name]
  if self.nodes[name]!=self.original_node and sum(h==token for h in self.handles.values())>1:
   # Several observation roles of the same published grad token are one native acquisition.
   del self.handles[name];self.observe(label);return
  super().drop_tensor(name,label)
 def execute(self):
  need(self.run.owner('initial',True)==dict(pointer=0,length=0,bytes=b'',live=1),'fresh child')
  r,=self.call('create-original',[self.run.create(self.row)]);self.register('original',r['value'],original=True);self.observe('created-noAD')
  self.refusal('noAD-save-rejected',[(60001,1,1,r['value'],0,0,0,0)],7)
  r,=self.call('enable-leaf',[(90,self.handles['original'],1,0,0,0,0,0)]);need(r['value']==self.handles['original'],'real leaf metadata');self.requires=True;self.observe('requires-grad-leaf')
  r,=self.call('create-seed',[self.run.create(self.row['seed'])]);self.register('seed',r['value']);self.observe('seed-created')
  if self.row['save_phase']=='after-backward':self.backward('original','backward-before-save');self.get_grad('prior_grad','original','public-prior-grad')
  self.save('first','original','saved-first');self.save('twin','original','saved-twin');self.check('first','checked-first');self.unpack('unpacked','first','unpacked-same-original')
  s=self.saved['first']['token'];h=self.handles['original']
  for op in(47,48,49,56):self.refusal('legacy-'+str(op),[(op,s,0,0,0,0,0,0)],1)
  for op in(219,220):
   for act in(2,3,4):self.refusal('foreign-'+str(op)+'-'+str(act),[(op,1,act,s,0,0,0,0)],9)
  for label,cmd in [('schema',(60001,2,2,s,0,0,0,0)),('action',(60001,1,0,s,0,0,0,0)),('unused',(60001,1,2,s,0,0,0,1))]:self.refusal(label,[cmd],7)
  for label,cmd in [('create',(60001,1,1,h,0,0,0,0)),('unpack',(60001,1,3,s,0,0,0,0)),('release',(60001,1,4,s,0,0,0,0)),('backward',(57,h,self.handles['seed'],0,0,0,0,0))]:self.refusal('late-'+label,[cmd,(60001,2,2,s,0,0,0,0)],7)
  self.backward('unpacked','backward-after-unpack');self.get_grad('grad','unpacked','get-real-grad')
  self.drop_tensor('original','release-original');self.drop_tensor('unpacked','Saved-only-original-with-grad')
  self.check('first','check-private-AD-original');self.refusal('late-private-republish',[(60001,1,3,s,0,0,0,0),(60001,2,2,s,0,0,0,0)],7)
  self.unpack('revived','first','revived-same-AD-node');self.get_grad('same_grad','revived','revived-same-grad')
  need(self.handles['same_grad']==self.handles['grad'],'Saved-only interval retained exact gradient identity')
  self.backward('revived','accumulate-existing-grad')
  h=self.handles['revived'];self.refusal('late-clear-grad',[(70,h,0,0,0,0,0,0),(60001,2,2,s,0,0,0,0)],7)
  r,=self.call('clear-grad-none',[(70,h,0,0,0,0,0,0)]);need(r['value']==1,'real grad unbind');self.grad_factor=0;self.observe('cleared-grad-old-public-survives')
  self.backward('revived','rebuild-grad');self.get_grad('rebuilt_grad','revived','get-rebuilt-grad');need(self.handles['rebuilt_grad']!=self.handles['grad'],'fresh real gradient incarnation after unbind')
  r,=self.call('disable-requires-grad',[(90,h,0,0,0,0,0,0)]);need(r['value']==h,'same leaf identity');self.requires=False;self.observe('current-requires-grad-false')
  self.check('first','check-after-AD-toggle');self.unpack('toggled','first','unpack-current-metadata');self.refusal('save-current-noAD',[(60001,1,1,h,0,0,0,0)],7)
  r,=self.call('enable-again',[(90,h,1,0,0,0,0,0)]);need(r['value']==h,'same leaf identity');self.requires=True;self.observe('current-requires-grad-true')
  self.refusal('grad-mode-fill-rejected',[(100,h,self.row['mutation_word'],0,0,0,0,0)],5)
  self.refusal('late-no-grad-fill',[(100,h,self.row['mutation_word'],1,0,0,0,0),(60001,2,2,s,0,0,0,0)],7)
  r,=self.call('no-grad-fill',[(100,h,self.row['mutation_word'],1,0,0,0,0)]);need(r['value']==1,'one Version bump');self.version+=1;self.mutated=True;self.observe('stale-saved-current-original')
  for name in('first','twin'):
   for action in(2,3):self.refusal('stale-Version-'+name+'-'+str(action),[(60001,1,action,self.saved[name]['token'],0,0,0,0)],6)
  self.drop_saved('first','release-stale-first');self.drop_saved('twin','release-stale-twin');self.save('current','revived','save-current-Version')
  self.drop_tensor('revived','drop-revived');self.drop_tensor('toggled','Saved-only-second-with-real-grad');s=self.saved['current']['token']
  self.refusal('late-last-private-release',[(60001,1,4,s,0,0,0,0),(60001,2,2,s,0,0,0,0)],7);self.unpack('last','current','republish-final-original')
  if self.release_order=='saved-last':self.drop_tensor('last','last-public-first');self.drop_saved('current','last-Saved-reclaims-leaf')
  else:self.drop_saved('current','last-Saved-first');self.drop_tensor('last','last-public-reclaims-leaf')
  for name in list(self.handles):self.drop_tensor(name,'release-'+name)
  need(not self.saved and not self.handles,'all real references balanced');self.run.finish()
  return dict(schema='heptatorch.saved-adleaf60001.native-case.v1',case_id=self.row['case_id'],status='PASS_NATIVE_ADLEAF_OWNER_ONLY',recipe=self.row,release_order=self.release_order,
   original_node=self.original_node,original_incarnation=self.uid,frames=len(self.run.frames),owners=len(self.run.owners),timeline=self.timeline,physical=self.physical,controls=self.controls,saved_events=self.saved_events,
   child_exit=self.run.session.exit_code,rollback_bytes=self.run.rollback_bytes,readonly_bytes=self.run.readonly_bytes,Torch_reference_executed=False,full_SavedVariable_qualification=False)
