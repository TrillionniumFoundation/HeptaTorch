#!/usr/bin/env python3
"""Real wire217 native execution with unchanged transport and complete Owner capture.

Finite independent integer expectations, not a Torch oracle or general DAG claim.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,itertools,json,math,resource,struct,sys,traceback
HERE=Path(__file__).resolve().parent
SOURCE='c068b18d6ac8c921d5b596874ce5d4e85b27cee13084cb6b2655931f76e6ba26'
ELF='97fa28c104a41353418fc58435fcba5f630fc156853e0863568caf54889c1349'
ELF_BYTES=7860224
SHAPE=[2,1,2,1,2];STRIDES=[4,4,2,2,1];PERMUTED=[1,8,2,4,4]

def need(ok,msg):
 if not ok:raise AssertionError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m

def framework():
 rows=json.loads((HERE/'support-lineage.json').read_bytes())['files']
 for r in rows:
  b=(HERE/r['path']).read_bytes();need(len(b)==r['bytes']and sha(b)==r['sha256'],'whole original support '+r['path'])
 native=module(HERE/'support/native.py','autograd217_original_native');arena=module(HERE/'support/arena.py','autograd217_original_arena')
 ns={'arena':arena,'need':need};exec(compile((HERE/'original-audit-memory.py').read_bytes(),str(HERE/'original-audit-memory.py'),'exec'),ns)
 wire,observer=native.framework();return native,arena,ns['audit_memory'],wire,observer

def raw_values(dtype,values):
 if dtype==5:return b''.join(struct.pack('<e',x)for x in values)
 words=[int.from_bytes(struct.pack('<f',x),'little')for x in values]
 return b''.join(struct.pack('<H',((x+0x7fff+((x>>16)&1))>>16)&65535)for x in words)

def constructor(dtype,values,shape=SHAPE,strides=STRIDES):
 return dict(dtype=dtype,shape=shape,strides=strides,offset=0,storage_elements=len(values),physical_hex=raw_values(dtype,values).hex())

def layout(memory,index):
 n=memory.node(index);token=n[24];public=memory.row(1,token)
 need(public[6]==index and n[30]==n[38]==1,'real live descriptor and Tensor wrapper')
 rank,count,dtype=n[0],n[1],n[72];need(5<=rank<=64 and dtype in (5,6),'strict typed rank-N test domain')
 need(n[12]==5931051888428469041 and n[15:20]==(index,n[40],rank,0,0),'complete geometry union')
 hold,extent=n[13:15];need(extent==64+16*rank,'geometry extent')
 hr=memory.row(6,hold);need(hr[3:]==(1,4,index,n[40],extent),'complete actual geometry hold')
 gs,raw=memory.storage(hr[2]);need(gs[3]==extent and gs[5:]==(1,1,0),'exact private geometry Storage')
 q=struct.unpack('<'+'Q'*(len(raw)//8),raw);need(q[:8]==(5931051888428470065,1,rank,index,n[40],count,extent,0),'whole geometry header')
 shape=list(q[8:8+rank]);strides=list(q[8+rank:]);need(math.prod(shape)==count,'full integer count')
 sr,data=memory.storage(n[27]);vr=memory.row(3,n[28]);need(n[29]%2==0 and public[2:5]==(n[27],n[28],n[29]),'actual public data identities')
 need(n[2]==((1<<63)|(sr[2]+n[29])) and n[8]==index,'actual data pointer and descriptor root')
 logical=bytearray()
 for coord in itertools.product(*(range(s)for s in shape)):
  at=n[29]+2*sum(a*b for a,b in zip(coord,strides));need(0<=at<=len(data)-2,'logical data address');logical.extend(data[at:at+2])
 return dict(token=token,node=index,incarnation=n[40],dtype=dtype,rank=rank,shape=shape,strides=strides,numel=count,offset=n[29]//2,width=2,
  logical_hex=logical.hex(),physical_hex=data.hex(),storage=n[27],version_handle=n[28],version=vr[2],storage_bytes=len(data),
  geometry_hold=hold,geometry_bytes=extent,descriptor=list(n),public_row=list(public))

class Check:
 def __init__(self,native,arena,audit,wire,observer,binary,out,dtype,order):
  self.native,self.arena,self.audit,self.wire,self.observer=native,arena,audit,wire,observer
  self.run=native.CapturedRun(wire,observer,binary,out);self.dtype=dtype;self.order=order;self.nodes={};self.handles={};self.expected={};self.grad_binding=None;self.snapshots=[]
 def call(self,label,cmds,expected=0,readonly=False):return self.run.call(cmds,label=label,error=expected,readonly=readonly)
 def add(self,name,handle,values,shape=SHAPE,strides=STRIDES,version=0,kind='noAD'):
  m=self.observer.Memory(self.run.owner('identify-'+name,True)['bytes']);self.nodes[name]=m.row(1,handle)[6];self.handles[name]=handle
  self.expected[name]=dict(values=list(values),shape=list(shape),strides=list(strides),version=version,kind=kind,public=True)
 def remove(self,name):
  del self.nodes[name];del self.handles[name];del self.expected[name]
 def observe(self,label):
  state=self.run.owner(label+'-whole-owner',True);m=self.observer.Memory(state['bytes'])
  active={i for i in range(1,m.q(8))if m.node(i)[38]==1};need(active==set(self.nodes.values()),(label,'complete live descriptor set',active,self.nodes))
  physical={name:layout(m,i)for name,i in self.nodes.items()};handles={name:v['token']for name,v in physical.items()}
  graphs={i:0 for i in active};views=dict(graphs);grads=dict(graphs)
  for name,v in physical.items():
   n=v['descriptor'];x=self.expected[name]
   need((v['dtype'],v['shape'],v['strides'],v['version'])==(self.dtype,x['shape'],x['strides'],x['version']),(label,name,'geometry/dtype/Version'))
   need(v['logical_hex']==raw_values(self.dtype,x['values']).hex(),(label,name,'independent exact typed values',v['logical_hex'],x['values']))
   need((n[25]!=0)==x['public'],(label,name,'public wrapper lifetime'))
   need(all(n[i]==0 for i in range(52,72)),(label,name,'all steady-state gradient/graph scratch clear'))
   if x['kind']=='base':
    need(n[3]==n[5]==n[51]==n[83]==0 and n[4]==1,'strict actual leaf')
    if self.grad_binding is None:need(n[45]==n[48]==n[49]==0,'gradient genuinely absent')
    else:
     g=physical[self.grad_binding];need(n[45]==1 and n[48]==g['node'] and n[49]==g['incarnation'],'full actual gradient UID binding');grads[g['node']]+=1
   elif x['kind']=='view':
    b=physical['base'];need(n[5]==44 and n[4]==n[9]==n[51]==n[83]==1 and n[6]==n[80]==b['node']and n[81]==b['incarnation'],'actual op44 and distinct ViewInfo base identities')
    need(v['storage']==b['storage']and v['version_handle']==b['version_handle']and n[82]<=v['version'],'shared Storage/Version and lazy attribute Version')
    graphs[b['node']]+=1;views[b['node']]+=1
   else:need(n[3]==n[4]==n[5]==n[51]==n[83]==0,'actual noAD gradient/seed Tensor')
  for name,v in physical.items():
   i=v['node'];n=v['descriptor'];need((n[11],n[75],n[50],n[26])==(graphs[i],views[i],grads[i],graphs[i]+views[i]+grads[i]),(label,name,'complete graph/ViewInfo/gradient reference sum'))
  a=self.audit(m,handles,physical)
  self.snapshots.append(dict(label=label,frame=self.run.session.frames,roles=physical,audit=a,owner_sha256=sha(state['bytes']),owner_length=state['length']))
  return physical
 def setup(self):
  initial=self.run.owner('initial-native-owner',True);need(initial['pointer']==initial['length']==0 and initial['bytes']==b'','fresh unmaterialized native Owner')
  b,s=self.call('create-base-and-seed',[self.run.create(constructor(self.dtype,[0]*8)),self.run.create(constructor(self.dtype,list(range(1,9))))])
  self.add('base',b['value'],[0]*8);self.add('seed',s['value'],range(1,9));self.observe('created')
  x,=self.call('enable-real-leaf202',[(202,1,1,b['value'],0,0,0,0)]);need(x['value']==b['value'],'same leaf enable handle');self.expected['base']['kind']='base';self.observe('leaf')
  for name,strides in [('view1',STRIDES),('view2',PERMUTED)]:
   g=self.native.geometry(constructor(self.dtype,[0]*8,strides=strides));r,=self.call('create-'+name,[(211,1,1,b['value'],self.wire.Payload(g),len(g),0,0)])
   self.add(name,r['value'],[0]*8,strides=strides,kind='view');self.observe('after-'+name)
  z,=self.call('initial-grad-none',[(217,1,2,b['value'],0,0,0,0)],readonly=True);need(z['value']==0 and not z['payload'],'initial None gradient')
 def backward(self,label,view,contribution,gradient):
  r,=self.call(label,[(217,1,1,self.handles[view],self.handles['seed'],0,0,0)]);need(r['value']==1 and not r['payload'],'actual backward acknowledgment')
  m=self.observer.Memory(self.run.owner(label+'-binding',True)['bytes']);bn=m.node(self.nodes['base']);gn=m.node(bn[48])
  if gradient not in self.nodes:
   self.nodes[gradient]=bn[48];self.handles[gradient]=gn[24];self.expected[gradient]=dict(values=list(contribution),shape=list(SHAPE),strides=list(STRIDES),version=1,kind='noAD',public=False)
  else:
   x=self.expected[gradient];x['values']=[a+b for a,b in zip(x['values'],contribution)];x['version']+=1
  self.grad_binding=gradient;self.observe(label)
 def get(self,name,label):
  r,=self.call(label,[(217,1,2,self.handles['base'],0,0,0,0)]);need(r['value']and not r['payload'],'real gradient public handle');self.handles[name]=r['value'];self.expected[name]['public']=True;self.observe(label);return r['value']
 def drop(self,name,opcode=147,remove=True):
  action=5 if opcode==147 else 4
  self.call('drop-'+name,[(opcode,1,action,self.handles[name],0,0,0,0)])
  if remove:self.remove(name)
  else:self.expected[name]['public']=False
 def execute(self):
  self.setup();one=list(range(1,9));mapping=[sum(i*s for i,s in zip(c,PERMUTED))for c in itertools.product(*(range(x)for x in SHAPE))]
  perm=[0]*8
  for value,at in zip(one,mapping):perm[at]+=value
  self.backward('first-backward','view1',one,'oldgrad');g1=self.get('oldgrad','get-first-gradient')
  self.backward('second-backward','view1',one,'oldgrad');self.backward('second-path-shared-leaf','view2',perm,'oldgrad')
  r,=self.call('read-original147-gradient',[(147,1,3,g1,0,0,0,0)],readonly=True);need(r['payload']==raw_values(self.dtype,self.expected['oldgrad']['values']),'exact original wire147 gradient read')
  self.call('native-late-multi-command-rollback',[(217,1,1,self.handles['view1'],self.handles['seed'],0,0,0),(217,1,2,self.handles['base'],0,0,0,1)],expected=7);self.observe('rollback-complete')
  bad,=self.call('create-bad-shape-seed',[self.run.create(constructor(self.dtype,[1,2,3,4],shape=[1,1,2,1,2]))]);self.add('badseed',bad['value'],[1,2,3,4],shape=[1,1,2,1,2]);self.observe('badseed-created')
  self.call('seed-shape-original-refusal',[(217,1,1,self.handles['view1'],self.handles['badseed'],0,0,0)],expected=2);self.observe('shape-rollback')
  self.call('clear-first-gradient',[(217,1,3,self.handles['base'],0,0,0,0)]);self.grad_binding=None;self.observe('cleared-public-gradient-survives')
  none,=self.call('none-after-clear',[(217,1,2,self.handles['base'],0,0,0,0)],readonly=True);need(none['value']==0,'None after clear')
  self.backward('recreate-new-gradient','view2',perm,'newgrad');g2=self.get('newgrad','get-new-gradient');need(g2!=g1 and self.nodes['newgrad']!=self.nodes['oldgrad'],'new binding has a distinct actual Tensor')
  again=self.get('newgrad','second-public-acquire');need(again==g2,'same handle for multiple live references')
  self.call('drop-one-public-gradient',[(147,1,5,g2,0,0,0,0)]);self.observe('one-public-gradient-left')
  self.drop('newgrad',remove=False);self.observe('private-gradient-retained')
  g3=self.get('newgrad','republish-private-gradient');need(g3!=g2,'old public identity rotates')
  self.call('old-public-handle-refused',[(147,1,3,g2,0,0,0,0)],expected=1);self.observe('old-handle-rollback')
  if self.order=='base-first':
   self.drop('base',211,remove=False);self.observe('private-base-two-views')
   self.backward('private-base-backward','view2',perm,'newgrad')
   self.drop('view1',211);self.observe('one-view-retains-base')
   self.drop('view2',211);self.remove('base');self.grad_binding=None;self.observe('views-gone-gradients-public')
  else:
   self.drop('view1',211);self.observe('one-view-left')
   self.drop('view2',211);self.observe('base-owns-gradient-after-views')
   self.drop('base',211);self.grad_binding=None;self.observe('base-gone-gradients-public')
  for name in ['oldgrad','newgrad','seed','badseed']:self.drop(name);self.observe('released-'+name)
  need(not self.nodes,'all roles released')
  self.run.finish()
  return dict(status='PASS',dtype=self.dtype,order=self.order,frames=len(self.run.frames),owners=len(self.run.owners),snapshots=self.snapshots,independent_permutation=mapping,independent_contribution=perm,child_exit=self.run.session.exit_code)

def main():
 p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated native qualification')
 need(isinstance(ELF,str) and len(ELF)==64 and all(c in '0123456789abcdef' for c in ELF) and ELF!='1b57d050cdac42c4269357bafed662062467c5c4c474b88e5dbfc7634c635824' and type(ELF_BYTES)is int and 0<ELF_BYTES<=8<<20,'new cold ELF identity must be frozen before execution')
 resource.setrlimit(resource.RLIMIT_AS,(1536<<20,1536<<20));resource.setrlimit(resource.RLIMIT_CPU,(900,900));resource.setrlimit(resource.RLIMIT_FSIZE,(64<<20,64<<20))
 report=json.loads((a.build/'build.json').read_bytes());binary=a.build/'heptatorch'
 need(report['status']=='PASS_NATIVE_BUILD_ONLY'and report['source_sha256']==SOURCE and report['functions']==2044 and not report['objects_reused']and report['all_inputs_unchanged'],'own complete cold identity')
 need(sha(binary.read_bytes())==report['native_sha256']==ELF and len(binary.read_bytes())==ELF_BYTES,'exact own newly built ELF')
 sources={str(f.relative_to(HERE)):f.read_bytes()for f in HERE.rglob('*')if f.is_file()and f.suffix in {'.py','.json'}and '__pycache__'not in f.parts}
 a.output.mkdir(parents=True,exist_ok=False);native,arena,audit,wire,observer=framework();cases=[]
 try:
  for dtype in (5,6):
   for order in ('base-first','view-first'):
    c=Check(native,arena,audit,wire,observer,binary,a.output/(str(dtype)+'-'+order),dtype,order)
    try:r=c.execute()
    except BaseException:
     c.run.save();(c.run.path/'failure.json').write_bytes(js({'traceback':traceback.format_exc(),'snapshots':c.snapshots,'native_source':SOURCE,'native_sha256':ELF}));c.run.failure();raise
    (c.run.path/'case-report.json').write_bytes(js(r));cases.append(r);print(json.dumps({k:r[k]for k in ('status','dtype','order','frames','owners','child_exit')}),flush=True)
  for n,b in sources.items():need((HERE/n).read_bytes()==b,'input source unchanged '+n)
  need(sha(binary.read_bytes())==ELF,'ELF unchanged after every actual child')
  final=dict(schema='heptatorch.typed-autograd217.local-native.v1',status='PASS_FINITE_NATIVE',source_sha256=SOURCE,native_sha256=ELF,cases=cases,total_frames=sum(x['frames']for x in cases),total_owners=sum(x['owners']for x in cases),Torch_executed=False,H_executed=False,general_DAG_qualified=False,source_inputs={n:{'bytes':len(b),'sha256':sha(b)}for n,b in sources.items()})
  need(len(cases)==4 and final['total_frames']==118 and final['total_owners']==384 and sum(len(c['snapshots'])for c in cases)==106,'all original4 frames/Owners/snapshots retained')
  (a.output/'report.json').write_bytes(js(final));print(json.dumps({'status':final['status'],'cases':len(cases),'frames':final['total_frames'],'owners':final['total_owners']}))
 except BaseException:
  (a.output/'failure.json').write_bytes(js({'completed_cases':len(cases),'traceback':traceback.format_exc(),'native_sha256':ELF}));raise

if __name__=='__main__':main()
