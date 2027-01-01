#!/usr/bin/env python3
"""Independent fixed42 reference, full source inverse and pure protocol refusal checks."""
import ast,copy,hashlib,importlib.util,json,os,resource,signal,struct,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parent
FIXED={'CHECK_NATIVE_MATERIALIZED42.v1.py':(49303,'e319e93f82f60e64fbb0ddc9b19414dc384080a6d165c60f6d02ba9af6c46b91'),'RUN_NATIVE_MATERIALIZED42_ONCE.v1.py':(15387,'32ecddd88a571e474d316039637d4d57994f6d6ba9cd2d5d2e7e494ed63d7196'),'PREDECLARED42.json':(200573,'66663599b9795d41cb4c27b6cda347ee88efb1d292e6e8080347b95b37088fa9'),'COMPLETE_CONTROL_SOURCE_RELATION.json':(345178,'f4fbca26b0f4166cf170eeb265f56f2052999eb2766cb618e15f926061e1d18e')}
A=0
def need(v,m):
 global A;A+=1
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def strict(a,b):
 if type(a)is not type(b):return False
 if type(a)is dict:return a.keys()==b.keys()and all(strict(a[k],b[k])for k in a)
 if type(a)is list:return len(a)==len(b)and all(strict(x,y)for x,y in zip(a,b))
 return a==b
def deny(e,a):
 if e in('subprocess.Popen','os.fork','os.forkpty','os.posix_spawn','os.exec','os.system','socket.connect','socket.__new__'):raise RuntimeError('pure control forbids process/network '+e)
def mod(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def patch(obj,path,value):
 parent=obj
 for key in path[:-1]:parent=parent[key]
 old=copy.deepcopy(parent[path[-1]]);parent[path[-1]]=copy.deepcopy(value)
 return dict(path=path,before=old,after=value)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60);sys.addaudithook(deny)
 start,cpu=time.monotonic(),time.process_time();out=R/'controls-actual-v1';out.mkdir(exist_ok=False)
 report=dict(status='FAIL',native_executed=False,VM_executed=False,Torch_executed=False,synthetic_protocol_fixtures_only=True,reference_mutations=[],snapshot_mutations=[],frame_mutations=[],outer_mutations=[],input_bindings=[])
 raws={}
 for name,want in FIXED.items():
  b=(R/'prepared-v1'/name).read_bytes();need((len(b),pin(b)['sha256'])==want,'whole fixed prepared control '+name);raws[name]=b
 for name,sha in [('MATERIALIZED42_REPORT.json','d5af9007359051d855e4299020e1d14bb36820387bde1e395c13097ce8f03503'),('ORIGINAL_CASES20.json','6df8c0547cedd5eaa084c1fc18fc61c8a8d2fe7ddbc4d107a43c6b811230707d')]:
  b=(R/'inputs'/name).read_bytes();need(pin(b)['sha256']==sha,'whole fixed original input');raws[name]=b
 W=mod(R/'prepared-v1/CHECK_NATIVE_MATERIALIZED42.v1.py','independent_native42_module')
 plan=json.loads(raws['PREDECLARED42.json']);ref=json.loads(raws['MATERIALIZED42_REPORT.json']);old=json.loads(raws['ORIGINAL_CASES20.json'])
 need(W.check_reference(plan,ref)is True,'all42 full positive reference')
 need(strict(plan['configs']['decay-maximize-first'],old['configs']['decay-maximize-first']),'exact old six-u64 words')
 pairs=[]
 for index,(spec,row)in enumerate(zip(plan['cases'],ref['cases'])):
  need(spec['case']==index and spec['name']==row['name']and spec['original_case']==row['original_case'],'fixed ordered reference role')
  for role in('parameter','gradient'):
   need(strict(spec[role],row['case'][role]),'entire source fixture body preserved')
  want=W.expected_from_materialized(spec,row);stages=row['stages'];before=dict(stages['parameter_before']);before['requires_grad']=True
  need(strict(want['initial']['parameter'],before)and strict(want['initial']['gradient'],stages['gradient_before']),'only explicit Parameter wrapper flag differs in initial mapping')
  obs=want['observations'][0];need(obs['label']=='decay-maximize-first'and obs['before']['momentum']is None,'fresh first step no prior momentum')
  for role,stage in [('parameter','optimizer_parameter'),('gradient','gradient_after'),('momentum','optimizer_momentum')]:
   need(strict(obs[role],stages[stage]),'every complete actual reference field unmodified')
   W.compare_full(copy.deepcopy(obs[role]),obs[role],'whole-reference-positive')
  pairs.append(dict(case=index,name=row['name'],expected=want))
 (out/'COMPLETE_EXPECTED_REFERENCE_MAPPING.json').write_bytes(enc(pairs))
 relation=json.loads(raws['COMPLETE_CONTROL_SOURCE_RELATION.json'])
 for file in relation['complete_forward_and_reverse']:
  before=file['complete_before_source'];after=file['complete_after_source'];need(pin(before.encode())==file['before']and pin(after.encode())==file['after'],'whole source pair identity')
  value=before
  for edit in file['edits']:
   need(value.count(edit['before'])==1,'unique complete forward edit');value=value.replace(edit['before'],edit['after'])
  need(value==after,'whole forward reconstruction')
  for edit in reversed(file['edits']):
   need(value.count(edit['after'])==1,'unique complete inverse edit');value=value.replace(edit['after'],edit['before'])
  need(value==before,'whole inverse reconstruction')
  need((R/'prepared-v1'/file['name']).read_text()==after,'actual installed derived body')
 def refusal(bucket,name,fn,context):
  try:fn()
  except (AssertionError,KeyError,IndexError,ValueError,TypeError,struct.error)as e:bucket.append(dict(name=name,refused=True,error=dict(type=type(e).__name__,message=str(e)),context=context))
  else:raise AssertionError('unsafe accepted mutation '+name)
 changes=[
 ('status',['status'],'FAIL'),('Torch-not-executed',['Torch_executed'],False),('native-origin',['native_HIA_executed'],True),('VM-origin',['HIA_VM_executed'],True),
 ('wrong-torch',['reference','torch'],'2.14.0+cpu'),('wrong-capability',['reference','capability'],'DEFAULT'),
 ('case-failure',['cases',0,'status'],'FAIL'),('wrong-original-order',['cases',0,'original_case'],19),
 ('missing-gradient-stage',['cases',0,'stages','gradient_before'],{}),
 ('bit-bool-type',['cases',0,'stages','negative','logical_bits',0],True),
 ('rank-float-type',['cases',0,'stages','negative','rank'],2.0),
 ('offset-bool-type',['cases',0,'stages','negative','storage_offset'],False),
 ('negative-stride',['cases',0,'stages','negative','strides',0],-1),
 ('bad-storage-extent',['cases',0,'stages','negative','storage_nbytes'],1),
 ('input-word',['cases',0,'stages','gradient_before','storage_words',0],0),
 ('changed-gradient',['cases',0,'stages','gradient_after','version'],1),
 ('changed-clone-momentum',['cases',0,'stages','cloned','logical_bits',0],0),
 ('already-grad-parameter',['cases',0,'stages','parameter_before','requires_grad'],True),
 ('nonleaf-wrapper',['cases',0,'stages','parameter_before','is_leaf'],False),
 ('wrong-gradient-requires',['cases',0,'stages','gradient_before','requires_grad'],True),
 ('missing-case',['cases'],ref['cases'][:-1]),
 ('duplicate-name',['cases',1,'name'],ref['cases'][0]['name'])]
 for name,path,value in changes:
  bad=copy.deepcopy(ref);delta=patch(bad,path,value)
  refusal(report['reference_mutations'],name,lambda:W.check_reference(plan,bad),dict(kind='reference',patch=delta,complete_derived_body=pin(enc(bad))))
 for name,path,value in [('case-bool',['cases',0,'case'],False),('reordered',['cases'],list(reversed(plan['cases']))),('changed-source-hash',['source_reference','sha256'],'0'*64),('config-word',['configs','decay-maximize-first',0],0),('missing-config',['configs'],{})]:
  bad=copy.deepcopy(plan);delta=patch(bad,path,value)
  refusal(report['reference_mutations'],name,lambda:W.check_reference(bad,ref),dict(kind='plan',patch=delta,complete_derived_body=pin(enc(bad))))
 for role in('parameter','gradient','momentum'):
  want=pairs[0]['expected']['observations'][0][role]
  for field in tuple(W.FIELDS)+('storage_words',):
   bad=copy.deepcopy(want);x=bad[field]
   if type(x)is bool:value=not x
   elif type(x)is list:value=copy.deepcopy(x);value[0]=value[0]^1 if type(value[0])is int else None
   else:value=x+1
   delta=patch(bad,[field],value)
   refusal(report['snapshot_mutations'],role+'/'+field,lambda:W.compare_full(bad,want,'mutant'),dict(role=role,patch=delta,complete_mutated_snapshot=bad,complete_original_snapshot=want))
 image=pin(b'synthetic-protocol-image-not-executed');image={k:image[k]for k in('bytes','sha256')}
 cfg=plan['configs']['decay-maximize-first']
 def q(op,a=0,b=0,c=0,d=0,payload=b''):
  return struct.pack('<8s3Q',b'HTOPT066'if op==61130 else b'HTORCH03',1,96+len(payload),0)+struct.pack('<8Q',op,a,b,c,d,0,0,0)+payload
 def r(op,value=1,payload=b''):
  return struct.pack('<8s3Q',b'HTORSP03',3,1,0)+struct.pack('<4Q',op,0,value,len(payload))+payload
 qs=[q(53),q(53),q(61130,5,11,0,96,struct.pack('<6Q',*cfg)),q(53)]
 rs=[r(53),r(53),r(61130,13,struct.pack('<2Q',5,0)),r(53)]
 observations=[dict(label='decay-maximize-first',frame_before_step=2,frame_after_step=3,identity_before={'parameter':{'public_handle':11}},momentum_handle_before=0,momentum_handle_after=13,config_words=cfg)]
 def fixture(name,requests,responses,obs,changes=None,stderr=b''):
  dest=out/'synthetic-frames'/name;dest.mkdir(parents=True,exist_ok=False)
  qw=[struct.pack('<8sQ',b'HTOWNR01',len(b))+b for b in requests];rw=[struct.pack('<8sQ',b'HTOWNS01',len(b))+b for b in responses]
  events=[]
  for i,(a,b,body)in enumerate(zip(qw,rw,responses)):
   events.append(dict(frame=i+1,request={k:pin(a)[k]for k in('bytes','sha256')},response={k:pin(b)[k]for k in('bytes','sha256')},status=struct.unpack_from('<Q',body,24)[0]))
  bodies={'requests.frames.bin':b''.join(qw),'responses.frames.bin':b''.join(rw),'frames.jsonl':b''.join((json.dumps(e,sort_keys=True)+'\n').encode()for e in events),'stderr.bin':stderr,'stdout-after-responses.bin':b''}
  transport=dict(process_stopped=True,clean_eof=True,exit_code=0,cleanup_errors=[],attempted_frames=len(qw),completed_frames=len(qw),stderr={'bytes':len(stderr)},stdout_after_responses={'bytes':0},binary_before=image,binary_after=image,automatic_request_retry=False)
  transport.update({n:{k:pin(bodies[n])[k]for k in('bytes','sha256')}for n in('requests.frames.bin','responses.frames.bin','frames.jsonl')})
  if changes:transport.update(changes)
  bodies['transport.json']=enc(transport);bodies['OBSERVATION.json']=enc(obs)
  for n,b in bodies.items():(dest/n).write_bytes(b)
  return dest,dict(synthetic=True,files={n:pin(b)for n,b in bodies.items()},observation=obs)
 dest,meta=fixture('positive',qs,rs,observations)
 positive=W.audit_sgd_trace(dest,image,observations);need(positive['frames']==4 and len(positive['sgd_version5'])==1 and len(positive['public53_frames'])==3,'complete synthetic fixed42 protocol positive')
 report['synthetic_positive']=dict(fixture=meta,reader_result=positive)
 def replace_word(raw,offset,value):
  b=bytearray(raw);struct.pack_into('<Q',b,offset,value);return bytes(b)
 variants=[]
 for name,index,offset,value,role in [
  ('version4-request',2,40,4,'request'),('wrong-parameter',2,48,12,'request'),
  ('wrong-previous-momentum',2,56,12,'request'),('wrong-config',2,96,0,'request'),
  ('wrong-response-version',2,64,4,'response'),('semantic-error611303',2,72,611303,'response'),
  ('wrong-return-handle',2,48,14,'response'),('reply-population',2,16,0,'response'),
  ('reply-command',2,32,90,'response'),('ordinary-status7',2,24,7,'response'),
  ('owner-value0',0,48,0,'response')]:
  bq,br=copy.deepcopy(qs),copy.deepcopy(rs);target=bq if role=='request'else br;target[index]=replace_word(target[index],offset,value);variants.append((name,bq,br,observations,None,b''))
 variants.extend([
  ('only-two-owner-audits',qs[:-1],rs[:-1],observations,None,b''),
  ('two-SGD-commands',qs+[qs[2]],rs+[rs[2]],observations,None,b''),
  ('wrong-step-window',qs,rs,[dict(observations[0],frame_before_step=3)],None,b''),
  ('wrong-label',qs,rs,[dict(observations[0],label='plain')],None,b''),
  ('not-stopped',qs,rs,observations,{'process_stopped':False},b''),
  ('not-EOF',qs,rs,observations,{'clean_eof':False},b''),
  ('nonzero-exit',qs,rs,observations,{'exit_code':7},b''),
  ('cleanup-error',qs,rs,observations,{'cleanup_errors':['synthetic']},b''),
  ('retried-frame',qs,rs,observations,{'automatic_request_retry':True},b''),
  ('changed-binary',qs,rs,observations,{'binary_after':dict(image,sha256='0'*64)},b''),
  ('incomplete-frames',qs,rs,observations,{'attempted_frames':5},b''),
  ('nonempty-stderr',qs,rs,observations,None,b'synthetic-error')])
 for name,bq,br,obs,changes,stderr in variants:
  dest,meta=fixture(name,bq,br,obs,changes,stderr)
  refusal(report['frame_mutations'],name,lambda:W.audit_sgd_trace(dest,image,obs),meta)
 outer=ast.parse(raws['RUN_NATIVE_MATERIALIZED42_ONCE.v1.py'].decode())
 main=next(n for n in outer.body if isinstance(n,ast.FunctionDef)and n.name=='main')
 expressions={}
 for node in ast.walk(main):
  if isinstance(node,ast.Assign)and len(node.targets)==1 and isinstance(node.targets[0],ast.Subscript):
   target=node.targets[0]
   if isinstance(target.value,ast.Name)and target.value.id=='result'and isinstance(target.slice,ast.Constant)and target.slice.value in('complete42_worker_pass','status')and not isinstance(node.value,ast.Constant):
    need(target.slice.value not in expressions,'unique actual outer gate');expressions[target.slice.value]=compile(ast.Expression(node.value),'<whole-frozen-outer-gate>','eval')
 need(set(expressions)=={'complete42_worker_pass','status'},'both actual final report gates')
 worker_report=dict(status='PASS_ACTUAL_NATIVE_LOWP_MATERIALIZED42_FIRST_STEP_FIXED_TORCH',completed_cases=42,passed_cases=42,completed_states=42,actual_version5_commands=42,public53_successes=126,observed_original_resource_bounds=True,final_direct_children=[])
 need(eval(expressions['complete42_worker_pass'],{'__builtins__':{}},{'worker_report':worker_report})is True,'complete fixed42 outer positive population')
 for key,value in [('status','FAIL'),('completed_cases',41),('passed_cases',41),('completed_states',41),('actual_version5_commands',41),('public53_successes',125),('observed_original_resource_bounds',False),('final_direct_children',[123])]:
  bad=dict(worker_report);bad[key]=value;need(eval(expressions['complete42_worker_pass'],{'__builtins__':{}},{'worker_report':bad})is False,'actual outer refuses incomplete fixed42 '+key);report['outer_mutations'].append(dict(key=key,worker_report=bad,refused=True))
 result={key:True for key in('protocol_pass','complete42_worker_pass','whole_worker_after_equal','whole_request_after_equal','whole_image_binding_after_equal','final_readback_within_original_outer_bound')}
 need(eval(expressions['status'],{'__builtins__':{}},{'result':result})=='PASS_NATIVE_LOWP_MATERIALIZED42_AND_TERMINAL','actual complete outer terminal positive')
 for key in result:
  bad=dict(result);bad[key]=False;need(eval(expressions['status'],{'__builtins__':{}},{'result':bad})=='FAIL','actual final terminal gate '+key);report['outer_mutations'].append(dict(key=key,terminal_inputs=bad,refused=True))
 old_binding_path=R.parent/'native-lowprecision-public20-v1/preparation-502-v1/NATIVE_IMAGE_BINDING.json'
 old_raw=old_binding_path.read_bytes();need(pin(old_raw)['sha256']=='30c58791541055d45e8eaf1c525e4b0f4aa634a01c2a20ebe695348f233ec000','fixed known-failed source502 binding')
 proof=json.loads(old_raw);W20=mod(R/'prepared-v1/CHECK_NATIVE_SGD20.v5.py','independent_pending20_module')
 report['known_failed_image_refusals']=[]
 refusal(report['known_failed_image_refusals'],'pending20-reject-source502',lambda:W20.validate_image_binding(old_raw,Path(proof['image']['path'])),dict(original_binding=pin(old_raw)))
 proof42=copy.deepcopy(proof);proof42['schema']='heptatorch.native-lowprecision-materialized42.image-binding.v1'
 refusal(report['known_failed_image_refusals'],'pending42-reject-source502',lambda:W.validate_image_binding(enc(proof42),Path(proof['image']['path'])),dict(original_binding=pin(old_raw),only_schema_changed=True,complete_updated_binding=pin(enc(proof42))))
 for name,worker,outer in [('PREPARE_NATIVE_MATERIALIZED42_REQUEST.v1.py','CHECK_NATIVE_MATERIALIZED42.v1.py','RUN_NATIVE_MATERIALIZED42_ONCE.v1.py'),('PREPARE_NATIVE_SGD20_REQUEST.v5.py','CHECK_NATIVE_SGD20.v5.py','RUN_NATIVE_SGD20_ONCE.v3.py')]:
  M=mod(R/'prepared-v1'/name,'exact_pending_'+name.replace('.','_'));wp=pin((R/'prepared-v1'/worker).read_bytes());op=pin((R/'prepared-v1'/outer).read_bytes())
  need(M.WORKER==(wp['bytes'],wp['sha256'])and M.OUTER==(op['bytes'],op['sha256']),'all pending transitive control pins')
 for name,b in raws.items():
  parent=R/'prepared-v1'if name in FIXED else R/'inputs';need((parent/name).read_bytes()==b,'complete fixed input after')
  report['input_bindings'].append(dict(path=str(parent/name),content=pin(b),whole_final_equal=True))
 need(old_binding_path.read_bytes()==old_raw,'old source502 record unchanged')
 report.update(status='PASS_PURE_FIXED42_REFERENCE_SOURCE_AND_PROTOCOL_CONTROLS_ONLY',complete_reference_cases=42,recorded_stage_snapshots=336,parameter_initial_only_requires_grad_adjusted=True,original14_limits=W.ORIGINAL14,source_inverse_files=len(relation['complete_forward_and_reverse']),assertions=A,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=30,wall_seconds=60,AS_bytes=1073741824),synthetic_protocol_fixture_count=1+len(variants),all_native_and_Torch_execution_forbidden=True,image_unbound=True,application_request_created=False)
 need(report['CPU_seconds']<=30 and report['wall_seconds']<=60,'whole pure-control original bound')
 report['all_files_before_report']={str(p.relative_to(out)):pin(p.read_bytes())for p in sorted(out.rglob('*'))if p.is_file()}
 (out/'REPORT.json').write_bytes(enc(report));print(json.dumps({k:report[k]for k in('status','complete_reference_cases','recorded_stage_snapshots','source_inverse_files','assertions','CPU_seconds','wall_seconds','synthetic_protocol_fixture_count')},sort_keys=True));return 0
if __name__=='__main__':
 try:raise SystemExit(main())
 except Exception as e:
  p=R/'controls-actual-v1';p.mkdir(exist_ok=True);b=enc(dict(status='FAIL_PURE_CONTROL',native_executed=False,Torch_executed=False,VM_executed=False,failure=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),assertions=A));(p/'FAILURE.json').write_bytes(b);sys.stderr.write(b.decode());raise
