#!/usr/bin/env python3
"""New original-VM identity on one actual lawful Owner; no damaged inputs or host cuts."""
import gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,time,traceback
from pathlib import Path
H=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1');ROOT=H/'metadata-transpose-first-refusal-v1'
BASIS=ROOT/'VM-controls-v1/CHECK_METADATA_FIRST_REFUSAL.v1.py'
# Exact original basis pin, including all original VM/provider/input pins.
BASIS_PIN=(10080,'e31fceba35a03936c1de01d282ee968a3d4bd13826ca500d2025c5d4d64a8c1a')
NEW={
 'runtime':(ROOT/'actual-source-v4/result/package/source82/tools/current_runtime/source/runtime.hepta',16105630,'d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395'),
 'source_report':(ROOT/'actual-source-v4/result/REPORT.json',2495,'b37a2da013608e63c1c6db0ade34a8b4c8d80df1735cc446b4054872469d2584'),
 'source_terminal':(ROOT/'actual-source-v4/TERMINAL.json',734,'6386b6306e1fc90445abfe5b3f3468a2aa20e2d9c7d1c19fa166c84a3c9aa9af'),
 'legal_requests':(ROOT/'EXISTING_LEGAL_REQUESTS.v1.json',3904,'84647e4b297fe50abeb20a7be1a9f1479d1b9966e32553853e609a41dca938fb')}
READONLY=(('rankn_descriptor_valid',(8,),1),('publicmetadata3604_node',(8606711814,),8),('rankn_lookup',(8606711814,),8),('adam_rankn_lowp_strided_lookup_v1',(8606711814,),8),('half_dtype_audit',(),0))
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(q):return (json.dumps(q,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def main():
 out=ROOT/'candidate-legal-VM-v3';out.mkdir(exist_ok=False);resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('original120-second complete legal VM diagnostic')));signal.alarm(120)
 report=dict(schema='heptatorch.lowp-transposed-moment.scoped-legal-VM.v1',status='FAIL',observations=[],files=[],damaged_Owner=False,malformed_wire=False,native_or_Torch_executed=False,original_VM_used=True,host_callee_cuts=False,whole_Owner_qualification=False,aggregate_cgroup_qualification=False,limits=dict(CPU=90,wall=120,outer=150,AS=2147483648,steps_per_VM=20000000));loaded={};watched={};parsed={};current=None;V=None
 def emit(name,b,compress=False):
  original=b
  if compress:b=gzip.compress(b,compresslevel=1,mtime=0);need(gzip.decompress(b)==original,'whole gzip inverse')
  with (out/name).open('xb')as f:need(f.write(b)==len(b),'whole create-only write')
  need((out/name).read_bytes()==b,'whole evidence reread');row=dict(path=name,content=pin(b))
  if compress:row['decoded']=pin(original)
  report['files'].append(row)
 def save_vm(label,m,owner,response=None,scratch=None):
  emit(label+'.owner.after.gz',bytes(owner),True)
  if response is not None:emit(label+'.response.bin',bytes(response))
  if scratch is not None:emit(label+'.scratch.gz',bytes(scratch),True)
  emit(label+'.complete-trace.json.gz',enc(dict(calls=dict(m.calls),blocks=[[f,l,n]for(f,l),n in sorted(m.blocks.items())],returns=m.returns,stores=m.stores,first_terror=getattr(m,'first_terror',None),steps=m.steps,parsed_functions=sorted(m.parsed))),True)
 try:
  bb=BASIS.read_bytes();need((len(bb),pin(bb)['sha256'])==BASIS_PIN,'whole frozen original input reader');sp=importlib.util.spec_from_file_location('original_diagnostic_inputs',BASIS);C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)
  pins={**C.PINS,**NEW}
  for k,(p,n,h)in pins.items():
   ph=C.nine(p);b=p.read_bytes();need(ph==C.nine(p)and not p.is_symlink()and(len(b),pin(b)['sha256'])==(n,h),'whole fixed input '+k);loaded[k]=b;watched[k]=dict(path=str(p),physical=ph,content=pin(b))
  sr=json.loads(loaded['source_report']);st=json.loads(loaded['source_terminal']);need(sr['status']=='PASS_COMPLETE113_SCOPED_METADATA_SOURCE_ONLY'and st['status']=='PASS_SOURCE_ONLY'and sr['functions']==4633,'actual whole113 source gate for this candidate')
  raw=gzip.decompress(loaded['owner']);cap=json.loads(loaded['capture']);need(cap['status']=='PASS_CAPTURED_EXISTING_TRANSPOSED_MOMENT_METADATA_PREFIX'and cap['native_finish_verified']and len(cap['frames'])==118 and struct.unpack_from('<Q',raw)[0]==0,'same full actual lawful pre-state');need(gzip.decompress(loaded['native_after'])==raw,'preserve actual old native rollback observation')
  spec=importlib.util.spec_from_file_location('unchanged_original_VM',C.PINS['VM'][0]);V=importlib.util.module_from_spec(spec);spec.loader.exec_module(V)
  texts={m[1].decode():m[0].decode()for m in re.finditer(rb'^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n',loaded['runtime'],re.M)};need(len(texts)==4633,'whole candidate runtime')
  providers={m[1].decode():m[0].decode()for m in re.finditer(rb'^fn (round_f16|round_bf16)\([^\n]*\) -> [\s\S]*?^end\n',loaded['rng03'],re.M)};need(set(providers)=={'round_f16','round_bf16'}and not(set(providers)&set(texts)),'whole unchanged linked HIA rounding providers');texts.update(providers)
  class Observed(V.VM):
   def run(self,name,values):
    if name=='terror'and not hasattr(self,'first_terror'):self.first_terror=dict(stack=list(self.stack)+[name],code=values[1],status_before=struct.unpack_from('<Q',values[0])[0])
    return super().run(name,values)
  for i,(name,args,expected)in enumerate(READONLY):
   owner=bytearray(raw);m=Observed(texts,maximum_steps=20000000);m.parsed=parsed;current=(f'predicate-{i:02d}',m,owner,None,None);cw,cc=time.monotonic(),time.process_time();result=m.run(name,[owner,*args]);parsed=m.parsed
   item=dict(kind='original_readonly_HIA_predicate',function=name,arguments=list(args),result=result,expected=expected,steps=m.steps,Owner_whole_unchanged=bytes(owner)==raw,status=struct.unpack_from('<Q',owner)[0],CPU_seconds=time.process_time()-cc,wall_seconds=time.monotonic()-cw,first_terror=getattr(m,'first_terror',None));report['observations'].append(item);save_vm(*current);current=None
   need(type(result)is type(expected)and result==expected and item['Owner_whole_unchanged']and item['status']==0 and item['first_terror']is None,'new complete read-only scoped predicate')
  qdoc=json.loads(loaded['legal_requests']);need(qdoc['all_request_bytes_unmodified']and len(qdoc['requests'])==4,'only exact existing ordinary API requests')
  requests=[dict(name='original_typed_metadata',complete_request_hex=loaded['request'].hex(),request_pin={k:pin(loaded['request'])[k]for k in ('bytes','sha256')})]+qdoc['requests']
  for i,row in enumerate(requests):
   request=bytes.fromhex(row['complete_request_hex']);need({k:pin(request)[k]for k in row['request_pin']}==row['request_pin']and len(request)==96,'complete unmodified legal request')
   if 'source_file'in row:
    p=Path(row['source_file']);ph=C.nine(p);body=p.read_bytes();need({k:pin(body)[k]for k in row['source_whole_pin']}==row['source_whole_pin']and ph==C.nine(p),'whole original request stream');offset=0;frames=[]
    while offset<len(body):
     tag,size=struct.unpack_from('<8sQ',body,offset);need(tag==b'HTOWNR01'and offset+16+size<=len(body),'whole original frame extent');frames.append(body[offset+16:offset+16+size]);offset+=16+size
    need(offset==len(body)and frames[row['source_frame']-1]==request,'source frame exact body with EOF');watched['request_stream_'+row['name']]=dict(path=str(p),physical=ph,content=pin(body))
   owner=bytearray(raw);response=bytearray(4096);scratch=bytearray(5056);m=Observed(texts,maximum_steps=20000000);m.parsed=parsed;label=f'entry-{i:02d}-'+row['name'];current=(label,m,owner,response,scratch);cw,cc=time.monotonic(),time.process_time();result=m.run('entry',[request,response,owner,scratch]);parsed=m.parsed
   magic,version,count,status=struct.unpack_from('<8s3Q',response);op,error,value,size=struct.unpack_from('<4Q',response,32);payload=bytes(response[64:64+size]);item=dict(kind='original_entry_existing_legal_request',name=row['name'],request=pin(request),entry_result=result,response_header=[magic.decode(),version,count,status],response_record=[op,error,value,size],payload_hex=payload.hex(),steps=m.steps,Owner_whole_unchanged=bytes(owner)==raw,state_status=struct.unpack_from('<Q',owner)[0],first_terror=getattr(m,'first_terror',None),CPU_seconds=time.process_time()-cc,wall_seconds=time.monotonic()-cw);report['observations'].append(item);save_vm(*current);current=None
   need(magic==b'HTORSP03'and version==3 and count==1 and status==error==item['state_status']==0 and op==struct.unpack_from('<Q',request,32)[0]and size<=len(response)-64 and result==64+size and item['first_terror']is None,'complete successful original entry protocol')
   if row['name']=='original_typed_metadata':need(value==5 and payload==struct.pack('<5Q',5,2,8,1,0),'exact physical dtype width incarnation leaf and view')
   elif row['name']=='graph_probe':need(value in (0,1)and not payload,'unchanged actual graph ownership probe contract')
   elif row['name']=='rankn_metadata':
    want=(1,5,5,6,0,6,4328521737,4345298948,0,0,0,0,8690597893,144,1,1,1,2,3,6,6,6,1,2);need(value==8606711814 and payload==struct.pack('<24Q',*want),'complete exact legal transpose metadata')
   elif row['name']=='rankn_values':need(value==8606711814 and payload==bytes(12),'six whole lowprecision zero moment elements with width2')
   elif row['name']=='public_release':
    need(value==1 and not payload,'actual ordinary release acknowledgment');audit=Observed(texts,maximum_steps=20000000);audit.parsed=parsed;released_before=bytes(owner);current=('post-release-audit',audit,owner,None,None);valid=audit.run('half_dtype_audit',[owner]);parsed=audit.parsed;save_vm(*current);current=None;report['observations'].append(dict(kind='post_legal_release_full_audit',result=valid,Owner_whole_unchanged=bytes(owner)==released_before,steps=audit.steps));need(valid==0 and bytes(owner)==released_before,'complete lawful post-release audit')
   if row['name']!='public_release':need(item['Owner_whole_unchanged'],'all public read-only requests retain complete original Owner')
   need(time.process_time()-cpu<=90 and time.monotonic()-start<120,'original aggregate legal diagnostic budget')
  for n,p in parsed.items():need(p==V.parse(texts[n]),'all parsed cache entries equal original full parser')
  for k,(p,n,h)in pins.items():need(p.read_bytes()==loaded[k]and C.nine(p)==watched[k]['physical'],'whole fixed input unchanged')
  for k,v in watched.items():
   if k.startswith('request_stream_'):p=Path(v['path']);need(C.nine(p)==v['physical']and pin(p.read_bytes())==v['content'],'full original request source unchanged')
  need(BASIS.read_bytes()==bb,'unchanged original input reader');report['inputs_before_after_equal']=list(watched.values());report['status']='PASS_COMPLETE_SCOPED_LEGAL_METADATA_VALUE_AUDIT_RELEASE_VM'
 except BaseException as e:
  report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,'hia_stack',None))
  if current is not None:
   label=current[0]
   if not(out/(label+'.complete-trace.json.gz')).exists():save_vm(*current)
 finally:
  signal.alarm(0);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)));emit('REPORT.json',enc(report));print(json.dumps({k:report.get(k)for k in ('status','CPU_seconds','wall_seconds','failure')}),flush=True)
 return int(report['status']!='PASS_COMPLETE_SCOPED_LEGAL_METADATA_VALUE_AUDIT_RELEASE_VM')
if __name__=='__main__':raise SystemExit(main())
