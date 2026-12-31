import copy,hashlib,json,resource,signal,time,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
P=Path('/workspace/heptatorch-source32-ci-v2/owner147-bridge');Q=Path('/tmp/heptatorch-source32-ci-recovery-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
raw=(P/'CURRENT_GETTER147_CONTRACT.py').read_bytes();M=types.ModuleType('getter147');exec(compile(raw,'getter147','exec'),M.__dict__)
baseline=(Q/'original-owner-inputs-v2/OWNER_BASELINE.original.hepta').read_bytes()
prior_physical=(Q/'original-owner-inputs-v2/OLD_PHYSICAL_1cf8.hepta').read_bytes();prior_semantic=(Q/'original-owner-inputs-v2/OLD_SEMANTIC_d696.hepta').read_bytes()
current_physical=next(Path('/workspace/heptatorch-r56-baseline/runtime/current110').rglob('runtime.hepta')).read_bytes();current_semantic=(Q/'semantic147-actual-v2/CURRENT_SEMANTIC_VIEW.hepta').read_bytes()
model=(P/'original/GETTER_SEMANTICS.original.py').read_bytes();spec=(P/'original/GETTER_PATCH_SPEC.original.json').read_bytes();vm=(P/'original/GETTER_VM.original.py').read_bytes()
old=M.ci_complete_definitions(baseline);prior=M.ci_complete_definitions(prior_semantic);current=M.ci_complete_definitions(current_semantic)
bridge=dict(previous_current_definitions=prior,previous_physical_raw=prior_physical,previous_semantic_raw=prior_semantic,
 current_source_relation_raw=(Q/'semantic147-actual-v2/COMPLETE_SOURCE_RELATION.json').read_bytes(),original_contract_raw=(P/'original/CURRENT_GETTER_CONTRACT.py').read_bytes())
base=[old,current,current_physical,current_semantic,model,spec,vm,bridge];rows=[];start=time.process_time()
def refusal(name,args,edit):
 failure=None
 try:M.derive_binding_current147(*args)
 except (AssertionError,KeyError)as e:failure=dict(type=type(e).__name__,message=str(e))
 assert failure is not None,name
 rows.append(dict(name=name,exact_mutation=edit,rejection=failure))
for i,name in((2,'current_physical'),(3,'current_semantic'),(4,'original_model'),(5,'original_spec'),(6,'original_vm')):
 args=list(base);args[i]=args[i]+b'\n';refusal(name,args,dict(argument=i,append_utf8='\n',before=pin(base[i]),after=pin(args[i])))
for key in('previous_physical_raw','previous_semantic_raw','current_source_relation_raw','original_contract_raw'):
 args=list(base);args[7]=dict(bridge);args[7][key]=bridge[key]+b'\n';refusal(key,args,dict(bridge_key=key,append_utf8='\n',before=pin(bridge[key]),after=pin(args[7][key])))
for label,change in(('missing_bridge_role','remove'),('unknown_bridge_role','add')):
 args=list(base);args[7]=dict(bridge)
 if change=='remove':del args[7]['current_source_relation_raw']
 else:args[7]['unknown']=b''
 refusal(label,args,dict(change=change,key='current_source_relation_raw'if change=='remove'else'unknown'))
args=list(base);args[1]=dict(current);del args[1]['gradient_get_public'];refusal('missing_current_definition',args,dict(remove='gradient_get_public'))
args=list(base);args[7]=dict(bridge);args[7]['previous_current_definitions']=dict(prior);del args[7]['previous_current_definitions']['gradient_get_public'];refusal('missing_prior_definition',args,dict(remove='gradient_get_public',domain='previous_current_definitions'))
inverse=json.loads((P/'CURRENT_GETTER147_CONTRACT_WHOLE_INVERSE.json').read_bytes());oldraw=inverse['before']['whole_utf8'].encode();after=inverse['after']['whole_utf8'].encode()
assert oldraw==(P/'original/CURRENT_GETTER_CONTRACT.py').read_bytes()and after==raw
for step in inverse['edits']:
 at=step['offset'];a=step['before'].encode();b=step['after'].encode();assert oldraw[at:at+len(a)]==a;oldraw=oldraw[:at]+b+oldraw[at+len(a):]
assert oldraw==raw
for step in reversed(inverse['edits']):
 at=step['offset'];a=step['before'].encode();b=step['after'].encode();assert oldraw[at:at+len(b)]==b;oldraw=oldraw[:at]+a+oldraw[at+len(b):]
assert oldraw==(P/'original/CURRENT_GETTER_CONTRACT.py').read_bytes()
out=Path('/dev/shm/heptatorch-source32-getter-v1/DERIVATION_REFUSALS.json');assert not out.exists()
report=dict(status='PASS_ALL13_EXPLICIT_BINDING_REFUSALS_AND_WHOLE_CONTROLLER_INVERSE_ONLY',controller=pin(raw),negative_controls=rows,
 original26969_prefix_unchanged=True,whole_forward_inverse=True,cpu_seconds=time.process_time()-start,full_SOURCE_admission=None,native_admission=None)
assert len(rows)==13;out.write_bytes(enc(report));print(json.dumps(dict(path=str(out),**pin(enc(report)),negative_controls=len(rows),cpu_seconds=report['cpu_seconds'])))
