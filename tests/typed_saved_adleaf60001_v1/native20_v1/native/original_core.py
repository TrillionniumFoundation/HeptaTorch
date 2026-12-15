#!/usr/bin/env python3
"""Wire220 original Tensor identity; independent whole Owner decoder."""
import collections,itertools,json,math,struct,traceback
from pathlib import Path
import importlib.util,sys
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('saved220_original_core',HERE/'original_saved_core.py')
base=importlib.util.module_from_spec(spec);sys.modules[spec.name]=base;spec.loader.exec_module(base)
need=base.need;sha=base.sha;WIDTH=base.WIDTH
GEOMETRY_MAGIC=5931051888428470065
UNION_TAG=5931051888428469041
MAGIC=3544388098518373448
framework=base.framework
snapshot17=base.snapshot17
def node_state(self, index):
        node = self.node(index)
        token = node[24]
        public = self.row(1, token)
        need(public[6] == index and node[30] == node[38] == 1,
             "actual live descriptor owns one real Tensor row, public or Saved-private")
        rank, count, dtype = node[0], node[1], node[72]
        need(rank <= 64 and dtype in WIDTH, "declared rank and dtype")
        geometry_hold = 0
        geometry_bytes = 0
        if rank <= 4:
            shape = list(node[12:12+rank])
            strides = list(node[16:16+rank])
        else:
            need(node[12] == UNION_TAG and node[15:20] == (index, node[40], rank, 0, 0),
                 "complete descriptor geometry union identity")
            geometry_hold, geometry_bytes = node[13:15]
            need(geometry_bytes == 64+16*rank, "exact geometry allocation length")
            hold = self.row(6, geometry_hold)
            need(hold[3:] == (1, 4, index, node[40], geometry_bytes), "private geometry hold record")
            storage, raw_geometry = self.storage(hold[2])
            # Storage's weak count includes its one implicit weak reference
            # while a strong owner exists; field7 marks expired Storage.
            need(storage[3] == geometry_bytes and storage[5] == storage[6] == 1 and storage[7] == 0,
                 "geometry Storage has one strong owner, one implicit weak reference and is unexpired")
            words = struct.unpack("<" + "Q" * (geometry_bytes // 8), raw_geometry)
            need(words[:8] == (GEOMETRY_MAGIC, 1, rank, index, node[40], count, geometry_bytes, 0),
                 "complete geometry header binds owner and incarnation")
            shape = list(words[8:8+rank])
            strides = list(words[8+rank:])
        need(math.prod(shape) == count, "independent logical size product")
        storage, physical = self.storage(node[27])
        version = self.row(3, node[28])
        width = WIDTH[dtype]
        need(node[29] % width == 0, "aligned element offset")
        offset = node[29] // width
        logical = bytearray()
        for coordinates in itertools.product(*(range(size) for size in shape)):
            at = width*(offset + sum(i*s for i, s in zip(coordinates, strides)))
            need(0 <= at <= len(physical)-width, "every observed logical address fits physical Storage")
            logical.extend(physical[at:at+width])
        need(node[3] == node[4] == node[5] == node[51] == node[83] == 0,
             "noAD Tensor has no operation, requires-grad, history, view or base edge")
        return dict(token=token, node=index, incarnation=node[40], dtype=dtype, rank=rank,
                    shape=shape, strides=strides, numel=count, offset=offset,
                    width=width, logical_hex=logical.hex(), physical_hex=physical.hex(),
                    storage=node[27], version_handle=node[28], version=version[2],
                    storage_bytes=len(physical), storage_references=storage[5],
                    geometry_hold=geometry_hold, geometry_bytes=geometry_bytes,
                    requires_grad=False, is_view=False)
def saved_image(memory,token,row,captured_version,node,uid):
 sr=memory.row(5,token);hr=memory.row(6,sr[7]);ms,raw=memory.storage(hr[2])
 need(hr[3:]==(1,0,0,0,0),'distinct whole192 Saved private Hold')
 need(ms[3]==192 and ms[5:]==(1,1,0)and len(raw)==192,'one-owned exact192 metadata Storage')
 q=struct.unpack('<24Q',raw);n=memory.node(node)
 expected=(MAGIC,1,1,token,node,uid,captured_version,n[27],n[28],192,row['dtype'],len(row['shape']))+(0,)*12
 need(q==expected,'all24 metadata words including reserved zeros')
 dr,data=memory.storage(sr[2]);vr=memory.row(3,sr[3])
 need(sr[2:7]==(n[27],n[28],captured_version,n[29],max(0,len(data)-n[29])),
      'Saved borrows original Tensor Storage/Version and exact offset/span')
 return dict(token=token,row=list(sr),hold_token=sr[7],hold=list(hr),metadata_storage=hr[2],
  metadata_storage_row=list(ms),metadata_hex=raw.hex(),data_row=list(dr),data_hex=data.hex(),version_row=list(vr))
def audit(memory,arena,handles,saved,row,original_node,uid):
 tables=arena.live_tables(memory);page_info=arena.inspect(memory)
 active={i for i in range(1,memory.q(8))if memory.node(i)[38]==1}
 expected_active={original_node}if handles or saved else set()
 need(active==expected_active,'one original descriptor survives exactly public or Saved references')
 physical={name:memory.tensor(token)for name,token in handles.items()}
 nodes={i:node_state(memory,i)for i in active}
 need(set(tables['1'])=={p['token']for p in nodes.values()},'all actual Tensor rows include Saved-only retained original')
 for i,p in nodes.items():
  n=memory.node(i);public_refs=sum(q['node']==i for q in physical.values());private_refs=len(saved)
  public_word=public_refs if public_refs<2 else(1<<32)|public_refs
  need(n[25]==public_word and n[26]==n[39]==private_refs,'exact public count and208/312 Saved-private count')
  need(n[40]==uid and n[11]==n[50]==n[75]==n[77]==n[42]==0,'same incarnation and no hidden optimizer/view/scratch owners')
  need(all(n[j]==0 for j in range(52,72)),'entire20-word graph scratch reset')
  tr=memory.row(1,p['token'])
  need(tr[2:6]==(p['storage'],p['version_handle'],p['offset']*p['width'],max(0,p['storage_bytes']-p['offset']*p['width'])),
       'complete actual Tensor-row storage/version/offset/span')
 need(set(tables['5'])=={v['token']for v in saved.values()},'complete live Saved row census')
 images={name:saved_image(memory,v['token'],row,v['version'],original_node,uid)for name,v in saved.items()}
 holds={r['hold_token']for r in page_info['descriptor_pages']}
 holds.update(p['geometry_hold']for p in nodes.values()if p['geometry_hold'])
 holds.update(im['hold_token']for im in images.values())
 need(set(tables['6'])==holds,'all Hold rows exactly arena, original geometry, or declared Saved')
 need(set(memory.geometry_holds())=={p['geometry_hold']for p in nodes.values()if p['geometry_hold']},'full hidden/public geometry census')
 sr=collections.Counter();vr=collections.Counter()
 for p in nodes.values():sr[p['storage']]+=1;vr[p['version_handle']]+=1
 for hold in tables['6'].values():sr[hold[2]]+=1
 need(set(tables['2'])==set(sr)and set(tables['3'])==set(vr),'all Storage/Version owned only by actual Tensor rows/Holds')
 for token,count in sr.items():need(tables['2'][token][5:]==(count,1,0),'no duplicate Saved Storage ref; exact strong/weak/expired')
 for token,count in vr.items():need(tables['3'][token][3:]==(count,0,0,0,0),'no duplicate Saved Version ref; all reserved words')
 need(not tables['4']and not tables['7']and not tables['8'],'no undeclared Weak/optimizer/other ownership')
 for i in range(1,memory.q(8)):
  if i not in active:
   n=memory.node(i);need(n[25]==n[26]==n[30]==n[38]==n[39]==0,'all reclaimed descriptors have no public/private ownership')
 if not active:arena.inspect(memory,reclaimed=True)
 return physical,dict(tables={k:{str(t):list(v)for t,v in rows.items()}for k,rows in tables.items()},arena=page_info,
  saved=images,retained_nodes=nodes,all_eight_tables_matched=True)
class OriginalRun(base.SavedRun):
 def __init__(self,*args,release_order='tensor-last',**kwargs):
  super().__init__(*args,**kwargs);self.original_node=None;self.uid=None;self.release_order=release_order
 def register(self,name,token):
  m=self.observer.Memory(self.run.owner('identify-'+name,True)['bytes']);p=m.tensor(token)
  if self.original_node is None:self.original_node,self.uid=p['node'],p['incarnation']
  need(p['node']==self.original_node and p['incarnation']==self.uid,'same original Tensor node and incarnation')
  if self.handles:need(token==next(iter(self.handles.values())),'repeated unpack acquires same current public handle')
  self.handles[name]=token;self.nodes[name]=p['node']
 def observe(self,label,*,common=True):
  state=self.run.owner(label+'-whole-owner',True);m=self.observer.Memory(state['bytes'])
  physical,details=audit(m,self.arena,self.handles,self.saved,self.row,self.original_node,self.uid)
  raw,logical=base.expected_data(self.row,self.mutated)
  for p in details['retained_nodes'].values():
   need((p['dtype'],p['rank'],p['shape'],p['strides'],p['offset'],p['storage_bytes'],p['numel'])==
    (self.row['dtype'],len(self.row['shape']),self.row['shape'],self.row['strides'],self.row['offset'],self.row['storage_elements']*self.row['width'],math.prod(self.row['shape'])),'unchanged full original geometry')
   need(p['version']==self.version and p['physical_hex']==raw and p['logical_hex']==logical,'all current physical/logical bytes and Version')
   if self.data_storage is None:self.data_storage,self.version_handle=p['storage'],p['version_handle']
   need((p['storage'],p['version_handle'])==(self.data_storage,self.version_handle),'same original Storage and Version')
  for im in details['saved'].values():need(im['data_hex']==raw and im['version_row'][2]==self.version,'Saved-only current bytes and Version retained')
  selected={n:physical[n]for n in sorted(physical)}
  snapshots={n:base.snapshot17(p)for n,p in selected.items()}
  relations={a+'--'+b:dict(same_tensor=selected[a]['node']==selected[b]['node'],same_storage=selected[a]['storage']==selected[b]['storage'],left_version=selected[a]['version'],right_version=selected[b]['version'])for a,b in itertools.combinations(selected,2)}
  self.physical.append(dict(label=label,frame=self.run.session.frames,roles=physical,audit=details,owner_sha256=sha(state['bytes']),owner_length=state['length']))
  if common:self.timeline.append(dict(label=label,snapshots=snapshots,relations=relations))
  return physical
 def save(self,name,source,label):
  r,=self.call(label,[(220,1,1,self.handles[source],0,0,0,0)])
  need(not r['payload']and r['value']>>24&255==5,'real original-Tensor Saved handle')
  need(r['value']not in[v['token']for v in self.saved.values()],'new Saved row identity')
  self.saved[name]=dict(token=r['value'],version=self.version);self.observe(label)
 def unpack(self,name,saved,label):
  was_private=not self.handles
  previous=self.observer.Memory(self.run.owner(label+'-pre-publication',True)['bytes']).node(self.original_node)[24]
  r,=self.call(label,[(220,1,3,self.saved[saved]['token'],0,0,0,0)])
  need(not r['payload'],'unpack emits actual handle only')
  if was_private:need(r['value']!=previous,'fresh public token after all old public references dropped')
  else:need(r['value']==previous,'same handle with explicit public reference acquisition')
  self.register(name,r['value']);self.observe(label);self.query(name)
 def check(self,saved,label):
  r,=self.call(label,[(220,1,2,self.saved[saved]['token'],0,0,0,0)],readonly=True)
  need(r['value']==1 and not r['payload'],'unchanged Saved check acknowledgement')
 def drop_saved(self,name,label):
  token=self.saved[name]['token'];r,=self.call(label,[(220,1,4,token,0,0,0,0)])
  need(r['value']==1 and not r['payload'],'Saved-private release and boundary collection')
  del self.saved[name];self.observe(label)
  self.refusal(label+'-stale-check',[(220,1,2,token,0,0,0,0)],9)
 def execute(self):
  initial=self.run.owner('initial',True)
  need(initial==dict(pointer=0,length=0,bytes=b'',live=1),'fresh native child Owner')
  r,=self.call('create-original',[self.run.create(self.row)])
  self.register('original',r['value']);self.observe('created')
  self.save('old','original','saved-first');self.save('twin','original','saved-second')
  self.check('old','checked-first');self.unpack('first','old','first-unpack');self.unpack('second','twin','second-unpack')
  s=self.saved['old']['token'];h=self.handles['original']
  for op in(47,48,49,56):self.refusal('legacy-'+str(op)+'-rejects220',[(op,s,0,0,0,0,0,0)],1)
  for action in(2,3,4):self.refusal('219-action-'+str(action)+'-rejects220',[(219,1,action,s,0,0,0,0)],9)
  self.refusal('220-check-refuses-Tensor',[(220,1,2,h,0,0,0,0)],9)
  for label,cmd in [('schema',(220,2,2,s,0,0,0,0)),('action',(220,1,0,s,0,0,0,0)),('unused',(220,1,2,s,0,0,0,1))]:
   self.refusal('refuse-'+label,[cmd],7)
  for label,cmd in [('create',(220,1,1,h,0,0,0,0)),('unpack',(220,1,3,s,0,0,0,0)),('release',(220,1,4,s,0,0,0,0))]:
   self.refusal('late-'+label+'-rollback',[cmd,(220,2,2,s,0,0,0,0)],7)
  self.drop_tensor('original','released-original-public')
  self.drop_tensor('first','released-first-public')
  self.drop_tensor('second','only-two-Saved-retain-original')
  self.check('old','check-Saved-only')
  self.refusal('late-private-republish-rollback',[(220,1,3,s,0,0,0,0),(220,2,2,s,0,0,0,0)],7)
  self.unpack('revived','old','republished-original');self.unpack('again','twin','same-republished-original')
  self.drop_saved('twin','released-twin')
  r,=self.call('mutate-original-alias',[(201,1,1,self.handles['revived'],self.row['mutation_word'],0,0,0)])
  need(r['value']==1 and not r['payload'],'original in-place fill acknowledges exactly one Version bump')
  self.version+=1;self.mutated=True;self.observe('mutated-original')
  self.refusal('Version-mismatch-check',[(220,1,2,s,0,0,0,0)],6)
  self.refusal('Version-mismatch-unpack',[(220,1,3,s,0,0,0,0)],6)
  self.drop_saved('old','release-stale-Version-Saved')
  self.save('current','revived','resaved-current')
  self.drop_tensor('revived','drop-revived');self.drop_tensor('again','only-one-Saved-retains-original')
  s=self.saved['current']['token']
  self.refusal('late-last-private-release-rollback',[(220,1,4,s,0,0,0,0),(220,2,2,s,0,0,0,0)],7)
  self.check('current','check-after-GC-rollback');self.unpack('final','current','republished-again-same-node-UID')
  if self.release_order=='saved-last':
   self.drop_tensor('final','last-public-release');self.drop_saved('current','last-Saved-reclaims-original')
  else:
   self.drop_saved('current','Saved-release-public-survives');self.query('final');self.drop_tensor('final','last-public-reclaims-original')
  need(not self.handles and not self.saved,'all public acquisitions and Saved releases balanced')
  self.run.finish()
  return dict(schema='heptatorch.original-saved220.native-case.v1',case_id=self.row['case_id'],
   status='PASS_NATIVE_ORIGINAL_TENSOR_AND_EIGHT_OWNER_TABLES_ONLY',recipe=self.row,release_order=self.release_order,
   original_node=self.original_node,original_incarnation=self.uid,frames=len(self.run.frames),owners=len(self.run.owners),
   timeline=self.timeline,physical=self.physical,controls=self.controls,child_exit=self.run.session.exit_code,
   rollback_bytes=self.run.rollback_bytes,readonly_bytes=self.run.readonly_bytes,
   Torch_reference_executed=False,full_SavedVariable_qualification=False)
