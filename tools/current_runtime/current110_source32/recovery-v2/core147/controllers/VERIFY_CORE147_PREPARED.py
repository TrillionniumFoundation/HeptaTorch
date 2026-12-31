"""Run bounded pure checks on the complete Core147 sources; no SOURCE/model fork."""
import ast,copy,hashlib,json,resource,signal,time,types
from pathlib import Path
P=Path('/workspace/heptatorch-source32-ci-v2/owner147-bridge')
O=Path('/workspace/heptatorch-source32-ci-v2/core147-prepared-v2')
Q=Path('/tmp/heptatorch-source32-ci-recovery-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
clock=time.monotonic();cpu=time.process_time();checks=[]
def check(name,value):
 assert value,name
 checks.append(dict(name=name,status='PASS'))
def reject(name,f,expected):
 try:f()
 except Exception as e:
  assert expected in str(e),(name,type(e).__name__,str(e))
  checks.append(dict(name=name,status='PASS_REJECTED',exception_type=type(e).__name__,message=str(e)))
 else:raise AssertionError(name+' accepted')
def replay(name):
 d=json.loads((O/name).read_bytes());a=d['before']['whole_utf8'].encode();b=d['after']['whole_utf8'].encode()
 check(name+' complete before/after pins',pin(a)=={k:d['before'][k]for k in('bytes','sha256')}and pin(b)=={k:d['after'][k]for k in('bytes','sha256')})
 x=a
 for s in d['edits']:
  check(name+' forward preimage '+str(len(checks)),pin(x)==s['whole_before']and x.count(s['before_utf8'].encode())==1)
  x=x.replace(s['before_utf8'].encode(),s['after_utf8'].encode(),1)
  check(name+' forward result '+str(len(checks)),pin(x)==s['whole_after'])
 check(name+' complete forward',x==b)
 for s in reversed(d['edits']):
  assert pin(x)==s['whole_after']and x.count(s['after_utf8'].encode())==1
  x=x.replace(s['after_utf8'].encode(),s['before_utf8'].encode(),1);assert pin(x)==s['whole_before']
 check(name+' complete inverse',x==a)
 return a,b,d
old_core,core,core_relation=replay('CORE_WHOLE_SOURCE_INVERSE.json')
old_task,task,task_relation=replay('TASK_WHOLE_SOURCE_INVERSE.json')
check('complete unchanged input controller bytes',core==(O/'FULL_SEMANTIC_CORE_CURRENT.py').read_bytes()and task==(O/'CORE_GROUP_TASK_CURRENT.py').read_bytes())
md=json.loads((O/'MANIFEST_WHOLE_INVERSE.json').read_bytes());old_manifest=json.loads(md['before']['whole_utf8']);manifest=json.loads(md['after']['whole_utf8']);v=copy.deepcopy(old_manifest)
for s in md['edits']:
 assert pin(enc(v))==s['whole_before'];n=v
 for k in s['path'][:-1]:n=n[k]
 assert(s['path'][-1]in n)==s['existed']
 if s['existed']:assert n[s['path'][-1]]==s['before_value']
 n[s['path'][-1]]=s['after_value'];assert pin(enc(v))==s['whole_after']
check('six complete manifest edits forward',v==manifest and enc(v)==(O/'CURRENT_ASSETS.json').read_bytes())
for s in reversed(md['edits']):
 assert pin(enc(v))==s['whole_after'];n=v
 for k in s['path'][:-1]:n=n[k]
 assert n[s['path'][-1]]==s['after_value']
 if s['existed']:n[s['path'][-1]]=s['before_value']
 else:del n[s['path'][-1]]
 assert pin(enc(v))==s['whole_before']
check('six complete manifest edits inverse',v==old_manifest and enc(v)==md['before']['whole_utf8'].encode())
ns={'__name__':'_core147_pure_verification_'};exec(compile(core,'FULL_SEMANTIC_CORE_CURRENT.py','exec'),ns)
tn={'__name__':'_core147_task_pure_verification_'};exec(compile(task,'CORE_GROUP_TASK_CURRENT.py','exec'),tn)
check('original180 CPU and2GiB task resource',tn['RESOURCE']==dict(timeout_seconds=180,memory_max_bytes=2147483648)==manifest['resource'])
check('exact one source unit across core task manifest',tn['UNIT']==ns['CURRENT_UNIT']==manifest['source_unit'])
check('whole manifest pin across both control modules',tn['CURRENT_MANIFEST']==ns['CURRENT_MANIFEST']==pin(enc(manifest)))
rows=ns['current_asset_rows'](manifest);oldrows=ns['current_asset_rows'](old_manifest)
check('53 exact asset identities and138 roles',len(rows)==53 and sum(r['bytes']for r in rows.values())==149567882 and 85+len(rows)==138)
check('complete original client layer unchanged',manifest['client']==old_manifest['client'])
for k in('files','decoded','current_layer','current134_layer'):
 check('entire prior Owner layer '+k+' unchanged',manifest['owner'][k]==old_manifest['owner'][k])
check('old owner population inputs remain in full current set',all(rows[p]==r for p,r in ns['current_asset_rows'](old_manifest['owner']).items()))
conflict=[next(iter(rows.values()))];conflict.append(dict(conflict[0],sha256='0'*64))
reject('conflicting identity for one fixed path',lambda:ns['current_asset_rows'](conflict),'one complete current asset identity')
mapped=json.loads((O/'EXACT_NEW_ASSET_ROWS.json').read_bytes())
for r in mapped['rows']:
 b=Path(r['local_path']).read_bytes();check('whole new asset '+r['role'],pin(b)=={k:r['virtual'][k]for k in('bytes','sha256')})
semantic=(Q/'semantic147-actual-v2/CURRENT_SEMANTIC_VIEW.hepta').read_bytes()
union_raw=(Q/'semantic147-actual-v2/OWNER147_UNION_SPEC.json').read_bytes();union=json.loads(union_raw)
baseline=(Q/'original-owner-inputs-v2/OWNER_BASELINE.original.hepta').read_bytes()
proof=ns['positioned_union_inverse'](semantic,union,baseline)
check('actual147 complete source functions and14 positional helpers',len(proof['steps'])==161 and sum(s['kind']=='function'for s in proof['steps'])==147 and sum(s['kind']=='helper'for s in proof['steps'])==14 and proof['full_forward_inverse']is True)
check('actual exact whole source reconstruction',proof['whole_before']==pin(baseline)and proof['whole_after']==pin(semantic)and proof['helper_positions_not_assumed_to_be_at_tail']is True)
bad=copy.deepcopy(union);bad['functions'].pop(next(iter(bad['functions'])))
reject('missing one required Owner function',lambda:ns['positioned_union_inverse'](semantic,bad,baseline),'complete current147 functions')
bad=copy.deepcopy(union);bad['functions'][next(iter(bad['functions']))]['after']['sha256']='0'*64
reject('whole function identity changed',lambda:ns['positioned_union_inverse'](semantic,bad,baseline),'whole current union function endpoints')
bad=copy.deepcopy(union);bad['new_helpers'][next(iter(bad['new_helpers']))]['sha256']='0'*64
reject('whole helper identity changed',lambda:ns['positioned_union_inverse'](semantic,bad,baseline),'one complete actual helper insertion')
reject('historical baseline differs by one byte',lambda:ns['positioned_union_inverse'](semantic,union,baseline+b'\n'),'entire current semantic runtime inverses')
tree=ast.parse(task);guards={}
for n in ast.walk(tree):
 if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=='need'and len(n.args)==2 and isinstance(n.args[1],ast.Constant):
  label=n.args[1].value
  if label in('complete current original-population model contract','complete actual current Core endpoint and population','complete additional current getter population and exact bounded-contract controllers'):
   guards[label]=n.args[0]
check('both independent child and parent population guards retained',len(guards)==3)
g=json.loads((P/'GETTER147_COMPONENT_CONTRACT.json').read_bytes())if(P/'GETTER147_COMPONENT_CONTRACT.json').exists()else None
model=(P/'original/GETTER_SEMANTICS.original.py').read_bytes().replace(b'"scanad3845_chain":int(m==1)',b'"gradient_query_state_r53_v1":int(m==1)',1).replace(b'10360:b,0:e};saved=dict(mem)',b'10360:b,10040:0,0:e};saved=dict(mem)',1)
getter=dict(current_states=4640,current_mutations=3,current_helper_bounded_contract_explicit=True,current_copy54_bounded_states=2640,current_copy54_guard_rejections=15,current_checked_intrinsic_rejections=5,whole_getter_readonly_claimed=False,current_contract_controller=pin((P/'CURRENT_GETTER147_CONTRACT.py').read_bytes()),current_derived_verifier=pin(model))
c=dict(status='PASS_ALL_FIVE_CURRENT_SOURCE_ORIGINAL_POPULATIONS',all_original_populations_retained=True,all_original_population_results_compared=True,all_verifier_callables_original=False,original_owner_adjoint_getter_graph_callables_unchanged=True,owner_function_rows=147,owner_helper_rows=14,current_function_count=4470,physical_runtime=manifest['physical_runtime'],exact32_projected_runtime=pin(semantic),integer_getter=getter)
self=types.SimpleNamespace(expected_core_physical=manifest['physical_runtime'],expected_semantic=pin(semantic))
def accepted(label,obj):return eval(compile(ast.Expression(guards[label]),'<exact original task predicate>','eval'),{'core':obj,'self':self})
for label in guards:check('pure terminal predicate accepts complete supplied fields: '+label,accepted(label,c)is True)
for label in('complete current original-population model contract','complete actual current Core endpoint and population'):
 for key,badvalue in(('owner_function_rows',134),('owner_function_rows',146),('owner_helper_rows',13),('current_function_count',4469)):
  bad=copy.deepcopy(c);bad[key]=badvalue;check('pure terminal predicate rejects '+label+' '+key+'='+str(badvalue),accepted(label,bad)is False)
label='complete additional current getter population and exact bounded-contract controllers'
for key,badvalue in(('current_states',4639),('current_mutations',2),('current_copy54_bounded_states',2639),('current_copy54_guard_rejections',14),('current_checked_intrinsic_rejections',4),('whole_getter_readonly_claimed',True),('current_contract_controller',dict(bytes=26969,sha256='552c3fe36bd3c98a17e308b5e9b163191030206e1f49df043a719670d5b60d30')),('current_derived_verifier',dict(bytes=3211,sha256='e3dc6ef9f83ae7d8ac09ced0a2595d7951b1f5503f528a26b26b6056351e0060'))):
 bad=copy.deepcopy(c);bad['integer_getter'][key]=badvalue;check('pure terminal predicate rejects getter '+key,accepted(label,bad)is False)
proof_raw=enc(proof)
with(O/'COMPLETE147_POSITIONAL_SOURCE_PROOF.json').open('xb')as f:f.write(proof_raw)
report=dict(schema='heptatorch.current110.core147.prepared-validation.v1',status='PASS_PURE_SOURCE_POSITIONAL_INVERSES_AND_EXACT_TASK_PREDICATES_ONLY',checks=checks,check_count=len(checks),core=pin(core),task=pin(task),manifest=pin(enc(manifest)),asset_count=len(rows),asset_bytes=sum(r['bytes']for r in rows.values()),base_roles=85,total_roles=138,complete_positional_proof=pin(proof_raw),original_task_methods_preserved=29,original_core_functions_and_classes_preserved=19,terminal_predicate_fixtures_are_synthetic=True,Core_bind_current_executed=False,full_SOURCE_admission=None,original32_admission=None,H_started=False,native_executed=False,original_model_executed=False,elapsed_seconds=time.monotonic()-clock,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,local_pure_limits=dict(cpu_seconds=60,alarm_seconds=90,address_space_bytes=2147483648),original_SOURCE_limits=dict(cpu_seconds=180,outer_seconds=420,memory_max_bytes=2147483648))
with(O/'ACTUAL_PURE_VALIDATION_REPORT.json').open('xb')as f:f.write(enc(report))
print(json.dumps({k:report[k]for k in('status','check_count','asset_count','asset_bytes','total_roles','elapsed_seconds','cpu_seconds','maxrss_kib','full_SOURCE_admission')}))
