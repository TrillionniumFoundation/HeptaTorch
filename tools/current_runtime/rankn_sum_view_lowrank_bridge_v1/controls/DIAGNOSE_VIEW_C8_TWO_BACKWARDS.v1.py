#!/usr/bin/env python3
"""Original VM: scoped C8 bridge on captured lawful case08 and its two backward/53 sequence."""
import ast,gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,time,traceback
from pathlib import Path
H=Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1")
PINS={
"source_gate":(Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/complete113-on-C8-v1/REPORT.json"),106667,"28fee20e2d0d3605d775c247badcf968ebb60b0344f786d2903ffc7e3ed26d0a"),
"reference":(Path("/home/qq/HeptaTorch-work/root-df393480-native-r68-v1/backward12-controls-v1/FIXED_REFERENCE12_REPORT.json"),228451,"74cfe0c86d55e562992d3c323a1ae7a2fc99f8ae7c9b3c048e0e7191ddecad46"),
"VM":(Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/controls/ORIGINAL_SOURCE_VM.py"),7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
"runtime":(Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/complete113-on-C8-v1/package/source82/tools/current_runtime/source/runtime.hepta"),16395548,"3c6fc5a6d3bdb4f2b84001abe7526a6e613fcca776e8fe55324f370ab4d1113b"),
"capture":(Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/legal-prefix-native-v1/REPORT.json"),85043,"3edd54b11f50684a53e21f15bf7b575fa0120080404bd961d370ec512b0b56b6"),
"owner":(Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/legal-prefix-native-v1/native-before-failed-step.owner.gz"),2786,"cfbf8ac7ec24031f4ff6c36fcdca502063a6113e484d96ca36922086a2b4f369"),
"native_after":(Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/legal-prefix-native-v1/native-after-failed-step.owner.gz"),2786,"cfbf8ac7ec24031f4ff6c36fcdca502063a6113e484d96ca36922086a2b4f369"),
"request":(Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/legal-prefix-native-v1/failed-step.request.body"),96,"533b405f969fb7c7009090723ff596ecff5e20a3b2bcd09fac631394402103d5"),
"response":(Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/legal-prefix-native-v1/failed-step.response.body"),32,"118321a822f550b7f9973a109a508e58d71feb5b4ce7306245305df01895490e"),
"rng03":(Path("/home/qq/HeptaTorch-work/polynomial-a79-backward-integration-r68-v1/result-v1/package/source82/tools/current_runtime/source/units/rng03.hepta"),23515,"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def nine(p):
 s=p.lstat();return{k:getattr(s,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')}
def main():
 out=H/'candidate-VM-case08-v1';out.mkdir(exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
 def expire(*a):raise TimeoutError('original120 alarm')
 signal.signal(signal.SIGALRM,expire);signal.alarm(120);started=time.monotonic();cpu=time.process_time()
 r=dict(schema='heptatorch.f32-sum-rankn.view-backward.C8-bridge-VM-case08.v1',status='FAIL',native_executed=False,Torch_executed=False,original_VM_executed=True,original_VM_unchanged=True,host_callee_cuts=False,damaged_Owner_executed=False,malformed_wire_executed=False,arbitrary_Owner_qualification=False,aggregate_cgroup_qualification=False,limits=dict(CPU=90,alarm=120,outer=150,AS=2147483648,maximum_steps=20000000),files=[]);watched={};loaded={};events=[];m=None
 def emit(name,b,compress=False):
  original=b
  if compress:b=gzip.compress(b,compresslevel=1,mtime=0);need(gzip.decompress(b)==original,'complete inverse gzip')
  p=out/name
  with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only file')
  need(p.read_bytes()==b,'whole evidence readback');q=dict(path=name,content=pin(b))
  if compress:q['decoded']=pin(original)
  r['files'].append(q)
 try:
  for k,(p,n,h)in PINS.items():
   ph=nine(p);b=p.read_bytes();need(not p.is_symlink()and ph==nine(p)and(len(b),pin(b)['sha256'])==(n,h),'fixed complete input '+k);loaded[k]=b;watched[k]=dict(path=str(p),physical=ph,content=pin(b))
  cap=json.loads(loaded['capture']);need(cap['status']=='PASS_CAPTURED_EXISTING_SUM_VIEW_BACKWARD_PREFIX'and len(cap['frames'])==126 and cap['native_finish_verified']is True and cap['native_error_owner_whole_equal']is True,'actual lawful complete native prefix and closed process')
  original=gzip.decompress(loaded['owner']);need(gzip.decompress(loaded['native_after'])==original,'actual native complete error rollback');need(struct.unpack_from('<Q',original)[0]==0,'valid pre-state status')
  request=loaded['request'];need(request[:8]==b'HTORCH03'and struct.unpack_from('<8Q',request,32)==(57,4311744516,0,1,0,0,0,0),'original legal sum-view backward request')
  s=importlib.util.spec_from_file_location('unchanged_VM',PINS['VM'][0]);V=importlib.util.module_from_spec(s);s.loader.exec_module(V)
  texts={m[1].decode():m[0].decode()for m in re.finditer(rb'^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n',loaded['runtime'],re.M)};need(len(texts)==4715,'whole fixed4715 C8 bridge runtime')
  exports=loaded['rng03'].splitlines()[1];providers={x[1].decode():x[0].decode()for x in re.finditer(rb'^fn (round_f16|round_bf16)\([^\n]*\) -> [\s\S]*?^end\n',loaded['rng03'],re.M)}
  need(set(providers)=={'round_f16','round_bf16'}and not(set(providers)&set(texts)),'exact original linked source provider set without overrides')
  for n,h in [('round_f16','bfbc7cdfe038b6c70e8fbdf93b7b121c072a571764069391b23964909eec7821'),('round_bf16','de58e57a97f386750e823a7f0e90064fb01536919acc10cc713b232a75648129')]:need(n.encode()in exports and hashlib.sha256(providers[n].encode()).hexdigest()==h and ' = call('not in providers[n],'complete actual exported no-callee provider '+n)
  texts.update(providers);r['whole_linked_support_providers']={n:pin(b.encode())for n,b in providers.items()};r['prior_core_only_missing_provider_failure_preserved']=True
  class Observed(V.VM):
   def run(self,name,values):
    selected=name.startswith(('sum32_rankn_','strided','cloneretain','r45_','normalization_cast_','retained','scanad3845_','f64partial_'))or name in {'terror','private_tensor','public_node','valid','rankn_previous_private_tensor','version_can_bump','scanad3845_binding'}
    if not selected:return super().run(name,values)
    row=dict(sequence=len(events),function=name,stack=list(self.stack),arguments=[dict(buffer_bytes=len(v))if isinstance(v,(bytes,bytearray,memoryview))else v for v in values],steps_before=self.steps)
    events.append(row)
    if name=='terror'and 'first_terror'not in r:r['first_terror']=dict(stack=list(self.stack)+[name],code=values[1],state_status_before=struct.unpack_from('<Q',values[0])[0])
    try:result=super().run(name,values);row['result']=result if not isinstance(result,(bytes,bytearray,memoryview))else dict(buffer_bytes=len(result));return result
    finally:row['steps_after']=self.steps
  owner=bytearray(original);response=bytearray(256);scratch=bytearray(5056);m=Observed(texts,maximum_steps=20000000)
  result=m.run('entry',[request,response,owner,scratch]);r['entry_result']=result;r['state_status']=struct.unpack_from('<Q',owner)[0];r['reply_status']=struct.unpack_from('<Q',response,24)[0];r['steps']=m.steps
  need(r['state_status']==r['reply_status']==0 and result==64 and bytes(response[:64])==struct.pack('<8s7Q',b'HTORSP03',3,1,0,57,0,1,0),'new first legal backward complete success')
  r['operations']=[];r['comparisons']=[];r['numerical_comparison_performed']=True;r['reference_scope']='original case08 base and retained-output gradient complete snapshots at both backward stages'
  reference=json.loads(loaded['reference']);need(reference['status']=='PASS_COMPLETE_FIXED_TORCH_BACKWARD12'and reference['completed_cases']==reference['passed_cases']==12 and reference['completed_stages']==48,'original complete reference12')
  want=reference['cases'][8];need(want['case']==8 and want['spec']['construction']=='view_of_leaf'and want['spec']['retain_output_gradient']is True and want['spec']['seed_words']==[None,3204448256],'exact existing lawful case08')
  gate=json.loads(loaded['source_gate']);need(gate['status']=='PASS_COMPLETE113_ORIGINAL64_SOURCE_ONLY'and gate['runtime']['sha256']==PINS['runtime'][2],'actual full113 source gate')
  def word(addr):return m.run('getw',[owner,addr])
  def snapshot(node):
   if node==0:return None
   whole_before=bytes(owner);p=m.run('dptr',[owner,node]);rank=word(p);count=word(p+8);dtype=word(p+576)
   need(dtype==0 and 0<=rank<=64 and count<=4096,'bounded real F32 gradient metadata')
   shape_at=m.run('rankn_shape_base',[owner,node]);strides_at=m.run('rankn_stride_base',[owner,node])
   shape=[word(shape_at+8*i)for i in range(rank)];strides=[word(strides_at+8*i)for i in range(rank)]
   offset_bytes=word(p+232);need(offset_bytes%4==0,'whole F32 element offset')
   storage=m.run('so_storage_live',[owner,word(p+216)]);need(storage!=0,'live storage identity')
   nbytes=m.run('so_uget',[owner,storage+24]);need(nbytes<=65536 and nbytes%4==0,'bounded whole storage bytes')
   base=word(p+16)-offset_bytes;at=m.run('object_address',[owner,base]);need(0<=at<=len(owner)-nbytes,'whole actual storage in Owner')
   storage_hex=bytes(owner[at:at+nbytes]).hex();logical=[]
   for i in range(count):
    addr=m.run('u1524_rankn_fill_address',[owner,node,i]);physical=m.run('object_address',[owner,addr]);need(0<=physical<=len(owner)-4,'complete logical word address');logical.append(bytes(owner[physical:physical+4]))
   actual=dict(count=count,dtype=dtype,is_leaf=word(p+40)==0,logical_hex=b''.join(logical).hex(),rank=rank,requires_grad=bool(word(p+32)),shape=shape,storage_hex=storage_hex,storage_nbytes=nbytes,storage_offset=offset_bytes//4,strides=strides,version=m.run('tversion',[owner,node]))
   need(bytes(owner)==whole_before,'all HIA metadata reads leave complete Owner identical')
   return actual
  def compare(stage):
   base_p=m.run('dptr',[owner,1]);out_p=m.run('dptr',[owner,4])
   actual={'base_gradient':snapshot(word(base_p+384)),'output_gradient':snapshot(word(out_p+384))}
   expected={k:want['stages'][stage][k]for k in actual}
   r['comparisons'].append(dict(stage=want['stages'][stage]['label'],actual=actual,expected=expected,complete_equal=enc(actual)==enc(expected)))
   need(enc(actual)==enc(expected),'complete base/output gradient bits and metadata equal fixed reference')
  def record(index,label,q,n):
   body=bytes(response[:n]);r['operations'].append(dict(index=index,label=label,request=pin(q),response=pin(body),return_bytes=n,status=word(0),steps=m.steps,Owner=pin(bytes(owner))))
   emit('operation-%02d.request.bin'%index,q);emit('operation-%02d.response.bin'%index,body);emit('operation-%02d.owner.gz'%index,bytes(owner),True);emit('operation-%02d.scratch.gz'%index,bytes(scratch),True)
  record(0,'backward_first',request,result);compare(2)
  def wire(op,target=0,seed=0,retain=0):return struct.pack('<8s11Q',b'HTORCH03',1,96,0,op,target,seed,retain,0,0,0,0)
  follow=[('public53_after_first',wire(53)),('backward_second',wire(57,4311744516,4311744515,0)),('public53_after_second',wire(53))]
  for index,(label,q)in enumerate(follow,1):
   response=bytearray(256);scratch=bytearray(5056);n=m.run('entry',[q,response,owner,scratch]);op=struct.unpack_from('<Q',q,32)[0]
   record(index,label,q,n);need(word(0)==0 and n==64 and bytes(response[:64])==struct.pack('<8s7Q',b'HTORSP03',3,1,0,op,0,1,0),'complete original public command success '+label)
   if label=='backward_second':compare(3)
  need('first_terror'not in r,'no hidden first native-language refusal');r['state_status']=word(0);r['reply_status']=struct.unpack_from('<Q',response,24)[0];r['steps']=m.steps;r['all_four_public_requests_success']=True
  # Whole read-only descriptor census from the actual lawful pre-state.
  reader=V.VM(texts,maximum_steps=20000000);reader.parsed=m.parsed;r['actual_original_nodes']=[]
  observed=bytearray(original);end=reader.run('getw',[observed,8]);need(1<=end<=256 and bytes(observed)==original,'bounded actual descriptor population')
  for node in range(1,end):
   virtual=reader.run('dptr',[observed,node]);at=reader.run('object_address',[observed,virtual]);need(0<=at<=len(original)-672 and bytes(observed)==original,'whole original descriptor read')
   w=struct.unpack_from('<84Q',original,at);r['actual_original_nodes'].append(dict(node=node,descriptor_offset=at,complete_descriptor_words=list(w),fields={str(i):w[i//8]for i in(0,8,32,40,48,56,72,80,88,192,200,208,216,224,232,280,288,312,320,328,336,384,392,400,576,600,640,648,656,664)}))
  for n,p in m.parsed.items():need(p==V.parse(texts[n]),'every original cached AST equals original parser')
  emit('complete-VM.after.owner.gz',bytes(owner),True);emit('complete-VM.response.bin',bytes(response));emit('complete-VM.scratch.gz',bytes(scratch),True)
  emit('COMPLETE_ORIGINAL_VM_TRACE.json.gz',enc(dict(events=events,calls=dict(m.calls),blocks=[[f,l,c]for(f,l),c in sorted(m.blocks.items())],returns=m.returns,stores=m.stores,parsed_functions=sorted(m.parsed))),True)
  for k,(p,n,h)in PINS.items():need(nine(p)==watched[k]['physical']and p.read_bytes()==loaded[k],'whole input bytes and entity unchanged')
  r['inputs_before_after_equal']=list(watched.values());need(time.process_time()-cpu<=90 and time.monotonic()-started<120,'original complete execution bounds');r['status']='PASS_ORIGINAL_VM_LAWFUL_TWO_BACKWARDS_53_FIXED_GRADIENT_SNAPSHOTS'
 except BaseException as e:
  r['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,'hia_stack',None))
  if m is not None and not(out/'COMPLETE_ORIGINAL_VM_TRACE.json.gz').exists():emit('COMPLETE_ORIGINAL_VM_TRACE.json.gz',enc(dict(events=events,calls=dict(m.calls),blocks=[[f,l,c]for(f,l),c in sorted(m.blocks.items())],returns=m.returns,stores=m.stores)),True)
 finally:
  signal.alarm(0);r.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started,observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)));emit('REPORT.json',enc(r));print(json.dumps({k:r.get(k)for k in('status','CPU_seconds','wall_seconds','failure','first_terror')},sort_keys=True),flush=True)
 return int(r['status']!='PASS_ORIGINAL_VM_LAWFUL_TWO_BACKWARDS_53_FIXED_GRADIENT_SNAPSHOTS')
if __name__=='__main__':raise SystemExit(main())
