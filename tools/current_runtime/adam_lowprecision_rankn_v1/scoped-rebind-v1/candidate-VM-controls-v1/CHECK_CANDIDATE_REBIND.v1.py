#!/usr/bin/env python3
"""Original VM on one unmodified lawful native Owner and its original request."""
import ast,base64,gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,time,traceback
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175');H=B/'owner/adam-lowprecision-rankn-v1'
PINS={
'VM':(B/'ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py',7092,'35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c'),
'runtime':(H/'metadata-rebind-second-refusal-v1/actual-source-v1/result/package/source82/tools/current_runtime/source/runtime.hepta',16107085,'e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719'),
'capture':(Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/legal-prefix-native-v1/REPORT.json'),153045,'37791c8bbd1f96c8313d15862972625e171ba5b674227ba1aca34d26fbdd1ad3'),
'owner':(Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/legal-prefix-native-v1/native-before-failed-step.owner.gz'),3428,'094f345349cee75d131c37e4241a54be67426e2389cefa62a2e3d0d23ec7a234'),
'native_after':(Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/legal-prefix-native-v1/native-after-failed-step.owner.gz'),3428,'094f345349cee75d131c37e4241a54be67426e2389cefa62a2e3d0d23ec7a234'),
'request':(Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/legal-prefix-native-v1/failed-step.request.body'),128,'27908b8ccccb1d55d7d0e3a6391f47436c454fdc272cd0560918a74d28443361'),
'response':(Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/legal-prefix-native-v1/failed-step.response.body'),32,'118321a822f550b7f9973a109a508e58d71feb5b4ce7306245305df01895490e'),
'sequence':(Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/candidate-VM-controls-v1/EXACT_RECORDED_REQUESTS.json'),2915,'d4df57d58ddd1ef6ec917ce2c295a415036b3fae90b8a11d7eaeda89b29a2c22'),
'rng03':(H/'actual-source-planner-v1/result/package/source82/tools/current_runtime/source/units/rng03.hepta',23515,'7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865')}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def nine(p):
 s=p.lstat();return{k:getattr(s,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')}
def main():
 out=H/'metadata-rebind-second-refusal-v1/candidate-VM-v1';out.mkdir(exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
 def expire(*a):raise TimeoutError('original120 alarm')
 signal.signal(signal.SIGALRM,expire);signal.alarm(120);started=time.monotonic();cpu=time.process_time()
 r=dict(schema='heptatorch.adam-lowp-rankn.transposed-moment-metadata.original-VM.v1',status='FAIL',native_executed=False,Torch_executed=False,original_VM_executed=True,original_VM_unchanged=True,host_callee_cuts=False,damaged_Owner_executed=False,malformed_wire_executed=False,arbitrary_Owner_qualification=False,aggregate_cgroup_qualification=False,limits=dict(CPU=90,alarm=120,outer=150,AS=2147483648,maximum_steps=20000000),files=[]);watched={};loaded={};events=[];m=None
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
  cap=json.loads(loaded['capture']);need(cap['status']=='PASS_CAPTURED_EXISTING_TRANSPOSED_MOMENT_REBIND_PREFIX'and len(cap['frames'])==250 and cap['native_finish_verified']is True and cap['native_error_owner_whole_equal']is True,'actual lawful complete native prefix and closed process')
  original=gzip.decompress(loaded['owner']);need(gzip.decompress(loaded['native_after'])==original,'actual native complete error rollback');need(struct.unpack_from('<Q',original)[0]==0,'valid pre-state status')
  request=loaded['request'];need(request[:8]==b'HTOPT067'and struct.unpack_from('<8Q',request,32)==(77,13019119617,0,0,5,96,0,0),'original legal mode5 state-bind request')
  s=importlib.util.spec_from_file_location('unchanged_VM',PINS['VM'][0]);V=importlib.util.module_from_spec(s);s.loader.exec_module(V)
  texts={m[1].decode():m[0].decode()for m in re.finditer(rb'^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n',loaded['runtime'],re.M)};need(len(texts)==4634,'whole fixed4634 runtime')
  exports=loaded['rng03'].splitlines()[1];providers={x[1].decode():x[0].decode()for x in re.finditer(rb'^fn (round_f16|round_bf16)\([^\n]*\) -> [\s\S]*?^end\n',loaded['rng03'],re.M)}
  need(set(providers)=={'round_f16','round_bf16'}and not(set(providers)&set(texts)),'exact original linked source provider set without overrides')
  for n,h in [('round_f16','bfbc7cdfe038b6c70e8fbdf93b7b121c072a571764069391b23964909eec7821'),('round_bf16','de58e57a97f386750e823a7f0e90064fb01536919acc10cc713b232a75648129')]:need(n.encode()in exports and hashlib.sha256(providers[n].encode()).hexdigest()==h and ' = call('not in providers[n],'complete actual exported no-callee provider '+n)
  texts.update(providers);r['whole_linked_support_providers']={n:pin(b.encode())for n,b in providers.items()};r['prior_core_only_missing_provider_failure_preserved']=True
  class Observed(V.VM):
   def run(self,name,values):
    selected=name.startswith(('to_view_','rankn_adview_common_private_base','adam_rankn_lowp_','adam_public_','publicinspect_','publicmetadata','native_half_','rankn_','half_'))or name in {'terror','private_tensor','public_node','valid','rankn_previous_private_tensor','version_can_bump','scanad3845_binding'}
    if not selected:return super().run(name,values)
    row=dict(sequence=len(events),function=name,stack=list(self.stack),arguments=[dict(buffer_bytes=len(v))if isinstance(v,(bytes,bytearray,memoryview))else v for v in values],steps_before=self.steps)
    events.append(row)
    if name=='terror'and 'first_terror'not in r:r['first_terror']=dict(stack=list(self.stack)+[name],code=values[1],state_status_before=struct.unpack_from('<Q',values[0])[0])
    try:result=super().run(name,values);row['result']=result if not isinstance(result,(bytes,bytearray,memoryview))else dict(buffer_bytes=len(result));return result
    finally:row['steps_after']=self.steps
  sequence=json.loads(loaded['sequence']);need(len(sequence['operations'])==4 and sequence['request_bodies_modified']is False,'four exact existing legal requests')
  owner=bytearray(original);r['operations']=[];cache={};total_steps=0
  for index,op in enumerate(sequence['operations']):
   current=base64.b64decode(op['request_base64'],validate=True);need({k:pin(current)[k]for k in op['request']}==op['request'],'whole recorded request')
   if index==0:need(current==request,'same original legal mode5 request')
   before=bytes(owner);response=bytearray(256);scratch=bytearray(5056);m=Observed(texts,maximum_steps=20000000);m.parsed=cache;event_start=len(events)
   result=m.run('entry',[current,response,owner,scratch]);cache=m.parsed;total_steps+=m.steps
   state_status=struct.unpack_from('<Q',owner)[0];reply_status=struct.unpack_from('<Q',response,24)[0]
   row=dict(role=op['role'],original_native_frame=op['original_native_frame'],request=pin(current),entry_result=result,state_status=state_status,reply_status=reply_status,steps=m.steps,before=pin(before),after=pin(bytes(owner)))
   r['operations'].append(row)
   emit('operation-%02d.before.owner.gz'%index,before,True);emit('operation-%02d.after.owner.gz'%index,bytes(owner),True);emit('operation-%02d.response.bin'%index,bytes(response));emit('operation-%02d.scratch.gz'%index,bytes(scratch),True)
   emit('operation-%02d.COMPLETE_VM_TRACE.json.gz'%index,enc(dict(events=events[event_start:],calls=dict(m.calls),blocks=[[f,l,c]for(f,l),c in sorted(m.blocks.items())],returns=m.returns,stores=m.stores,parsed_functions=sorted(m.parsed))),True)
   need(result==64 and state_status==reply_status==0 and 'first_terror'not in r,'complete legal operation succeeds '+op['role'])
   if op['expected_response']is not None:
    expected=base64.b64decode(op['expected_response']['base64'],validate=True);need({k:pin(expected)[k]for k in op['expected_response']['content']}==op['expected_response']['content'],'complete recorded normal response pin');need(bytes(response[:result])==expected,'exact existing normal response '+op['role'])
   else:need(struct.unpack_from('<Q',response,32)[0]==77 and struct.unpack_from('<Q',response,48)[0]==1,'mode5 original successful reply payload')
  r['entry_result']=result;r['state_status']=state_status;r['reply_status']=reply_status;r['steps']=total_steps;r['numerical_comparison_performed']=False;r['all_request_bodies_from_actual_normal_API']=True;r['original_refusal_preserved']=True;r['native_wrapper_journal_restores_original_Owner']=True;r['journal_wrapper_not_executed_by_source_VM']=True
  # Read original complete descriptor rows without changing the captured lawful Owner.
  reader=V.VM(texts,maximum_steps=20000000);reader.parsed=m.parsed;r['actual_original_nodes']=[]
  handles=struct.unpack_from('<4Q',request,96);need(handles==(12901679108,8606711814,8606711815,8606711816),'exact original published state handles')
  for role,handle in zip(('step','first_moment','second_moment','maximum_moment'),handles):
   observed=bytearray(original);node=reader.run('rankn_previous_public_node',[observed,handle]);need(node>0 and bytes(observed)==original,'actual public state resolver is complete and read only')
   virtual=reader.run('dptr',[observed,node]);at=reader.run('object_address',[observed,virtual]);need(0<=at<=len(original)-672 and bytes(observed)==original,'whole original descriptor read')
   w=struct.unpack_from('<84Q',original,at);r['actual_original_nodes'].append(dict(role=role,handle=handle,node=node,descriptor_offset=at,complete_descriptor_words=list(w),fields={str(i):w[i//8]for i in(0,8,32,40,48,56,72,80,88,192,200,208,216,224,232,280,288,312,320,328,336,384,392,400,576,600,640,648,656,664)}))
  for n,p in m.parsed.items():need(p==V.parse(texts[n]),'every original cached AST equals original parser')
  emit('complete-VM.after.owner.gz',bytes(owner),True);emit('complete-VM.response.bin',bytes(response));emit('complete-VM.scratch.gz',bytes(scratch),True)
  emit('COMPLETE_ORIGINAL_VM_TRACE.json.gz',enc(dict(events=events,calls=dict(m.calls),blocks=[[f,l,c]for(f,l),c in sorted(m.blocks.items())],returns=m.returns,stores=m.stores,parsed_functions=sorted(m.parsed))),True)
  for k,(p,n,h)in PINS.items():need(nine(p)==watched[k]['physical']and p.read_bytes()==loaded[k],'whole input bytes and entity unchanged')
  r['inputs_before_after_equal']=list(watched.values());need(time.process_time()-cpu<=90 and time.monotonic()-started<120,'original complete execution bounds');r['status']='PASS_CANDIDATE_ORIGINAL_VM_LEGAL_BIND_AUDIT_CLOSE_AUDIT'
 except BaseException as e:
  r['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,'hia_stack',None))
  if m is not None and not(out/'COMPLETE_ORIGINAL_VM_TRACE.json.gz').exists():emit('COMPLETE_ORIGINAL_VM_TRACE.json.gz',enc(dict(events=events,calls=dict(m.calls),blocks=[[f,l,c]for(f,l),c in sorted(m.blocks.items())],returns=m.returns,stores=m.stores)),True)
 finally:
  signal.alarm(0);r.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started,observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)));emit('REPORT.json',enc(r));print(json.dumps({k:r.get(k)for k in('status','CPU_seconds','wall_seconds','failure','first_terror')},sort_keys=True),flush=True)
 return int(r['status']!='PASS_CANDIDATE_ORIGINAL_VM_LEGAL_BIND_AUDIT_CLOSE_AUDIT')
if __name__=='__main__':raise SystemExit(main())
