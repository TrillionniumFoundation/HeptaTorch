import sys,json,pathlib,hashlib,struct,math,contextlib,traceback,subprocess,types
q=json.load(sys.stdin);o=pathlib.Path(q['output']);o.mkdir(parents=True,exist_ok=False)
(o/'REQUEST.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
backend=q['backend'];native=backend=='native'
if native:
 sys.path.insert(0,q['client']);import heptatorch as h
else:
 import torch as h
assert native or h.__version__.split('+')[0]=='2.15.0',h.__version__
if native:
 def module(path,expected,name):
  p=pathlib.Path(path);b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==expected;m=types.ModuleType(name);m.__file__=str(p);exec(compile(b,str(p),'exec'),m.__dict__);return m
 OWNER=module(q['owner_path'],'663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318','complete_copy_owner')
 BASE_REPLAY=module(q['replay_path'],'acd6f6503d21d0a7022eb996cc4498fa51096211455e12fb29560cb1a39af80b','original_full_replay')
def physical_copy_effect(before,after,handle,metadata,success):
 bm,am=before['memory'],after['memory'];assert len(before['raw'])==len(after['raw'])
 if not success:
  assert before['record']['pointer']==after['record']['pointer'],'failed atomic frame must preserve the backing arena'
  assert before['raw']==after['raw'],'rejected copy must preserve every original owner byte'
  return {'complete_owner_rollback':True,'all84_and_all8_unchanged':True}
 node=bm.node(handle);vn=node[28];storage=bm.row(2,node[27]);version_before=bm.row(3,vn);version_after=am.row(3,vn);assert version_after[2]==version_before[2]+1
 version_at=OWNER.BASE+128+((3-1)*bm.slots+(vn&0xffffff)-1)*64+16
 allowed=set(range(version_at,version_at+8));shape=metadata['shape'];stride=metadata['stride'];width=4 if node[72]==0 else 8
 for index in range(math.prod(shape)):
  logical=index;offset=metadata['offset']
  for axis in range(len(shape)-1,-1,-1):logical,coord=divmod(logical,shape[axis]);offset+=coord*stride[axis]*width
  at=bm.start+storage[2]+offset;assert 0<=at<=len(before['raw'])-width;allowed.update(range(at,at+width))
 changed=[i for i,(a,b) in enumerate(zip(before['raw'],after['raw'])) if a!=b];assert all(i in allowed for i in changed),'copy modified bytes beyond destination elements and shared Version counter'
 assert bm.q(8)==am.q(8) and bm.live_counts()==am.live_counts()
 for index in range(1,bm.q(8)):assert OWNER.indexed_node(bm,index)==OWNER.indexed_node(am,index),'all84 descriptor words must remain unchanged'
 for kind in range(1,9):
  br,ar=OWNER.live_rows(bm,kind),OWNER.live_rows(am,kind);assert br.keys()==ar.keys()
  for token,row in br.items():
   expected=list(row)
   if kind==3 and token==vn:expected[2]+=1
   assert list(ar[token])==expected,'all owner rows differ only by one destination Version increment'
 return {'complete_owner_rollback':False,'changed_bytes':len(changed),'allowed_destination_bytes':len(allowed)-8,'all84_unchanged':True,'all8_rows_exact':True,'single_version_increment':True,'owner_objects_allocated':0,'arena_before':before['record']['pointer'],'arena_after':after['record']['pointer']}

def physical_copy_ad_effect(before,after,handle,metadata,success):
 bm,am=before['memory'],after['memory']
 if not success:
  assert before['record']['pointer']==after['record']['pointer']
  assert before['raw']==after['raw']
  return {'complete_owner_rollback':True,'all84_and_all8_unchanged':True}
 old=bm.node(handle);new=am.node(handle);assert old[27:30]==new[27:30]
 assert old[0:4]==new[0:4] and old[12:20]==new[12:20]
 version=old[28];assert am.row(3,version)[2]==bm.row(3,version)[2]+1
 assert new[4]==1 and new[5]==63323,'copy must install native CopyBackward'
 storage=old[27];shape=metadata['shape'];strides=metadata['stride'];allowed=set();width=4 if old[72]==0 else 8
 assert old[72]==new[72] and old[72] in (0,4),'equal float32/float64 copy dtype'
 for index in range(math.prod(shape)):
  rem=index;offset=metadata['offset']
  for axis in range(len(shape)-1,-1,-1):rem,coord=divmod(rem,shape[axis]);offset+=coord*strides[axis]*width
  allowed.update(range(offset,offset+width))
 source_tables={k:OWNER.live_rows(bm,k) for k in range(1,9)}
 target_tables={k:OWNER.live_rows(am,k) for k in range(1,9)}
 descriptor_storages={bm.row(6,bm.q(6144+i*8))[2] for i in range((bm.q(8)+255)//256)}
 storage_checks=0;changed_payload=0
 for token,row in source_tables[2].items():
  assert token in target_tables[2]
  after_row=target_tables[2][token];assert row[2:4]==after_row[2:4]
  if token in descriptor_storages:continue
  a=before['raw'][bm.start+row[2]:bm.start+row[2]+row[3]]
  b=after['raw'][am.start+after_row[2]:am.start+after_row[2]+after_row[3]]
  diffs=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
  assert len(a)==len(b) and (all(i in allowed for i in diffs) if token==storage else not diffs)
  storage_checks+=1;changed_payload+=len(diffs)
 for token,row in source_tables[3].items():
  assert token in target_tables[3]
  assert target_tables[3][token][2]==row[2]+(token==version)
 assert new[7] and new[9] in (0,1) and new[10] in (0,1)
 parent_source=OWNER.indexed_node(am,new[7]);assert parent_source[38]==1 and parent_source[26]>0
 if new[6]:
  parent_old=OWNER.indexed_node(am,new[6]);assert parent_old[38]==1 and parent_old[26]>0 and new[9]==1
 node_deltas={}
 for i in range(1,bm.q(8)):
  a,b=OWNER.indexed_node(bm,i),OWNER.indexed_node(am,i)
  changes=[j for j,(x,y) in enumerate(zip(a,b)) if x!=y]
  if changes:node_deltas[str(i)]={str(j):[a[j],b[j]] for j in changes}
 return {'complete_owner_rollback':False,'all_old_storage_bytes_checked':storage_checks,'changed_destination_payload_bytes':changed_payload,'single_shared_version_increment':True,'all8_and_all84_captured':True,'old_descriptor_word_deltas':node_deltas,'node_count_before':bm.q(8),'node_count_after':am.q(8),'copy_graph_kind':new[5],'source_parent':new[7],'old_destination_parent':new[6]}

def physical_copy_dispatch(before,after,handle,metadata,success):
 if success and after['memory'].node(handle)[5]==63323:
  assert before['memory'].node(handle)[72] in (0,4) and before['memory'].node(handle)[72]==after['memory'].node(handle)[72],'equal F32/F64 CopyBackward owner observer domain'
  return physical_copy_ad_effect(before,after,handle,metadata,success)
 return physical_copy_effect(before,after,handle,metadata,success)

reports=[]
def nest(shape,values):
 if not shape:return next(values)
 return [nest(shape[1:],values) for _ in range(shape[0])]
def flatten(v):
 if isinstance(v,list):
  for x in v:yield from flatten(x)
 else:yield v
def snapshot(t):
 if native:
  m=t.metadata();raw=t.to_bytes();return {'shape':list(m.shape),'stride':list(m.strides),'bytes':raw.hex(),'version':m.version,'requires_grad':m.requires_grad,'leaf':m.is_leaf,'storage_bytes':m.storage_bytes,'offset':m.storage_offset_bytes}
 vals=list(flatten(t.detach().tolist()));w=4 if t.dtype is h.float32 else 8
 return {'shape':list(t.shape),'stride':list(t.stride()),'bytes':struct.pack('<'+str(len(vals))+('f' if w==4 else 'd'),*vals).hex(),'version':t._version,'requires_grad':t.requires_grad,'leaf':t.is_leaf,'storage_bytes':t.untyped_storage().nbytes(),'offset':t.storage_offset()*w}
for c in q['cases']:
 row={'id':c['id'],'backend':backend};owned=[];session=None;d=o/c['id'];d.mkdir()
 try:
  if native:
   session=h.TensorSession(q['image'],expected_sha256=q['image_sha256'],trace_directory=d/'native')
   collector=OWNER.Collector(session.native,d/'native'/'owners')
  def create(spec,requires):
   shape=spec['shape'];count=math.prod(shape);dtype=getattr(h,c['dtype']);fill=spec.get('fill',0)
   if count:data=nest(shape,iter(float(fill+i) for i in range(count)));t=session.tensor(data,dtype=dtype,requires_grad=requires) if native else h.tensor(data,dtype=dtype,requires_grad=requires)
   else:t=session.full(shape,fill,dtype=dtype,requires_grad=requires) if native else h.full(shape,fill,dtype=dtype,requires_grad=requires)
   owned.append(t);return t
  def view(t,v):
   x=t.as_strided(v['size'],v['stride'],v['offset']);owned.append(x);return x
  db=create(c['dst'],c.get('dst_requires',False));dst=view(db,c['dst']['view']) if 'view' in c['dst'] else db
  sp=c['src']
  if sp.get('alias')=='self':sb=db;src=dst
  elif sp.get('alias')=='base':sb=db;src=view(db,sp['view'])
  else:
   sb=create(sp,c.get('src_requires',False));src=view(sb,sp['view']) if 'view' in sp else sb
  row['public_copy_exists']=hasattr(dst,'copy_');row['before']={'dst':snapshot(dst),'src':snapshot(src),'dst_base':snapshot(db),'src_base':snapshot(sb)}
  row['owned_base_none']=None if native else {'dst':db._base is None,'src':sb._base is None}
  if native:
   collector.bind_root(db._handle)
   before_owner=collector.capture('before-copy')
  try:
   with (h.enable_grad() if c.get('grad',True) else h.no_grad()):
    result=dst._copy_state_no_grad_(src) if native and q.get('entry','private')=='private' else dst.copy_(src)
   row['operation']={'ok':True,'identity':result is dst}
  except Exception as e:row['operation']={'ok':False,'type':type(e).__name__,'message':str(e),'status':getattr(e,'status',None)}
  if native:
   after_owner=collector.capture('after-copy')
   row['ownership_effect']=physical_copy_dispatch(before_owner,after_owner,dst._handle,row['before']['dst'],row['operation']['ok'])
  row['after']={'dst':snapshot(dst),'src':snapshot(src),'dst_base':snapshot(db),'src_base':snapshot(sb)}
  if native:row['audit_before_release']=session.audit()
 except Exception as e:row['setup_or_observer_error']={'type':type(e).__name__,'message':str(e),'traceback':traceback.format_exc()}
 finally:
  if native and session:
   cleanup=[];seen=set()
   for x in reversed(owned):
    if id(x) in seen:continue
    seen.add(id(x))
    try:
     if not x._released:x.release()
    except Exception as e:cleanup.append({'type':type(e).__name__,'message':str(e)})
   try:
    row['audit_after_release']=session.audit()
    for token in sorted({x._handle for x in owned}):
     try:session.native.command(96,token,4)
     except h.NativeError as e:assert e.status==1
     else:raise AssertionError('released public handle remained live')
    row['ownership']=collector.finish_after_release()
   except Exception as e:cleanup.append({'audit':str(e)})
   try:session.close()
   except Exception as e:cleanup.append({'close':str(e)})
   row['cleanup_errors']=cleanup
 if native and (d/'native'/'transport.json').is_file():
  try:
   tr=json.loads((d/'native'/'transport.json').read_text());assert tr['clean_eof'] and tr['exit_code']==0
   frames=BASE_REPLAY.replay(pathlib.Path(q['image']),q['image_sha256'],d/'replay',d/'native',OWNER.replay_type(h.NativeSession),h.NativeError)
   row['wire_replay']={'equal':True,'full_owner_equal':True,'frames':frames,'clean_eof':True}
  except Exception as e:row['wire_replay']={'equal':False,'error':str(e),'traceback':traceback.format_exc()}
 reports.append(row);(d/'REPORT.json').write_text(json.dumps(row,sort_keys=True,indent=2)+'\n')
summary={'schema':'heptatorch.copy-baseline-probe.v1','backend':backend,'image_sha256':q.get('image_sha256'),'torch_version':None if native else h.__version__,'cases':reports}
b=(json.dumps(summary,sort_keys=True,indent=2)+'\n').encode();(o/'REPORT.json').write_bytes(b)
print(json.dumps({'path':str(o/'REPORT.json'),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'cases':len(reports),'operation_ok':sum(r.get('operation',{}).get('ok',False) for r in reports),'observer_errors':sum('setup_or_observer_error' in r for r in reports),'backend':backend}))
