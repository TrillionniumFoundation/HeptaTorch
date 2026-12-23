#!/usr/bin/env python3
"""Observe full owned-state rollback under real Tensor/Storage capacity pressure."""
from pathlib import Path
import argparse,hashlib,importlib,json,lzma,struct,sys,types,resource
R=Path('/home/qq/heptatorch-c491-r41-recovery/HeptaTorch')
P=Path(__file__).resolve().parent
p=argparse.ArgumentParser(allow_abbrev=False)
for k in ('client','binary','output'):p.add_argument('--'+k,type=Path,required=True)
p.add_argument('--expected-image-sha256',required=True);p.add_argument('--case',action='append');a=p.parse_args()
C=a.client;B=a.binary;SHA=a.expected_image_sha256;E=a.output
F=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
watch={}
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def read(path,expected=None):
 path=Path(path);s=path.stat();raw=path.read_bytes();end=path.stat()
 fields=[getattr(s,k)for k in F];assert fields==[getattr(end,k)for k in F]
 record={**pin(raw),'physical':fields}
 if expected:assert pin(raw)==expected,str(path)
 if str(path)in watch:assert watch[str(path)]==record,str(path)
 watch[str(path)]=record;return raw
def save(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('x')as f:json.dump(value,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def require(value,message):
 if not value:raise ValueError(message)
E.mkdir(exist_ok=False);read(B,{'bytes':B.stat().st_size,'sha256':SHA});read(Path(__file__).resolve())
mods=sorted((C/'heptatorch').glob('*.py'));assert len(mods)==14
for f in mods:read(f)
sys.path.insert(0,str(C));api=importlib.import_module('heptatorch')
backend_path=R/'tools/current_runtime/rankn_mul_mixed_grad_r43_v1/mixed16/native.py'
raw=read(backend_path,{'bytes':20508,'sha256':'b59326afb61e74197da0ae60578429fc02fa98ace22e6a2d1fd9e0d7deda774b'})
BASE=types.ModuleType('v32_resource_existing_native_backend');BASE.__file__=str(backend_path);sys.modules[BASE.__name__]=BASE
exec(compile(raw,str(backend_path),'exec'),BASE.__dict__)
owner_path=R/'build/default-promotion-v25-root64-original-gates/candidate/tests/differentiable_view_native_review/owner_client.py'
owner_raw=read(owner_path,{'bytes':9780,'sha256':'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b'})
OWNER=types.ModuleType('v32_original_owner_transport');OWNER.__file__=str(owner_path)
exec(compile(owner_raw,str(owner_path),'exec'),OWNER.__dict__)
memory_path=owner_path.parent.parent/'half_logical/native.py'
memory_raw=read(memory_path,{'bytes':29406,'sha256':'9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f'})
memory_text=memory_raw.decode();memory_text=memory_text[memory_text.index('class Memory:'):memory_text.index('\n\ndef split_frames')].rstrip()+'\n'
assert memory_text==read(P/'original_memory.py').decode()
MEMORY=types.ModuleType('v32_original_memory');MEMORY.__dict__.update(BASE=139264,MASK=(1<<64)-1,require=require,struct=struct)
exec(compile(memory_text,str(memory_path)+':Memory','exec'),MEMORY.__dict__)
class ReadOwnProcess(OWNER.OwnerSession):
 def __init__(self,native):self.native=native;self.pid=native.pid;self.base=None
 def poll(self):return self.native._process.poll()
# Memory/owner methods are the unchanged original read-only implementation.
for mod in tuple(sys.modules.values()):
 f=getattr(mod,'__file__',None)
 if f and str(f).startswith(str(R)+'/')and Path(f).is_file()and str(f).endswith('.py'):read(Path(f))
plan=[{'id':'resource-rank'+str(rank)+'-'+kind,'rank':rank,'kind':kind,'shape':[1]*(rank-2)+[2,3]}for rank in(5,64)for kind in('storage0','tensor3','tensor4','atomic_tail')]
if a.case:
 assert set(a.case)<={x['id']for x in plan};plan=[x for x in plan if x['id']in a.case]
save(E/'plan.json',plan);save(E/'inputs-before.json',watch);rows=[]
for case in plan:
 d=E/'cases'/case['id'];s=None;owned=[];original_wrap=None;revoked=set();cleanup_errors=[];backend=None
 row={'case':case,'status':'FAIL','scope':'allocation failure rollback; no new Torch arithmetic claim'}
 try:
  s=api.TensorSession(B,expected_sha256=SHA,trace_directory=d/'native',timeout=30);original_wrap=s._wrap
  def wrap(response,*,rankn=False):
   old=s._tensors.get(response.value);t=original_wrap(response,rankn=rankn)
   if old is None:owned.append(t)
   return t
  s._wrap=wrap;backend=BASE.NativeBackend(api,s);owner=ReadOwnProcess(s.native)
  left=backend.tensor([1.0+2.0**-40,-2.0,0.5,-0.0,2.0**-500,-1.0],case['shape'],True)
  right=backend.tensor([0.25,3.0,-1.0,2.0,2.0**-10,-0.75],case['shape'],True)
  intermediate=backend.multiply(left,right)
  later_leaf=backend.tensor([-2.0,0.5,1.0+2.0**-40,-1.0,2.0**10,4.0],case['shape'],True)
  output=backend.multiply(intermediate,later_leaf)
  backend.retain_grad(intermediate);backend.retain_grad(output)
  seed1=backend.tensor([0.5,-1.0,2.0,-2.0,4.0,-4.0],case['shape'],False)
  seed2=backend.tensor([-1.0,0.25,-2.0,1.0,-0.5,2.0],case['shape'],False)
  backend.backward(output,seed1,True)
  tensors={'left':left,'right':right,'later_leaf':later_leaf,'intermediate':intermediate,'output':output}
  held={n:backend.grad(t)for n,t in tensors.items()};assert all(t is not None for t in held.values())
  row['old_gradients']={n:backend.describe(t)for n,t in held.items()}
  initial=owner.owner();memory=MEMORY.Memory(initial['bytes'])
  row['initial_live_counts']=memory.live_counts();row['slots']=memory.slots
  epochs={n:memory.node(t._handle)[40]for n,t in tensors.items()}
  assert epochs['intermediate']<epochs['later_leaf']<epochs['output']
  row['actual_birth_epochs']=epochs
  fillers=[]
  if case['kind']=='atomic_tail':free_target=None;table=None
  elif case['kind'].startswith('tensor'):
   filler_root=backend.tensor([0.0],[1],False);fillers.append(filler_root);free_target=int(case['kind'][6:]);table=0
  else:free_target=0;table=1
  for index in range(memory.slots+1):
   if table is None:break
   memory=MEMORY.Memory(owner.owner()['bytes']);free=memory.slots-memory.live_counts()[table]
   if free==free_target:break
   assert free>free_target
   if table==0:fillers.append(backend.as_strided(filler_root,[1],[1],0))
   else:fillers.append(backend.tensor([0.0],[1],False))
  else:raise AssertionError('bounded pressure population did not converge')
  require(s.audit(),'valid canonical pressure state')
  before=owner.owner();memory=MEMORY.Memory(before['bytes']);counts=memory.live_counts()
  if table is not None:assert memory.slots-counts[table]==free_target
  if table==0:assert min(memory.slots-counts[k]for k in(1,2,5))>=8
  row['pressure_live_counts']=counts;row['fillers']=len(fillers);row['free_table_index']=table;row['exact_free_rows']=free_target
  failure=None
  def vm_bytes(pid):
   for line in Path('/proc/'+str(pid)+'/status').read_text().splitlines():
    if line.startswith('VmSize:'):return int(line.split()[1])*1024
   raise AssertionError('missing own-child VmSize')
  extra=(1<<20)if table is None else 8192
  allowance=((before['length']+4095)//4096)*4096+extra
  original_limit=resource.prlimit(s.native.pid,resource.RLIMIT_AS)
  limit=vm_bytes(s.native.pid)+allowance
  assert original_limit[1]==resource.RLIM_INFINITY or limit<=original_limit[1]
  controlled_frame=s.native._attempted+1
  row['resource_control']={'frame':controlled_frame,'mechanism':'own-child temporary RLIMIT_AS soft bound','extra_beyond_current_vm':allowance,'native_vm_before':vm_bytes(s.native.pid),'limit':limit,'original_limit':list(original_limit),'factory_tail':table is None}
  row['resource_controls']=[row['resource_control']]
  resource.prlimit(s.native.pid,resource.RLIMIT_AS,(limit,original_limit[1]))
  try:
   if table is None:
    s.native.request([(57,output._handle,seed2._handle,0),(38,2,0,1024,1024,0,0,0)])
   else:backend.backward(output,seed2,False)
  except api.NativeError as error:failure=error.status;row['capacity_error']=BASE.error_record(error,True)
  finally:
   if s.native._process.poll()is None:resource.prlimit(s.native.pid,resource.RLIMIT_AS,original_limit)
  assert failure==3,('expected actual capacity refusal',failure)
  after=owner.owner()
  assert before['pointer']==after['pointer']and before['length']==after['length']and before['bytes']==after['bytes'],'complete canonical owner changed on refused backward'
  row['complete_owner_exactly_unchanged']=True;row['canonical_pointer_unchanged']=True
  row['owner_before']=pin(before['bytes']);row['owner_after']=pin(after['bytes'])
  row['all_84_descriptor_words_and_all_8_owner_tables_and_pool_bytes_unchanged']=True
  for tag,record in(('before',before),('after',after)):
   blob=lzma.compress(record['bytes']);path=d/(tag+'.owner.xz');path.parent.mkdir(parents=True,exist_ok=True)
   with path.open('xb')as f:f.write(blob)
   assert lzma.decompress(path.read_bytes())==record['bytes'];row[tag+'_archive']=pin(blob)
  require(s.audit(),'complete failed-backward rollback audit')
  for t in reversed(fillers):t.release()
  if table is None:
   prior_limit=resource.prlimit(s.native.pid,resource.RLIMIT_AS);retry_vm=vm_bytes(s.native.pid);retry_limit=retry_vm+allowance
   row['resource_controls'].append({'frame':s.native._attempted+1,'mechanism':'same allowance, backward alone after exact rollback','extra_beyond_current_vm':allowance,'native_vm_before':retry_vm,'limit':retry_limit,'original_limit':list(prior_limit),'factory_tail':False})
   resource.prlimit(s.native.pid,resource.RLIMIT_AS,(retry_limit,prior_limit[1]))
   try:backend.backward(output,seed2,False)
   finally:
    if s.native._process.poll()is None:resource.prlimit(s.native.pid,resource.RLIMIT_AS,prior_limit)
   row['identical_resource_allowance_backward_alone_succeeded']=True
  else:backend.backward(output,seed2,False)
  row['same_original_graph_retry_succeeded']=True
  row['new_gradients']={n:backend.describe(backend.grad(t))for n,t in tensors.items()}
  row['old_held_after_retry']={n:backend.describe(t)for n,t in held.items()}
  row['status']='PASS'
 except BaseException as error:row['error']=BASE.error_record(error,True)
 finally:
  if backend:row['native_progress']=backend.progress
  def cleanup(label,fn):
   try:fn()
   except BaseException as e:cleanup_errors.append({'step':label,**BASE.error_record(e)})
  if s is not None:
   cleanup('audit_before_release',lambda:BASE.need(s.audit(),'pre-release audit'))
   for t in reversed(owned):
    if not t._released:cleanup('release_'+str(t._handle),t.release)
   cleanup('audit_after_release',lambda:BASE.need(s.audit(),'post-release audit'))
   for handle in sorted({t._handle for t in owned}):
    def revoke(handle=handle):
     BASE.refusal(api,lambda:s.native.command(96,handle,4),1,'released resource handle');revoked.add(handle)
    cleanup('revoke_'+str(handle),revoke)
   if original_wrap is not None:s._wrap=original_wrap
   cleanup('close',s.close)
  row['lifetime']={'status':'PASS'if not cleanup_errors else'FAIL','all_public_handles_revoked':revoked=={t._handle for t in owned},'errors':cleanup_errors}
 try:
  replay_controls=[]
  class ResourceReplay(api.NativeSession):
   def exchange(self,body,*,expected_opcodes=None):
    matches=[x for x in row.get('resource_controls',[])if self._attempted+1==x['frame']]
    assert len(matches)<=1
    control=matches[0]if matches else None
    if control:
     prior=resource.prlimit(self.pid,resource.RLIMIT_AS);vm=vm_bytes(self.pid);bound=vm+control['extra_beyond_current_vm']
     resource.prlimit(self.pid,resource.RLIMIT_AS,(bound,prior[1]))
     replay_controls.append({'frame':control['frame'],'current_vm':vm,'limit':bound,'extra_beyond_current_vm':control['extra_beyond_current_vm']})
     try:return super().exchange(body,expected_opcodes=expected_opcodes)
     finally:
      if self._process.poll()is None:resource.prlimit(self.pid,resource.RLIMIT_AS,prior)
    return super().exchange(body,expected_opcodes=expected_opcodes)
  row['replayed_frames']=BASE.BASE.replay(B,SHA,d/'replay',d/'native',ResourceReplay,api.NativeError)
  assert len(replay_controls)==len(row.get('resource_controls',[]));row['replay_resource_controls']=replay_controls;row['wire_replay']=True
 except BaseException as e:row['wire_replay']=False;row['replay_error']=BASE.error_record(e,True)
 save(d/'result.json',row);rows.append(row)
 print(json.dumps({'id':case['id'],'status':row['status'],'capacity_error':row.get('capacity_error',{}).get('native_status'),'lifetime':row['lifetime']['status'],'wire_replay':row['wire_replay']}),flush=True)
for path in list(watch):read(Path(path))
save(E/'inputs-after.json',watch)
report={'status':'PASS'if all(r['status']=='PASS'and r['lifetime']['status']=='PASS'and r['wire_replay']for r in rows)else'FAILURES_PRESERVED','cases':len(rows),'passed':sum(r['status']=='PASS'for r in rows),'lifetime_passed':sum(r['lifetime']['status']=='PASS'for r in rows),'wire_replay_passed':sum(r['wire_replay']for r in rows),'complete_owner_rollback_passed':sum(r.get('complete_owner_exactly_unchanged',False)for r in rows),'all_input_bytes_and_nine_fields_unchanged':True,'image':watch[str(B)],'original_memory_class':pin(memory_text.encode()),'observations':rows}
save(E/'report.json',report);print(json.dumps({k:report[k]for k in('status','cases','passed','lifetime_passed','wire_replay_passed','complete_owner_rollback_passed')}),flush=True)
raise SystemExit(0 if report['status']=='PASS'else 2)
